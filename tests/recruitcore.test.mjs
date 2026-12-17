/* Offer Readiness Score, firm styles and the recruiting autopilot. Run: node --test tests/recruitcore.test.mjs */
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import path from "node:path";
import {fileURLToPath} from "node:url";
const root=path.join(path.dirname(fileURLToPath(import.meta.url)),"..");
const win={};
const ctx=vm.createContext({window:win,globalThis:{},Math,Object,Date,Set,String,Number,Array,JSON});
vm.runInContext(fs.readFileSync(path.join(root,"js/recruitcore.js"),"utf8"),ctx);
const R=win.MARecruit;
/* two tiny tracks: Foundations (f) and Private Equity (pe), 3 questions per level */
const TRACKS=[{id:"f",name:"Foundations",levels:[{n:"Accounting basics",q:[["a1"],["a2"],["a3"]]},{n:"EV basics",q:[["e1"],["e2"],["e3"]]}]},
  {id:"pe",name:"Private Equity",levels:[{n:"Paper LBO",q:[["p1"],["p2"],["p3"]]}]}];
const env={TRACKS,qKey:k=>"k"+k,today:"2026-12-16"};
const stat=(r,w)=>({r,w});

test("firm styles: known names, Bain Capital vs Bain, path fallback",()=>{
  assert.equal(R.archKey("Evercore"),"eb");
  assert.equal(R.archKey("Goldman Sachs"),"bb");
  assert.equal(R.archKey("Bain Capital"),"pe");
  assert.equal(R.archKey("Bain & Company"),"cons");
  assert.equal(R.archKey("Houlihan Lokey"),"rx");
  assert.equal(R.archKey("Citadel"),"mk");
  assert.equal(R.archKey("Some Regional Bank"),"bb");
  assert.equal(R.archKey("",  "Private equity"),"pe");
  assert.ok(R.sameFirm("Goldman","Goldman Sachs")&&R.sameFirm("goldman sachs","Goldman")&&!R.sameFirm("","Goldman"));
});

test("empty state scores 0 and the fixes point at the biggest gaps",()=>{
  const sc=R.score({},"Evercore",env);
  assert.equal(sc.total,0);assert.equal(sc.arch.key,"eb");
  const fx=R.fixes(sc,env);assert.equal(fx.length,3);
  assert.equal(fx[0].k,"tech");assert.ok(fx.every((f,i)=>i===0||fx[i-1].gain>=f.gain),"sorted by gain");
});

test("every part adds up and is capped at 100",()=>{
  const qstat={};for(const k of ["a1","a2","a3","e1","e2","e3"])qstat["k"+k]=stat(10,0);
  const S={qstat,superdays:[{sim:1,overall:10,firm:"Goldman Sachs"},{sim:1,overall:10,firm:"Morgan Stanley"}],
    ncrm:[{name:"Ann",firm:"Goldman Sachs",stage:"Referral / intro"}],coffee:[{sc:10}],apps:[{f:"Goldman Sachs",r:"SA",stage:"Offer"}]};
  const sc=R.score(S,"Goldman",env);
  assert.equal(sc.parts.tech.pts,40);assert.equal(sc.parts.interview.pts,25);assert.equal(sc.parts.network.pts,20);assert.equal(sc.parts.apply.pts,15);
  assert.equal(sc.total,100);
});

test("technicals scale with practice; Superdays in another style count at 80%",()=>{
  const S={qstat:{ka1:stat(5,5)},superdays:[{sim:1,overall:8,firm:"Citadel"},{sim:1,overall:8,firm:"Citadel"}]};
  const sc=R.score(S,"Evercore",env);
  assert.equal(sc.parts.tech.n,10);assert.equal(sc.parts.tech.pts,Math.round(40*0.5*(10/40)));
  assert.equal(sc.parts.interview.matched,0);assert.equal(sc.parts.interview.pts,Math.round(25*0.8*0.8));
  /* with networking and the application maxed, the off-style Superdays become a top fix */
  const S2={...S,ncrm:[{name:"Ann",firm:"Evercore",stage:"Referral / intro"}],coffee:[{sc:10}],apps:[{f:"Evercore",stage:"Offer"}]};
  const fx=R.fixes(R.score(S2,"Evercore",env),env);assert.ok(fx.some(f=>f.act==="superday"&&f.arg==="Evercore"));
});

test("weekly history: one entry a day, change vs a week ago",()=>{
  const S={};R.record(S,"Evercore",30,"2026-12-01");R.record(S,"Evercore",35,"2026-12-08");R.record(S,"Evercore",40,"2026-12-08");R.record(S,"Evercore",52,"2026-12-16");
  assert.equal(S.rdHist.evercore.length,3,"same day overwrites");
  assert.equal(R.weekChange(S,"Evercore","2026-12-16"),12);
  assert.equal(R.weekChange({},"Evercore","2026-12-16"),null);
});

test("targets: added firms first, rejected applications left out, no duplicates",()=>{
  const S={rdTargets:["Evercore"],apps:[{f:"evercore partners",stage:"Applied"},{f:"Lazard",stage:"Rejected"},{f:"Goldman Sachs",stage:"Planning"}],superdays:[{firm:"Goldman"}]};
  assert.deepEqual([...R.targets(S)],["Evercore","Goldman Sachs"]);
});

test("autopilot: deadlines 3 days early, overdue follow-ups today, first contact, daily study, weekly reps",()=>{
  const S={qstat:{ka1:stat(1,4)},apps:[{f:"Evercore",r:"SA",stage:"Planning",d:"2026-12-22"},{f:"Lazard",stage:"Planning",d:"2027-03-01"}],
    ncrm:[{name:"Ann",firm:"Moelis",stage:"Replied",next:"2026-12-10"}]};
  const p=R.plan(S,env,14),on=d=>p.filter(x=>x.date===d);
  assert.ok(p.some(x=>x.kind==="apply"&&x.date==="2026-12-19"&&/Evercore/.test(x.text)));
  assert.ok(!p.some(x=>/Lazard application/.test(x.text)),"deadline outside the window");
  assert.ok(on("2026-12-16").some(x=>x.text==="Follow up with Ann (Moelis)"),"overdue follow-up lands today");
  assert.ok(p.some(x=>x.text==="Reach out to someone at Evercore"));
  assert.equal(p.filter(x=>x.kind==="study").length,14);
  assert.ok(on("2026-12-16").some(x=>x.text==="Drill Accounting basics"));
  assert.equal(p.filter(x=>x.act==="superday").length,2);assert.equal(p.filter(x=>x.act==="coffee").length,2);
  assert.equal(new Set(p.map(x=>x.id)).size,p.length,"ids are unique");
  assert.deepEqual(p.map(x=>x.date),p.map(x=>x.date).slice().sort(),"sorted by date");
});

test("Superday firm style keeps fit rounds and swaps technicals into the firm's categories",()=>{
  const MOCK=[{c:"LBO & PE",d:2,q:"lbo1"},{c:"LBO & PE",d:2,q:"lbo2"},{c:"LBO & PE",d:1,q:"lbo0"},{c:"Accounting",d:3,q:"acc"},{c:"Behavioral",d:1,q:"why"}];
  const Rr=[{r:"Analyst"},{r:"Associate"},{r:"Vice President"},{r:"Managing Director"}];
  const md={c:"Behavioral",q:"Why Blackstone?",custom:1},qs=[{c:"Accounting",q:"x"},{c:"Accounting",q:"y"},{c:"Accounting",q:"z"},md];
  const out=R.sdQs("Blackstone","",Rr,qs,MOCK,[],false,[]);
  assert.equal(out[3],md);
  assert.ok(out.slice(0,3).every(q=>["LBO & PE","Valuation & DCF","Accounting"].includes(q.c)));
  assert.equal(new Set(out.slice(0,3).map(q=>q.q)).size,3,"no repeats");
  assert.match(R.sdVoice("Blackstone",""),/Buy-side/);assert.equal(R.sdVoice("",""),"");
});

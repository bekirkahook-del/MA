// Run: node tests/hit-tracking.test.mjs  (must print PASS twice). Guards the visit counter: no lost events, no double counts, safe parallel writes.
process.env.SUPABASE_SERVICE_ROLE_KEY="eyJtest";
const rows=new Map();let clock=1;
globalThis.fetch=async(url,opt={})=>{url=String(url);const m=opt.method||"GET";
 const id=(url.match(/id=eq\.([^&]+)/)||[])[1];const ua=(url.match(/updated_at=eq\.([^&]+)/)||[])[1];
 await new Promise(r=>setTimeout(r,Math.random()*5));
 if(m==="GET"){const r=rows.get(id);return new Response(JSON.stringify(r?[{data:structuredClone(r.data),updated_at:r.updated_at}]:[]),{status:200})}
 if(m==="POST"){const b=JSON.parse(opt.body);if(!rows.has(b.id))rows.set(b.id,{data:b.data,updated_at:"u"+(clock++)});return new Response("",{status:201})}
 if(m==="PATCH"){const r=rows.get(decodeURIComponent(id));if(!r)return new Response("[]",{status:200});if(ua&&decodeURIComponent(ua)!==r.updated_at)return new Response("[]",{status:200});
   const b=JSON.parse(opt.body);r.data=b.data;r.updated_at="u"+(clock++);return new Response(JSON.stringify([{}]),{status:200})}
 return new Response("",{status:500})};
const {default:h}=await import("../netlify/functions/hit.mjs");
const call=b=>h(new Request("http://x/hit",{method:"POST",headers:{"user-agent":"Mozilla/5.0 iPhone Mobile"},body:JSON.stringify(b)}),{geo:{}});
const v="abcd1234efgh";
// 1) events BEFORE the page-view exists, plus 8 parallel event+time writes
await Promise.all([call({v,ev:{gate_shown:1},p:"/",src:"tiktok",cmp:"dcf-explained"}),call({v,time:{"home":5},p:"/"}),call({v,ev:{gate_step_name:1},p:"/"}),call({v,ev:{gate_shown:1}}),call({v,time:{"home":5}}),call({v,ev:{gate_leave:1}}),call({v,time:{"learn":10}}),call({v,ev:{gate_shown:1}})]);
// 2) page-view arriving afterwards must not wipe anything
await call({v,p:"/",src:"tiktok",cmp:"dcf-explained"});
const row=[...rows.entries()].find(([k])=>k.endsWith("abcd1234efgh"))[1].data;
console.log(JSON.stringify({rows:rows.size,ev:row.ev,time:row.time,src:row.src,cmp:row.cmp}));

// 3) a retried payload (same nonce) must not count twice; meta fields land
const v2="zzzz9999yyyy";const dupBody={v:v2,ev:{gate_shown:1,view_learn:1},n:"abc123",w:"wall",err:["TypeError x @app.js:9"],perf:{ttfb:80,load:900,lcp:1200},iab:true,sw:390,lang:"en-US"};
await call(dupBody);await call(dupBody);await call({...dupBody,n:"def456",ev:{gate_step_name:1},w:"learn > lessons"});
const r2=[...rows.entries()].find(([k])=>k.endsWith(v2))[1].data;
console.log(JSON.stringify({ev:r2.ev,last:r2.last,err:r2.err,perf:r2.perf,iab:r2.iab,sw:r2.sw,ets:Object.keys(r2.ets||{}).length}));
const ok2=r2.ev.gate_shown===1&&r2.ev.gate_step_name===1&&r2.last==="learn > lessons"&&r2.err.length===1&&r2.perf.lcp===1200&&r2.iab===true&&r2.sw===390&&Object.keys(r2.ets).length===3;
console.log(ok2?"PASS dedupe+meta":"FAIL dedupe+meta");
// 4) Core Web Vitals: vitals-only payloads keep the worst INP/CLS and the first FCP; junk is ignored; a retry isn't applied twice
const v3="vitals000111";await call({v:v3,p:"/"});await call({v:v3,vit:{fcp:900,cls:40,inp:120},n:"vv1"});await call({v:v3,vit:{fcp:1500,cls:12,inp:340},n:"vv2"});await call({v:v3,vit:{fcp:-5,cls:"x",inp:999999},n:"vv3"});
const r3=[...rows.entries()].find(([k])=>k.endsWith(v3))[1].data;const ok3=r3.vit&&r3.vit.fcp===900&&r3.vit.cls===40&&r3.vit.inp===340;
console.log(ok3?"PASS vitals":"FAIL vitals "+JSON.stringify(r3.vit));
const ok=ok2&&ok3&&row.src==="tiktok"&&row.cmp==="dcf-explained"&&rows.size===3&&row.ev.gate_shown===3&&row.ev.gate_step_name===1&&row.ev.gate_leave===1&&row.time.home===10&&row.time.learn===10;
console.log(ok?"PASS no events lost":"FAIL");process.exit(ok?0:1);

/* Track decks: what each career path's deck is, and the math behind it.
   The AI only pulls inputs out of the case. Every IRR, recovery, price target and payback is calculated here, by code,
   so it can't be made up. Pure on purpose: the browser (js/casedeck.js), the server (netlify/functions/casedeck.mjs)
   and tests/deckmath.test.mjs all use this one file. Money is in $ millions and shares in millions unless a label says otherwise. */
(function(root){
"use strict";
/* small calculator for "=12*8%*3": the AI hands over the sum, never the answer. Numbers and + - * / ( ) % only; anything else is null. */
function calc(str){const t=String(str).replace(/^=/,"").replace(/[,\s$€£¥]/g,"").replace(/[×x](?=[\d(])/g,"*").replace(/÷/g,"/").replace(/−/g,"-");if(!t||t.length>160||/[^\d.+\-*/()%]/.test(t))return null;let p=0;
  const atom=()=>{if(t[p]==="-"){p++;return -atom()}if(t[p]==="("){p++;const v=sum();if(t[p++]!==")")throw 0;return pct(v)}const m=/^\d*\.?\d+|^\d+\.?/.exec(t.slice(p));if(!m)throw 0;p+=m[0].length;return pct(+m[0])};
  const pct=v=>{if(t[p]==="%"){p++;return v/100}return v},mul=()=>{let v=atom();while(t[p]==="*"||t[p]==="/"){const o=t[p++],w=atom();v=o==="*"?v*w:v/w}return v},sum=()=>{let v=mul();while(t[p]==="+"||t[p]==="-"){const o=t[p++],w=mul();v=o==="+"?v+w:v-w}return v};
  try{const v=sum();return p===t.length&&isFinite(v)?v:null}catch(e){return null}}
const isSum=v=>typeof v==="string"&&/[\d)%]\s*[-+*/×÷−]\s*[\d(]/.test(v);
const num=v=>v===null||v===undefined||v===""||typeof v==="boolean"?null:isFinite(+v)?+v:typeof v==="string"?calc(isSum(v)?v:v.replace(/[%x]\s*$/i,"")):null;
const has=(...a)=>a.every(v=>num(v)!==null);
const rd=(x,d=0)=>{const m=Math.pow(10,d);return Math.sign(x)*Math.round(Math.abs(x)*m*(1+1e-12))/m||0};
const n=(x,d=0)=>rd(x,d).toLocaleString("en-US",{minimumFractionDigits:0,maximumFractionDigits:d});
const neg=(x,s)=>x<0?"-"+s:s;
const CUR=["$","€","£","¥","C$","A$","₹","CHF "];let cur="$"; /* the case's own currency; set for each view */
const $m=x=>{const a=Math.abs(x);return neg(rd(x,1),rd(a)>=1000?`${cur}${n(a/1000,2)}B`:`${cur}${n(a,a<100?1:0)}M`)};
const $p=x=>neg(x,`${cur}${Math.abs(x).toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2})}`);
const X=(x,d=1)=>`${rd(x,d).toFixed(d)}x`;
const XI=x=>X(x,Math.abs(x*10-Math.round(x*10))>1e-6?2:1);
const pc=(x,d=1)=>`${rd(x,d).toFixed(d)}%`;
const sg=(x,d=1)=>(rd(x,d)>0?"+":"")+pc(x,d);

/* ---------- the six tracks (same ids as PROFS in js/app.js) ---------- */
const TRACKS={
  ib:{desk:"Bid Desk",line:"Which offer wins, and what is the company worth?",out:"ppt",name:"Investment Banking",deck:"Client pitch",sub:"Football field, bids side by side, accretion / dilution, deal timeline",ask:"e.g. Which bid should the founder take?",judge:"a managing director at an investment bank",
    crit:["Clear advice to the client","Valuation holds up","Deal structure and certainty","Process and timeline","Client-ready slides"]},
  pe:{desk:"Deal Screen",line:"Does it hit the target return, and what's the most you can pay?",out:"doc",name:"Private Equity",deck:"Investment committee memo",sub:"Sources & uses, IRR and MOIC, the most you can pay, value creation plan",ask:"e.g. Should the fund bid, and what's the most it should pay?",judge:"a partner on a private equity investment committee",
    crit:["Clear bid or pass","Returns math","Thesis and value creation","Downside and debt","Diligence plan"]},
  hf:{desk:"Pitch Desk",line:"Is the upside worth the risk?",out:"doc",name:"Hedge Funds & Markets",deck:"Stock pitch",sub:"Variant view, catalysts, bull / base / bear targets, what makes you wrong",ask:"e.g. Long or short, and what's the price target?",judge:"a portfolio manager at a hedge fund",
    crit:["Clear long or short","Variant view","Catalysts with dates","Risk / reward","What makes you wrong"]},
  er:{desk:"Coverage Desk",line:"What's the rating and the price target?",out:"doc",name:"Equity Research",deck:"Research note",sub:"Rating, price target, estimates, valuation, risks to the call",ask:"e.g. What's your rating and 12-month price target?",judge:"a director of research at a bank",
    crit:["Clear rating and target","Estimates backed by drivers","Valuation holds up","Catalysts and timing","Risks to the call"]},
  rx:{desk:"Recovery Desk",line:"Who gets paid, and who ends up owning it?",out:"ppt",name:"Restructuring",deck:"Restructuring pitch",sub:"Capital structure, recovery by lender, fulcrum security, options compared",ask:"e.g. How should the company fix its balance sheet?",judge:"a managing director in restructuring advisory",
    crit:["Clear path forward","Capital structure and fulcrum","Recovery math","Liquidity and runway","Creditor dynamics"]},
  mc:{desk:"Case Desk",line:"Why did profits move, and which option pays off?",out:"ppt",name:"Consulting",deck:"Case comp deck",sub:"Answer first, options compared, payback and NPV, phased roadmap",ask:"e.g. Should the company expand into Europe?",judge:"a partner at a strategy consulting firm",
    crit:["Answer first","Structure and logic","Evidence from the case","Economics hold up","Plan you could run"]}};
const track=k=>Object.hasOwn(TRACKS,k)?k:"mc";

/* ---------- inputs: [id, label, unit, default] and tables {id, label, cols} ----------
   A default is a plain assumption. It is always shown as one. */
const INPUTS={
  ib:{f:[["ebitda","EBITDA","$M"],["netDebt","Net debt","$M"],["acqNI","Buyer net income","$M"],["acqShares","Buyer shares","M"],["acqPrice","Buyer share price","$"],["tgtNI","Target net income","$M"],["dealPrice","Purchase price (equity)","$M"],["debtRate","Interest rate on new debt","%"],["tax","Tax rate","%",25],["synergies","Yearly pre-tax synergies","$M"]],
    t:[{id:"methods",label:"Valuation ranges",max:6,cols:[["name","Method"],["low","Low","num"],["high","High","num"],["basis","In",["x EBITDA","$M"]]]},
       {id:"offers",label:"Bids or asking price",max:5,cols:[["name","Bid"],["value","Total value ($M)","num"],["cash","Paid at closing ($M)","num"]]}]},
  pe:{f:[["ebitda","EBITDA today","$M"],["growth","EBITDA growth a year","%"],["entry","Entry multiple","x"],["leverage","Debt","x EBITDA"],["rate","Interest rate","%"],["capex","Capex a year","$M"],["tax","Tax rate","%",25],["years","Years held","yrs",5],["exit","Exit multiple","x"],["target","Target IRR","%",20]],t:[]},
  hf:{f:[["price","Share price today","$"],["eps","EPS today","$"],["dir","Direction","dir","Long"]],
    t:[{id:"cases",label:"Scenarios",max:4,cols:[["name","Case"],["eps","EPS","num"],["mult","P/E","num"],["prob","Odds %","num"],["why","What happens"]]}]},
  rx:{f:[["ebitda","EBITDA","$M"],["cash","Cash","$M"],["burn","Cash burn a month","$M"],["spare","Spare cash to hand out","$M",0],["costs","Bankruptcy and admin costs","$M",0],["low","Low valuation multiple","x EBITDA"],["base","Base valuation multiple","x EBITDA"],["high","High valuation multiple","x EBITDA"]],
    t:[{id:"debt",label:"Capital structure (rank 1 is paid first)",max:8,cols:[["name","Claim"],["amt","Amount ($M)","num"],["rate","Interest %","num"],["rank","Rank","num"]]}]},
  mc:{f:[["disc","Discount rate","%",10],["years","Years looked at","yrs",5]],
    t:[{id:"opts",label:"Options",max:4,cols:[["name","Option"],["cost","Upfront cost ($M)","num"],["gain","Yearly profit gain ($M)","num"]]},
       {id:"pl",label:"Profit, before and after",max:8,cols:[["name","Line"],["was","Before ($M)","num"],["now","After ($M)","num"],["kind","Type",["Cost","Revenue"]]]},
       {id:"size",label:"Market size (each line multiplies the one before)",max:6,cols:[["name","Step"],["v","Number","num"],["unit","Unit"]]}]}};
INPUTS.er={f:INPUTS.hf.f.filter(x=>x[0]!=="dir"),t:INPUTS.hf.t};

/* cleans whatever the AI or the user sends: known keys only, numbers are numbers, plain text is short.
   {f:{id:{v,src}}, t:{id:[{...,src}]}} . src = where the case says it; empty src = an assumption. */
function tidy(k,m){const D=INPUTS[track(k)],o={cur:CUR.includes(m&&m.cur)?m.cur:"$",f:{},t:{}},S=v=>String(v==null?"":v).slice(0,160);
  const F=(m&&m.f)||{},T=(m&&m.t)||{};
  D.f.forEach(([id,,u,def])=>{const x=F[id]||{};
    if(u==="dir"){o.f[id]={v:/short/i.test(x.v)?"Short":"Long",src:S(x.src)};return}
    const v=num(x.v);if(isSum(x.v)&&v!==null)x.src="= "+x.v.replace(/^=\s*/,"");o.f[id]=v===null&&def!==undefined&&!x.cleared?{v:def,src:"",def:true}:Object.assign({v,src:v===null?"":S(x.src)},x.def&&v===def?{def:true}:{},x.cleared&&v===null?{cleared:true}:{})});
  D.t.forEach(t=>{o.t[t.id]=(Array.isArray(T[t.id])?T[t.id]:[]).slice(0,t.max).map(r=>{const y={src:S(r&&r.src)};
    t.cols.forEach(([c,,ty])=>{const v=r&&r[c];if(ty==="num"&&isSum(v)&&num(v)!==null)y.src=("= "+v.replace(/^=\s*/,"")).slice(0,160);y[c]=ty==="num"?num(v):Array.isArray(ty)?(ty.includes(v)?v:ty[0]):String(v==null?"":v).slice(0,90)});return y}).filter(r=>t.cols.some(([c,,ty])=>ty==="num"?r[c]!==null:!Array.isArray(ty)&&r[c]))});
  return o}
const vals=(k,m)=>{const o={},x=tidy(k,m);Object.keys(x.f).forEach(i=>o[i]=x.f[i].v);return Object.assign(o,x.t)};

/* ---------- finance ---------- */
/* Simple LBO: level growth, all free cash flow pays down debt, D&A assumed equal to capex, no fees, interest on opening debt. */
function lbo(i){
  if(!has(i.ebitda,i.growth,i.entry,i.leverage,i.rate,i.exit,i.years)||i.ebitda<=0||i.entry<=0||i.years<1||i.years>15)return null;
  const y=Math.round(i.years),ev=i.ebitda*i.entry,debt0=Math.min(i.ebitda*i.leverage,ev*.95),eq=ev-debt0,g=1+i.growth/100;
  let e=i.ebitda,d=debt0,cash=0,cx=num(i.capex)||0,neg=false;const rows=[];
  for(let t=1;t<=y;t++){e*=g;cx*=g;const int=d*i.rate/100,tax=Math.max(0,(e-cx-int)*(num(i.tax)||0)/100),fcf=e-int-tax-cx;if(fcf<0)neg=true;
    const pay=Math.min(d,fcf);d-=pay;cash+=fcf-pay;rows.push({t,ebitda:e,int,tax,capex:cx,fcf,debt:d})}
  const xev=e*i.exit,xeq=xev-d+cash,moic=xeq/eq,irr=moic>0?(Math.pow(moic,1/y)-1)*100:-100;
  return {years:y,ev,debt0,eq,rows,exitEbitda:e,xev,debtEnd:d,cash,xeq,moic,irr,neg,cover:i.ebitda/(debt0*i.rate/100||Infinity),
    bridge:{growth:(e-i.ebitda)*i.entry,multiple:(i.exit-i.entry)*e,paydown:debt0-d+cash}}}
/* highest entry multiple that still earns the target IRR (same debt, same exit) */
function maxEntry(i){if(!has(i.target))return null;let lo=Math.max(.5,(num(i.leverage)||0)/.95+.01),hi=60;const f=x=>{const r=lbo({...i,entry:x});return r?r.irr:-100};
  if(f(lo)<i.target)return null;for(let k=0;k<60;k++){const m=(lo+hi)/2;f(m)>=i.target?lo=m:hi=m}return lo}
function merger(i){
  if(!has(i.acqNI,i.acqShares,i.acqPrice,i.tgtNI,i.dealPrice)||i.acqShares<=0||i.acqPrice<=0)return null;
  const eps=i.acqNI/i.acqShares,t=1-(num(i.tax)||0)/100,syn=(num(i.synergies)||0)*t,sh=i.dealPrice/i.acqPrice;
  const one=(ni,s)=>({eps:ni/s,acc:(ni/s/eps-1)*100});
  const stock=one(i.acqNI+i.tgtNI,i.acqShares+sh),stockS=one(i.acqNI+i.tgtNI+syn,i.acqShares+sh);let cash=null,cashS=null,int=null;
  if(has(i.debtRate)){int=i.dealPrice*i.debtRate/100*t;cash=one(i.acqNI+i.tgtNI-int,i.acqShares);cashS=one(i.acqNI+i.tgtNI-int+syn,i.acqShares)}
  return {eps,newShares:sh,int,syn,stock,stockS,cash,cashS,pePaid:i.tgtNI>0?i.dealPrice/i.tgtNI:null,peBuyer:eps>0?i.acqPrice/eps:null}}
/* value handed down the ranks; claims with the same rank share pro rata */
function waterfall(ev,debt){let left=Math.max(0,ev);const out=debt.map(()=>0);
  [...new Set(debt.map(d=>d.rank))].sort((a,b)=>a-b).forEach(r=>{const ix=debt.map((d,i)=>i).filter(i=>debt[i].rank===r),tot=ix.reduce((s,i)=>s+debt[i].amt,0),pay=Math.min(left,tot);
    ix.forEach(i=>out[i]=tot?pay*debt[i].amt/tot:0);left-=pay});return {pay:out,left}}
function npv(cost,gain,rate,years){let v=-cost;for(let t=1;t<=years;t++)v+=gain/Math.pow(1+rate/100,t);return v}

/* ---------- views: what a calculated slide shows. {kpis:[{v,l}], table:{head,rows,hi}, chart, note} ----------
   chart kinds: bar {items:[{k,v,t}]}, range {items:[{k,lo,hi,a,b}],marks:[{v,t}]}, bridge {items:[{k,v,t,total}]} */
const noNum=(rows,...c)=>(rows||[]).filter(r=>r.name&&!has(...c.map(x=>r[x])));
const left=(rows,...c)=>{const L=noNum(rows,...c);return L.length?` Left out because a number is missing: ${L.map(r=>r.name).join(", ")}.`:""};
const CALC={
  football(i){const F=(i.methods||[]).filter(m=>has(m.low,m.high)&&(m.basis==="$M"||has(i.ebitda))).map(m=>{const k=m.basis==="$M"?1:i.ebitda,lo=Math.min(m.low,m.high)*k,hi=Math.max(m.low,m.high)*k;return {k:m.name,lo,hi,a:$m(lo),b:$m(hi)}});
    if(F.length<2)return null;
    const O=(i.offers||[]).filter(o=>has(o.value)),lo=Math.max(...F.map(f=>f.lo)),hi=Math.min(...F.map(f=>f.hi)),kp=[];
    if(hi>=lo)kp.push({v:`${$m(lo)} to ${$m(hi)}`,l:"where every method overlaps"});
    O.slice(0,3).forEach(o=>kp.push({v:$m(o.value)+(i.ebitda>0?` (${X(o.value/i.ebitda)})`:""),l:o.name}));
    const say=hi>=lo?O.map(o=>`${o.name} at ${$m(o.value)} is ${o.value>hi?`${$m(o.value-hi)} ABOVE the overlap`:o.value<lo?`${$m(lo-o.value)} BELOW the overlap`:"INSIDE the overlap"}`):["the methods do not all overlap: there is no single range they agree on"];
    return {say,kpis:kp.slice(0,4),chart:{kind:"range",label:"Enterprise value by method",items:F,marks:O.map(o=>({v:o.value,t:o.name}))},note:"Multiples are times EBITDA. Bids are shown at their full headline value."}},
  bids(i){const O=(i.offers||[]).filter(o=>has(o.value));if(O.length<2)return null;const best=Math.max(...O.map(o=>o.value)),C=O.some(o=>has(o.cash));
    const K=O.filter(o=>has(o.cash)),mc=Math.max(...K.map(o=>o.cash)),top=(L,f,x)=>L.filter(o=>o[f]===x).map(o=>o.name).join(" and ");
    const say=[`highest total value: ${top(O,"value",best)}`].concat(K.length>1?[`most money paid at closing: ${top(K,"cash",mc)}`]:[]);
    return {say,table:{head:["Bid","Total value"].concat(i.ebitda>0?["x EBITDA"]:[],C?["Paid at closing","% paid at closing"]:[],["vs. top bid"]),rows:O.map(o=>[o.name,$m(o.value)].concat(i.ebitda>0?[X(o.value/i.ebitda)]:[],C?[has(o.cash)?$m(o.cash):"n/a",has(o.cash)&&o.value?pc(o.cash/o.value*100,0):"n/a"]:[],[o.value===best?"Top":sg((o.value/best-1)*100)]))},
      note:C?"Paid at closing leaves out earnouts and anything paid later. It doesn't say how likely each deal is to close.":""}},
  accretion(i){const r=merger(i);if(!r)return null;const row=(k,a,b)=>[k,$p(a.eps),sg(a.acc),$p(b.eps),sg(b.acc)],R=[row("All stock",r.stock,r.stockS)];if(r.cash)R.push(row("All cash, new debt",r.cash,r.cashS));
    const syn=has(i.synergies)&&i.synergies>0,cut=x=>syn?x:x.slice(0,3);
    return {kpis:[{v:$p(r.eps),l:"buyer EPS today"}].concat(r.pePaid&&r.peBuyer?[{v:`${X(r.pePaid)} vs. ${X(r.peBuyer)}`,l:"P/E paid vs. buyer's own P/E"}]:[],[{v:`${n(r.newShares,1)}M`,l:"new shares if all stock"}]),
      table:{head:cut(["How it's paid","New EPS","Change","EPS with synergies","Change"]),rows:R.map(cut)},note:"Before fees and purchase accounting."}},
  returns(i){const r=lbo(i);if(!r)return null;const mx=maxEntry(i);
    const steps=[-1,0,1],ex=steps.map(s=>i.exit+s).filter(x=>x>0),en=steps.map(s=>i.entry+s).filter(x=>x>0&&x*.95>i.leverage);
    return {kpis:[{v:pc(r.irr),l:`IRR over ${r.years} years, in at ${XI(i.entry)}, out at ${XI(i.exit)}`},{v:X(r.moic,2),l:"money multiple (MOIC)"}].concat(has(i.target)?[{v:mx?X(mx):"None",l:mx?`most you can pay for ${pc(i.target,0)} IRR (${$m(mx*i.ebitda)})`:`no price earns ${pc(i.target,0)} IRR with this debt`}]:[]),
      table:{head:["Entry \\ exit"].concat(ex.map(x=>XI(x))),rows:en.map(a=>[XI(a)].concat(ex.map(b=>pc(lbo({...i,entry:a,exit:b}).irr)))),hi:[en.indexOf(i.entry),ex.indexOf(i.exit)+1]},cap:"IRR by entry and exit multiple",
      note:`Assumes ${n(i.growth,1)}% yearly EBITDA growth, all free cash flow pays down debt, ${has(i.capex)?"D&A equal to capex":"no capex (none was entered, so the return looks better than it is)"}, no fees, same debt at every price.`+(r.neg?" Cash flow is negative in at least one year.":"")}},
  sources(i){const r=lbo(i);if(!r)return null;const T=v=>[$m(v),pc(v/r.ev*100,0),X(v/i.ebitda)];
    return {kpis:[{v:$m(r.ev),l:`purchase price (${XI(i.entry)} EBITDA)`},{v:$m(r.eq),l:`equity check (${pc(r.eq/r.ev*100,0)})`},{v:isFinite(r.cover)?X(r.cover):"n/a",l:"EBITDA / interest, year 1 debt"}],
      table:{head:["Sources and uses","Amount","% of total","x EBITDA"],rows:[["Source: debt"].concat(T(r.debt0)),["Source: sponsor equity"].concat(T(r.eq)),["Use: buy the company"].concat(T(r.ev))]},note:"Fees left out."}},
  bridge(i){const r=lbo(i);if(!r)return null;const b=r.bridge;
    return {kpis:[{v:$m(r.eq),l:"equity in"},{v:$m(r.xeq),l:"equity out"},{v:$m(r.debt0-r.debtEnd),l:"debt paid down"}],
      chart:{kind:"bridge",label:"Where the return comes from ($M)",items:[{k:"Equity in",v:r.eq,t:$m(r.eq),total:true},{k:"EBITDA growth",v:b.growth,t:$m(b.growth)},{k:"Exit multiple",v:b.multiple,t:$m(b.multiple)},{k:"Debt paydown",v:b.paydown,t:$m(b.paydown)},{k:"Equity out",v:r.xeq,t:$m(r.xeq),total:true}]},note:""}},
  scenarios(i,k){const C=(i.cases||[]).filter(c=>has(c.eps,c.mult)).map(c=>{const t=c.eps*c.mult;return {...c,t,up:i.price>0?(t/i.price-1)*100:null}});if(C.length<2||!(i.price>0))return null;
    const short=i.dir==="Short",S=[...C].sort((a,b)=>a.t-b.t),bear=S[0],bull=S[S.length-1],P=C.reduce((s,c)=>s+(num(c.prob)||0),0),ok=C.every(c=>has(c.prob))&&Math.abs(P-100)<.6;
    const ev=ok?C.reduce((s,c)=>s+c.t*c.prob/100,0):null,gain=short?i.price-bear.t:bull.t-i.price,loss=short?bull.t-i.price:i.price-bear.t;
    const base=C.find(c=>/base/i.test(c.name))||S[Math.floor((S.length-1)/2)];
    return {kpis:[{v:$p(base.t),l:`${/base/i.test(base.name)?"base":base.name} target (${sg(base.up)})`}].concat(ev!==null?[{v:$p(ev),l:`odds-weighted value (${sg((ev/i.price-1)*100)})`}]:[],gain>0&&loss>0?[{v:X(gain/loss),l:"best-case gain / worst-case loss"}]:[]),
      table:{head:["Case","EPS","P/E","Value","vs. today"].concat(ok?["Odds"]:[],["What happens"]),rows:C.map(c=>[c.name,$p(c.eps),XI(c.mult),$p(c.t),sg(c.up)].concat(ok?[pc(c.prob,0)]:[],[c.why||""]))},
      note:`Share price today is ${$p(i.price)}`+(i.eps>0?`, or ${X(i.price/i.eps)} EPS of ${$p(i.eps)}.`:".")+(ok||!C.some(c=>has(c.prob))?"":" Odds don't add to 100%, so they're left out.")}},
  target(i){const v=CALC.scenarios(i);if(!v)return null;const C=(i.cases||[]).filter(c=>has(c.eps,c.mult));
    return {kpis:v.kpis,chart:{kind:"bar",label:"Value per share by case ($)",items:[{k:"Today",v:rd(i.price,2),t:$p(i.price),base:true}].concat(C.map(c=>({k:c.name,v:rd(c.eps*c.mult,2),t:$p(c.eps*c.mult)})))},note:v.note}},
  capstack(i){const D=(i.debt||[]).filter(d=>has(d.amt)&&d.amt>0).map(d=>({...d,rank:num(d.rank)||99})).sort((a,b)=>a.rank-b.rank);if(D.length<2)return null;
    const tot=D.reduce((s,d)=>s+d.amt,0),R=D.every(d=>has(d.rate)),int=D.reduce((s,d)=>s+d.amt*(num(d.rate)||0)/100,0),e=i.ebitda>0;let cum=0;
    return {kpis:[{v:$m(tot),l:"total debt and claims"}].concat(e?[{v:X(tot/i.ebitda),l:"debt / EBITDA"}]:[],int>0&&e?[{v:X(i.ebitda/int),l:`EBITDA / interest of ${$m(int)}`}]:[],has(i.cash,i.burn)&&i.burn>0?[{v:`${n(i.cash/i.burn,1)} months`,l:"of cash left at today's burn"}]:[]).slice(0,4),
      table:{head:["Claim, paid in this order","Amount"].concat(R?["Interest"]:[],e?["Adds up to (x EBITDA)"]:[]),rows:D.map((d,j)=>{cum+=d.amt;const last=!D[j+1]||D[j+1].rank!==d.rank;return [d.name,$m(d.amt)].concat(R?[pc(d.rate)]:[],e?[last?X(cum/i.ebitda):"shared"]:[])})},note:left(i.debt,"amt").trim()}},
  recovery(i){const D=(i.debt||[]).filter(d=>has(d.amt)&&d.amt>0).map(d=>({...d,rank:num(d.rank)||99})).sort((a,b)=>a.rank-b.rank);if(D.length<2||!(i.ebitda>0))return null;
    const cs=[["Low",i.low],["Base",i.base],["High",i.high]].filter(c=>has(c[1]));if(!cs.length)return null;
    const W=cs.map(([k,m])=>{const ev=i.ebitda*m,net=Math.max(0,ev+(num(i.spare)||0)-(num(i.costs)||0));return {k,m,ev,net,...waterfall(net,D)}});
    const b=W.find(w=>w.k==="Base")||W[0],ix=D.findIndex((d,j)=>b.pay[j]<d.amt-.005),f=ix<0?null:D[ix];
    return {kpis:[{v:$m(b.ev),l:`${b.k.toLowerCase()} enterprise value (${XI(b.m)})`},{v:f?f.name:"None",l:f?"fulcrum security: first claim not paid in full":"every claim is paid in full"}].concat([{v:$m(b.left),l:"left for shareholders"}]),
      table:{head:["Claim","Owed"].concat(W.map(w=>`${w.k} (${XI(w.m)})`)),rows:D.map((d,j)=>[d.name,$m(d.amt)].concat(W.map(w=>pc(w.pay[j]/d.amt*100,0)))),hiRow:ix<0?undefined:ix},cap:"Recovery by claim (% of what is owed)",
      note:`Value to share = EBITDA x multiple`+(num(i.spare)?` + ${$m(i.spare)} spare cash`:"")+(num(i.costs)?` - ${$m(i.costs)} costs`:"")+". Claims with the same rank share equally by size."+left(i.debt,"amt")}},
  economics(i){const y=Math.round(num(i.years)||5),O=(i.opts||[]).filter(o=>has(o.cost,o.gain));if(!O.length||y<1||y>30)return null;const r=has(i.disc)?i.disc:10;
    const L=O.map(o=>({...o,npv:npv(o.cost,o.gain,r,y),pay:o.gain>0?o.cost/o.gain:null})),best=[...L].sort((a,b)=>b.npv-a.npv)[0];
    return {kpis:[{v:best.name,l:"highest value created"},{v:$m(best.npv),l:`NPV over ${y} years at ${pc(r,0)}`}].concat(best.pay!==null&&best.cost>0?[{v:`${n(best.pay,1)} years`,l:"payback"}]:[]),
      table:{head:["Option","Upfront cost","Yearly gain","Payback",`${y}-year NPV`],rows:L.map(o=>[o.name,$m(o.cost),$m(o.gain),o.cost<=0?"None needed":o.pay===null?"Never":`${n(o.pay,1)} years`,$m(o.npv)]),hiRow:L.indexOf(best)},note:"Assumes the yearly gain starts in year 1 and stays level."}},
  profit(i){const L=(i.pl||[]).filter(l=>has(l.was,l.now));if(!L.some(l=>l.kind==="Revenue")||!L.some(l=>l.kind==="Cost"))return null;
    const P=w=>L.reduce((s,l)=>s+(l.kind==="Revenue"?1:-1)*l[w],0),a=P("was"),b=P("now"),D=L.map(l=>({k:l.name,v:(l.kind==="Revenue"?1:-1)*(l.now-l.was)})).filter(x=>Math.abs(x.v)>.0049).sort((x,y)=>Math.abs(y.v)-Math.abs(x.v)),R=w=>L.filter(l=>l.kind==="Revenue").reduce((s,l)=>s+l[w],0);
    return {kpis:[{v:`${$m(a)} to ${$m(b)}`,l:"profit, before and after"}].concat(a>0?[{v:sg((b/a-1)*100),l:"change in profit"}]:[],R("was")>0&&R("now")>0?[{v:`${pc(a/R("was")*100)} to ${pc(b/R("now")*100)}`,l:"profit margin"}]:[]),
      chart:{kind:"bridge",label:"What moved profit",items:[{k:"Before",v:a,t:$m(a),total:true}].concat(D.map(x=>({...x,t:(x.v>0?"+":"")+$m(x.v)})),[{k:"After",v:b,t:$m(b),total:true}])},note:"A cost that rises shows as a drop in profit."+left(i.pl,"was","now")}},
  sizing(i){const S=(i.size||[]).filter(s=>has(s.v));if(S.length<2)return null;let t=1;const R=S.map(s=>{const p=/%/.test(s.unit);t*=p?s.v/100:s.v;return [s.name,p?pc(s.v,s.v%1?1:0):n(s.v,2)+(s.unit?` ${s.unit}`:""),n(t,t<100?2:0)]});
    return {kpis:[{v:n(t,t<100?2:0),l:"market size, in the units of the lines below"}],table:{head:["Step","Number","Running total"],rows:R},note:"Each line multiplies the one before it."+left(i.size,"v")}}};
/* which calculated slides each track can have, in deck order; label = what the user sees */
const LBO="EBITDA, growth, entry and exit multiples, debt and interest rate",CAS="today's share price and at least two cases with EPS and P/E";
/* [type, name, what it needs] */
const VIEWS={ib:[["football","Valuation (football field)","EBITDA and at least two valuation ranges"],["bids","Bids side by side","at least two bids"],["accretion","Accretion / dilution","the buyer's net income, shares and price, the target's net income and the purchase price"]],pe:[["returns","Returns and sensitivity",LBO],["sources","Sources and uses",LBO],["bridge","Value creation bridge",LBO]],
  hf:[["target","Price target chart",CAS],["scenarios","Bull / base / bear",CAS]],er:[["target","Price target chart",CAS],["scenarios","Bull / base / bear",CAS]],rx:[["recovery","Recovery waterfall","EBITDA, a valuation multiple and at least two claims"],["capstack","Capital structure","at least two claims"]],mc:[["profit","Profit bridge","revenue and cost lines, before and after"],["economics","Option economics","at least one option with a cost and a yearly gain"],["sizing","Market size","at least two steps"]]};
const isCalc=t=>Object.hasOwn(CALC,t);
function view(k,type,m){if(!isCalc(type)||!VIEWS[track(k)].some(v=>v[0]===type))return null;const c=m&&m.cur;cur=CUR.includes(c)?c:"$";try{return CALC[type](vals(k,m))}catch(e){return null}}
const ready=(k,m)=>VIEWS[track(k)].map(v=>v[0]).filter(t=>view(k,t,m));
/* every calculated result as plain lines: goes to the AI as the only results it may quote, and to the figure checker */
function facts(k,m){const L=[];ready(k,m).forEach(t=>{const v=view(k,t,m);(v.say||[]).forEach(x=>L.push(`[${t}] ${x}`));(v.kpis||[]).forEach(x=>L.push(`[${t}] ${x.l}: ${x.v}`));
  if(v.table)v.table.rows.forEach(r=>L.push(`[${t}] ${r.map((c,j)=>j?`${v.table.head[j]} ${c}`:(v.cap?`${v.cap}, ${v.table.head[0]} `:"")+c).join("; ")}`));
  if(v.chart)v.chart.items.forEach(x=>L.push(`[${t}] ${x.k}: ${x.t||`${x.a} to ${x.b}`}`))});return [...new Set(L)]}

/* ---------- is this figure in the case? ----------
   Units count: "$1.35B" in the case also covers "$1,350M", and a bare 1,350 in a "$M" table covers "$1.35 billion". */
const FIG=/([$€£¥₹]\s?)?(\d[\d,.]*)(\s?(?:%|(?:percent|bps|pp|x|thousand|million|billion|mm|bn|[mbk])\b))?/gi;
const key=x=>String(rd(Math.abs(parseFloat(String(x).replace(/,/g,""))),6));
const mult=u=>{u=String(u||"").trim().toLowerCase();return /^(b|bn|billion)$/.test(u)?1e9:/^(m|mm|million)$/.test(u)?1e6:/^(k|thousand)$/.test(u)?1e3:1};
function known(text,extra){const raw=new Set(),abs=new Set(),add=(t,round)=>{for(const m of String(t||"").matchAll(FIG)){const v=parseFloat(m[2].replace(/,/g,""));if(!isFinite(v))continue;raw.add(key(v));if(round)raw.add(key(rd(v)));const u=mult(m[3]);if(u>1){abs.add(key(v*u));if(round)abs.add(key(rd(v)*u))}}};
  add(text);(extra||[]).forEach(t=>add(t,true));
  return (v,u)=>{const x=parseFloat(String(v).replace(/,/g,"")),k=mult(u);return raw.has(key(x))||k>1&&(abs.has(key(x*k))||raw.has(key(x*k/1e6))||raw.has(key(x*k/1e3)))||k===1&&(abs.has(key(x*1e6))||abs.has(key(x*1e3)))}}
/* an input counts as "from the case" only if its number really is in the case text. Everything else becomes an assumption. */
function audit(k,m,text){const o=tidy(k,m),is=known(text),D=INPUTS[track(k)];
  const ok=(v,src)=>/^= /.test(src)?[...src.matchAll(/\d[\d.]*/g)].every(x=>is(x[0])||["12","52","365","100","1","2"].includes(x[0])):is(v);
  D.f.forEach(([id,,u])=>{const x=o.f[id];if(u!=="dir"&&x.v!==null&&!x.def&&!x.mine&&!ok(x.v,x.src))x.src=""});
  D.t.forEach(t=>o.t[t.id].forEach(r=>{if(t.cols.some(([c,,ty])=>ty==="num"&&c!=="rank"&&r[c]!==null&&!ok(r[c],r.src)))r.src=""}));return o}

/* ---------- did the reader miss a number the case gives? ----------
   Dec 25, 2026: a live run left capex blank, the math counted it as zero, and the memo told the fund it could pay $15M too much.
   A blank is only safe if the case really doesn't give the figure. HINT = how a case words an input; only wording that can't mean something else. */
const HINT={ebitda:/\bEBITDA\b/i,growth:/\bEBITDA\b[^.]*\b(?:up|grow\w*|grew)\b/i,entry:/\bask(?:s|ed|ing)?\b/i,leverage:/\bdebt\b|\bleverage\b/i,rate:/\binterest\b/i,debtRate:/\binterest\b|\bborrow/i,capex:/\bcap\s?-?ex\b|\bcapital (?:expenditures?|spending)\b/i,
  tax:/\btax(?:es)? (?:rate|at)\b|\btaxed at\b/i,years:/\bhold(?:s|ing)?\b/i,target:/\bIRR\b|\btarget return\b|\bhurdle\b/i,netDebt:/\bnet debt\b/i,synergies:/\bsynerg/i,cash:/\bcash\b/i,burn:/\bburn/i,costs:/\b(?:bankruptcy|admin\w*|restructuring|professional) (?:costs?|fees)\b/i,
  price:/\btrad(?:es?|ing) at\b|\bshare price\b/i,eps:/\bEPS\b|\bearnings per share\b/i,disc:/\bdiscount rate\b|\bcost of capital\b|\bWACC\b/i};
const TABLE=/^[^.\d]{0,30}(?:[:=|\t]|\(\s*(?:[$€£¥₹]\s?M|%|x)\s*\))[^\d.]{0,12}\d/; /* what follows the name of a figure in a table row */
const OTHERS=/\b(?:rivals?|competitors?|peers?|industry|sector|comparable|similar|average|typical(?:ly)?|last year|previously|used to)\b/i; /* maybe someone else's figure, or an old one: ask, don't assume */
/* figures in t that are in this input's unit, as numbers in that unit */
function inUnit(t,u){const L=[];if(u==="yrs"){for(const m of t.matchAll(/(\d+(?:\.\d+)?)[- ]years?\b/gi))L.push({v:+m[1],at:m.index});return L}
  for(const m of t.matchAll(FIG)){const v=parseFloat(m[2].replace(/,/g,"")),q=String(m[3]||"").trim().toLowerCase(),k=mult(q),ok=u==="$M"?m[1]&&k>=1e6:u==="M"?!m[1]&&k>=1e6:u==="$"?m[1]&&k===1:u==="%"?q==="%"||q==="percent":/^x/.test(u)?q==="x":false;if(isFinite(v)&&ok)L.push({v:u==="$M"||u==="M"?rd(v*k/1e6,6):v,at:m.index})}
  return L}
/* inputs the case gives but the model doesn't have: [{id,label,found:{v,src}|null}]. found only when the wording leaves one possible number. */
function gaps(k,m,text){const D=INPUTS[track(k)],o=tidy(k,m),S=String(text||"").split(/(?<=[.!?;])\s+|\n+/).filter(s=>/\d/.test(s)),out=[];
  D.f.forEach(([id,label,u])=>{const x=o.f[id],h=HINT[id];if(!h||x.cleared||!(x.v===null||x.def))return;const vals=new Map();let seen=false,unclear=false;
    S.forEach(s=>{const hit=h.exec(s);if(!hit)return;const end=hit.index+hit[0].length,rest=s.slice(end),row=TABLE.exec(rest);let all=inUnit(s,u);
      /* an exhibit line: "Capex ($M): 7", "Tax rate | 25". One number is an answer; several are years side by side, so ask */
      if(!all.length&&row){const N=[...rest.matchAll(/\d[\d,]*(?:\.\d+)?/g)];all=N.map(x=>({v:parseFloat(x[0].replace(/,/g,"")),at:end+x.index}))}
      if(!all.length)return;seen=true;
      const stop=rest.search(/,\s|\band\b|;/),lim=end+(stop<0?rest.length:stop),near=all.filter(f=>f.at>=hit.index&&f.at<lim),pick=near.length===1?near[0]:!near.length&&all.length===1?all[0]:null;
      if(pick&&!OTHERS.test(s))vals.set(pick.v,vals.get(pick.v)||s.trim().slice(0,150));else unclear=true});
    if(!seen)return;const one=!unclear&&vals.size===1?[...vals][0]:null;if(x.def&&!one)return;out.push({id,label,found:one?{v:one[0],src:one[1]}:null})});
  const T={debt:["amt"],pl:["was","now"],size:["v"]};D.t.forEach(t=>T[t.id]&&noNum(o.t[t.id],...T[t.id]).forEach(r=>out.push({id:t.id,label:r.name,row:true,found:null})));
  return out}
/* Dec 25: the Bid Desk assumed a buyer's profit, shares and share price the case never gave, and called the deal "2.8% accretive".
   A company's own figures come from the case or not at all; only judgement calls (growth, tax, exit, rates, odds) may be assumed. Not used on what the user types. */
const OWN=["ebitda","netDebt","acqNI","acqShares","acqPrice","tgtNI","dealPrice","synergies","capex","leverage","price","eps","cash","burn","spare","costs"],OWNROWS=["methods","offers","debt","pl"];
function ground(k,m,text){const o=tidy(k,m),is=known(text),D=INPUTS[track(k)];D.f.forEach(([id,,u])=>{const x=o.f[id];if((id==="spare"||id==="costs")&&/^= /.test(x.src)&&!x.def)x.src="",x.v=null; /* "cash less three months of burn" is a guess, not a case figure */
    if(OWN.includes(id)&&x.v!==null&&!x.def&&!x.src&&!inUnit(String(text||""),u).some(f=>f.v===x.v))o.f[id]={v:null,src:""}}); /* in the case but not quoted: keep it, marked to check */
  /* a row goes only if not one of its numbers is in the case */
  D.t.forEach(t=>{if(OWNROWS.includes(t.id))o.t[t.id]=o.t[t.id].filter(r=>r.src||t.cols.some(([c,,ty])=>ty==="num"&&c!=="rank"&&r[c]!==null&&is(r[c])))});return o}
const fill=(k,m,text)=>{const o=tidy(k,m);gaps(k,o,text).forEach(g=>{if(g.found)o.f[g.id]={v:g.found.v,src:g.found.src}});return o};
/* two readings of the same case: keep the first, take from the second what the first lacks */
const merge=(k,a,b)=>{const D=INPUTS[track(k)],o=tidy(k,a),z=tidy(k,b);D.f.forEach(([id,,u])=>{const x=o.f[id],y=z.f[id];if(u!=="dir"&&y.v!==null&&!y.def&&(x.v===null||x.def||!x.src&&y.src))o.f[id]=y});D.t.forEach(t=>{if(!o.t[t.id].length)o.t[t.id]=z.t[t.id]});return o};
/* did the AI really write this slide? A blank one must never count as done. */
const wrote=(type,x)=>{const L=v=>Array.isArray(v)?v:[],t=v=>String(v==null?"":v).trim(),b=L(x&&x.b).some(t),kd=kind(type);if(!x)return false;
  return kd==="table"?L(x.table&&x.table.rows).some(r=>L(r).some(t)):kd==="phases"?L(x.phases).filter(p=>p&&t(p.t)).length>1:kd==="tree"?L(x.tree).filter(p=>p&&t(p.t)).length>1:kd==="calc"?b||t(x.notes).length>20:b};

/* ---------- slide types. kind = how it is drawn ---------- */
const TYPES={exec:["Executive summary","pillars"],situation:["Situation","bullets"],analysis:["Analysis","bullets"],financials:["Financials","bullets"],recommendation:["Recommendation","bullets"],options:["Options compared","table"],risks:["Risks","table"],roadmap:["Timeline","phases"],
  thesis:["Investment thesis","pillars"],plan:["Value creation plan","table"],diligence:["Diligence plan","table"],variant:["Variant view","table"],catalysts:["Catalysts","phases"],wrong:["What makes us wrong","table"],creditors:["Who wants what","table"],tree:["Issue tree","tree"]};
const USE={ib:["exec","situation","analysis","options","recommendation","risks","roadmap"],pe:["exec","thesis","situation","analysis","plan","risks","diligence","recommendation","roadmap"],hf:["exec","thesis","variant","catalysts","analysis","financials","wrong","recommendation"],
  er:["exec","thesis","financials","analysis","catalysts","risks","recommendation"],rx:["exec","situation","options","creditors","analysis","recommendation","risks","roadmap"],mc:["exec","situation","tree","analysis","options","recommendation","financials","risks","roadmap"]};
const typeName=(k,t)=>{const v=VIEWS[track(k)].find(x=>x[0]===t);return v?v[1]:(TYPES[t]||["Slide"])[0]};
const kind=t=>isCalc(t)?"calc":(TYPES[t]||[,"bullets"])[1];
/* only types this track can really show */
const okType=(k,t,m)=>USE[track(k)].includes(t)||t==="title"||!!view(k,t,m)?t:"analysis";

root.MA_DECKMATH={calc,known,FIG,audit,TYPES,USE,typeName,kind,okType,CUR,TRACKS,INPUTS,VIEWS,track,tidy,vals,lbo,maxEntry,merger,waterfall,npv,view,ready,facts,isCalc,gaps,fill,ground,merge,wrote};
})(typeof globalThis!=="undefined"?globalThis:window);

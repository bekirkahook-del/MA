/* Track desks (Pro): one niche service per career path. Bid Desk (IB), Deal Screen (PE), Pitch Desk (markets), Coverage Desk (ER),
   Recovery Desk (RX), Case Desk (consulting). Type the numbers or drop in a file; the analysis is calculated live by js/deckmath.js,
   the AI writes around it, and it exports as PowerPoint, Word, Excel (working formulas) or PDF (js/deckout.js).
   Everything is Pro (Bekir, Dec 25, 2026): the server refuses free accounts in netlify/functions/casedeck.mjs. Free accounts see a locked
   sample. Work someone already made stays readable if their Pro ends. The heavier files load only when a desk opens. */
(function(){
"use strict";
const q$=s=>document.querySelector(s);
const MAXC=60000, KEY="ma-casedecks-v2", OLD="ma-casedeck-v1", NUMS="ma-desks-v1", BATCH=3;
let M,D,O,E=t=>String(t==null?"":t);
const grab=()=>{const g=globalThis;M=g.MA_DECKMATH;D=g.MA_DECKDRAW;O=g.MA_DECKOUT;if(D)E=D.E;return !!(M&&D&&O)};
const script=src=>new Promise((ok,no)=>{const s=document.createElement("script");s.src=src;s.onload=ok;s.onerror=()=>no(new Error("load "+src));document.head.appendChild(s)});
let loading=null;
const need=()=>grab()?Promise.resolve():loading||(loading=(async()=>{for(const f of ["deckmath","deckdraw","deckout"])await script(`/js/${f}.js`);grab();css()})().catch(e=>{loading=null;throw e}));
const pro=()=>{try{return isPro()}catch(e){return false}};
const signedIn=()=>!!(window.MA_AUTH&&MA_AUTH.session);
const tok=async()=>{const A=window.MA_AUTH||{};try{if(A.sb){const s=(await A.sb.auth.getSession()).data.session;if(s)return s.access_token}}catch(e){}return A.session&&A.session.access_token||""};
const ai=async body=>{const t=await tok();if(!t)throw Object.assign(new Error("Sign in first."),{code:401});let r;
  try{r=await fetch("/.netlify/functions/casedeck",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+t},body:JSON.stringify(body)})}catch(e){throw Object.assign(new Error("Couldn't reach the server. Check your connection and try again."),{code:"net"})}
  const j=await r.json().catch(()=>({}));if(!r.ok){const e=new Error(j.error||(r.status>=500?"The AI took too long. Try again.":"That didn't go through. Try again."));e.code=j.code||r.status;throw e}return j.result};
const hard=e=>e&&(["limit","pro","capacity","no_key",400,402,401,403,429].includes(e.code));
const tryAi=async p=>{try{return await ai(p)}catch(e){if(hard(e))throw e;
  /* "auth" = the server copy that answered was refused by the AI service: give a healthy one time to free up */
  for(const w of e.code==="auth"?[3000]:[1200]){await new Promise(r=>setTimeout(r,w));
    try{return await ai(p)}catch(e2){if(!e2||e2.code==="limit")throw e;e=e2;if(e.code!=="auth")throw e}}throw e}}; /* the first try failed on our side: never tell the user they hit their limit */
const why=e=>e&&e.code&&e.message||"Something went wrong on our side. Try again.";
const ev=n=>{try{questEvt&&questEvt(n)}catch(e){}};
const unlock=()=>upgrade("Unlock all six track desks with Pro");

/* ---------- saved work (last 10, on this device) ---------- */
const norm=d=>{d.track=M.track(d.track);d.model=d.model?M.tidy(d.track,d.model):null;d.slides.forEach((s,i)=>{s.b=s.b||[];if(i&&!M.isCalc(s.type)&&!M.TYPES[s.type])s.type="analysis"});return d};
const loadAll=()=>{try{const a=JSON.parse(localStorage.getItem(KEY)||"[]");if(Array.isArray(a)&&a.length)return a.filter(d=>d&&Array.isArray(d.slides))}catch(e){}
  try{const o=JSON.parse(localStorage.getItem(OLD)||"null");if(o&&o.slides)return [Object.assign({id:"d"+(o.at||Date.now()),theme:"navy",full:true},o)]}catch(e){}return []};
const saveDeck=d=>{d.at=Date.now();const a=loadAll().filter(x=>x.id!==d.id);a.unshift(d);try{localStorage.setItem(KEY,JSON.stringify(a.slice(0,10)))}catch(e){try{localStorage.setItem(KEY,JSON.stringify(a.slice(0,3)))}catch(_){}}};
const dropDeck=id=>{try{localStorage.setItem(KEY,JSON.stringify(loadAll().filter(x=>x.id!==id)))}catch(e){}};
const nums=(k,m)=>{let a={};try{a=JSON.parse(localStorage.getItem(NUMS)||"{}")||{}}catch(e){}if(m===undefined)return M.tidy(k,a[k]);a[k]=m;try{localStorage.setItem(NUMS,JSON.stringify(a))}catch(e){}};

/* ---------- samples: made-up companies, one per desk ---------- */
const F=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[k,{v,src:"Sample case"}])),S1=a=>a.map(r=>({...r,src:"Sample case"}));
const STOCK=`Larkspur Fitness (made up) runs 210 low-price gyms. The shares trade at $42.00. It earned $2.80 a share last year on revenue of $640 million, up 9%.
In March it raised monthly dues by $2 to $26. Members leaving each month rose from 3.1% to 3.6% that quarter, and the stock fell 24%. In the two quarters since, the rate has come back to 3.2%.
64 of its gyms are under three years old. Those earn an 18% margin, while gyms older than that earn 31%. Management says new gyms take about three years to fill up. It plans 22 openings next year, down from 38.
Net debt is $210 million against EBITDA of $145 million. Rivals trade at 14x to 18x next year's earnings.
Consensus earnings for next year are $3.05 a share. If the newer gyms reach older-gym margins on schedule, earnings could reach $3.70. If members keep leaving at the March rate, they could fall to $2.40. Third-quarter results are due on October 28, and an investor day is set for January 15.`;
const CASES=[{name:"Bull",eps:3.7,mult:18,prob:25,why:"New gyms fill up on schedule"},{name:"Base",eps:3.3,mult:16,prob:50,why:"Members leaving stays near 3.2%"},{name:"Bear",eps:2.4,mult:12,prob:25,why:"Members keep leaving at the March rate"}];
const SAMPLES={
 ib:{q:"Which bid should the family take, and how should we counter?",m:{f:F({ebitda:62,netDebt:40}),t:{methods:S1([{name:"Trading comps",low:8.5,high:10.5,basis:"x EBITDA"},{name:"Precedent deals",low:9.5,high:12,basis:"x EBITDA"},{name:"DCF",low:590,high:690,basis:"$M"}]),offers:S1([{name:"Bid 1: strategic",value:640,cash:640},{name:"Bid 2: PE fund",value:"585+80",cash:585}])}},
  t:`Harbor Lane Outfitters (made up) is a family-owned outdoor retailer with 74 stores. The family wants to sell and has hired your bank. Revenue is $480 million, growing 7% a year. EBITDA is $62 million and net debt is $40 million.
Listed peers trade at 8.5x to 10.5x EBITDA. Recent deals in the sector were done at 9.5x to 12.0x EBITDA. The bank's DCF gives an enterprise value of $590 million to $690 million.
Two final bids are in. Bid 1 is from a larger retailer: $640 million, all cash at closing. Its stores overlap with Harbor Lane in 11 markets, and counsel expects an antitrust review of about 8 months. Bid 2 is from a private equity fund: $585 million in cash at closing plus up to $80 million more if EBITDA reaches $75 million within two years. Its financing is committed and it could close in 60 days. It has asked the current management team to stay.
The family cares most about price, but wants to know the deal will close and that employees are looked after.`},
 pe:{q:"Should the fund bid, and what's the most it should pay?",m:{f:F({ebitda:48,growth:9,entry:12,leverage:5.5,rate:9.5,capex:7,tax:25,years:5,exit:11,target:20}),t:{}},
  t:`Pinecrest Veterinary (made up) owns 84 animal clinics in 9 states. Your private equity fund has been invited to bid. Revenue is $310 million and EBITDA is $48 million, up 9% a year for the last three years. Capex is $7 million a year. The tax rate is 25%.
The founder is asking 12.0x EBITDA. Lenders have offered debt of 5.5x EBITDA at 9.5% interest. Your fund holds companies for 5 years and needs a 20% IRR. Similar clinic groups have been sold at 10x to 12x EBITDA.
Clinics bought in the last two years run at a 12% margin, against 17% for clinics owned longer. 31 of the 84 clinics are in the newer group. Vets are hard to hire: 14% left last year, and each departure costs a clinic about 3 months of growth. The company buys supplies clinic by clinic and has no central purchasing. Prices have gone up 4% a year without losing pet owners. The largest state by revenue is considering a cap on corporate ownership of clinics.`},
 hf:{q:"Long or short, and what's the price target?",m:{f:{...F({price:42,eps:2.8}),dir:{v:"Long",src:""}},t:{cases:S1(CASES)}},t:STOCK},
 er:{q:"What's your rating and 12-month price target?",m:{f:F({price:42,eps:2.8}),t:{cases:S1(CASES)}},t:STOCK},
 rx:{q:"How should the company fix its balance sheet, and who ends up owning it?",m:{f:F({ebitda:95,cash:45,burn:6,low:5,base:5.75,high:6.5}),t:{debt:S1([{name:"Revolver",amt:80,rate:8,rank:1},{name:"First-lien term loan",amt:420,rate:10,rank:2},{name:"Second-lien notes",amt:250,rate:12,rank:3},{name:"Unsecured notes",amt:300,rate:9.5,rank:4}])}},
  t:`Calder Packaging (made up) makes cardboard boxes at 12 plants. You advise the board. Revenue fell 11% to $880 million after two large customers left, and EBITDA is $95 million. The company has $45 million of cash and is burning $6 million a month.
It owes $80 million on a revolver at 8% (paid first), $420 million on a first-lien term loan at 10%, $250 million of second-lien notes at 12%, and $300 million of unsecured notes at 9.5%. The unsecured notes come due in 9 months. The first-lien loan is due in 3 years.
Packaging companies are valued at 5.0x to 6.5x EBITDA. One hedge fund owns 38% of the second-lien notes and has asked to meet the board. The unsecured notes are spread across more than 60 holders. Suppliers have started asking for payment in 15 days instead of 45. Three of the 12 plants lose money, and closing them would cost $18 million and save $14 million a year.`},
 mc:{q:"Why did profits fall, and what should the company do?",m:{f:F({disc:10,years:5}),t:{pl:S1([{name:"Sales",was:156,now:158,kind:"Revenue"},{name:"Ingredients",was:41,now:47,kind:"Cost"},{name:"Labor",was:52,now:57,kind:"Cost"},{name:"Rent",was:22,now:23,kind:"Cost"},{name:"Other costs",was:17,now:16,kind:"Cost"}]),opts:S1([{name:"Raise prices 4%",cost:1,gain:4.5},{name:"New ordering app",cost:9,gain:3.6},{name:"Close 30 worst cafes",cost:6,gain:2.8}])}},
  t:`Tallow & Rye (made up) runs 260 bakery cafes. The CEO has hired your team because profit dropped while sales held up.
Sales were $156 million last year and $158 million this year. Ingredients rose from $41 million to $47 million. Labor rose from $52 million to $57 million. Rent went from $22 million to $23 million. Other costs fell from $17 million to $16 million. Two of the three main rivals raised prices about 6% this year. Tallow & Rye has not raised prices in two years.
The team has costed three options. Raising prices 4% would cost $1 million in new menus and marketing and add $4.5 million of profit a year, after allowing for some lost customers. A new ordering app would cost $9 million and add $3.6 million a year. Closing the 30 worst cafes would cost $6 million and add $2.8 million a year. The board wants to decide at its meeting in 6 weeks and looks at projects over 5 years with a 10% discount rate.
In a survey of 1,200 customers, 71% said they come for the bread, and 18% named price as a reason they visit less.`}};

/* ---------- styles ---------- */
const UI=`.panel:has(.cd-root){max-width:1080px}.cd-root *{box-sizing:border-box}.cd-in{width:100%;font:inherit;border:1px solid var(--rule);border-radius:4px;padding:10px;background:var(--sheet);color:var(--ink)}
.cd-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.cd-row label{font-size:13px;color:var(--ink-2);display:flex;gap:6px;align-items:center}.cd-meta{font-size:12.5px;color:var(--ink-2);margin:6px 0}.cd-g{display:grid;gap:10px}
.cd-desks{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:0 0 18px}.cd-desks button{text-align:left;border:1px solid var(--rule);background:var(--sheet);border-radius:5px;padding:9px 12px;color:var(--ink);font:inherit;cursor:pointer}.cd-desks b{display:block;font-size:14.5px}.cd-desks span{font-size:12px;color:var(--ink-2)}.cd-desks [aria-pressed=true]{border-color:var(--cobalt);box-shadow:inset 0 0 0 1px var(--cobalt)}
.cd-seg{display:inline-flex;border:1px solid var(--rule);border-radius:5px;overflow:hidden}.cd-seg button{border:0;background:var(--sheet);color:var(--ink-2);font:inherit;font-size:13.5px;padding:7px 14px;cursor:pointer}.cd-seg [aria-pressed=true]{background:var(--cobalt);color:#fff}
.cd-num{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px 16px}.cd-num label{display:grid;grid-template-columns:1fr 92px;gap:2px 8px;align-items:center;font-size:13.5px;color:var(--ink)}.cd-num small,.cd-nt small{font-size:11.5px;color:var(--ink-2)}.cd-num .cd-in,.cd-nt .cd-in{padding:6px 8px;font-size:13.5px}.cd-num small{grid-column:1/-1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.cd-as{color:var(--brass)!important}
.cd-nt{overflow-x:auto;margin:14px 0 0}.cd-nt table{border-collapse:collapse;width:100%;min-width:460px}.cd-nt caption{text-align:left;font-weight:600;font-size:13.5px;color:var(--ink);padding:0 0 4px}.cd-nt th{font-size:12px;font-weight:500;color:var(--ink-2);text-align:left;padding:2px 6px 2px 0;text-transform:none;letter-spacing:0}.cd-nt td{padding:3px 6px 3px 0;vertical-align:middle}.cd-x{border:0;background:none;color:var(--ink-2);font-size:17px;cursor:pointer;padding:2px 8px}
.cd-res{display:grid;gap:14px;margin:16px 0}.cd-need{border:1px dashed var(--rule);border-radius:4px;padding:12px 14px;font-size:13.5px;color:var(--ink-2);margin:0}
.cd-strip{display:flex;gap:8px;overflow-x:auto;padding:4px 2px 10px}.cd-strip button{flex:0 0 132px;border:0;background:none;padding:0;cursor:pointer;text-align:left;color:var(--ink-2);font-size:11px}.cd-strip .cd-s{pointer-events:none;margin-bottom:3px}.cd-strip [aria-current=true] .cd-s{outline:3px solid var(--cobalt)}.cd-strip i{font-style:normal;color:var(--brass);font-weight:700}
.cd-notes{height:64px;width:100%;font:inherit;font-size:13.5px;border:1px solid var(--rule);border-radius:4px;padding:8px 10px;margin:8px 0;background:var(--sheet);color:var(--ink);resize:vertical}
.cd-card{border:1px solid var(--rule);border-radius:5px;padding:14px 16px;margin:14px 0;background:var(--sheet)}.cd-card h3{font-size:16px;margin:0 0 8px;color:var(--ink)}.cd-card p{font-size:14px;color:var(--ink-2);margin:0 0 8px}details.cd-card>summary{cursor:pointer;font-weight:600;color:var(--ink)}details.cd-card[open]>summary{margin-bottom:12px}
.cd-score{display:grid;grid-template-columns:minmax(150px,210px) 1fr 30px;gap:4px 12px;align-items:center;font-size:13.5px;color:var(--ink);margin:0 0 8px}.cd-score u{height:7px;background:var(--rule);border-radius:4px;overflow:hidden;text-decoration:none}.cd-score u i{display:block;height:100%;background:var(--cobalt)}.cd-score small{grid-column:1/-1;color:var(--ink-2);font-size:12.5px}
.cd-fix{display:flex;gap:12px;justify-content:space-between;align-items:flex-start;border-top:1px solid var(--rule);padding:10px 0;font-size:14px;color:var(--ink)}.cd-fix span{display:block;color:var(--ink-2);font-size:13px}.cd-fix button{flex:none}.cd-q{border-top:1px solid var(--rule);padding:10px 0;font-size:14px}.cd-q b{display:block;color:var(--ink)}.cd-q p{margin:3px 0 0}.cd-w{color:var(--brass)!important;font-style:italic}
.cd-prog{font-size:14px;color:var(--ink-2);margin:12px 0 0}.cd-pbar{height:6px;background:var(--rule);border-radius:3px;overflow:hidden;margin:6px 0 12px}.cd-pbar i{display:block;height:100%;background:var(--cobalt);transition:width .4s}
.cd-list{display:grid;gap:6px;margin:8px 0}.cd-list>div{display:flex;justify-content:space-between;align-items:center;gap:10px;border:1px solid var(--rule);border-radius:4px;padding:8px 12px;background:var(--sheet)}.cd-list b{font-size:14px;color:var(--ink)}.cd-list span{font-size:12px;color:var(--ink-2)}.cd-pro{font-size:11px;font-weight:700;background:var(--brass-soft);color:var(--brass);padding:1px 6px;border-radius:3px;margin-left:6px;letter-spacing:0}`;
function css(){if(!D||q$("#cdCss"))return;const s=document.createElement("style");s.id="cdCss";s.textContent=UI+D.CSS+D.DOCCSS;document.head.appendChild(s)}

/* ---------- reading files ---------- */
async function pdfText(buf){
  const pdfjs=await import("/vendor/pdfjs/pdf.min.mjs");pdfjs.GlobalWorkerOptions.workerSrc="/vendor/pdfjs/pdf.worker.min.mjs";
  const doc=await pdfjs.getDocument({data:buf,isEvalSupported:false}).promise;let out="";
  for(let p=1;p<=Math.min(doc.numPages,80)&&out.length<MAXC*1.2;p++){const tc=await (await doc.getPage(p)).getTextContent();let y=null;out+=tc.items.map(i=>{const n=i.transform?i.transform[5]:0,br=y!==null&&Math.abs(n-y)>3;y=n;return (br?"\n":" ")+i.str}).join("")+"\n\n"}
  return out.replace(/[ \t]+/g," ").replace(/ ?\n ?/g,"\n").replace(/\n{3,}/g,"\n\n").trim()}
async function readFile(f){const n=(f.name||"").toLowerCase();
  if(/\.docx$/.test(n)){if(!window.mammoth)await script("/vendor/mammoth.browser.min.js");return (await window.mammoth.extractRawText({arrayBuffer:await f.arrayBuffer()})).value.replace(/\n{3,}/g,"\n\n").trim()}
  if(/\.(doc|pptx?|xlsx?|key|pages)$/.test(n))throw Object.assign(new Error("Save that file as a PDF or Word (.docx) first, or paste the text."),{code:"type"});
  return /\.pdf$/.test(n)||f.type==="application/pdf"?pdfText(await f.arrayBuffer()):f.text()}

/* ---------- the numbers: editable inputs, results calculated as you type ---------- */
const srcTag=x=>!x||x.v===null?"":x.def?"Standard assumption":!x.src?"Assumption: check it":x.src;
function numsHTML(k,m,ed){const I=M.INPUTS[k],u=x=>x.replace("$",m.cur),dis=ed?"":" disabled",val=v=>v===null||v===undefined?"":E(v),tag=(x,ex)=>{const t=srcTag(x);return `<small${/^(Assumption|Standard)/.test(t)?' class="cd-as"':""} title="${E(t)}"${ex||""}>${E(t)}</small>`};
  return `<div class="cd-num">${I.f.map(([id,label,un])=>`<label><span>${E(label)}${un&&un!=="dir"?` (${E(u(un))})`:""}</span>${un==="dir"?`<select class="cd-in" data-nf="${id}"${dis}><option${m.f[id].v==="Long"?" selected":""}>Long</option><option${m.f[id].v==="Short"?" selected":""}>Short</option></select>`:`<input class="cd-in" inputmode="decimal" autocomplete="off" data-nf="${id}" value="${val(m.f[id].v)}"${dis}>${tag(m.f[id])}`}</label>`).join("")}</div>
  ${I.t.map(t=>`<div class="cd-nt"><table><caption>${E(u(t.label))}</caption><tr>${t.cols.map(c=>`<th>${E(u(c[1]))}</th>`).join("")}<th></th></tr>${m.t[t.id].map((r,j)=>`<tr>${t.cols.map(([c,l,ty])=>`<td>${Array.isArray(ty)?`<select class="cd-in" aria-label="${E(l)}" data-nt="${t.id}.${j}.${c}"${dis}>${ty.map(o=>`<option value="${E(o)}"${r[c]===o?" selected":""}>${E(u(o))}</option>`).join("")}</select>`:`<input class="cd-in" aria-label="${E(l)}" autocomplete="off"${ty==="num"?' inputmode="decimal"':""} data-nt="${t.id}.${j}.${c}" value="${val(r[c])}"${dis}>`}</td>`).join("")}<td>${ed?`<button class="cd-x" data-nx="${t.id}.${j}" aria-label="Remove row">×</button>`:""}</td></tr><tr><td colspan="${t.cols.length+1}" style="padding-top:0">${tag({v:1,src:r.src},` data-ts="${t.id}.${j}"`)}</td></tr>`).join("")}</table>${ed&&m.t[t.id].length<t.max?`<button class="ghost sm" data-na="${t.id}">+ Add a row</button>`:""}</div>`).join("")}`}
/* box: where the inputs live. get/set: the model. done: called after every change */
function bindNums(box,k,get,set,done){let wait;const I=M.INPUTS[k];
  const draw=()=>{box.innerHTML=numsHTML(k,get(),true);
    box.querySelectorAll("[data-nf],[data-nt]").forEach(el=>el.oninput=()=>{const m=JSON.parse(JSON.stringify(get())),v=el.value.trim(),me="Your number";
      if(el.dataset.nf){m.f[el.dataset.nf]=v===""?{v:null,src:"",cleared:true}:{v,src:me};const s=el.parentNode.querySelector("small");if(s){s.textContent=v===""?"":me;s.className=""}}
      else{const [t,j,c]=el.dataset.nt.split("."),r=m.t[t][+j];r[c]=v;if(I.t.find(x=>x.id===t).cols.find(x=>x[0]===c)[2]==="num"){r.src=me;const s=box.querySelector(`[data-ts="${t}.${j}"]`);if(s){s.textContent=me;s.className=""}}}
      set(m);clearTimeout(wait);wait=setTimeout(done,250)});
    box.querySelectorAll("[data-na]").forEach(b=>b.onclick=()=>{const m=get(),t=I.t.find(x=>x.id===b.dataset.na),r={src:"Your number"};t.cols.forEach(([c,l,ty])=>r[c]=ty==="num"?null:Array.isArray(ty)?ty[0]:`${l} ${m.t[t.id].length+1}`);if(t.id==="debt")r.rank=m.t.debt.length+1;m.t[t.id].push(r);set(m,true);draw();done()});
    box.querySelectorAll("[data-nx]").forEach(b=>b.onclick=()=>{const m=get(),[t,j]=b.dataset.nx.split(".");m.t[t].splice(+j,1);set(m,true);draw();done()})};
  draw();return draw}
const oneSlide=(k,m,t,theme)=>D.slideHTML({track:k,model:m,theme:theme||"navy",title:"",answer:"",slides:[]},{h:M.typeName(k,t),type:t,b:[]},1,false).replace(/>2<\/div><\/div><\/div><\/div>$/,"></div></div></div></div>");
const results=(k,m)=>M.VIEWS[k].map(([t,name,needs])=>M.view(k,t,m)?oneSlide(k,m,t):`<p class="cd-need"><b>${E(name)}</b> needs ${E(needs)}.</p>`).join("");

/* ---------- home ---------- */
let mode="file";
const mine=()=>{const p=new URLSearchParams(location.search).get("track");if(p&&Object.hasOwn(M.TRACKS,p))return p;let k="";try{k=profKey()}catch(e){}if(Object.hasOwn(M.TRACKS,k))return k;try{k=localStorage.getItem("ma-desk")||""}catch(e){}return Object.hasOwn(M.TRACKS,k)?k:"ib"};
const savedHTML=()=>{const a=loadAll();return a.length?`<div class="label" style="margin-top:20px">Your work</div><div class="cd-list">${a.map(d=>`<div><div><b>${E(d.title)}</b><br><span>${E(M.TRACKS[M.track(d.track)].desk)} · ${new Date(d.at).toLocaleDateString()}</span></div><div class="cd-row"><button class="ghost sm" data-open="${E(d.id)}">Open</button><button class="ghost sm" data-del="${E(d.id)}" aria-label="Delete ${E(d.title)}">×</button></div></div>`).join("")}</div>`:""};
const picker=k=>`<div class="cd-desks" role="group" aria-label="Pick a desk">${Object.entries(M.TRACKS).map(([id,t])=>`<button type="button" data-desk="${id}" aria-pressed="${id===k}"><b>${E(t.desk)}</b><span>${E(t.name)}</span></button>`).join("")}</div>`;
function bindHome(){panel.querySelectorAll("[data-desk]").forEach(b=>b.onclick=()=>{try{localStorage.setItem("ma-desk",b.dataset.desk)}catch(e){}draw(b.dataset.desk)});
  panel.querySelectorAll("[data-open]").forEach(b=>b.onclick=()=>{const d=loadAll().find(x=>x.id===b.dataset.open);if(d)show(norm(d))});
  panel.querySelectorAll("[data-del]").forEach(b=>b.onclick=()=>{if(!b.dataset.sure){b.dataset.sure=1;b.textContent="Delete?";return}dropDeck(b.dataset.del);draw(panel.querySelector('[data-desk][aria-pressed="true"]').dataset.desk)})}
async function home(k){try{await need()}catch(e){console.error(e);toast("Couldn't load the desks. Check your connection and try again.");return}css();draw(typeof k==="string"&&Object.hasOwn(M.TRACKS,k)?k:mine())}
/* openPanel jumps to the first button: start at the top instead */
const panelAt0=html=>{openPanel(html);const c=panel.querySelector(".close");if(c)c.focus({preventScroll:true});for(let e=panel;e&&e!==document.body;e=e.parentElement)e.scrollTop=0};
function draw(k){const T=M.TRACKS[k],out=T.out==="doc"?"Word":"PowerPoint";
  if(!pro()){panelAt0(`<div class="cd-root"><div class="label">Track desks<span class="cd-pro">PRO</span></div><h2>${E(T.desk)}</h2><p class="sub">${E(T.line)} Type in your numbers or drop in a case, and get the ${E(T.deck.toLowerCase())} people in ${E(T.name)} really write.</p>${picker(k)}
    <p class="cd-meta">Sample, from a made-up company:</p>${oneSlide(k,SAMPLES[k].m,M.VIEWS[k][0][0])}
    <div class="cd-card" style="border-left:3px solid var(--brass)"><h3>What you get with Pro</h3><p>${E(T.sub)}. The math is done by a calculator, not guessed by AI, and every number shows where it came from.</p><p>An AI judge playing ${E(T.judge)} scores your work, fixes weak slides in one click and asks the questions you'll face. Export to PowerPoint, Word, PDF and Excel with working formulas.</p><p>All six desks are included.</p><div class="actions" style="margin:4px 0 0"><button class="btn" id="cdUp">Unlock with Pro</button></div></div>${savedHTML()}</div>`);
    q$("#cdUp").onclick=unlock;bindHome();return}
  panelAt0(`<div class="cd-root"><div class="label">Track desks</div><h2>${E(T.desk)}</h2><p class="sub">${E(T.line)}</p>${picker(k)}
   <div class="cd-row" style="justify-content:space-between;margin-bottom:12px"><div class="cd-seg" role="group" aria-label="How to start"><button data-mode="file" aria-pressed="${mode==="file"}">Start from a file</button><button data-mode="nums" aria-pressed="${mode==="nums"}">Type my numbers</button></div><button class="ghost sm" id="cdS">Try a sample</button></div>
   ${mode==="file"?`<div class="cd-g"><input class="cd-in" id="cdQ" aria-label="The question to answer" placeholder="The question you have to answer, ${E(T.ask)}" maxlength="300">
    <textarea class="cd-in" id="cdT" rows="9" aria-label="Case text" placeholder="Paste the case, deal summary or your notes here, or pick a file below"></textarea>
    <div class="cd-row"><input type="file" id="cdF" aria-label="Case file" accept=".pdf,.docx,.txt,.md"><span class="cd-meta" id="cdC">PDF, Word or text</span></div>
    <div class="cd-row"><label>Length <select class="cd-in" id="cdN" style="width:auto;padding:6px">${[8,10,12,15].map(n=>`<option value="${n}"${n===10?" selected":""}>${n} ${T.out==="doc"?"sections":"slides"}</option>`).join("")}</select></label>
    <label>Style <select class="cd-in" id="cdTh" style="width:auto;padding:6px">${Object.entries(D.THEMES).map(([id,v])=>`<option value="${id}">${v.name}</option>`).join("")}</select></label><label>Team or school <input class="cd-in" id="cdW" style="width:190px;padding:6px" maxlength="80"></label></div></div>
    <div class="actions"><button class="btn" id="cdGo">Write my ${E(T.deck.toLowerCase())}</button></div><p class="cd-meta">You get ${T.out==="doc"?"a written document plus matching slides":"slides plus a written version"}, and an Excel model when the case has enough numbers. AI can be wrong: check every line against your case before you present.</p><div id="cdOut" aria-live="polite"></div>`
   :`<div id="cdNums"></div><div class="cd-row" style="margin:14px 0 0"><button class="btn sm" id="cdXl">Download the Excel model</button><button class="ghost sm" id="cdClr">Clear</button><span class="cd-meta">No AI used here. You can type sums like 12*8%.</span></div><div class="cd-res" id="cdRes" aria-live="polite"></div>`}${savedHTML()}</div>`);
  bindHome();panel.querySelectorAll("[data-mode]").forEach(b=>b.onclick=()=>{mode=b.dataset.mode;draw(k)});
  if(mode==="nums"){let m=nums(k);const res=()=>{q$("#cdRes").innerHTML=results(k,m);q$("#cdXl").disabled=!M.ready(k,m).length},re=bindNums(q$("#cdNums"),k,()=>m,x=>{m=M.tidy(k,x);nums(k,m)},res);res();
    q$("#cdS").onclick=()=>{m=M.tidy(k,SAMPLES[k].m);nums(k,m);re();res()};q$("#cdClr").onclick=()=>{m=M.tidy(k,null);nums(k,m);re();res()};
    q$("#cdXl").onclick=()=>run(q$("#cdXl"),()=>O.xlsx({track:k,model:m,title:T.desk}),"casedeck_xl");return}
  const t=q$("#cdT"),cnt=()=>{q$("#cdC").textContent=t.value.length?`${t.value.length.toLocaleString()} characters${t.value.length>MAXC?` (the first ${MAXC.toLocaleString()} are used)`:""}`:"PDF, Word or text"};t.oninput=cnt;
  q$("#cdS").onclick=()=>{q$("#cdQ").value=SAMPLES[k].q;t.value=SAMPLES[k].t;cnt()};
  q$("#cdF").onchange=async e=>{const f=e.target.files[0];if(!f)return;q$("#cdC").textContent="Reading the file…";
    try{t.value=await readFile(f);cnt();if(!t.value.trim())q$("#cdC").textContent="No text in that file (it may be a scan). Paste the text instead."}catch(err){console.error(err);q$("#cdC").textContent=err.code==="type"?err.message:"Couldn't read that file. Paste the text instead."}};
  q$("#cdGo").onclick=()=>build({track:k,q:q$("#cdQ").value.trim(),text:t.value.trim().slice(0,MAXC),n:+q$("#cdN").value,who:q$("#cdW").value.trim(),theme:q$("#cdTh").value})}
async function run(b,f,name){if(!pro()){unlock();return}b.disabled=true;try{await f();ev(name)}catch(e){console.error(e);toast("That download didn't work. Try again.")}b.disabled=false}

/* ---------- build ---------- */
async function build(o){
  const out=q$("#cdOut"),k=M.track(o.track);
  if(!pro()){unlock();return}
  if(o.text.length<300){out.innerHTML=`<p class="note">Add the case text first (at least a few paragraphs).</p>`;return}
  if(!signedIn()){toast("Sign in first");window.maOpenAuth&&maOpenAuth("up");return}
  const btn=q$("#cdGo");btn.disabled=true;let deck=null;
  const prog=(m,p)=>out.innerHTML=`<p class="cd-prog">${E(m)}</p><div class="cd-pbar"><i style="width:${Math.round(p*100)}%"></i></div>`;
  try{prog("Pulling out the numbers, running the math and planning the story…",.08);
    deck=start(o,k,await tryAi({action:"storyline",track:k,q:o.q,text:o.text,n:o.n}));saveDeck(deck);
    await fillSlides(deck,todo(deck),(d,n)=>prog(`Writing it up (${d} of ${n} parts done)…`,.3+.65*d/n));
    const rest=todo(deck);if(rest.length){prog("Finishing the last parts…",.96);try{await fillSlides(deck,rest)}catch(e){console.error(e)}} /* the page offers "Finish writing" if this didn't get them all */
    deck.full=true;saveDeck(deck);ev("casedeck");show(deck)
  }catch(e){console.error(e);if(e&&e.code==="pro"){out.innerHTML="";unlock()}else if(deck)show(deck,1,why(e));else out.innerHTML=`<p class="note">${E(why(e))}</p>`}
  finally{if(btn)btn.disabled=false}}
/* the AI's storyline -> our deck: unknown slide types become plain ones, and every calculated slide appears exactly once */
function start(o,k,r){const model=r&&r.model?M.tidy(k,r.model):null,seen=new Set();
  const slides=(r&&Array.isArray(r.slides)?r.slides:[]).slice(0,15).map((s,i)=>{let t=i?M.okType(k,String(s.type||""),model):"title";if(i&&t==="title")t="analysis";if(M.isCalc(t)){if(seen.has(t))t="analysis";seen.add(t)}return {h:String(s.h||"").slice(0,160),type:t,b:[],notes:""}});
  if(slides.length<4)throw Object.assign(new Error("The AI's outline came back too short. Try again."),{code:"short"});
  const d={id:"d"+Date.now(),track:k,model,title:String(r.title||"Recommendation").slice(0,120),answer:String(r.answer||"").slice(0,300),who:o.who,q:o.q,theme:o.theme||"navy",slides,full:false,qa:null,src:o.text};
  (model?M.ready(k,model):[]).filter(t=>!seen.has(t)).forEach(t=>{const at=slides.findIndex((s,i)=>i>1&&["risks","wrong","diligence","creditors","roadmap","recommendation"].includes(s.type));slides.splice(at<0?slides.length:at,0,{h:calcTitle(d,t),type:t,b:[],notes:""})});
  flags.head(d);return d}
const calcTitle=(d,t)=>{const v=M.view(d.track,t,d.model),x=v&&v.kpis&&v.kpis[0];return M.typeName(d.track,t)+(x?`: ${x.v} ${x.l}`:"")};
const written=s=>(s.b||[]).length||s.table||s.phases||s.tree||s.notes; /* decks from the old builder have no ok mark */
const todo=d=>d.slides.map((s,i)=>i).filter(i=>i&&!d.slides[i].ok&&!(d.full&&written(d.slides[i])));

/* writes slides in parallel groups. What worked is kept even if one group fails, so nothing already paid for is lost */
async function fillSlides(deck,idx,onProg,how){
  const groups=[];for(let i=0;i<idx.length;i+=BATCH)groups.push(idx.slice(i,i+BATCH));
  let done=0,bad=null;const got=[];onProg&&onProg(0,groups.length);
  await Promise.all(groups.map(async g=>{try{
    const r=await tryAi({action:"slides",track:deck.track,text:deck.src||"",q:deck.q||"",model:deck.model,deck:brief(deck,how?g:[]),idx:g,how:how||""});
    (r&&r.slides||[]).forEach(x=>{const i=(+x.n||0)-1;if(g.includes(i)&&M.wrote(deck.slides[i].type,x)){apply(deck.slides[i],x,!!how||!deck.slides[i].h);got.push(i)}})}catch(e){bad=bad||e}
    done++;onProg&&onProg(done,groups.length)}));
  flags.body(deck,got);if(how||got.some(i=>deck.slides[i].isNew)){flags.heads(deck,got);got.forEach(i=>delete deck.slides[i].isNew)}
  if(got.length)saveDeck(deck);if(bad)throw bad;if(!got.length&&idx.length)throw Object.assign(new Error("The AI's answer came back empty. Try again."),{code:"empty"})}

const cut=(v,n)=>String(v==null?"":v).trim().slice(0,n);
const cutW=(v,n)=>{const s=String(v==null?"":v).trim();return s.length<=n?s:s.slice(0,n-1).replace(/\s+\S*$/,"")+"…"}; /* never mid-word */
function apply(s,x,title){const A=(v,n)=>(Array.isArray(v)?v:[]).slice(0,n);
  if(title&&cut(x.h,160))s.h=cut(x.h,160);
  s.b=A(x.b,M.kind(s.type)==="table"?2:5).map(v=>cut(v,240)).filter(Boolean);s.notes=cut(x.notes,900);s.src=cut(x.src,90);s.ok=true;
  const kp=A(x.kpis,4).filter(k=>k&&cut(k.v,40)).map(k=>({v:cut(k.v,40),l:cut(k.l,60)}));s.kpis=kp.length>1?kp:null;
  const c=x.chart,it=c?A(c.items,8).filter(q=>q&&isFinite(+q.v)):[];s.chart=it.length>=3?{label:cut(c.label,60),unit:cut(c.unit,20),items:it.map(q=>({k:cut(q.k,28),v:+q.v}))}:null;
  const t=x.table,rw=t?A(t.rows,6).filter(r=>Array.isArray(r)&&r.some(Boolean)):[];s.table=t&&Array.isArray(t.head)&&t.head.length>=2&&rw.length?{head:t.head.slice(0,5).map(v=>cut(v,40)),rows:rw.map(r=>t.head.slice(0,5).map((_,j)=>cut(r[j],160)))}:null;
  const p=A(x.phases,5).filter(z=>z&&z.t);s.phases=p.length>=2?p.map(z=>({t:cut(z.t,60),when:cutW(z.when,40),d:cut(z.d,220)})):null;
  const tr=A(x.tree,4).filter(z=>z&&z.t);s.tree=tr.length>=2?tr.map(z=>({t:cut(z.t,80),sub:A(z.sub,3).map(v=>cut(v,110)).filter(Boolean),a:cut(z.a,120)})):null;
  /* one main visual per slide, the one its type asks for */
  const kd=M.kind(s.type);if(kd!=="table")s.table=null;if(kd!=="phases")s.phases=null;if(kd!=="tree")s.tree=null;if(kd!=="bullets"){s.chart=null;s.kpis=null}if(s.chart)s.kpis=null}

/* ---------- a figure that is in neither the case nor the calculated results is flagged, never silently shipped ----------
   Runs once, on text the AI just wrote, so a line the user checked and cleared is not flagged again when another slide is rewritten. */
const warn=v=>/^(Assumption|Check):/i.test(v||""), unflag=v=>String(v||"").replace(/^Check:\s*/i,"");
/* every text on a slide: f(value) returns the new value. "when" is the plan's own timeline, not a case fact */
function each(s,f){if(s.h)s.h=f(s.h);s.b=(s.b||[]).map(f);s.notes=f(s.notes);(s.kpis||[]).forEach(k=>{k.v=f(k.v,k)});if(s.table)s.table.rows=s.table.rows.map(r=>r.map(c=>f(c)));(s.phases||[]).forEach(p=>{p.t=f(p.t);p.d=f(p.d)});(s.tree||[]).forEach(b=>{b.t=f(b.t);b.sub=b.sub.map(x=>f(x));b.a=f(b.a)})}
const flags=(()=>{
  const make=d=>{const is=M.known(`${d.src||""} ${d.q||""}`,d.model?M.facts(d.track,d.model):[]);
    /* one digit alone just counts things ("3 pillars"); with a unit it is a figure ("5%", "$3") */
    const bad=v=>[...String(v||"").matchAll(M.FIG)].some(m=>!is(m[2],m[3])&&(m[1]||m[3]||m[2].replace(/\D/g,"").length>1));
    return {is,bad,mark:v=>!v||warn(v)||!bad(v)?v:"Check: "+v}};
  return {make,
    head(d){const {mark}=make(d);d.title=mark(d.title);d.answer=mark(d.answer);d.slides.forEach((s,i)=>{if(i)s.h=mark(s.h)})},
    heads(d,idx){const {mark}=make(d);idx.forEach(i=>d.slides[i].h=mark(d.slides[i].h))},
    body(d,idx){const {is,bad,mark}=make(d);idx.forEach(i=>{const s=d.slides[i],h=s.h;each(s,mark);s.h=h;if(s.chart&&(bad(s.chart.label)||s.chart.items.some(it=>!is(it.v)||bad(it.k))))s.chart.check=true})},
    qa(d){const {mark}=make(d);(d.qa||[]).forEach(x=>{x.q=mark(x.q);x.a=mark(x.a)})},
    /* the user changed an input: lines quoting a result that no longer holds get marked */
    stale(d,old){const a=make(old),b=make(d),f=v=>!v||warn(v)||a.bad(v)||!b.bad(v)?v:"Check: "+v;let n=0;const g=v=>{const r=f(v);if(r!==v)n++;return r};d.title=g(d.title);d.answer=g(d.answer);d.slides.forEach((s,i)=>i&&each(s,g));(d.qa||[]).forEach(x=>{x.q=g(x.q);x.a=g(x.a)});return n}}})();
/* what the AI gets back: the same story without our Check marks. full = slides that also need their text */
const bodyOf=(d,s)=>{const L=[],v=M.isCalc(s.type)?M.view(d.track,s.type,d.model):null;(v&&v.kpis||s.kpis||[]).forEach(k=>L.push(`${k.v} (${k.l})`));L.push(...(s.b||[]));/* the calculated table or chart is on the slide too: without it the judge says it's missing */if(v&&v.table)L.push(`Table${v.cap?` (${v.cap})`:""}: ${v.table.head.join(" | ")}`,...v.table.rows.map(r=>r.join(" | ")));if(v&&v.chart)L.push(`Chart (${v.chart.label}): ${v.chart.items.map(x=>`${x.k} ${x.t||`${x.a} to ${x.b}`}`).join(", ")}`);if(s.table)L.push(s.table.head.join(" | "),...s.table.rows.map(r=>r.join(" | ")));(s.phases||[]).forEach(p=>L.push(`${p.t}, ${p.when}: ${p.d}`));(s.tree||[]).forEach(b=>L.push(`${b.t}: ${b.sub.join("; ")} -> ${b.a}`));if(s.chart)L.push(`Chart ${s.chart.label}: ${s.chart.items.map(x=>`${x.k} ${x.v}`).join(", ")}`);return L.map(x=>String(x).replace(/Check:\s*/gi,"")).filter(Boolean).join("\n").slice(0,900)};
const brief=(d,full)=>({title:unflag(d.title),answer:unflag(d.answer),slides:d.slides.map((z,i)=>({h:unflag(z.h),type:z.type,body:full&&(full===true||full.includes(i))?bodyOf(d,z):""}))});
const toCheck=d=>{const L=[];if(warn(d.title)||warn(d.answer))L.push(0);d.slides.forEach((s,i)=>{if(!i)return;let n=s.chart&&s.chart.check?1:0;const c=JSON.parse(JSON.stringify(s));each(c,v=>{if(warn(v))n++;return v});for(;n>0;n--)L.push(i)});return L};

/* ---------- the finished work: edit, reorder, judge, export ---------- */
const put=(d,path,v)=>{const p=path.split(".");if(p[0]==="title"||p[0]==="answer"){d[p[0]]=v;return}if(p[0]==="qa"){if(d.qa&&d.qa[+p[1]])d.qa[+p[1]][p[2]]=v;return}
  const s=d.slides[+p[0]];if(!s)return;const [,a,b,c,e]=p;if(a==="h"||a==="src"||a==="notes")s[a]=v;else if(a==="b")s.b[+b]=v;else if(a==="t"&&s.table)s.table.rows[+b][+c]=v;else if(a==="ph"&&s.phases)s.phases[+b][c]=v;else if(a==="k"&&s.kpis)s.kpis[+b][c]=v;else if(a==="tr"&&s.tree){if(c==="sub")s.tree[+b].sub[+e]=v;else s.tree[+b][c]=v}};
function show(d,at,said){norm(d);const k=d.track,T=M.TRACKS[k],can=pro(),left=can?todo(d):[],persist=()=>saveDeck(d);let i=Math.min(at===undefined?1:at,d.slides.length-1),view=d.view||(T.out==="doc"?"doc":"slides");
  panelAt0(`<div class="cd-root"><div class="label">${E(T.desk)} · ${E(T.deck)}</div><h2 data-m="title">${E(d.title)}</h2><p class="sub" data-m="answer">${E(d.answer)}</p>
   ${can?"":`<div class="cd-card" style="border-left:3px solid var(--brass)"><p>You can read this, but editing and exporting need Pro.</p><button class="btn sm" id="cdUp">Unlock with Pro</button></div>`}
   ${left.length?`<div class="cd-card" style="border-left:3px solid var(--brass)"><p>${left.length} ${left.length===1?"part still needs":"parts still need"} writing. Everything done so far is saved.</p><button class="btn sm" id="cdFin">Finish writing</button></div>`:""}
   <div id="cdGap" aria-live="polite"></div>
   <div class="cd-row" style="justify-content:space-between;margin:10px 0"><div class="cd-seg" role="group" aria-label="View"><button data-v="slides">Slides</button><button data-v="doc">Write-up</button></div><div class="cd-row"><button class="ghost sm" id="cdChk"></button><label>Style <select class="cd-in" id="cdTh2" style="width:auto;padding:5px">${Object.entries(D.THEMES).map(([id,v])=>`<option value="${id}"${id===d.theme?" selected":""}>${v.name}</option>`).join("")}</select></label></div></div>
   <div id="cdMsg" aria-live="polite">${said?`<p class="note">${E(said)}</p>`:""}</div><div id="cdMain"></div>
   ${d.model||M.VIEWS[k].length?`<details class="cd-card" id="cdNumBox"><summary>The numbers behind it</summary><p>Change one and every calculated slide updates. Text that quotes an old result gets marked "Check".</p><div id="cdNums"></div></details>`:""}
   <div class="cd-card" id="cdJudge"></div>
   <div class="actions" style="flex-wrap:wrap" id="cdEx"></div></div>`);
  const $=s=>panel.querySelector(s),msg=(m,undo)=>{const el=$("#cdMsg");el.innerHTML=m?`<p class="note">${E(m)}${undo?` <button class="ghost sm" id="cdUndo">Undo</button>`:""}</p>`:"";if(undo)$("#cdUndo").onclick=()=>{undo();msg("")}};
  const count=()=>{const L=toCheck(d),b=$("#cdChk");b.hidden=!L.length;b.textContent=`${L.length} ${L.length===1?"line":"lines"} to check`;b.onclick=()=>{view="slides";i=L.find(x=>x>i)??L[0];main();msg('Lines marked "Check" or "Assumption" use a figure that is in neither your case nor the calculated results. Fix or confirm it, then delete the mark.')}};
  const edits=box=>{box.querySelectorAll("[data-p]").forEach(el=>{el.oninput=()=>{put(d,el.dataset.p,el.textContent.replace(/\s+/g," ").trim());if(el.dataset.p==="title"||el.dataset.p==="answer")panel.querySelectorAll(`[data-m="${el.dataset.p}"]`).forEach(x=>x.textContent=d[el.dataset.p]);el.dataset.dirty=1;const w=warn(el.textContent);el.classList.toggle("cd-w",w);if(!w&&el.style.fontStyle==="italic")el.style.fontStyle=el.style.color="";persist()};
    el.onkeydown=e=>{if(e.key==="Enter"){e.preventDefault();el.blur()}};el.onblur=()=>{if(el.dataset.dirty&&view==="slides")setTimeout(()=>{if(!box.contains(document.activeElement)||!document.activeElement.dataset.p)main()},0);else count()}})};
  const thumbs=()=>`<div class="cd-strip" role="group" aria-label="Slides">${d.slides.map((s,j)=>`<button data-go="${j}" aria-current="${j===i}" aria-label="Slide ${j+1}: ${E(s.h||(j?"New slide":d.title))}">${D.slideHTML(d,s,j,false)}${j+1}${toCheck({...d,title:"",answer:"",slides:d.slides.map((x,q)=>q===j?x:{b:[]})}).length?" <i>Check</i>":""}</button>`).join("")}</div>`;
  const types=()=>M.VIEWS[k].filter(v=>M.view(k,v[0],d.model)&&!d.slides.some(s=>s.type===v[0])).map(v=>[v[0],v[1]]).concat(M.USE[k].map(t=>[t,M.typeName(k,t)]));
  function main(){panel.querySelectorAll("[data-v]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.v===view)));count();const box=$("#cdMain");
    if(view==="doc"){box.innerHTML=D.docHTML(d,can);if(can)edits(box);return}
    const s=d.slides[i];box.innerHTML=`${thumbs()}${D.slideHTML(d,s,i,can)}${i?`<textarea class="cd-notes" id="cdNo" aria-label="${T.out==="doc"?"Paragraph for the write-up":"Speaker notes"}" placeholder="${T.out==="doc"?"Paragraph for the write-up":"Speaker notes"}"${can?"":" disabled"}>${E(s.notes||"")}</textarea>`:""}
      ${can?`<div class="cd-row">${i?`<form class="cd-row" id="cdRw" style="flex:1;min-width:260px"><input class="cd-in" id="cdHow" style="flex:1;min-width:170px;padding:7px 9px" maxlength="240" aria-label="What to change on this slide" placeholder="What should change? e.g. make it punchier"><button class="ghost sm">Rewrite</button></form><button class="ghost sm" data-mv="-1" aria-label="Move slide left"${i<2?" disabled":""}>←</button><button class="ghost sm" data-mv="1" aria-label="Move slide right"${i===d.slides.length-1?" disabled":""}>→</button><button class="ghost sm" id="cdRm">Delete</button>`:""}<select class="cd-in" id="cdAdd" aria-label="Add a slide" style="width:auto;padding:6px"><option value="">+ Add a slide</option>${types().map(([t,n])=>`<option value="${t}">${E(n)}</option>`).join("")}</select></div>`:""}`;
    box.querySelectorAll("[data-go]").forEach(b=>b.onclick=()=>{const x=$(".cd-strip").scrollLeft;i=+b.dataset.go;main();$(".cd-strip").scrollLeft=x});
    if(!can)return;edits(box);const no=$("#cdNo");if(no)no.oninput=()=>{s.notes=no.value;persist();count()};
    box.querySelectorAll("[data-mv]").forEach(b=>b.onclick=()=>{const j=i+ +b.dataset.mv;d.slides.splice(j,0,d.slides.splice(i,1)[0]);i=j;persist();main()});
    if($("#cdRm"))$("#cdRm").onclick=()=>{if(d.slides.length<4){msg("Keep at least three slides.");return}const [x]=d.slides.splice(i,1),was=i;i=Math.min(i,d.slides.length-1);persist();main();msg("Slide deleted.",()=>{d.slides.splice(was,0,x);i=was;persist();main()})};
    $("#cdAdd").onchange=async e=>{const t=e.target.value;if(!t)return;if(d.slides.length>=20){msg("20 slides is the most one deck can have.");return}const c=M.isCalc(t),x={h:c?calcTitle(d,t):"",type:t,b:[],notes:"",isNew:!c,ok:c};d.slides.splice(i+1,0,x);i++;if(c){persist();main();return}
      if(!d.src){d.slides.splice(i,1);i--;main();msg("This one has no case text saved with it, so new slides can't be written.");return}
      main();msg("Writing the new slide…");try{await fillSlides(d,[d.slides.indexOf(x)]);msg("")}catch(err){console.error(err);const j=d.slides.indexOf(x);if(j>0&&!x.ok){d.slides.splice(j,1);i=Math.max(1,j-1)}msg(why(err))}persist();main()};
    if($("#cdRw"))$("#cdRw").onsubmit=e=>{e.preventDefault();rewrite(i,$("#cdHow").value.trim()||"Write a stronger version of this slide",$("#cdRw button"))}}
  async function rewrite(j,how,b){const s=d.slides[j],old=JSON.stringify(s),t=b.textContent;b.disabled=true;b.textContent="Writing…";
    try{await fillSlides(d,[j],null,how);persist();i=d.slides.indexOf(s);view="slides";main();msg("Slide rewritten.",()=>{const n=d.slides.indexOf(s);if(n>0)d.slides[n]=JSON.parse(old);persist();main()});return true}catch(e){console.error(e);msg(why(e));b.disabled=false;b.textContent=t;return false}}
  function judge(){const el=$("#cdJudge"),J=d.judge,avg=J&&J.scores.length?J.scores.reduce((a,b)=>a+b.s,0)/J.scores.length:0;if(!can&&!J&&!(d.qa&&d.qa.length)){el.hidden=true;return}
    el.innerHTML=`<h3>${J?`Judge score: ${avg.toFixed(1)} / 10`:"Get it judged"}</h3><p>${J?`Scored by an AI judge playing ${E(T.judge)}.`:`An AI judge playing ${E(T.judge)} scores it, names the three changes that matter most, and asks the hard questions.`}</p>
      ${J?J.scores.map((x,j)=>`<div class="cd-score"><span>${E(T.crit[j])}</span><u><i style="width:${x.s*10}%"></i></u><b>${x.s}</b><small>${E(x.why)}</small></div>`).join("")+J.fixes.map((x,j)=>{const n=d.slides.findIndex(s=>s.fid&&s.fid===x.fid);return n>0?`<div class="cd-fix"><div><b>Slide ${n+1}: ${E(x.issue)}</b><span>${E(x.fix)}</span></div>${x.done?"<span>Done</span>":can?`<button class="ghost sm" data-fx="${j}">Fix it</button>`:""}</div>`:""}).join(""):""}
      ${can?`<button class="${J?"ghost":"btn"} sm" id="cdQa">${J?"Judge it again":"Judge my work"}</button>`:""}
      ${d.qa&&d.qa.length?`<h3 style="margin-top:16px">Questions to expect</h3>${d.qa.map((x,j)=>`<div class="cd-q"><b${can?` contenteditable="true"`:""} data-p="qa.${j}.q"${warn(x.q)?' class="cd-w"':""}>${E(x.q)}</b><p${can?` contenteditable="true"`:""} data-p="qa.${j}.a"${warn(x.a)?' class="cd-w"':""}>${E(x.a)}</p></div>`).join("")}`:""}`;
    el.querySelectorAll("[data-p]").forEach(x=>x.oninput=()=>{put(d,x.dataset.p,x.textContent.trim());persist()});
    el.querySelectorAll("[data-fx]").forEach(b=>b.onclick=async()=>{const x=d.judge.fixes[+b.dataset.fx],n=d.slides.findIndex(s=>s.fid&&s.fid===x.fid);if(n>0&&await rewrite(n,`${x.issue}. ${x.fix}`,b)){x.done=true;persist();judge()}});
    if($("#cdQa"))$("#cdQa").onclick=async()=>{const b=$("#cdQa");b.disabled=true;b.textContent="Reading it like a judge…";
      try{const r=await tryAi({action:"qa",track:k,text:d.src||"",q:d.q||"",model:d.model,deck:brief(d,true)}),sc=(r&&r.scores||[]).slice(0,T.crit.length).map(x=>({s:Math.min(10,Math.max(1,Math.round(+x.s||1))),why:cut(x.why,240)}));
        d.slides.forEach((s,j)=>s.fid=j);d.judge=sc.length===T.crit.length?{scores:sc,fixes:(r.fixes||[]).slice(0,3).map(x=>({fid:(+x.n||0)-1,issue:cut(x.issue,180),fix:cut(x.fix,300)})).filter(x=>x.fid>0&&x.fid<d.slides.length)}:null;
        d.qa=(r&&r.qa||[]).slice(0,8).map(x=>({q:cut(x.q,240),a:cut(x.a,700)})).filter(x=>x.q);flags.qa(d);persist();judge();count()}catch(e){console.error(e);b.disabled=false;b.textContent=J?"Judge it again":"Judge my work";msg(why(e));$("#cdMsg").scrollIntoView&&$("#cdMsg").scrollIntoView({block:"center"})}}}
  const ex={ppt:["PowerPoint",()=>O.pptx(d),"casedeck_dl"],doc:["Word",()=>O.docx(d),"casedeck_doc"],pdf:["PDF",()=>O.printPdf(d,view==="doc").then(()=>toast('Choose "Save as PDF" in the print window')),"casedeck_pdf"],xl:["Excel model",()=>O.xlsx(d),"casedeck_xl"],txt:["Copy as text",async()=>{await navigator.clipboard.writeText(O.outline(d));toast("Copied")},"casedeck_txt"]};
  /* a number the case gives but the math doesn't have makes the answer wrong, so it is said at the top, before anything else */
  const gapBar=()=>{const el=$("#cdGap");if(!can||!d.model||!d.src){el.innerHTML="";return}const G=M.gaps(k,d.model,d.src),none=!M.ready(k,d.model).length,names=G.map(g=>g.label+(g.found?` (the case says "${g.found.src.slice(0,80)}")`:"")).join(", ");
    const t=G.length?`The case mentions ${G.length===1?"a number":"numbers"} the math doesn't have: ${names}. The results are off until you add ${G.length===1?"it":"them"}.`:none?`There weren't enough numbers in the case for the calculated ${T.out==="doc"?"sections":"slides"}. They need ${M.VIEWS[k].map(v=>v[2]).filter((v,j,a)=>a.indexOf(v)===j).join(", or ")}.`:"";
    el.innerHTML=t?`<div class="cd-card" style="border-left:3px solid var(--brass)"><p>${E(t)}</p><button class="btn sm" id="cdGapGo">Add the numbers</button></div>`:"";
    if(t)$("#cdGapGo").onclick=()=>{const b=$("#cdNumBox");b.open=true;const g=G.find(x=>!x.row),inp=g&&b.querySelector(`[data-nf="${g.id}"]`);(inp||b).scrollIntoView&&(inp||b).scrollIntoView({block:"center"});if(inp)inp.focus()}};
  const exBar=()=>{const L=[T.out==="doc"?"doc":"ppt",T.out==="doc"?"ppt":"doc","pdf","xl","txt"].filter(x=>x!=="xl"||M.ready(k,d.model).length);$("#cdEx").innerHTML=L.map((x,j)=>`<button class="${j?"ghost":"btn"}" data-ex="${x}">${j||x==="txt"?"":"Download "}${ex[x][0]}</button>`).join("")+`<button class="ghost" id="cdNew">Back to the desks</button>`;panel.querySelectorAll("[data-ex]").forEach(b=>b.onclick=()=>run(b,ex[b.dataset.ex][1],ex[b.dataset.ex][2]));$("#cdNew").onclick=()=>draw(k)};
  main();judge();exBar();gapBar();
  if($("#cdUp"))$("#cdUp").onclick=unlock;
  panel.querySelectorAll("[data-v]").forEach(b=>b.onclick=()=>{view=d.view=b.dataset.v;persist();main()});
  $("#cdTh2").onchange=e=>{d.theme=e.target.value;if(can)persist();main()};
  if($("#cdFin"))$("#cdFin").onclick=async()=>{const b=$("#cdFin");if(!d.src){msg("This one has no case text saved with it. Start a new one with the same case.");return}b.disabled=true;try{await fillSlides(d,todo(d),(x,n)=>b.textContent=`Writing… ${x}/${n}`);d.full=true;persist();show(d)}catch(e){console.error(e);show(d,i,why(e))}};
  const nb=$("#cdNums");if(nb){if(can){let old=null;bindNums(nb,k,()=>d.model||M.tidy(k,null),x=>{old=old||{...d,model:d.model};d.model=M.tidy(k,x)},()=>{const n=old?flags.stale(d,old):0;old=null;persist();main();exBar();gapBar();panel.querySelectorAll("[data-m]").forEach(x=>x.textContent=d[x.dataset.m]);if(n)msg(`${n} ${n===1?"line quotes":"lines quote"} a result that just changed. ${n===1?"It's":"They're"} marked "Check".`)})}else nb.innerHTML=numsHTML(k,d.model||M.tidy(k,null),false)}}

/* ---------- entry: Toolkit card + #casedeck / ?tool=casedeck deep links ---------- */
function addCard(){const k=q$("#toolkitCard .kit");if(!k||k.querySelector("[data-cd]"))return;const b=document.createElement("button");b.dataset.cd="1";
  b.innerHTML=`<b>Track desks ${pro()?"":"<i>Pro</i>"}</b><span>Bids, LBOs, pitches, recoveries, cases</span>`;b.onclick=()=>home();k.appendChild(b)}
try{const _rw=renderWeakCard;renderWeakCard=function(){_rw.apply(this,arguments);try{addCard()}catch(e){console.error(e)}}}catch(e){console.error(e)}
try{addCard()}catch(e){}
const want=()=>location.hash==="#casedeck"||["casedeck","desk"].includes(new URLSearchParams(location.search).get("tool"));
const open=()=>{if(want())setTimeout(home,400)};
window.addEventListener("hashchange",open);if(document.readyState==="complete")open();else window.addEventListener("load",open);
grab();
window.MA_CASEDECK={home,todo,show,build,start,fillSlides,flags,apply,brief,toCheck,SAMPLES,need,readFile};
})();

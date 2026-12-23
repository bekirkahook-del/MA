/* Case comp deck builder (Dec 23, 2026). Paste or upload a case (PDF/text) and get a consulting-style deck:
   one point per slide (action titles), built only from the case file, previewed here and downloaded as an editable .pptx.
   3 AI calls per deck (storyline + 2 slide batches) so it fits the free 3-a-day allowance: the first deck is free.
   Numbers must come from the case text; anything the AI assumes is labeled "Assumption" on the slide. */
(function(){
"use strict";
const q$=s=>document.querySelector(s);
const E=t=>(typeof esc==="function"?esc:(x=>String(x).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))))(String(t==null?"":t));
const MAXC=24000, KEY="ma-casedeck-v1";
const ai=async p=>{await samplePromise;if(!SAMPLE)throw Object.assign(new Error("signin"),{code:401});return SAMPLE.json(p,{modelTier:"default"})};
const tryAi=async p=>{try{return await ai(p)}catch(e){if(e&&(e.code==="limit"||e.code===401||e.code===403||e.code===429||e.message==="signin"))throw e;await new Promise(r=>setTimeout(r,1200));return ai(p)}};
const signedIn=()=>!!(window.MA_AUTH&&MA_AUTH.session);
let last=null;try{last=JSON.parse(localStorage.getItem(KEY)||"null")}catch(e){}

const css=`.cd-g{display:grid;gap:10px}.cd-in{width:100%;font:inherit;border:1px solid var(--rule);border-radius:4px;padding:10px;background:var(--sheet);color:var(--ink)}
.cd-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.cd-row label{font-size:13px;color:var(--ink-2)}.cd-meta{font-size:12.5px;color:var(--ink-2)}
.cd-slides{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;margin:14px 0}
.cd-s{aspect-ratio:16/9;border:1px solid var(--rule);border-radius:4px;background:#fff;color:#13203B;padding:10px 12px;overflow:hidden;position:relative;font-size:9.5px;line-height:1.35}
.cd-s h4{font-size:11.5px;margin:0 0 6px;color:#13203B;outline:none}.cd-s h4[contenteditable]:focus{background:#FFF7D6}
.cd-s ul{margin:0;padding-left:13px}.cd-s .n{position:absolute;right:8px;bottom:5px;font-size:8.5px;color:#7A869E}.cd-s .as{color:#7D590E;font-style:italic}
.cd-s.t{background:#13203B;color:#fff;display:flex;flex-direction:column;justify-content:center}.cd-s.t h4{color:#fff;font-size:14px}
.cd-bar{display:flex;align-items:flex-end;gap:4px;height:46px;margin-top:6px}.cd-bar i{flex:1;background:#2448D8;border-radius:2px 2px 0 0;min-height:2px}
.cd-prog{font-size:14px;color:var(--ink-2);margin:10px 0}`;
if(!q$("#cdCss")){const s=document.createElement("style");s.id="cdCss";s.textContent=css;document.head.appendChild(s)}

async function pdfText(buf){
  const pdfjs=await import("/vendor/pdfjs/pdf.min.mjs");pdfjs.GlobalWorkerOptions.workerSrc="/vendor/pdfjs/pdf.worker.min.mjs";
  const doc=await pdfjs.getDocument({data:buf,isEvalSupported:false}).promise;let out="";
  for(let p=1;p<=Math.min(doc.numPages,40)&&out.length<MAXC*1.5;p++){const tc=await (await doc.getPage(p)).getTextContent();out+=tc.items.map(i=>i.str).join(" ")+"\n\n"}
  return out.replace(/[ \t]+/g," ").trim()}

function home(){
  openPanel(`<div class="label">Case comp deck builder</div><h2>Your case file in, a full deck out</h2>
  <p class="sub">Paste the case or upload the PDF. You get a storyline where every slide makes one point, built only from your case file, then download it as an editable PowerPoint. Your first deck is free.</p>
  <div class="cd-g">
   <input class="cd-in" id="cdQ" placeholder="The question you have to answer (e.g. Should POP MART expand into Europe?)" maxlength="300">
   <textarea class="cd-in" id="cdT" rows="8" placeholder="Paste the case text here, or upload the case PDF below"></textarea>
   <div class="cd-row"><input type="file" id="cdF" accept=".pdf,.txt,.md"><span class="cd-meta" id="cdC"></span></div>
   <div class="cd-row"><label>Slides <select class="cd-in" id="cdN" style="width:auto;padding:6px"><option>8</option><option selected>10</option><option>12</option></select></label>
   <label>Team / school (title slide) <input class="cd-in" id="cdW" style="width:220px;padding:6px" maxlength="80"></label></div>
  </div>
  <div class="actions"><button class="btn" id="cdGo">Build my deck</button>${last?`<button class="ghost" id="cdLast">Open last deck</button>`:""}</div>
  <p class="cd-meta">Uses 3 AI uses (free accounts get 3 a day). It's AI: check every number against the case before you present.</p><div id="cdOut"></div>`);
  const t=q$("#cdT"),cnt=()=>{q$("#cdC").textContent=t.value.length?`${t.value.length.toLocaleString()} characters${t.value.length>MAXC?` (first ${MAXC.toLocaleString()} used)`:""}`:""};
  t.oninput=cnt;
  q$("#cdF").onchange=async e=>{const f=e.target.files[0];if(!f)return;q$("#cdC").textContent="Reading file…";
    try{t.value=/\.pdf$/i.test(f.name)||f.type==="application/pdf"?await pdfText(await f.arrayBuffer()):(await f.text());cnt();if(!t.value.trim())q$("#cdC").textContent="No text found in that file (scanned PDF?). Paste the text instead."}
    catch(err){console.error(err);q$("#cdC").textContent="Couldn't read that file. Paste the text instead."}};
  if(last)q$("#cdLast").onclick=()=>show(last);
  q$("#cdGo").onclick=()=>build({q:q$("#cdQ").value.trim(),text:t.value.trim().slice(0,MAXC),n:+q$("#cdN").value,who:q$("#cdW").value.trim()})}

const RULES=`Rules: use ONLY facts and numbers that appear in the case text. Never invent a number, company fact, quote or source. If a slide needs a figure the case does not give, write it as an assumption and start that bullet with "Assumption:". Action titles are full sentences that state the takeaway (max 15 words), never topic labels.`;

async function build(o){
  const out=q$("#cdOut");
  if(o.text.length<300){out.innerHTML=`<p class="note">Add the case text first (at least a few paragraphs).</p>`;return}
  if(!signedIn()){toast("Make a free account to build your deck");window.maOpenAuth&&maOpenAuth("up");return}
  const btn=q$("#cdGo");btn.disabled=true;
  const prog=m=>out.innerHTML=`<p class="cd-prog">${E(m)}</p>`;
  try{
    prog("Reading the case and writing the storyline (1 of 3)…");
    const sl=await tryAi(`You are a top-tier strategy consultant coaching a student team for a business case competition.
Case question: ${o.q||"(not given: infer the central question from the case)"}
CASE TEXT:
"""${o.text}"""
Write the deck storyline using the pyramid principle: answer first, then the support. ${o.n} slides total. Slide 1 is the title slide, slide 2 the executive summary, the last slide is next steps / implementation. ${RULES}
Return JSON {"title":string (deck title, max 10 words),"answer":string (the recommendation in one sentence),"slides":[{"h":string (action title),"type":"title"|"exec"|"situation"|"analysis"|"options"|"recommendation"|"financials"|"risks"|"roadmap"}]} with exactly ${o.n} slides.`);
    const slides=(sl&&Array.isArray(sl.slides)?sl.slides:[]).slice(0,o.n).map(s=>({h:String(s.h||"").slice(0,160),type:s.type||"analysis",b:[]}));
    if(slides.length<4)throw new Error("short storyline");
    const deck={title:String(sl.title||"Case recommendation"),answer:String(sl.answer||""),who:o.who,q:o.q,slides,at:Date.now()};
    const body=slides.map((s,i)=>({i,s})).filter(x=>x.s.type!=="title");
    const half=Math.ceil(body.length/2),parts=[body.slice(0,half),body.slice(half)].filter(p=>p.length);
    let done=0;prog(`Writing the slides (2 of 3)…`);
    await Promise.all(parts.map(async part=>{
      const r=await tryAi(`You are building slides for a student business case competition deck titled "${deck.title}". Recommendation: ${deck.answer}
CASE TEXT:
"""${o.text}"""
Write the body for these slides (keep each action title exactly as given):
${part.map(x=>`${x.i+1}. [${x.s.type}] ${x.s.h}`).join("\n")}
For each slide: 3 to 4 short bullets (max 16 words each) that prove the title. Add "chart" only when the case gives at least 3 comparable numbers for it. ${RULES}
Return JSON {"slides":[{"n":number (slide number),"b":[string],"chart":{"label":string,"unit":string,"items":[{"k":string,"v":number}]}|null}]}.`);
      (r&&r.slides||[]).forEach(x=>{const s=slides[(+x.n||0)-1];if(!s||s.type==="title")return;s.b=(x.b||[]).slice(0,5).map(v=>String(v).slice(0,220));
        const c=x.chart;if(c&&Array.isArray(c.items)&&c.items.length>=3&&c.items.every(it=>isFinite(+it.v)))s.chart={label:String(c.label||""),unit:String(c.unit||""),items:c.items.slice(0,8).map(it=>({k:String(it.k).slice(0,24),v:+it.v}))}});
      done++;prog(done<parts.length?"Writing the slides (2 of 3)…":"Finishing (3 of 3)…")}));
    // a number on a slide that doesn't appear anywhere in the case gets flagged instead of silently shipped
    const nums=new Set((o.text.match(/\d[\d,.]*/g)||[]).map(x=>x.replace(/[,]/g,"").replace(/\.$/,"")));
    slides.forEach(s=>{s.b=s.b.map(b=>{if(/^Assumption:/i.test(b))return b;const bad=(b.match(/\d[\d,.]*/g)||[]).map(x=>x.replace(/,/g,"").replace(/\.$/,"")).filter(x=>x.length>1&&!nums.has(x));return bad.length?"Check: "+b:b})});
    last=deck;try{localStorage.setItem(KEY,JSON.stringify(deck))}catch(e){}
    try{questEvt&&questEvt("casedeck")}catch(e){}
    show(deck)
  }catch(e){console.error(e);
    out.innerHTML=`<p class="note">${e&&e.code==="limit"?E(e.message)+" Your deck needs 3 AI uses.":e&&(e.code===401||e.message==="signin")?"Sign in to build your deck.":"The deck builder is busy right now. Try again in a minute."}</p>`;
    if(e&&e.code==="limit"&&typeof upgrade==="function")setTimeout(()=>upgrade("Build unlimited case decks with Pro"),900)}
  finally{if(btn)btn.disabled=false}}

function slideHTML(d,s,i){
  if(s.type==="title"||i===0)return `<div class="cd-s t"><h4 contenteditable data-i="${i}">${E(d.title)}</h4><div>${E(d.who||"")}</div><div style="opacity:.75;margin-top:4px">${E(d.answer)}</div></div>`;
  const ch=s.chart?`<div class="cd-bar">${(()=>{const mx=Math.max(...s.chart.items.map(x=>Math.abs(x.v)))||1;return s.chart.items.map(x=>`<i title="${E(x.k)}: ${x.v}${E(s.chart.unit)}" style="height:${Math.max(4,Math.abs(x.v)/mx*100)}%"></i>`).join("")})()}</div>`:"";
  return `<div class="cd-s"><h4 contenteditable data-i="${i}">${E(s.h)}</h4><ul>${s.b.map(b=>`<li${/^(Assumption|Check):/i.test(b)?' class="as"':""}>${E(b)}</li>`).join("")}</ul>${ch}<span class="n">${i+1}</span></div>`}

function show(d){
  openPanel(`<div class="label">Case comp deck</div><h2>${E(d.title)}</h2><p class="sub">${E(d.answer)}</p>
  <p class="cd-meta">Click any title to edit it. Lines starting with "Assumption" or "Check" use a figure not found in your case: verify or replace them before you present.</p>
  <div class="cd-slides">${d.slides.map((s,i)=>slideHTML(d,s,i)).join("")}</div>
  <div class="actions"><button class="btn" id="cdDl">Download PowerPoint</button><button class="ghost" id="cdNew">New deck</button></div>`);
  panel.classList.add("wide");
  panel.querySelectorAll("[contenteditable]").forEach(h=>h.oninput=()=>{const i=+h.dataset.i;if(i===0&&d.slides[0].type==="title")d.title=h.textContent.trim();else d.slides[i].h=h.textContent.trim();try{localStorage.setItem(KEY,JSON.stringify(d))}catch(e){}});
  q$("#cdDl").onclick=()=>pptx(d).catch(e=>{console.error(e);toast("Download failed. Try again.")});
  q$("#cdNew").onclick=home}

function loadLib(){return window.PptxGenJS?Promise.resolve():new Promise((ok,no)=>{const s=document.createElement("script");s.src="/vendor/pptxgen.bundle.js";s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
async function pptx(d){
  await loadLib();const P=new PptxGenJS();P.layout="LAYOUT_WIDE";P.title=d.title;
  const NAVY="13203B",BLUE="2448D8",GREY="4A5672",F="Calibri";
  d.slides.forEach((s,i)=>{const sl=P.addSlide();
    if(i===0||s.type==="title"){sl.background={color:NAVY};
      sl.addText(d.title,{x:0.7,y:2.2,w:11.9,h:1.2,fontFace:F,fontSize:36,bold:true,color:"FFFFFF"});
      if(d.answer)sl.addText(d.answer,{x:0.7,y:3.5,w:11.9,h:1,fontFace:F,fontSize:18,color:"C9D3EA"});
      if(d.who)sl.addText(d.who,{x:0.7,y:6.4,w:11.9,h:0.5,fontFace:F,fontSize:14,color:"C9D3EA"});return}
    sl.addShape(P.ShapeType.rect,{x:0,y:0,w:13.33,h:0.12,fill:{color:BLUE},line:{color:BLUE}});
    sl.addText(s.h,{x:0.5,y:0.35,w:12.3,h:1,fontFace:F,fontSize:24,bold:true,color:NAVY,valign:"top"});
    const w=s.chart?6.6:12.3;
    if(s.b.length)sl.addText(s.b.map(b=>({text:b,options:{bullet:true,color:/^(Assumption|Check):/i.test(b)?"7D590E":GREY,italic:/^(Assumption|Check):/i.test(b)}})),{x:0.5,y:1.6,w,h:4.9,fontFace:F,fontSize:16,valign:"top",paraSpaceAfter:8});
    if(s.chart)sl.addChart(P.ChartType.bar,[{name:s.chart.label||"Value",labels:s.chart.items.map(x=>x.k),values:s.chart.items.map(x=>x.v)}],{x:7.3,y:1.6,w:5.5,h:4.6,barDir:"col",chartColors:[BLUE],showValue:true,dataLabelFontSize:11,dataLabelFormatCode:"General",catAxisLabelFontSize:11,valAxisHidden:true,valGridLine:{style:"none"},showTitle:!!s.chart.label,title:s.chart.label+(s.chart.unit?` (${s.chart.unit})`:""),titleFontSize:13});
    sl.addText(String(i+1),{x:12.4,y:7.0,w:0.6,h:0.3,fontFace:F,fontSize:10,color:"7A869E",align:"right"});
    sl.addText("Built with mnaprep.com",{x:0.5,y:7.0,w:4,h:0.3,fontFace:F,fontSize:9,color:"9AA5BE"})});
  await P.writeFile({fileName:(d.title||"case-deck").replace(/[^\w\- ]+/g,"").slice(0,60)+".pptx"});
  try{questEvt&&questEvt("casedeck_dl")}catch(e){}}

/* entry: a card in the Toolkit, and #casedeck / ?tool=casedeck deep links (for the landing page and videos) */
function addCard(){const k=q$("#toolkitCard .kit");if(!k||k.querySelector("[data-cd]"))return;const b=document.createElement("button");b.dataset.cd="1";
  b.innerHTML=`<b>Case comp deck</b><span>Case file in, editable PowerPoint out</span>`;b.onclick=home;k.appendChild(b)}
try{const _rw=renderWeakCard;renderWeakCard=function(){_rw.apply(this,arguments);try{addCard()}catch(e){console.error(e)}}}catch(e){console.error(e)}
try{addCard()}catch(e){}
const want=()=>location.hash==="#casedeck"||new URLSearchParams(location.search).get("tool")==="casedeck";
const open=()=>{if(want())setTimeout(home,400)};
window.addEventListener("hashchange",open);if(document.readyState==="complete")open();else window.addEventListener("load",open);
window.MA_CASEDECK={home,show,build};
})();

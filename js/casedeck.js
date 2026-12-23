/* Case comp deck builder (Pro). Paste or upload a case (PDF/text) and get a consulting-style deck:
   answer-first storyline, one point per slide, real layouts (exec summary pillars, option tables, risk tables,
   roadmaps, charts), speaker notes and judge Q&A prep. Built only from the case file; any figure not found in the
   case is flagged. Export: editable PowerPoint (.pptx), PDF (print) and a text outline.
   Free accounts: storyline preview (1 AI use) with slide bodies locked. Pro: full deck, Q&A, regenerate, exports. */
(function(){
"use strict";
const q$=s=>document.querySelector(s);
const E=t=>String(t==null?"":t).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const MAXC=24000, KEY="ma-casedecks-v2", OLD="ma-casedeck-v1", BATCH=3;
const pro=()=>{try{return isPro()}catch(e){return false}};
const signedIn=()=>!!(window.MA_AUTH&&MA_AUTH.session);
const ai=async p=>{await samplePromise;if(!SAMPLE)throw Object.assign(new Error("signin"),{code:401});return SAMPLE.json(p,{modelTier:"default"})};
const hard=e=>e&&(e.code==="limit"||e.code===401||e.code===403||e.code===429||e.message==="signin");
const tryAi=async p=>{try{return await ai(p)}catch(e){if(hard(e))throw e;await new Promise(r=>setTimeout(r,1200));return ai(p)}};

/* ---------- saved decks (last 10, on this device) ---------- */
const loadAll=()=>{try{const a=JSON.parse(localStorage.getItem(KEY)||"[]");if(Array.isArray(a))return a}catch(e){}
  try{const o=JSON.parse(localStorage.getItem(OLD)||"null");if(o&&o.slides)return [Object.assign({id:"d"+(o.at||Date.now()),theme:"navy",full:true},o)]}catch(e){}return []};
const saveDeck=d=>{d.at=Date.now();const a=loadAll().filter(x=>x.id!==d.id);a.unshift(d);try{localStorage.setItem(KEY,JSON.stringify(a.slice(0,10)))}catch(e){try{localStorage.setItem(KEY,JSON.stringify(a.slice(0,3)))}catch(_){}}};
const dropDeck=id=>{try{localStorage.setItem(KEY,JSON.stringify(loadAll().filter(x=>x.id!==id)))}catch(e){}};

/* ---------- themes (same colors in preview, PDF and PowerPoint) ---------- */
const THEMES={
  navy:{name:"Navy",dark:"13203B",accent:"2448D8",text:"34405A",muted:"7A869E",soft:"E3E9FC",warn:"7D590E"},
  forest:{name:"Forest",dark:"0F3B2E",accent:"1F8A5B",text:"2F3E39",muted:"74857E",soft:"DDF1E7",warn:"8A5A00"},
  slate:{name:"Charcoal & red",dark:"1F2328",accent:"C8102E",text:"3A3F45",muted:"80868D",soft:"F6DDE1",warn:"8A5A00"}};
const th=d=>THEMES[d.theme]||THEMES.navy;

const css=`.cd-g{display:grid;gap:10px}.cd-in{width:100%;font:inherit;border:1px solid var(--rule);border-radius:4px;padding:10px;background:var(--sheet);color:var(--ink);box-sizing:border-box}
.cd-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.cd-row label{font-size:13px;color:var(--ink-2);display:flex;gap:6px;align-items:center}.cd-meta{font-size:12.5px;color:var(--ink-2)}
.cd-slides{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;margin:14px 0}
.cd-wrap{position:relative}.cd-tools{display:flex;gap:6px;margin-top:5px}.cd-tools button{font-size:12px;padding:3px 9px}
.cd-s{aspect-ratio:16/9;border:1px solid var(--rule);border-radius:4px;background:#fff;color:#34405A;padding:4.5% 5%;overflow:hidden;position:relative;font:9.5px/1.35 Calibri,Carlito,Arial,sans-serif;container-type:inline-size;box-sizing:border-box}
.cd-s *{box-sizing:border-box}.cd-s .acc{position:absolute;left:0;top:0;right:0;height:2.2%}
.cd-s h4{font-size:4.6cqw;line-height:1.2;margin:1% 0 3%;outline:none;font-weight:700}.cd-s [contenteditable]:focus{background:#FFF7D6;outline:none}
.cd-s ul{margin:0;padding-left:4%;font-size:3.1cqw}.cd-s li{margin:0 0 1.2%}.cd-s .n{position:absolute;right:3%;bottom:2.5%;font-size:2.2cqw}.cd-s .ft{position:absolute;left:5%;bottom:2.5%;font-size:2cqw;opacity:.7}
.cd-s .as{font-style:italic}.cd-s.t{display:flex;flex-direction:column;justify-content:center;color:#fff}.cd-s.t h4{color:#fff;font-size:6.5cqw}.cd-s.t .cd-sub{font-size:3.4cqw;color:#E6EAF3;margin-top:2%;line-height:1.35}
.cd-two{display:flex;gap:4%}.cd-two>div{flex:1;min-width:0}
.cd-ans{border-radius:3px;padding:2.5% 3%;font-size:3.3cqw;font-weight:700;margin-bottom:3%}
.cd-pil{display:flex;gap:3%}.cd-pil>div{flex:1;border-top:3px solid;padding-top:2%;font-size:2.9cqw}
.cd-tb{width:100%;border-collapse:collapse;font-size:2.8cqw;table-layout:fixed}.cd-tb th{color:#fff;text-align:left!important;padding:1.2% 1.5%;font-weight:700}.cd-tb td{text-align:left!important;padding:1.2% 1.5%;border-bottom:1px solid #E1E5EC;vertical-align:top}
.cd-ph{display:flex;gap:2%}.cd-ph>div{flex:1;font-size:2.7cqw}.cd-ph b{display:block;color:#fff;padding:2% 4%;border-radius:2px;margin-bottom:3%}.cd-ph i{display:block;font-style:normal;opacity:.75;margin-bottom:2%}
.cd-bars{display:flex;align-items:flex-end;gap:4%;height:58cqw;max-height:100%;padding-top:4%}.cd-bars>div{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;font-size:2.4cqw}
.cd-bars u{display:block;width:100%;border-radius:2px 2px 0 0;min-height:2px;text-decoration:none}.cd-ch{height:44cqw;display:flex;flex-direction:column}.cd-ch .cap{font-size:2.6cqw;font-weight:700;margin-bottom:2%}
.cd-lock{position:absolute;inset:22% 0 0 0;background:linear-gradient(180deg,rgba(255,255,255,.4),#fff 45%);display:flex;align-items:center;justify-content:center;font-size:3.2cqw;font-weight:700;color:#13203B}
.cd-notes{min-height:0!important;height:58px;width:100%;font:inherit;font-size:12.5px;border:1px solid var(--rule);border-radius:4px;padding:6px 8px;margin-top:5px;background:var(--sheet);color:var(--ink);resize:vertical;box-sizing:border-box}
.cd-prog{font-size:14px;color:var(--ink-2);margin:10px 0}.cd-pbar{height:6px;background:var(--rule);border-radius:3px;overflow:hidden;margin:6px 0 12px}.cd-pbar i{display:block;height:100%;background:var(--cobalt);transition:width .4s}
.cd-qa{border:1px solid var(--rule);border-radius:4px;padding:10px 14px;margin:8px 0;background:var(--sheet)}.cd-qa b{display:block;color:var(--ink);margin-bottom:4px}.cd-qa p{margin:0;font-size:14px;color:var(--ink-2)}
.cd-list{display:grid;gap:6px;margin:8px 0}.cd-list>div{display:flex;justify-content:space-between;align-items:center;gap:10px;border:1px solid var(--rule);border-radius:4px;padding:8px 12px;background:var(--sheet)}
.cd-list b{font-size:14px;color:var(--ink)}.cd-list span{font-size:12px;color:var(--ink-2)}.cd-pro{font-size:11px;font-weight:700;background:var(--brass-soft);color:var(--brass);padding:1px 6px;border-radius:3px;margin-left:4px}`;
if(!q$("#cdCss")){const s=document.createElement("style");s.id="cdCss";s.textContent=css;document.head.appendChild(s)}

async function pdfText(buf){
  const pdfjs=await import("/vendor/pdfjs/pdf.min.mjs");pdfjs.GlobalWorkerOptions.workerSrc="/vendor/pdfjs/pdf.worker.min.mjs";
  const doc=await pdfjs.getDocument({data:buf,isEvalSupported:false}).promise;let out="";
  for(let p=1;p<=Math.min(doc.numPages,40)&&out.length<MAXC*1.5;p++){const tc=await (await doc.getPage(p)).getTextContent();out+=tc.items.map(i=>i.str).join(" ")+"\n\n"}
  return out.replace(/[ \t]+/g," ").trim()}

/* ---------- home ---------- */
function home(){
  const saved=loadAll();
  openPanel(`<div class="label">Case comp deck builder${pro()?"":'<span class="cd-pro">PRO</span>'}</div><h2>Your case file in, a winning deck out</h2>
  <p class="sub">Paste the case or upload the PDF. You get an answer-first storyline where every slide makes one point, real consulting layouts, speaker notes and the questions judges will ask. Built only from your case file. Export to PowerPoint or PDF.</p>
  ${pro()?"":`<p class="cd-meta" style="margin-top:-4px"><b>Free:</b> preview your full storyline. <b>Pro:</b> the finished deck, speaker notes, judge Q&amp;A and PowerPoint/PDF export.</p>`}
  <div class="cd-g">
   <input class="cd-in" id="cdQ" placeholder="The question you have to answer (e.g. Should the company expand into Europe?)" maxlength="300">
   <textarea class="cd-in" id="cdT" rows="8" placeholder="Paste the case text here, or upload the case PDF below"></textarea>
   <div class="cd-row"><input type="file" id="cdF" accept=".pdf,.txt,.md"><span class="cd-meta" id="cdC"></span></div>
   <div class="cd-row"><label>Slides <select class="cd-in" id="cdN" style="width:auto;padding:6px"><option>8</option><option selected>10</option><option>12</option><option>15</option></select></label>
   <label>Style <select class="cd-in" id="cdTh" style="width:auto;padding:6px">${Object.entries(THEMES).map(([k,v])=>`<option value="${k}">${v.name}</option>`).join("")}</select></label>
   <label>Team / school <input class="cd-in" id="cdW" style="width:200px;padding:6px" maxlength="80" placeholder="for the title slide"></label></div>
  </div>
  <div class="actions"><button class="btn" id="cdGo">${pro()?"Build my deck":"Preview my storyline free"}</button></div>
  <p class="cd-meta">It's AI: check every number against the case before you present. Anything not found in your case is flagged.</p><div id="cdOut"></div>
  ${saved.length?`<div class="label" style="margin-top:18px">Your decks</div><div class="cd-list">${saved.map(d=>`<div><div><b>${E(d.title)}</b><br><span>${d.slides.length} slides · ${new Date(d.at).toLocaleDateString()}${d.full?"":" · storyline only"}</span></div><div class="cd-row"><button class="ghost sm" data-open="${E(d.id)}">Open</button><button class="ghost sm" data-del="${E(d.id)}" aria-label="Delete deck">×</button></div></div>`).join("")}</div>`:""}`);
  const t=q$("#cdT"),cnt=()=>{q$("#cdC").textContent=t.value.length?`${t.value.length.toLocaleString()} characters${t.value.length>MAXC?` (first ${MAXC.toLocaleString()} used)`:""}`:""};
  t.oninput=cnt;
  q$("#cdF").onchange=async e=>{const f=e.target.files[0];if(!f)return;q$("#cdC").textContent="Reading file…";
    try{t.value=/\.pdf$/i.test(f.name)||f.type==="application/pdf"?await pdfText(await f.arrayBuffer()):(await f.text());cnt();if(!t.value.trim())q$("#cdC").textContent="No text found in that file (scanned PDF?). Paste the text instead."}
    catch(err){console.error(err);q$("#cdC").textContent="Couldn't read that file. Paste the text instead."}};
  panel.querySelectorAll("[data-open]").forEach(b=>b.onclick=()=>{const d=loadAll().find(x=>x.id===b.dataset.open);if(d)show(d)});
  panel.querySelectorAll("[data-del]").forEach(b=>b.onclick=()=>{dropDeck(b.dataset.del);home()});
  q$("#cdGo").onclick=()=>build({q:q$("#cdQ").value.trim(),text:t.value.trim().slice(0,MAXC),n:+q$("#cdN").value,who:q$("#cdW").value.trim(),theme:q$("#cdTh").value})}

const RULES=`Rules: use ONLY facts and numbers that appear in the case text. Never invent a number, company fact, quote or source. If something needs a figure the case does not give, write it as an assumption and start that line with "Assumption:". Action titles are full sentences that state the takeaway (max 14 words), never topic labels.`;
const SHAPE=`{"n":number (slide number),"b":[string] (3-4 bullets, max 15 words each),"notes":string (what the presenter says, 2-3 sentences),"chart":{"label":string,"unit":string,"items":[{"k":string,"v":number}]}|null,"table":{"head":[string],"rows":[[string]]}|null,"phases":[{"t":string,"when":string,"d":string}]|null}`;
const LAYOUT=`Layout per type: exec = "b" holds exactly 3 supporting pillars (each "Pillar: one-line proof"); options = "table" comparing 2-4 options (head like ["Option","Pros","Cons","Verdict"]); risks = "table" with head ["Risk","Impact","Mitigation"] (Impact is High/Medium/Low); roadmap = "phases" with 3-4 phases; situation/analysis/financials = bullets plus "chart" ONLY when the case gives at least 3 comparable numbers; recommendation = bullets. Keep table cells under 12 words.`;

/* ---------- build ---------- */
async function build(o){
  const out=q$("#cdOut");
  if(o.text.length<300){out.innerHTML=`<p class="note">Add the case text first (at least a few paragraphs).</p>`;return}
  if(!signedIn()){toast("Make a free account to build your deck");window.maOpenAuth&&maOpenAuth("up");return}
  const btn=q$("#cdGo");btn.disabled=true;
  const full=pro();
  const prog=(m,p)=>out.innerHTML=`<p class="cd-prog">${E(m)}</p><div class="cd-pbar"><i style="width:${Math.round(p*100)}%"></i></div>`;
  try{
    prog("Reading the case and writing the storyline…",.08);
    const sl=await tryAi(`You are a top-tier strategy consultant coaching a student team for a business case competition.
Case question: ${o.q||"(not given: infer the central question from the case)"}
CASE TEXT:
"""${o.text}"""
Write the deck storyline using the pyramid principle: answer first, then the support. ${o.n} slides total. Slide 1 is the title slide, slide 2 the executive summary, include at least one options slide, one risks slide, and end with a roadmap / next steps slide. ${RULES}
Return JSON {"title":string (deck title, max 10 words),"answer":string (the recommendation in one sentence),"slides":[{"h":string (action title),"type":"title"|"exec"|"situation"|"analysis"|"options"|"recommendation"|"financials"|"risks"|"roadmap"}]} with exactly ${o.n} slides.`);
    const slides=(sl&&Array.isArray(sl.slides)?sl.slides:[]).slice(0,o.n).map(s=>({h:String(s.h||"").slice(0,160),type:String(s.type||"analysis"),b:[],notes:""}));
    if(slides.length<4)throw new Error("short storyline");
    slides[0].type="title";
    const deck={id:"d"+Date.now(),title:String(sl.title||"Case recommendation").slice(0,120),answer:String(sl.answer||"").slice(0,300),who:o.who,q:o.q,theme:o.theme||"navy",slides,full:false,qa:null,src:o.text};
    if(!full){saveDeck(deck);try{questEvt&&questEvt("casedeck")}catch(e){}show(deck);return}
    await fillSlides(deck,deck.slides.map((s,i)=>i).filter(i=>deck.slides[i].type!=="title"),(d,n)=>prog(`Writing the slides (${d} of ${n} batches done)…`,.15+.8*d/n));
    deck.full=true;saveDeck(deck);
    try{questEvt&&questEvt("casedeck")}catch(e){}
    show(deck)
  }catch(e){console.error(e);
    out.innerHTML=`<p class="note">${e&&e.code==="limit"?E(e.message):e&&(e.code===401||e.message==="signin")?"Sign in to build your deck.":"The deck builder is busy right now. Try again in a minute."}</p>`;
    if(e&&e.code==="limit"&&!full)setTimeout(()=>upgrade("Build full case comp decks with Pro"),900)}
  finally{if(btn)btn.disabled=false}}

/* write slide bodies in parallel batches (keeps each AI call inside the server's time limit) */
async function fillSlides(deck,idx,onProg){
  const groups=[];for(let i=0;i<idx.length;i+=BATCH)groups.push(idx.slice(i,i+BATCH));
  let done=0;onProg&&onProg(0,groups.length);
  await Promise.all(groups.map(async g=>{
    const r=await tryAi(`You are building slides for a student business case competition deck titled "${deck.title}". Recommendation: ${deck.answer}
CASE TEXT:
"""${deck.src||""}"""
Write these slides (keep each action title exactly as given):
${g.map(i=>`${i+1}. [${deck.slides[i].type}] ${deck.slides[i].h}`).join("\n")}
${LAYOUT} ${RULES}
Return JSON {"slides":[${SHAPE}]}.`);
    (r&&r.slides||[]).forEach(x=>{const i=(+x.n||0)-1;if(g.includes(i))apply(deck.slides[i],x)});
    done++;onProg&&onProg(done,groups.length)}));
  flagNumbers(deck)}

function apply(s,x){
  s.b=(Array.isArray(x.b)?x.b:[]).slice(0,5).map(v=>String(v).slice(0,220));
  s.notes=String(x.notes||"").slice(0,700);
  const c=x.chart;s.chart=c&&Array.isArray(c.items)&&c.items.length>=3&&c.items.every(it=>isFinite(+it.v))?{label:String(c.label||"").slice(0,60),unit:String(c.unit||"").slice(0,20),items:c.items.slice(0,8).map(it=>({k:String(it.k).slice(0,24),v:+it.v}))}:null;
  const t=x.table;s.table=t&&Array.isArray(t.head)&&Array.isArray(t.rows)&&t.head.length>=2&&t.rows.length?{head:t.head.slice(0,4).map(v=>String(v).slice(0,40)),rows:t.rows.slice(0,5).map(r=>t.head.slice(0,4).map((_,j)=>String((r||[])[j]==null?"":r[j]).slice(0,140)))}:null;
  const p=x.phases;s.phases=Array.isArray(p)&&p.length>=2?p.slice(0,4).map(z=>({t:String(z.t||"").slice(0,50),when:String(z.when||"").slice(0,40),d:String(z.d||"").slice(0,180)})):null}

/* a figure that appears nowhere in the case is flagged instead of silently shipped */
function flagNumbers(deck){
  const norm=x=>x.replace(/,/g,"").replace(/\.$/,"");
  const nums=new Set((String(deck.src||"").match(/\d[\d,.]*/g)||[]).map(norm));
  const bad=str=>(String(str).match(/\d[\d,.]*/g)||[]).map(norm).filter(x=>x.length>1&&!nums.has(x)).length>0;
  const fix=v=>/^(Assumption|Check):/i.test(v)||!bad(v)?v:"Check: "+v;
  deck.slides.forEach(s=>{s.b=(s.b||[]).map(fix);
    if(s.table)s.table.rows=s.table.rows.map(r=>r.map(c=>bad(c)&&!/^(Assumption|Check):/i.test(c)?"Check: "+c:c));
    if(s.phases)s.phases.forEach(p=>{p.d=fix(p.d)});
    if(s.chart&&s.chart.items.some(it=>!nums.has(norm(String(it.v)))))s.chart.check=true})}

/* ---------- preview ---------- */
const warn=v=>/^(Assumption|Check):/i.test(v);
function bodyHTML(d,s,i){const T=th(d),c="#"+T.accent,dk="#"+T.dark,w="#"+T.warn;
  const li=(arr,p)=>`<ul>${arr.map((b,j)=>`<li contenteditable data-p="${i}.${p}.${j}"${warn(b)?` class="as" style="color:${w}"`:""}>${E(b)}</li>`).join("")}</ul>`;
  const chart=s.chart?`<div class="cd-ch"><div class="cap" style="color:${dk}">${E(s.chart.label)}${s.chart.unit?` (${E(s.chart.unit)})`:""}${s.chart.check?` <span style="color:${w}">· Check figures</span>`:""}</div><div class="cd-bars">${(()=>{const mx=Math.max(...s.chart.items.map(x=>Math.abs(x.v)))||1;return s.chart.items.map(x=>`<div><span>${E(x.v)}</span><u style="height:${Math.max(3,Math.abs(x.v)/mx*85)}%;background:${c}"></u><span>${E(x.k)}</span></div>`).join("")})()}</div></div>`:"";
  if(s.type==="exec")return `<div class="cd-ans" style="background:#${T.soft};color:${dk}">${E(d.answer)}</div><div class="cd-pil">${(s.b.length?s.b:["",""]).slice(0,3).map((b,j)=>`<div style="border-color:${c}" contenteditable data-p="${i}.b.${j}"${warn(b)?` class="as"`:""}>${E(b)}</div>`).join("")}</div>`;
  if(s.table)return `<table class="cd-tb"><tr>${s.table.head.map(h=>`<th style="background:${dk}">${E(h)}</th>`).join("")}</tr>${s.table.rows.map((r,ri)=>`<tr>${r.map((v,ci)=>`<td contenteditable data-p="${i}.t.${ri}.${ci}"${warn(v)?` style="color:${w};font-style:italic"`:""}>${E(v)}</td>`).join("")}</tr>`).join("")}</table>${s.b.length&&s.table.rows.length<4?`<div style="margin-top:3%">${li(s.b.slice(0,2),"b")}</div>`:""}`;
  if(s.phases)return `<div class="cd-ph">${s.phases.map((p,j)=>`<div><b style="background:${j===0?dk:c}" contenteditable data-p="${i}.ph.${j}.t">${E(p.t)}</b><i contenteditable data-p="${i}.ph.${j}.when">${E(p.when)}</i><span contenteditable data-p="${i}.ph.${j}.d"${warn(p.d)?` style="color:${w};font-style:italic"`:""}>${E(p.d)}</span></div>`).join("")}</div>`;
  if(chart)return `<div class="cd-two"><div>${li(s.b,"b")}</div><div>${chart}</div></div>`;
  return li(s.b,"b")}
function slideHTML(d,s,i,locked){const T=th(d);
  if(s.type==="title"||i===0)return `<div class="cd-s t" style="background:#${T.dark}"><h4 contenteditable data-p="title">${E(d.title)}</h4><div class="cd-sub">${E(d.answer)}</div>${d.who?`<div class="cd-sub" style="margin-top:8%">${E(d.who)}</div>`:""}</div>`;
  return `<div class="cd-s"><div class="acc" style="background:#${T.accent}"></div><h4 style="color:#${T.dark}" contenteditable data-p="${i}.h">${E(s.h)}</h4>${locked?`<ul><li>Supporting proof from your case</li><li>Chart, table or roadmap for this point</li><li>Speaker notes</li></ul><div class="cd-lock">🔒 Full slide with Pro</div>`:bodyHTML(d,s,i)}<span class="ft" style="color:#${T.muted}">${E(d.who||"")}</span><span class="n" style="color:#${T.muted}">${i+1}</span></div>`}

function show(d){
  const full=d.full&&pro(), locked=!d.full;
  openPanel(`<div class="label">Case comp deck</div><h2>${E(d.title)}</h2><p class="sub">${E(d.answer)}</p>
  ${locked?`<div class="cd-qa" style="border-left:3px solid var(--brass)"><b>Your storyline is ready. Unlock the full deck with Pro.</b><p>Pro writes every slide from your case (charts, option and risk tables, a roadmap), adds speaker notes and the questions judges will ask, and exports to PowerPoint and PDF.</p><div class="actions" style="margin:8px 0 0"><button class="btn" id="cdUp">${pro()?"Build the full deck":"Unlock with Pro"}</button></div></div>`
  :`<p class="cd-meta">Click any title, bullet or table cell to edit it. Italic lines marked "Assumption" or "Check" use a figure not found in your case: verify or replace them before you present.</p>`}
  <div class="cd-row" style="margin:10px 0"><label>Style <select class="cd-in" id="cdTh2" style="width:auto;padding:5px">${Object.entries(THEMES).map(([k,v])=>`<option value="${k}"${k===d.theme?" selected":""}>${v.name}</option>`).join("")}</select></label></div>
  <div class="cd-slides">${d.slides.map((s,i)=>`<div class="cd-wrap">${slideHTML(d,s,i,locked)}${!locked&&i>0?`<textarea class="cd-notes" rows="2" data-notes="${i}" placeholder="Speaker notes">${E(s.notes||"")}</textarea><div class="cd-tools"><button class="ghost sm" data-re="${i}">↻ Rewrite slide</button></div>`:""}</div>`).join("")}</div>
  ${d.qa&&d.qa.length?`<div class="label">Judge Q&amp;A prep</div>${d.qa.map(x=>`<div class="cd-qa"><b>${E(x.q)}</b><p>${E(x.a)}</p></div>`).join("")}`:""}
  <div class="actions" style="flex-wrap:wrap">${locked?"":`<button class="btn" id="cdDl">Download PowerPoint</button><button class="ghost" id="cdPdf">Download PDF</button><button class="ghost" id="cdTxt">Copy outline</button>${d.qa&&d.qa.length?"":`<button class="ghost" id="cdQa">Prep judge Q&amp;A</button>`}`}<button class="ghost" id="cdNew">New deck</button></div><div id="cdMsg"></div>`);
  panel.classList.add("wide");
  const persist=()=>saveDeck(d);
  q$("#cdTh2").onchange=e=>{d.theme=e.target.value;persist();show(d)};
  panel.querySelectorAll("[data-p]").forEach(el=>el.oninput=()=>{const v=el.textContent.trim(),p=el.dataset.p.split(".");
    if(p[0]==="title")d.title=v;else{const s=d.slides[+p[0]];if(!s)return;
      if(p[1]==="h")s.h=v;else if(p[1]==="b")s.b[+p[2]]=v;else if(p[1]==="t"&&s.table)s.table.rows[+p[2]][+p[3]]=v;else if(p[1]==="ph"&&s.phases)s.phases[+p[2]][p[3]]=v}
    persist()});
  panel.querySelectorAll("[data-notes]").forEach(el=>el.oninput=()=>{d.slides[+el.dataset.notes].notes=el.value;persist()});
  const msg=m=>{const el=q$("#cdMsg");if(el)el.innerHTML=m?`<p class="note">${E(m)}</p>`:""};
  if(locked){q$("#cdUp").onclick=async()=>{if(!pro()){upgrade("Build full case comp decks with Pro");return}
      if(!d.src){msg("This deck was made before full builds were saved. Start a new deck with the same case.");return}
      const b=q$("#cdUp");b.disabled=true;
      try{await fillSlides(d,d.slides.map((s,i)=>i).filter(i=>i>0),(x,n)=>{b.textContent=`Writing slides… ${x}/${n}`});d.full=true;persist();show(d)}
      catch(e){console.error(e);b.disabled=false;b.textContent="Build the full deck";msg(e&&e.code==="limit"?e.message:"The deck builder is busy right now. Try again in a minute.")}};}
  else{
    const gate=()=>{if(pro())return true;upgrade("Export and edit case decks with Pro");return false};
    q$("#cdDl").onclick=async()=>{if(!gate())return;const b=q$("#cdDl");b.disabled=true;try{await pptx(d)}catch(e){console.error(e);toast("Download failed. Try again.")}b.disabled=false};
    q$("#cdPdf").onclick=()=>{if(gate())printPdf(d)};
    q$("#cdTxt").onclick=async()=>{if(!gate())return;try{await navigator.clipboard.writeText(outline(d));toast("Outline copied")}catch(e){toast("Couldn't copy. Try again.")}};
    const qa=q$("#cdQa");if(qa)qa.onclick=async()=>{if(!gate())return;qa.disabled=true;qa.textContent="Thinking like a judge…";
      try{const r=await tryAi(`You are a demanding judge at a business case competition (a partner at a strategy consulting firm). The team recommends: ${d.answer}
Their storyline: ${d.slides.slice(1).map((s,i)=>`${i+2}. ${s.h}`).join(" | ")}
CASE TEXT:
"""${String(d.src||"").slice(0,16000)}"""
Write the 6 toughest questions you would ask in Q&A, each with a strong 2-3 sentence answer the team can give, using only facts from the case. ${RULES}
Return JSON {"qa":[{"q":string,"a":string}]}.`);
        d.qa=(r&&r.qa||[]).slice(0,8).map(x=>({q:String(x.q||"").slice(0,240),a:String(x.a||"").slice(0,600)})).filter(x=>x.q);persist();show(d)}
      catch(e){console.error(e);qa.disabled=false;qa.textContent="Prep judge Q&A";msg(e&&e.code==="limit"?e.message:"Q&A prep is busy right now. Try again in a minute.")}};
    panel.querySelectorAll("[data-re]").forEach(b=>b.onclick=async()=>{if(!gate())return;const i=+b.dataset.re;b.disabled=true;b.textContent="Rewriting…";
      try{await fillSlides(d,[i]);persist();show(d)}catch(e){console.error(e);b.disabled=false;b.textContent="↻ Rewrite slide";msg(e&&e.code==="limit"?e.message:"Couldn't rewrite that slide. Try again.")}});
  }
  q$("#cdNew").onclick=home}

/* ---------- exports ---------- */
function outline(d){const L=[`# ${d.title}`,d.answer?`Recommendation: ${d.answer}`:"",""];
  d.slides.forEach((s,i)=>{if(i===0)return;L.push(`## ${i+1}. ${s.h}`);
    (s.type==="exec"||!s.table)&&s.b.forEach(b=>L.push(`- ${b}`));
    if(s.table){L.push("| "+s.table.head.join(" | ")+" |","|"+s.table.head.map(()=>" --- |").join(""));s.table.rows.forEach(r=>L.push("| "+r.join(" | ")+" |"))}
    if(s.phases)s.phases.forEach(p=>L.push(`- ${p.t} (${p.when}): ${p.d}`));
    if(s.chart)L.push(`- Chart: ${s.chart.label}${s.chart.unit?` (${s.chart.unit})`:""}: ${s.chart.items.map(x=>`${x.k} ${x.v}`).join(", ")}`);
    if(s.notes)L.push(`> Notes: ${s.notes}`);L.push("")});
  if(d.qa&&d.qa.length){L.push("## Judge Q&A");d.qa.forEach(x=>L.push(`**Q:** ${x.q}`,`**A:** ${x.a}`,""))}
  return L.filter((x,i,a)=>!(x===""&&a[i-1]==="")).join("\n")}

function printPdf(d){
  const html=`<!doctype html><html><head><meta charset="utf-8"><title>${E(d.title)}</title><style>${css}
@page{size:13.333in 7.5in;margin:0}html,body{margin:0;background:#fff}.cd-s{width:13.333in;height:7.5in;aspect-ratio:auto;border:0;border-radius:0;page-break-after:always;break-after:page;font-size:13pt}
.cd-s:last-child{page-break-after:auto}[contenteditable]{outline:none}</style></head><body>${d.slides.map((s,i)=>slideHTML(d,s,i,false)).join("")}${d.qa&&d.qa.length?`<div class="cd-s"><div class="acc" style="background:#${th(d).accent}"></div><h4 style="color:#${th(d).dark}">Appendix: judge Q&amp;A</h4><ul>${d.qa.map(x=>`<li><b>${E(x.q)}</b> ${E(x.a)}</li>`).join("")}</ul></div>`:""}</body></html>`;
  const f=document.createElement("iframe");f.setAttribute("aria-hidden","true");f.style.cssText="position:fixed;right:0;bottom:0;width:0;height:0;border:0";f.srcdoc=html.replace(/ contenteditable/g,"");
  f.onload=()=>{setTimeout(()=>{try{f.contentWindow.focus();f.contentWindow.print()}catch(e){console.error(e);toast("Use Download PowerPoint instead.")}setTimeout(()=>f.remove(),60000)},300)};
  document.body.appendChild(f);toast('Choose "Save as PDF" in the print window');try{questEvt&&questEvt("casedeck_pdf")}catch(e){}}

function loadLib(){return window.PptxGenJS?Promise.resolve():new Promise((ok,no)=>{const s=document.createElement("script");s.src="/vendor/pptxgen.bundle.js";s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
async function pptx(d){
  await loadLib();const P=new PptxGenJS();P.layout="LAYOUT_WIDE";P.title=d.title;P.company=d.who||"";
  const T=th(d),F="Calibri",W=13.333;
  const txt=(v,o)=>({text:v,options:Object.assign({color:warn(v)?T.warn:T.text,italic:warn(v)},o||{})});
  const foot=(sl,i)=>{sl.addText(String(i+1),{x:W-1.1,y:7.0,w:0.6,h:0.3,fontFace:F,fontSize:10,color:T.muted,align:"right"});if(d.who)sl.addText(d.who,{x:0.5,y:7.0,w:6,h:0.3,fontFace:F,fontSize:9,color:T.muted})};
  const head=(sl,s)=>{sl.addShape(P.ShapeType.rect,{x:0,y:0,w:W,h:0.12,fill:{color:T.accent},line:{color:T.accent}});
    sl.addText(s.h,{x:0.5,y:0.3,w:W-1,h:1.05,fontFace:F,fontSize:24,bold:true,color:T.dark,valign:"top",fit:"shrink"})};
  const fs=(arr,w)=>{const n=arr.join(" ").length*(12.3/w);return n>900?13:n>650?14:n>450?16:18};
  const bullets=(sl,arr,x,y,w,h)=>{if(arr.length)sl.addText(arr.map(b=>txt(b,{bullet:true})),{x,y,w,h,fontFace:F,fontSize:fs(arr,w),valign:"top",paraSpaceAfter:10})};
  d.slides.forEach((s,i)=>{const sl=P.addSlide();if(s.notes)sl.addNotes(s.notes);
    if(i===0||s.type==="title"){sl.background={color:T.dark};
      sl.addText(d.title,{x:0.7,y:2.0,w:W-1.4,h:1.3,fontFace:F,fontSize:38,bold:true,color:"FFFFFF",fit:"shrink"});
      if(d.answer)sl.addText(d.answer,{x:0.7,y:3.4,w:W-1.4,h:1.1,fontFace:F,fontSize:18,color:"E6EAF3",fit:"shrink"});
      if(d.who)sl.addText(d.who,{x:0.7,y:6.3,w:W-1.4,h:0.5,fontFace:F,fontSize:14,color:"C9D3EA"});return}
    head(sl,s);
    if(s.type==="exec"){
      sl.addShape(P.ShapeType.rect,{x:0.5,y:1.5,w:W-1,h:1.0,fill:{color:T.soft},line:{color:T.soft}});
      sl.addText(d.answer,{x:0.7,y:1.5,w:W-1.4,h:1.0,fontFace:F,fontSize:18,bold:true,color:T.dark,valign:"middle",fit:"shrink"});
      const pil=s.b.slice(0,3),pw=(W-1-0.5*(pil.length-1))/Math.max(1,pil.length);
      pil.forEach((b,j)=>{const x=0.5+j*(pw+0.5);sl.addShape(P.ShapeType.rect,{x,y:2.9,w:pw,h:0.08,fill:{color:T.accent},line:{color:T.accent}});
        const m=String(b).match(/^([^:]{2,40}):\s*(.*)$/);
        sl.addText(m&&!warn(b)?[{text:m[1],options:{bold:true,color:T.dark,breakLine:true}},txt(m[2])]:[txt(b)],{x,y:3.05,w:pw,h:3.3,fontFace:F,fontSize:String(b).length>110?15:17,valign:"top"})});
    }else if(s.table){
      const rows=[s.table.head.map(h=>({text:h,options:{bold:true,color:"FFFFFF",fill:{color:T.dark}}}))].concat(s.table.rows.map(r=>r.map(c=>({text:c,options:{color:warn(c)?T.warn:T.text,italic:warn(c)}}))));
      const nc=s.table.head.length,cw=nc===3&&/impact/i.test(s.table.head[1])?[4.2,1.6,W-1-5.8]:null,cells=s.table.rows.flat().join(" ").length;
      sl.addTable(rows,Object.assign({x:0.5,y:1.55,w:W-1,fontFace:F,fontSize:cells>700?12:cells>400?13:15,border:{type:"solid",pt:0.75,color:"D3D9E4"},valign:"top",autoPage:false,margin:0.1},cw?{colW:cw}:{}));
    }else if(s.phases){
      const n=s.phases.length,pw=(W-1-0.3*(n-1))/n;
      s.phases.forEach((p,j)=>{const x=0.5+j*(pw+0.3),col=j===0?T.dark:T.accent;
        sl.addShape(P.ShapeType.chevron||P.ShapeType.rect,{x,y:1.6,w:pw,h:0.7,fill:{color:col},line:{color:col}});
        sl.addText(p.t,{x:x+0.25,y:1.6,w:pw-0.5,h:0.7,fontFace:F,fontSize:14,bold:true,color:"FFFFFF",valign:"middle",fit:"shrink"});
        sl.addText([{text:p.when,options:{bold:true,color:T.muted,breakLine:true}},txt(p.d)],{x,y:2.5,w:pw,h:3.8,fontFace:F,fontSize:15,valign:"top"})});
    }else if(s.chart){
      bullets(sl,s.b,0.5,1.6,6.3,4.9);
      sl.addChart(P.ChartType.bar,[{name:s.chart.label||"Value",labels:s.chart.items.map(x=>x.k),values:s.chart.items.map(x=>x.v)}],{x:7.2,y:1.55,w:5.6,h:4.9,barDir:"col",chartColors:[T.accent],showValue:true,dataLabelFontSize:11,dataLabelFormatCode:"General",catAxisLabelFontSize:11,valAxisHidden:true,valGridLine:{style:"none"},showTitle:!!s.chart.label,title:s.chart.label+(s.chart.unit?` (${s.chart.unit})`:"")+(s.chart.check?" · check figures":""),titleFontSize:13,titleColor:T.dark});
    }else bullets(sl,s.b,0.5,1.6,W-1,4.9);
    foot(sl,i)});
  if(d.qa&&d.qa.length){const sl=P.addSlide();head(sl,{h:"Appendix: questions we expect from the judges"});
    sl.addText(d.qa.flatMap(x=>[{text:x.q,options:{bold:true,color:T.dark,breakLine:true}},{text:x.a,options:{color:T.text,breakLine:true,paraSpaceAfter:8}}]),{x:0.5,y:1.45,w:W-1,h:5.4,fontFace:F,fontSize:d.qa.map(x=>x.q+x.a).join(" ").length>1600?11:13,valign:"top"});foot(sl,d.slides.length)}
  await P.writeFile({fileName:(d.title||"case-deck").replace(/[^\w\- ]+/g,"").trim().slice(0,60)+".pptx"});
  try{questEvt&&questEvt("casedeck_dl")}catch(e){}}

/* ---------- entry: Toolkit card + #casedeck / ?tool=casedeck deep links ---------- */
function addCard(){const k=q$("#toolkitCard .kit");if(!k||k.querySelector("[data-cd]"))return;const b=document.createElement("button");b.dataset.cd="1";
  b.innerHTML=`<b>Case comp deck ${pro()?"":"<i>Pro</i>"}</b><span>Case file in, PowerPoint out</span>`;b.onclick=home;k.appendChild(b)}
try{const _rw=renderWeakCard;renderWeakCard=function(){_rw.apply(this,arguments);try{addCard()}catch(e){console.error(e)}}}catch(e){console.error(e)}
try{addCard()}catch(e){}
const want=()=>location.hash==="#casedeck"||new URLSearchParams(location.search).get("tool")==="casedeck";
const open=()=>{if(want())setTimeout(home,400)};
window.addEventListener("hashchange",open);if(document.readyState==="complete")open();else window.addEventListener("load",open);
window.MA_CASEDECK={home,show,build,pptx,outline,printPdf};
})();

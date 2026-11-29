/* Pro + Max study guides: one cumulative guide per track, built live from TRACKS
   (so it always matches the curriculum). Free users see the button and get sent to the Pro page. */
(function(){
  const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
  const live=()=>{try{return TRACKS}catch(e){return []}};
  const paid=()=>{try{return !!isPro()}catch(e){return false}};
  const L="ABCD";

  function levelHTML(tr,lv,i){
    const brief=(lv.brief||[]).map(b=>`<li>${b}</li>`).join("");
    const ex=lv.ex?`<h4>Worked example</h4><pre>${esc(lv.ex)}</pre>`:"";
    const qs=(lv.q||[]).map((q,k)=>{
      const opts=(q[1]||[]).map((o,j)=>`<li class="${j===q[2]?"right":""}"><span>${L[j]||j+1}.</span> ${esc(o)}${j===q[2]?" <em>✓</em>":""}</li>`).join("");
      return `<div class="q"><p><b>Q${k+1}.</b> ${esc(q[0])}</p><ul class="opts">${opts}</ul><p class="why"><b>Why:</b> ${esc(q[3]||"")}</p></div>`;
    }).join("");
    return `<section class="lvl"><h3><span class="num">Level ${i+1}</span> ${esc(lv.n)}</h3>${lv.sub?`<p class="sub">${esc(lv.sub)}</p>`:""}
      <h4>Key ideas</h4><ul class="brief">${brief}</ul>${ex}<h4>Practice questions (${(lv.q||[]).length})</h4>${qs}</section>`;
  }

  function trackHTML(tr){
    const toc=tr.levels.map((lv,i)=>`<li>Level ${i+1}: ${esc(lv.n)}</li>`).join("");
    const nq=tr.levels.reduce((n,l)=>n+(l.q||[]).length,0);
    return `<article class="trk"><header><p class="kick">${esc(tr.tag||"")}</p><h2>${esc(tr.name)}</h2><p>${esc(tr.desc||"")}</p>
      <p class="meta">${tr.levels.length} levels · ${nq} practice questions with explanations</p><ol class="toc">${toc}</ol></header>
      ${tr.levels.map((lv,i)=>levelHTML(tr,lv,i)).join("")}</article>`;
  }

  const CSS=`body{font:15px/1.55 Georgia,serif;color:#16213a;max-width:820px;margin:0 auto;padding:28px 22px}
  h1{font-size:30px;margin:0 0 4px}h2{font-size:26px;margin:0 0 6px}h3{font-size:19px;margin:30px 0 4px;border-top:2px solid #16213a;padding-top:14px}h4{font:700 12px/1 system-ui;letter-spacing:.08em;text-transform:uppercase;color:#2448d8;margin:18px 0 8px}
  .kick,.meta,.sub{color:#5b6579}.kick{font:700 12px system-ui;text-transform:uppercase;letter-spacing:.1em;margin:0}.num{font:700 12px system-ui;color:#2448d8;margin-right:6px}
  pre{background:#f3f5fa;padding:12px 14px;border-radius:6px;overflow:auto;font:13px/1.5 ui-monospace,monospace;white-space:pre-wrap}
  .q{margin:12px 0;padding:10px 12px;border:1px solid #dde2ee;border-radius:6px;break-inside:avoid}.q p{margin:0 0 6px}.opts{list-style:none;padding:0;margin:0 0 6px}.opts li{padding:2px 0}.opts span{display:inline-block;width:20px;color:#5b6579}
  .right{font-weight:700;color:#0d7a45}.why{color:#3c4660;font-size:14px}.toc{columns:2;color:#3c4660}.brief li{margin:5px 0}.bar{position:sticky;top:0;background:#fff;padding:10px 0;border-bottom:1px solid #dde2ee;display:flex;gap:10px;align-items:center;justify-content:space-between;font:14px system-ui}
  .bar button{font:600 14px system-ui;padding:8px 14px;border:0;border-radius:6px;background:#2448d8;color:#fff;cursor:pointer}.trk{break-after:page;margin-bottom:40px}.foot{color:#5b6579;font:12px system-ui;margin-top:30px}
  @media print{.bar{display:none}body{padding:0}}`;

  function open(ids,title){
    if(!paid()){try{toast("Study guides are a Pro and Max perk")}catch(e){}try{showTab("pro")}catch(e){}return}
    const tr=live().filter(t=>ids.includes(t.id)&&t.levels&&t.levels.length);
    if(!tr.length)return;
    const html=`<!doctype html><html><head><meta charset="utf-8"><title>${esc(title)} · M&A Prep</title><style>${CSS}</style></head><body>
      <div class="bar"><span>${esc(title)} · M&amp;A Prep</span><button onclick="window.print()">Save as PDF / Print</button></div>
      <h1>${esc(title)}</h1><p class="meta">Generated ${new Date().toLocaleDateString()} from the live M&A Prep curriculum. For Pro and Max members.</p>
      ${tr.map(trackHTML).join("")}<p class="foot">mnaprep.com · personal study use only. Practice questions are for learning and are not investment advice.</p></body></html>`;
    const w=window.open("","_blank");
    if(!w){try{toast("Allow pop-ups for mnaprep.com to open your guide")}catch(e){}return}
    w.document.open();w.document.write(html);w.document.close();
    try{questEvt&&questEvt("guide")}catch(e){}
  }
  window.maGuide=open;

  function bar(scope){
    const ok=paid();
    return `<div class="sguide" style="display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap;border:1px solid var(--brass,#b08a3e);border-radius:4px;padding:14px 18px;margin:16px 0">
      <div><b>${scope}</b><div style="font-size:13px;color:var(--ink-2,#5b6579)">Every level, key idea, worked example and practice question in one printable guide.</div></div>
      <button class="ghost outline" data-guide="${scope==="Complete study guide: every track"?"all":"track"}">${ok?"Open guide":"Unlock with Pro"}</button></div>`;
  }

  // track page
  const rt=window.renderTrackPage;
  if(typeof rt==="function")window.renderTrackPage=function(){
    const r=rt.apply(this,arguments);
    try{const el=document.getElementById("trackPage"),tr=live().find(t=>t.id===curTrack);
      if(el&&tr&&!el.querySelector(".sguide")){
        el.insertAdjacentHTML("beforeend",bar(tr.name+" study guide"));
        el.querySelector(".sguide button").onclick=()=>open([tr.id],tr.name+" Study Guide");}
    }catch(e){}
    return r;
  };
  // Pro page
  const rp=window.renderPro;
  if(typeof rp==="function")window.renderPro=function(){
    const r=rp.apply(this,arguments);
    try{const el=document.getElementById("proPage");
      if(el&&!el.querySelector(".sguide")){
        el.insertAdjacentHTML("beforeend",bar("Complete study guide: every track"));
        el.querySelector(".sguide button").onclick=()=>open(live().map(t=>t.id),"Complete M&A Prep Study Guide");}
    }catch(e){}
    return r;
  };
})();

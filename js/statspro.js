/* Owner stats page, advanced layer (Dec 18, 2026). Draws into #msPulse and #msPro after js/admin.js renders.
   Everything here is computed from the visit rows the page already loads: nothing is estimated from outside data.
   Pulse: plain-English alerts (traffic spikes/drops, new sources, error and speed regressions), today's pace and month projection.
   Pro: engagement + bounce, Core Web Vitals at p75 (Google's thresholds), browser / OS / screen / language,
   traffic quality per source, raw referrer domains, weekly retention cohorts. Auto-refresh every 60s (toggle, remembered). */
(function(){
  const LS={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}}};
  const css=document.createElement("style");css.textContent=`
.sp-al{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px}
.sp-a{display:flex;gap:10px;align-items:flex-start;border:1px solid var(--rule);border-left:3px solid var(--cobalt);border-radius:8px;padding:10px 12px;background:var(--paper);font-size:13px;line-height:1.45}
.sp-a.up{border-left-color:var(--good)}.sp-a.dn{border-left-color:var(--bad)}.sp-a.ok{border-left-color:var(--good);opacity:.85}
.sp-a i{font-style:normal;font-size:17px;flex:none}.sp-a b{color:var(--ink)}
.sp-bar{display:flex;height:10px;border-radius:5px;overflow:hidden;background:var(--rule);min-width:90px}.sp-bar i{display:block;height:100%}
.sp-g{background:#1e8e3e}.sp-n{background:#e0a800}.sp-p{background:#c62828}
.sp-pill{display:inline-block;font:600 11px var(--mono);padding:2px 7px;border-radius:99px;color:#fff}
.sp-coh td{text-align:center;font-family:var(--mono);font-size:12px;padding:6px 4px}.sp-coh td:first-child{text-align:left;font-family:inherit}
.sp-coh td.c{color:var(--ink)}.sp-coh td.c span{display:block;border-radius:4px;padding:4px 0}
.sp-sw{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--ink-2);cursor:pointer}
.sp-q{display:flex;align-items:center;gap:6px}.sp-q i{display:block;height:8px;border-radius:4px;background:var(--cobalt);max-width:70px}
.sp-th{all:unset;cursor:pointer}
#msPulse>.ms-sec,#msPro>.ms-sec,#msPro>.ms-grid2>.ms-sec{background:var(--paper);border:1px solid var(--rule);border-radius:6px;padding:16px 18px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 18px -12px rgba(0,0,0,.18)}
#msPro>.ms-grid2{margin-top:22px}#msPro>.ms-grid2>.ms-sec{margin-top:0}`;document.head.appendChild(css);

  const med=a=>{a=a.filter(x=>x!=null&&!isNaN(x)).sort((x,y)=>x-y);return a.length?a[a.length>>1]:null};
  const pq=(a,q)=>{a=a.filter(x=>x!=null&&!isNaN(x)&&x>=0).sort((x,y)=>x-y);return a.length?a[Math.max(0,Math.ceil(q*a.length)-1)]:null};
  const mean=a=>a.length?a.reduce((s,x)=>s+x,0)/a.length:0;
  const sd=a=>{if(a.length<2)return 0;const m=mean(a);return Math.sqrt(a.reduce((s,x)=>s+(x-m)*(x-m),0)/(a.length-1))};
  const secOf=v=>{let s=0;if(v.time&&typeof v.time==="object")for(const x of Object.values(v.time))s+=+x||0;return s};
  const engaged=v=>!!(v.acct||(v.ev&&Object.keys(v.ev).length)||secOf(v)>0||v.last);
  const signed=v=>!!(v.ev&&v.ev.signup);
  const fm=x=>x>=3600?(x/3600).toFixed(1)+" hr":x>=60?Math.round(x/60)+" min":Math.round(x)+" sec";
  const n0=x=>Math.round(x).toLocaleString();

  /* ---------- user agent ---------- */
  const browser=ua=>{if(!ua)return"";if(/musical_ly|BytedanceWebview|TikTok/i.test(ua))return"TikTok app";if(/Instagram/i.test(ua))return"Instagram app";if(/FBAN|FBAV|FB_IAB/i.test(ua))return"Facebook app";
    if(/Snapchat/i.test(ua))return"Snapchat app";if(/LinkedInApp/i.test(ua))return"LinkedIn app";if(/Edg\//.test(ua))return"Edge";if(/OPR\/|Opera/.test(ua))return"Opera";if(/SamsungBrowser/.test(ua))return"Samsung Internet";
    if(/FxiOS|Firefox\//.test(ua))return"Firefox";if(/CriOS|Chrome\//.test(ua))return"Chrome";if(/Safari\//.test(ua))return"Safari";return"Other"};
  const osOf=ua=>{if(!ua)return"";if(/iPhone|iPod/.test(ua))return"iPhone (iOS)";if(/iPad/.test(ua))return"iPad";if(/Android/.test(ua))return"Android";if(/CrOS/.test(ua))return"ChromeOS";
    if(/Windows/.test(ua))return"Windows";if(/Mac OS X|Macintosh/.test(ua))return"Mac";if(/Linux/.test(ua))return"Linux";return"Other"};
  const screen=w=>!w?"":w<400?"Small phone (<400px)":w<768?"Phone (400–767px)":w<1024?"Tablet (768–1023px)":w<1440?"Laptop (1024–1439px)":"Big screen (1440px+)";
  let LN=null;try{LN=new Intl.DisplayNames(["en"],{type:"language"})}catch(e){}
  const langOf=l=>{if(!l)return"";const b=String(l).split("-")[0];try{return LN?LN.of(b):b}catch(e){return b}};

  /* ---------- Core Web Vitals (Google thresholds; CLS stored x1000) ---------- */
  const CWV=[
    {k:"lcp",n:"Largest paint (LCP)",g:2500,p:4000,get:v=>v.perf&&v.perf.lcp,f:x=>(x/1000).toFixed(2)+"s",core:1},
    {k:"inp",n:"Interaction delay (INP)",g:200,p:500,get:v=>v.vit&&v.vit.inp,f:x=>Math.round(x)+"ms",core:1},
    {k:"cls",n:"Layout shift (CLS)",g:100,p:250,get:v=>v.vit&&v.vit.cls,f:x=>(x/1000).toFixed(3),core:1},
    {k:"fcp",n:"First paint (FCP)",g:1800,p:3000,get:v=>v.vit&&v.vit.fcp,f:x=>(x/1000).toFixed(2)+"s"},
    {k:"ttfb",n:"Server response (TTFB)",g:800,p:1800,get:v=>v.perf&&v.perf.ttfb,f:x=>Math.round(x)+"ms"}];
  const grade=(m,x)=>x==null?null:x<=m.g?"g":x<=m.p?"n":"p";
  const pill=(m,x)=>{const g=grade(m,x);return g?`<span class="sp-pill sp-${g}">${m.f(x)}</span>`:`<span class="note">no data</span>`};

  let LAST=null,timer=null,lastLoad=0;
  document.addEventListener("ma-stats-drawn",e=>{LAST=e.detail;lastLoad=(LAST.C&&LAST.C.at)||Date.now();try{pulse(LAST)}catch(x){console.error(x)}try{pro(LAST)}catch(x){console.error(x)}});

  /* ================= PULSE ================= */
  function pulse(D){const el=document.getElementById("msPulse");if(!el)return;const {V,h}=D,{esc,dayStr,etHour,srcName}=h;
    const today=dayStr(new Date()),dS=i=>dayStr(new Date(Date.now()-i*864e5));
    const byDay={};V.forEach(v=>{(byDay[v.d]=byDay[v.d]||new Set()).add(v.vid)});const pp=d=>(byDay[d]?byDay[d].size:0);
    const hist=[];for(let i=1;i<=28;i++)hist.push(pp(dS(i)));const histDays=new Set(Array.from({length:28},(_,i)=>dS(i+1)));
    /* share of a normal day's visitors that have arrived by this time of day (ET), from the last 28 days */
    const hrs=Array(24).fill(0);V.forEach(v=>{if(histDays.has(v.d)&&v.t){const x=etHour(v.t);if(x>=0)hrs[x]++}});const hT=hrs.reduce((a,b)=>a+b,0);
    let nh=0,nm=0;try{const [a,b]=new Date().toLocaleString("en-US",{timeZone:"America/New_York",hour:"numeric",minute:"numeric",hour12:false}).split(":");nh=(+a)%24;nm=+b||0}catch(e){}
    let cum=0;for(let i=0;i<nh;i++)cum+=hrs[i];cum+=hrs[nh]*(nm/60);const share=hT?cum/hT:0;
    const sofar=pp(today),proj=share>=.08&&hT>=50?Math.round(sofar/share):null;
    const typ=med(hist)||0,mu=mean(hist),sg=sd(hist);
    const wd=new Date(today+"T12:00:00").getDay(),same=hist.filter((_,i)=>new Date(dS(i+1)+"T12:00:00").getDay()===wd),sameAvg=same.length?Math.round(mean(same)):null;
    /* month projection: days so far + today's pace + recent daily average for the days left */
    const mPre=today.slice(0,8);let mtd=0;for(const d in byDay)if(d.startsWith(mPre)&&d<today)mtd+=byDay[d].size;
    const dim=new Date(+today.slice(0,4),+today.slice(5,7),0).getDate(),left=dim-(+today.slice(8,10));
    const avg7=mean(hist.slice(0,7)),mProj=Math.round(mtd+(proj!=null?proj:Math.max(sofar,avg7))+avg7*left);

    const A=[],add=(t,i,x)=>A.push(`<div class="sp-a ${t}"><i>${i}</i><div>${x}</div></div>`);
    const zOf=x=>sg?(x-mu)/sg:0;
    if(proj!=null&&sg){const z=zOf(proj);if(z>=2)add("up","🚀",`<b>Traffic spike.</b> On pace for <b>${n0(proj)}</b> people today vs a normal <b>${n0(typ)}</b> (${(proj/Math.max(1,typ)).toFixed(1)}×).`);
      else if(z<=-2)add("dn","📉",`<b>Traffic drop.</b> On pace for <b>${n0(proj)}</b> people today vs a normal <b>${n0(typ)}</b>.`)}
    {const y=hist[0],z=zOf(y);if(sg&&z>=2)add("up","📈",`Yesterday had <b>${n0(y)}</b> people, well above normal (${n0(typ)}).`);else if(sg&&z<=-2)add("dn","⚠️",`Yesterday had only <b>${n0(y)}</b> people vs a normal ${n0(typ)}.`)}
    /* sources: last 2 days vs the 28 before */
    const rec=new Set([today,dS(1)]),srcP={};V.forEach(v=>{const s=srcName(v.src||v.ref),o=srcP[s]=srcP[s]||{r:new Set(),p:new Set()};if(rec.has(v.d))o.r.add(v.vid);else if(histDays.has(v.d)&&v.d!==dS(1))o.p.add(v.vid)});
    Object.entries(srcP).map(([s,o])=>({s,r:o.r.size,p:o.p.size,exp:o.p.size/27*2})).filter(x=>x.r>=3).sort((a,b)=>b.r-a.r).slice(0,12).forEach(x=>{
      if(!x.p)add("up","✨",`<b>New source:</b> ${esc(x.s)} sent <b>${x.r}</b> people in the last 2 days (none in the 4 weeks before).`);
      else if(x.r>=5&&x.r>=2.5*x.exp)add("up","📣",`<b>${esc(x.s)}</b> is surging: <b>${x.r}</b> people in 2 days vs ~${Math.max(1,Math.round(x.exp))} normally (${(x.r/Math.max(.5,x.exp)).toFixed(1)}×).`)});
    /* new referrer domains this week */
    const wk=new Set(Array.from({length:7},(_,i)=>dS(i))),seen=new Set(),nr={};V.forEach(v=>{if(v.ref&&!wk.has(v.d))seen.add(v.ref)});V.forEach(v=>{if(v.ref&&wk.has(v.d)&&!seen.has(v.ref))(nr[v.ref]=nr[v.ref]||new Set()).add(v.vid)});
    const nrl=Object.entries(nr).sort((a,b)=>b[1].size-a[1].size).slice(0,5);
    if(nrl.length)add("","🔗",`<b>New sites linking to you this week:</b> ${nrl.map(([k,s])=>`${esc(k)} (${s.size})`).join(", ")}.`);
    /* errors and speed regressions */
    const rate=(f,days)=>{const r=V.filter(v=>days.has(v.d));return [r.filter(f).length,r.length]};
    const [eR,eRn]=rate(v=>(v.err||[]).length,rec),[eP,ePn]=rate(v=>(v.err||[]).length,new Set([...histDays].filter(d=>!rec.has(d))));
    if(eR>=3&&eRn&&ePn&&eR/eRn>2*Math.max(.002,eP/ePn)){const m={};V.filter(v=>rec.has(v.d)).forEach(v=>(v.err||[]).forEach(x=>m[x]=(m[x]||0)+1));const top=Object.entries(m).sort((a,b)=>b[1]-a[1])[0];
      add("dn","🐞",`<b>JS errors up:</b> ${eR} visitors hit one in 2 days (${(eR/eRn*100).toFixed(1)}% vs ${(eP/ePn*100).toFixed(1)}% normally).${top?` Top: <code>${esc(top[0].slice(0,90))}</code>`:""}`)}
    const d3=new Set([today,dS(1),dS(2)]),lR=pq(V.filter(v=>d3.has(v.d)).map(v=>v.perf&&v.perf.lcp),.75),lP=pq(V.filter(v=>histDays.has(v.d)&&!d3.has(v.d)).map(v=>v.perf&&v.perf.lcp),.75);
    const lRn=V.filter(v=>d3.has(v.d)&&v.perf&&v.perf.lcp).length;
    if(lR&&lP&&lRn>=10&&lR>1.25*lP)add("dn","🐢",`<b>Site got slower:</b> p75 load (LCP) is ${(lR/1000).toFixed(2)}s over the last 3 days vs ${(lP/1000).toFixed(2)}s before.`);
    else if(lR&&lP&&lRn>=10&&lR<.8*lP)add("up","⚡",`<b>Site got faster:</b> p75 load (LCP) ${(lR/1000).toFixed(2)}s vs ${(lP/1000).toFixed(2)}s before.`);
    /* sign-ups: record day + best post */
    const suDay=d=>new Set(V.filter(v=>v.d===d&&signed(v)).map(v=>v.vid)).size,suH=Array.from({length:27},(_,i)=>suDay(dS(i+2))),suY=suDay(dS(1)),suT=suDay(today);
    if(suT>Math.max(0,...suH,suY)&&suT>=2)add("up","🏆",`<b>Record sign-up day</b> so far: <b>${suT}</b> today (best in 4 weeks).`);
    else if(suY>Math.max(0,...suH)&&suY>=2)add("up","🏆",`Yesterday was the <b>best sign-up day</b> in 4 weeks: <b>${suY}</b>.`);
    {const m={};V.filter(v=>rec.has(v.d)&&v.cmp&&signed(v)).forEach(v=>{m[v.cmp]=(m[v.cmp]||0)+1});const b=Object.entries(m).sort((a,b)=>b[1]-a[1])[0];if(b&&b[1]>=2)add("up","🎯",`Best post for sign-ups (2 days): <b>${esc(b[0])}</b> with ${b[1]}.`)}
    if(!A.length)add("ok","✅",`<b>All normal.</b> No spikes, drops, new sources, error or speed problems in the last 2 days.`);

    const auto=LS.get("ma-stats-auto")==="1",kp=(l,v,s)=>`<div class="mx-kpi"><span>${l}</span><b>${v}</b>${s?`<span class="note" style="font-weight:500">${s}</span>`:""}</div>`;
    el.innerHTML=`<div class="ms-sec"><h3>Pulse <small><label class="sp-sw"><input type="checkbox" id="spAuto"${auto?" checked":""}> Auto-refresh every 60s</label> · <span id="spAge"></span></small></h3>
      <div class="mx-kpis" style="margin:0 0 12px">${kp("People today so far",n0(sofar),share?`${Math.round(share*100)}% of a normal day is in`:"")}${kp("On pace for",proj!=null?n0(proj):"–",proj!=null?"today, by the usual hourly curve":"too early to call")}${kp("Normal day",n0(typ),sameAvg!=null?`avg ${["Sun","Mon","Tue","Wed","Thu","Fri","Sat"][wd]}: ${n0(sameAvg)}`:"median, last 28 days")}${kp("This month, projected",n0(mProj),`${n0(mtd)} so far · person-days`)}</div>
      <div class="sp-al">${A.join("")}</div></div>`;
    const cb=document.getElementById("spAuto");if(cb)cb.onchange=()=>{LS.set("ma-stats-auto",cb.checked?"1":"");arm()};arm();age()}

  function age(){const a=document.getElementById("spAge");if(a){const s=Math.round((Date.now()-lastLoad)/1000);a.textContent="updated "+(s<60?s+"s":Math.round(s/60)+"m")+" ago"}}
  setInterval(age,15000);
  function arm(){clearInterval(timer);timer=null;if(LS.get("ma-stats-auto")!=="1")return;
    timer=setInterval(async()=>{if(document.visibilityState!=="visible"||!document.getElementById("msBody")){if(!document.getElementById("msBody")){clearInterval(timer);timer=null}return}
      const ae=document.activeElement;if(ae&&/INPUT|TEXTAREA/.test(ae.tagName)&&ae.type!=="checkbox")return; /* don't redraw while typing in the account search */
      if(window.__maStatsReload)await window.__maStatsReload()},60000)}

  /* ================= PRO ================= */
  let QSORT="people",VSEG="all";
  function pro(D){const el=document.getElementById("msPro");if(!el)return;const {V,cur,N,h}=D,{esc,rows,donut,srcName,pct,tally,dayStr}=h;
    const rng=N===1?"today":N+" days";const ppl=a=>new Set(a.map(v=>v.vid)).size;
    /* engagement */
    const eng=cur.filter(engaged),secs=eng.map(secOf).filter(x=>x>0);
    const dS=i=>dayStr(new Date(Date.now()-i*864e5)),win=n=>{const s=new Set(Array.from({length:n},(_,i)=>dS(i)));return ppl(V.filter(v=>s.has(v.d)))};
    const dau=win(1),wau=win(7),mau=win(30),dpp=cur.length/Math.max(1,ppl(cur));
    const kp=(l,v,s)=>`<div class="mx-kpi"><span>${l}</span><b>${v}</b>${s?`<span class="note" style="font-weight:500">${s}</span>`:""}</div>`;
    const engS=`<div class="ms-sec"><h3>Engagement <small>${rng} · engaged = clicked, used something, spent active time or is signed in</small></h3><div class="mx-kpis" style="margin:0">
      ${kp("Engaged visits",pct(eng.length,cur.length)+"%",`${n0(eng.length)} of ${n0(cur.length)}`)}${kp("Bounce rate",(cur.length?100-pct(eng.length,cur.length):0)+"%","left without doing anything")}
      ${kp("Active time",secs.length?fm(med(secs)):"–","median, engaged visitors")}${kp("Days per person",dpp.toFixed(2),"visit days in the range")}
      ${kp("Stickiness",mau?pct(dau,mau)+"%":"–",`today ${n0(dau)} · 7d ${n0(wau)} · 30d ${n0(mau)}`)}</div></div>`;

    /* Core Web Vitals */
    const seg=VSEG==="all"?cur:cur.filter(v=>v.dev===(VSEG==="phone"?"Phone":"Computer"));
    const vrow=m=>{const xs=seg.map(m.get).filter(x=>x!=null&&x>=0),n=xs.length;const c={g:0,n:0,p:0};xs.forEach(x=>c[grade(m,x)]++);
      const p75=pq(xs,.75),ph=pq(cur.filter(v=>v.dev==="Phone").map(m.get),.75),pc=pq(cur.filter(v=>v.dev==="Computer").map(m.get),.75);
      return {m,n,p75,c,html:`<tr><td>${m.core?"<b>":""}${m.n}${m.core?"</b>":""}</td><td>${pill(m,p75)}</td><td class="n">${ph==null?"–":m.f(ph)}</td><td class="n">${pc==null?"–":m.f(pc)}</td>
        <td>${n?`<div class="sp-bar" data-tip="${pct(c.g,n)}% good · ${pct(c.n,n)}% needs work · ${pct(c.p,n)}% poor (${n} visits)"><i class="sp-g" style="width:${c.g/n*100}%"></i><i class="sp-n" style="width:${c.n/n*100}%"></i><i class="sp-p" style="width:${c.p/n*100}%"></i></div>`:'<span class="note">collecting</span>'}</td><td class="n">${n}</td></tr>`}};
    const VR=CWV.map(vrow),core=VR.filter(r=>r.m.core),haveAll=core.every(r=>r.p75!=null),pass=haveAll&&core.every(r=>grade(r.m,r.p75)==="g");
    const verdict=haveAll?(pass?`<span class="sp-pill sp-g">PASSES Core Web Vitals</span>`:`<span class="sp-pill sp-p">FAILS Core Web Vitals</span> <span class="note">fix: ${core.filter(r=>grade(r.m,r.p75)!=="g").map(r=>r.m.n.split(" (")[0]).join(", ")}</span>`):`<span class="note">INP and CLS started collecting Dec 18, 2026; the pass/fail verdict appears once real visits have them.</span>`;
    const cwvS=`<div class="ms-sec"><h3>Core Web Vitals <small>${rng} · p75 = 75% of visits were this fast or faster (what Google ranks on)</small></h3>
      <div class="ms-top" style="margin:0 0 8px"><div>${verdict}</div><div class="ms-seg" role="group" aria-label="Device">${[["all","All"],["phone","Phones"],["computer","Computers"]].map(([k,l])=>`<button type="button" data-vs="${k}" aria-pressed="${VSEG===k}">${l}</button>`).join("")}</div></div>
      <table class="ms-tbl"><thead><tr><th>Metric</th><th>p75</th><th class="n">Phones</th><th class="n">Computers</th><th>Good · needs work · poor</th><th class="n">Visits</th></tr></thead><tbody>${VR.map(r=>r.html).join("")}</tbody></table>
      <p class="ms-hint">Green ≤ Google's "good" line (LCP 2.5s, INP 200ms, CLS 0.1, FCP 1.8s, TTFB 0.8s), red past "poor".</p></div>`;

    /* technology */
    const withUa=cur.filter(v=>v.ua),noUa=cur.length-withUa.length;
    const techS=`<div class="ms-grid2">
      <div class="ms-sec"><h3>Browser <small>${rng} · in-app = opened inside TikTok/Instagram etc.</small></h3>${donut(tally(withUa,v=>browser(v.ua),7),"visits")}${noUa?`<p class="ms-hint">${n0(noUa)} older visits have no browser info (logged from Dec 12).</p>`:""}</div>
      <div class="ms-sec"><h3>Operating system</h3>${donut(tally(withUa,v=>osOf(v.ua),7),"visits")}</div>
      <div class="ms-sec"><h3>Screen size</h3>${rows(["Small phone (<400px)","Phone (400–767px)","Tablet (768–1023px)","Laptop (1024–1439px)","Big screen (1440px+)"].map(k=>[k,cur.filter(v=>screen(v.sw)===k).length]).filter(x=>x[1]))}</div>
      <div class="ms-sec"><h3>Language</h3>${rows(tally(cur,v=>langOf(v.lang),8))}</div></div>`;

    /* traffic quality by source */
    const g={};cur.forEach(v=>{const s=srcName(v.src||v.ref),o=g[s]=g[s]||{p:new Set(),e:new Set(),su:new Set(),sec:0};o.p.add(v.vid);if(engaged(v))o.e.add(v.vid);if(signed(v))o.su.add(v.vid);o.sec+=secOf(v)});
    let Q=Object.entries(g).map(([s,o])=>({s,p:o.p.size,e:o.e.size/o.p.size,t:o.sec/o.p.size,su:o.su.size,r:o.su.size/o.p.size}));
    const tMax=Math.max(1,...Q.map(x=>x.t)),rMax=Math.max(.0001,...Q.map(x=>x.r));
    Q.forEach(x=>{x.q=Math.round(100*(.45*x.e+.25*Math.min(1,x.t/tMax)+.30*(x.r/rMax)))});
    const sk={people:x=>-x.p,eng:x=>-x.e,time:x=>-x.t,su:x=>-x.su,rate:x=>-x.r,q:x=>-x.q}[QSORT];Q.sort((a,b)=>sk(a)-sk(b));
    const th=(k,l)=>`<th class="n"><button type="button" class="sp-th" data-qs="${k}">${l}${QSORT===k?" ▾":""}</button></th>`;
    const qS=`<div class="ms-sec"><h3>Traffic quality by source <small>${rng} · which channels send people who stay and sign up · tap a column to sort</small></h3>
      ${Q.length?`<table class="ms-tbl"><thead><tr><th>Source</th>${th("people","People")}${th("eng","Engaged")}${th("time","Active time / person")}${th("su","Sign-ups")}${th("rate","Sign-up rate")}${th("q","Quality")}</tr></thead><tbody>${Q.slice(0,15).map(x=>`<tr><td>${esc(x.s)}</td><td class="n">${n0(x.p)}</td><td class="n">${Math.round(x.e*100)}%</td><td class="n">${x.t?fm(x.t):"–"}</td><td class="n">${x.su}</td><td class="n">${(x.r*100).toFixed(1)}%</td><td><div class="sp-q"><i style="width:${x.q*.7}px"></i><b>${x.q}</b></div></td></tr>`).join("")}</tbody></table>
      <p class="ms-hint">Quality (0–100) = 45% engaged rate + 25% active time + 30% sign-up rate, each relative to your best source in this range.</p>`:`<p class="note">No visits in this range.</p>`}</div>`;

    /* raw referrer domains */
    const rf={};cur.forEach(v=>{if(!v.ref)return;const o=rf[v.ref]=rf[v.ref]||{p:new Set(),su:new Set()};o.p.add(v.vid);if(signed(v))o.su.add(v.vid)});
    const RF=Object.entries(rf).sort((a,b)=>b[1].p.size-a[1].p.size).slice(0,12);
    const refS=`<div class="ms-sec"><h3>Referring sites <small>${rng} · exact domains, before grouping</small></h3>${RF.length?`<table class="ms-tbl"><thead><tr><th>Domain</th><th class="n">People</th><th class="n">Sign-ups</th></tr></thead><tbody>${RF.map(([k,o])=>`<tr><td><a href="https://${esc(k)}" target="_blank" rel="noopener noreferrer">${esc(k)}</a></td><td class="n">${o.p.size}</td><td class="n">${o.su.size}</td></tr>`).join("")}</tbody></table>`:`<p class="note">No referring sites in this range.</p>`}</div>`;

    /* weekly retention cohorts (first-visit week, Monday start, ET) */
    const mon=d=>{const t=new Date(d+"T12:00:00");t.setDate(t.getDate()-((t.getDay()+6)%7));return dayStr(t)};
    const first={},vd={};V.forEach(v=>{const f=v.first&&/^\d{4}-\d{2}-\d{2}$/.test(v.first)?v.first:v.d;if(!first[v.vid]||f<first[v.vid])first[v.vid]=f;(vd[v.vid]=vd[v.vid]||new Set()).add(v.d)});
    const minD=V.reduce((m,v)=>v.d<m?v.d:m,"9999"),thisW=mon(dayStr(new Date())),coh={};
    for(const [vid,f] of Object.entries(first)){const w=mon(f);if(w<minD)continue;(coh[w]=coh[w]||[]).push(vid)}
    const W=Object.keys(coh).sort().slice(-8),wks=(a,b)=>Math.round((Date.parse(b+"T12:00:00")-Date.parse(a+"T12:00:00"))/(7*864e5));
    const cohS=`<div class="ms-sec"><h3>Retention by first-visit week <small>% of each week's new visitors who came back in later weeks · not filtered by range</small></h3>${W.length?`<div style="overflow-x:auto"><table class="ms-tbl sp-coh"><thead><tr><th>First visit week</th><th class="n">People</th>${Array.from({length:8},(_,k)=>`<th class="n">${k?"Wk "+k:"Wk 0"}</th>`).join("")}</tr></thead><tbody>${W.map(w=>{const ids=coh[w],age=wks(w,thisW);
        return `<tr><td>${new Date(w+"T12:00:00").toLocaleDateString(undefined,{month:"short",day:"numeric"})}</td><td class="n">${ids.length}</td>${Array.from({length:8},(_,k)=>{if(k>age)return"<td></td>";
          const back=ids.filter(id=>[...vd[id]].some(d=>wks(w,mon(d))===k)).length,p=k?back/ids.length*100:100;
          return `<td class="c" data-tip="${back} of ${ids.length} people"><span style="background:color-mix(in srgb,var(--cobalt) ${Math.round(Math.min(100,p*(k?2.2:.6)))}%,transparent)">${k?p.toFixed(p<10?1:0)+"%":"100%"}</span></td>`}).join("")}</tr>`}).join("")}</tbody></table></div>
      <p class="ms-hint">Wk 1 = came back the week after their first visit. Your own visits never count. Data covers the last 62 days.</p>`:`<p class="note">Not enough history yet.</p>`}</div>`;

    el.innerHTML=engS+cwvS+qS+cohS+refS+techS;
    el.querySelectorAll("[data-vs]").forEach(b=>b.onclick=()=>{VSEG=b.dataset.vs;pro(LAST)});
    el.querySelectorAll("[data-qs]").forEach(b=>b.onclick=()=>{QSORT=b.dataset.qs;pro(LAST)})}
})();

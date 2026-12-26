/* Live presence (everyone) + the owner-only Site stats page. */
(function(){
  const A=window.MA_AUTH;if(!A||!A.sb)return;const sb=A.sb;
  const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  let vid="";try{vid=localStorage.getItem("ma-vid")||""}catch(e){}
  if(!vid){vid=Math.random().toString(36).slice(2,10)+Date.now().toString(36);try{localStorage.setItem("ma-vid",vid)}catch(e){}}
  const notrack=()=>{try{return !!localStorage.getItem("ma-notrack")}catch(e){return false}};
  const curTab=()=>{const w=document.getElementById("wire");if(w&&!w.hidden)return"news";const t=document.querySelector('nav.tabs [aria-selected="true"]');return t?t.dataset.tab:"home"};
  const src=(()=>{const q=new URLSearchParams(location.search);const u=q.get("utm_source");if(u)return u.toLowerCase();try{const h=new URL(document.referrer).hostname.replace(/^www\./,"");if(h&&!/mnaprep\.com$/.test(h))return h}catch(e){}return""})();
  const since=Date.now();

  /* ---------- live presence ---------- */
  let chan=null,lastTab="",live={};
  function joinLive(track){
    try{chan=sb.channel("site-live",{config:{presence:{key:vid}}});
      chan.on("presence",{event:"sync"},()=>{live=chan.presenceState();if(window.__maStatsOpen)drawLive()});
      chan.subscribe(st=>{if(st==="SUBSCRIBED"&&track)push()})}catch(e){}}
  function push(){if(!chan||notrack())return;const t=curTab();if(t===lastTab)return;lastTab=t;
    try{chan.track({tab:t,m:/Mobi|Android|iPhone|iPad/i.test(navigator.userAgent),src,a:!!A.session,t:since})}catch(e){}}
  setTimeout(()=>{joinLive(!notrack())},2500);
  document.addEventListener("click",()=>setTimeout(push,400));setInterval(push,20000);

  /* ---------- owner check ---------- */
  let owner=false;const startHash=window.MA_START_HASH||location.hash;
  A.ready.then(async s=>{if(!s||!window.claude)return;try{const u=await window.claude.use("user");owner=!!(u&&u.isOwner&&u.isOwner())}catch(e){}
    if(!owner)return;try{localStorage.setItem("ma-notrack","1")}catch(e){}
    try{if(chan)chan.untrack()}catch(e){}
    addLinks();setInterval(addLinks,3000);if(/^#(admin|stats)$/.test(startHash)||/^#(admin|stats)$/.test(location.hash))setTimeout(openStats,800)});
  window.addEventListener("hashchange",()=>{if(owner&&(location.hash==="#admin"||location.hash==="#stats"))openStats()});
  function addHeader(){const top=document.querySelector(".top-r");if(!top||top.querySelector("#statsBtn"))return;const b=document.createElement("button");b.id="statsBtn";b.type="button";b.className="iconbtn";b.title="Site stats (only you)";b.setAttribute("aria-label","Site stats");
    b.innerHTML='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>';b.onclick=openStats;const g=top.querySelector("#setBtn");top.insertBefore(b,g||null)}
  function addLinks(){addHeader();const f=document.querySelector("footer");if(f&&!f.querySelector("[data-stats]")){const b=document.createElement("button");b.type="button";b.dataset.stats="1";b.className="fb-link";b.textContent="Site stats";b.title="Only you can see this";b.onclick=openStats;f.appendChild(b)}
    const d=document.querySelector(".dr-foot");if(d&&!d.querySelector("[data-stats]")){const b=document.createElement("button");b.type="button";b.dataset.stats="1";b.textContent="Site stats (only you)";b.onclick=()=>{try{closeDrawer()}catch(e){}openStats()};d.insertBefore(b,d.firstChild)}}

  /* ---------- stats page ---------- */
  const st=document.createElement("style");st.textContent=`
.ms-sec{margin-top:22px}.ms-sec h3{font-size:15px;font-weight:700;margin:0 0 10px;display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.ms-sec h3 small{font-weight:500;color:var(--ink-2);font-size:12px}
.ms-tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
.ms-tile{border:1px solid var(--rule);border-radius:4px;padding:10px 12px;background:var(--paper)}
.ms-tile b{display:block;font-family:var(--mono);font-size:22px;font-weight:600}.ms-tile span{font-size:11.5px;color:var(--ink-2)}
.ms-bars{display:flex;align-items:flex-end;gap:4px;height:130px;border-bottom:1px solid var(--rule);padding-top:16px}
.ms-bar{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:3px;min-width:0;height:100%}
.ms-bar i{display:block;width:100%;background:var(--cobalt);border-radius:4px 4px 0 0;min-height:2px}
.ms-bar em{font-style:normal;font-family:var(--mono);font-size:10px;color:var(--ink-2)}
.ms-days{display:flex;gap:4px}.ms-days span{flex:1;text-align:center;font-family:var(--mono);font-size:9.5px;color:var(--ink-2);padding-top:4px;min-width:0;overflow:hidden}
.ms-tbl{width:100%;border-collapse:collapse;font-size:13px}.ms-tbl td,.ms-tbl th{padding:7px 6px;border-bottom:1px solid var(--rule);text-align:left}
.ms-tbl th{font-family:var(--mono);font-size:10.5px;font-weight:500;color:var(--ink-2);text-transform:uppercase;letter-spacing:.06em}
.ms-tbl td.n{text-align:right;font-family:var(--mono)}.ms-tbl th.n{text-align:right}
.ms-row{display:grid;grid-template-columns:minmax(0,1fr) 110px 44px;gap:8px;align-items:center;font-size:13px;padding:4px 0}
.ms-row .tr{height:8px;background:var(--paper);border-radius:4px;overflow:hidden}.ms-row .tr i{display:block;height:100%;background:var(--cobalt)}
.ms-row b{font-family:var(--mono);font-weight:500;text-align:right}
.ms-grid2{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.ms-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--good);margin-right:6px;animation:msPulse 1.6s infinite}
@keyframes msPulse{50%{opacity:.35}}
.ms-top{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-top:14px}
.ms-seg{display:inline-flex;border:1px solid var(--rule);border-radius:4px;overflow:hidden}.ms-seg button{font:inherit;font-size:12.5px;font-weight:600;padding:6px 12px;border:0;background:none;color:var(--ink-2);cursor:pointer}
.ms-seg button[aria-pressed=true]{background:var(--ink);color:var(--paper)}
.ms-tiles.five{grid-template-columns:repeat(5,minmax(0,1fr))}
.ms-tile .ch{display:inline-block;font-family:var(--mono);font-size:10.5px;margin-left:6px;padding:1px 5px;border-radius:5px}
.ms-tile .ch.up{color:var(--good);background:color-mix(in srgb,var(--good) 12%,transparent)}.ms-tile .ch.dn{color:var(--bad);background:color-mix(in srgb,var(--bad) 12%,transparent)}
.ms-bar .stk{display:flex;flex-direction:column;justify-content:flex-end;width:100%;height:100%}.ms-bar .stk i{border-radius:0}.ms-bar .stk i:first-child{border-radius:4px 4px 0 0}
.ms-bar .stk i.nw{background:var(--brass)}
.ms-leg{display:flex;gap:14px;font-size:12px;color:var(--ink-2);margin-top:8px}.ms-leg span:before{content:"";display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:-1px;background:var(--cobalt)}.ms-leg span.nw:before{background:var(--brass)}
.ms-hrs{height:90px}.ms-hrs .ms-bar i{background:var(--good)}
.ms-search{font:inherit;font-size:13px;padding:7px 10px;border:1px solid var(--rule);border-radius:4px;background:var(--paper);color:var(--ink);width:200px}
.ms-ins{border:1px solid var(--rule);border-left:3px solid var(--brass);border-radius:4px;padding:10px 14px;background:var(--paper);font-size:13.5px;line-height:1.55}.ms-ins li{margin:2px 0}
@media (max-width:620px){.ms-tiles,.ms-tiles.five{grid-template-columns:repeat(2,minmax(0,1fr))}.ms-grid2{grid-template-columns:1fr}.ms-search{width:100%}}`;document.head.appendChild(st);
  const st2=document.createElement("style");st2.textContent=`
#msBody>.ms-sec,#msBody>.ms-grid2>.ms-sec{background:var(--paper);border:1px solid var(--rule);border-radius:6px;padding:16px 18px;box-shadow:0 1px 2px rgba(0,0,0,.04),0 6px 18px -12px rgba(0,0,0,.18)}
#msBody>.ms-grid2{margin-top:22px}#msBody>.ms-grid2>.ms-sec{margin-top:0}
#msBody .ms-tile{background:color-mix(in srgb,var(--ink) 3%,var(--paper));transition:transform .15s,box-shadow .15s,border-color .15s}
#msBody .ms-tile:hover{transform:translateY(-2px);box-shadow:0 8px 18px -10px rgba(0,0,0,.35);border-color:color-mix(in srgb,var(--cobalt) 45%,var(--rule))}
.ms-tile svg.sp{display:block;width:100%;height:22px;margin-top:6px}.ms-tile svg.sp polyline{fill:none;stroke:var(--cobalt);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;opacity:.85}
.ms-chart{position:relative}.ms-svg{width:100%;height:auto;display:block;touch-action:pan-y;cursor:crosshair}
.ms-gr{stroke:var(--rule);stroke-width:1}.ms-ax{fill:var(--ink-2);font:10px var(--mono)}
.ms-ln{fill:none;stroke:var(--cobalt);stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1;animation:msDraw .9s ease forwards}
.ms-pv{fill:none;stroke:var(--ink-2);stroke-width:1.5;stroke-dasharray:4 4;opacity:.55}
.ms-cross{stroke:var(--ink-2);stroke-width:1;stroke-dasharray:3 3;transition:opacity .1s}.ms-pt{fill:var(--paper);stroke:var(--cobalt);stroke-width:2.6;transition:opacity .1s}
@keyframes msDraw{to{stroke-dashoffset:0}}
.ms-leg span.pv:before{background:none;border-top:2px dashed var(--ink-2);height:0;width:14px;border-radius:0;vertical-align:3px}
#msTip{position:fixed;z-index:2147483000;pointer-events:none;background:var(--ink);color:var(--paper);padding:8px 11px;border-radius:4px;font-size:12px;line-height:1.45;box-shadow:0 10px 26px -8px rgba(0,0,0,.5);opacity:0;transition:opacity .12s;max-width:260px}
#msTip b{font-family:var(--mono);font-size:15px}#msTip .tt-d{font-weight:700;margin-bottom:2px}#msTip .tt-p{opacity:.7;font-size:11.5px}#msTip .tt-c{font-family:var(--mono);font-size:11px;opacity:.85}
.ms-row.clk{cursor:pointer;border-radius:4px;padding:4px 6px;margin:0 -6px;transition:background .12s}.ms-row.clk:hover,.ms-row.clk:focus-visible{background:color-mix(in srgb,var(--cobalt) 8%,transparent);outline:none}
.ms-row.on{background:color-mix(in srgb,var(--cobalt) 14%,transparent);font-weight:600}
.ms-chip{font:inherit;font-size:12.5px;font-weight:600;padding:5px 11px;border-radius:99px;border:1px solid var(--cobalt);background:color-mix(in srgb,var(--cobalt) 10%,var(--paper));color:var(--ink);cursor:pointer}
.ms-hint{font-size:12px;color:var(--ink-2);margin:10px 0 0}
.ms-bars .ms-bar i{transform-origin:bottom;animation:msGrow .5s ease backwards;transition:filter .12s}.ms-bar:hover i{filter:brightness(1.2)}
@keyframes msGrow{from{transform:scaleY(0)}}
@media (prefers-reduced-motion:reduce){.ms-ln{animation:none;stroke-dashoffset:0}.ms-bars .ms-bar i{animation:none}#msBody .ms-tile{transition:none}}`;document.head.appendChild(st2);

  const ago=ms=>{const m=Math.round((Date.now()-ms)/60000);if(m<1)return"just now";if(m<60)return m+"m ago";const h=Math.round(m/60);if(h<24)return h+"h ago";return Math.round(h/24)+"d ago"};
  const dayStr=d=>d.toLocaleDateString("en-CA",{timeZone:"America/New_York"});
  const SRC_NAME={tiktok:"TikTok",instagram:"Instagram","l.instagram.com":"Instagram","instagram.com":"Instagram","tiktok.com":"TikTok","google.com":"Google","bing.com":"Bing","linkedin.com":"LinkedIn","lnkd.in":"LinkedIn","t.co":"X / Twitter","x.com":"X / Twitter",social:"Social posts","duckduckgo.com":"DuckDuckGo","reddit.com":"Reddit","facebook.com":"Facebook","m.facebook.com":"Facebook","l.facebook.com":"Facebook","chatgpt.com":"ChatGPT","chat.openai.com":"ChatGPT",chatgpt:"ChatGPT","perplexity.ai":"Perplexity","claude.ai":"Claude","gemini.google.com":"Gemini","copilot.microsoft.com":"Copilot","snapchat.com":"Snapchat","discord.com":"Discord","groupme.com":"GroupMe"};
  const srcName=s=>s?(SRC_NAME[s]||s):"Direct / typed in";
  const TAB_NAME={home:"Home",learn:"Learn",practice:"Practice",compete:"Compete",career:"Career",pro:"Pro",news:"News"};
  const rows=(pairs,total,fk)=>{const mx=Math.max(1,...pairs.map(p=>p[1]));return pairs.length?pairs.map(([k,v])=>`<div class="ms-row${fk?" clk"+(FILT[fk]===k?" on":""):""}"${fk?` data-fk="${fk}" data-fv="${esc(k)}" tabindex="0" role="button" aria-pressed="${FILT[fk]===k}"`:""}><span>${esc(k)}</span><span class="tr"><i style="width:${(v/mx*100).toFixed(0)}%"></i></span><b>${v}</b></div>`).join(""):`<p class="note">Nothing yet.</p>`};
  const tally=(arr,fn,n=6)=>{const m={};arr.forEach(x=>{const k=fn(x);if(k)m[k]=(m[k]||0)+1});return Object.entries(m).sort((a,b)=>b[1]-a[1]).slice(0,n)};

  function drawLive(){const el=document.getElementById("msLive");if(!el)return;
    const ppl=Object.values(live).map(a=>a[0]).filter(Boolean);
    el.innerHTML=`<h3><span><span class="ms-dot"></span>On the site right now: ${ppl.length}</span><small>updates live</small></h3>
      ${ppl.length?`<table class="ms-tbl"><thead><tr><th>Looking at</th><th>Device</th><th>Came from</th><th class="n">Here for</th></tr></thead><tbody>${ppl.sort((a,b)=>a.t-b.t).slice(0,25).map(p=>`<tr><td>${esc(TAB_NAME[p.tab]||p.tab)}${p.a?" · signed in":""}</td><td>${p.m?"Phone":"Computer"}</td><td>${esc(srcName(p.src))}</td><td class="n">${esc(ago(p.t).replace(" ago",""))}</td></tr>`).join("")}</tbody></table>`:`<p class="note">Nobody else right now. (Your own visits aren't counted.)</p>`}`}

  let RANGE=14,CACHE=null;
  const PAGE_NAME=p=>{p=(p||"/").replace(/\/$/,"")||"/";if(p==="/")return"Home page";const m=p.match(/^\/guides?\/([^/.]+)/);if(m)return"Guide: "+m[1].replace(/-/g," ");return p};
  const etHour=t=>{try{return +new Date(t).toLocaleString("en-US",{hour:"numeric",hour12:false,timeZone:"America/New_York"})%24}catch(e){return -1}};
  const hr=h=>h===0?"12a":h<12?h+"a":h===12?"12p":(h-12)+"p";
  const pct=(a,b)=>b?Math.round(a/b*100):0;
  const chg=(cur,prev)=>{if(!prev)return cur?'<span class="ch up">new</span>':"";const c=Math.round((cur-prev)/prev*100);return c===0?"":`<span class="ch ${c>0?"up":"dn"}">${c>0?"+":""}${c}%</span>`};

  /* ---------- interactive helpers: tooltip, sparkline, line chart ---------- */
  let FILT={src:"",dev:""},METRIC="visits";
  const MET={visits:"Visits",people:"Unique people",new:"New people"};
  const tipEl=document.createElement("div");tipEl.id="msTip";tipEl.setAttribute("aria-hidden","true");document.body.appendChild(tipEl);
  const tip=(h,x,y)=>{tipEl.innerHTML=h;tipEl.style.opacity=1;const w=tipEl.offsetWidth,hh=tipEl.offsetHeight;let l=x+14,t=y-hh-12;if(l+w>innerWidth-8)l=x-w-14;if(t<8)t=y+18;tipEl.style.left=Math.max(8,l)+"px";tipEl.style.top=t+"px"};
  const untip=()=>{tipEl.style.opacity=0};
  document.addEventListener("pointermove",e=>{const t=e.target;if(!t||!t.closest)return;const el=t.closest("[data-tip]");if(el)tip(esc(el.dataset.tip),e.clientX,e.clientY);else if(!t.closest(".ms-chart"))untip()});
  window.addEventListener("blur",untip);
  const spark=a=>{if(a.length<2)return"";const m=Math.max(1,...a),w=100,h=22;return `<svg class="sp" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" aria-hidden="true"><polyline vector-effect="non-scaling-stroke" points="${a.map((v,i)=>(i/(a.length-1)*w).toFixed(1)+","+(h-2-(v/m)*(h-4)).toFixed(1)).join(" ")}"/></svg>`};
  const scroller=el=>{let p=el.parentElement;while(p&&p!==document.body){if(/(auto|scroll)/.test(getComputedStyle(p).overflowY)&&p.scrollHeight>p.clientHeight)return p;p=p.parentElement}return null};
  function lineChart(cur,prv,labs,name){
    const W=720,H=210,L=36,R=12,T=12,B=26,n=cur.length;
    const m0=Math.max(1,...cur,...prv),raw=m0/4,pw=Math.pow(10,Math.floor(Math.log10(raw))),st=Math.max(1,[1,2,2.5,5,10].map(k=>k*pw).find(q=>q>=raw)),mx=st*4;
    const x=i=>L+(n<2?0:i/(n-1)*(W-L-R)),y=v=>T+(1-v/mx)*(H-T-B);
    const pth=a=>a.map((v,i)=>(i?"L":"M")+x(i).toFixed(1)+" "+y(v).toFixed(1)).join("");
    const grid=[0,1,2,3,4].map(k=>{const v=st*k,yy=y(v).toFixed(1);return `<line class="ms-gr" x1="${L}" x2="${W-R}" y1="${yy}" y2="${yy}"/><text class="ms-ax" x="${L-6}" y="${(y(v)+3).toFixed(1)}" text-anchor="end">${v}</text>`}).join("");
    const k=Math.ceil(n/8),xl=labs.map((l,i)=>(n-1-i)%k===0?`<text class="ms-ax" x="${x(i).toFixed(1)}" y="${H-8}" text-anchor="${i===n-1&&n>1?"end":"middle"}">${l.slice(5).replace("-","/")}</text>`:"").join("");
    const html=`<div class="ms-chart" id="msLine"><svg class="ms-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(name)} per day compared with the previous period"><defs><linearGradient id="msG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--cobalt);stop-opacity:.3"/><stop offset="1" style="stop-color:var(--cobalt);stop-opacity:0"/></linearGradient></defs>${grid}${xl}<path d="${pth(cur)}L${x(n-1).toFixed(1)} ${y(0).toFixed(1)}L${x(0).toFixed(1)} ${y(0).toFixed(1)}Z" fill="url(#msG)"/>${prv.some(v=>v)?`<path class="ms-pv" d="${pth(prv)}"/>`:""}<path class="ms-ln" pathLength="1" d="${pth(cur)}"/><line class="ms-cross" y1="${T}" y2="${H-B}" style="opacity:0"/><circle class="ms-pt" r="5" style="opacity:0"/></svg></div>`;
    const bind=root=>{if(!root)return;const svg=root.querySelector("svg"),cr=svg.querySelector(".ms-cross"),pt=svg.querySelector(".ms-pt");
      const at=e=>{const r=svg.getBoundingClientRect(),px=(e.clientX-r.left)/r.width*W;let i=n<2?0:Math.round((px-L)/(W-L-R)*(n-1));i=Math.max(0,Math.min(n-1,i));
        cr.setAttribute("x1",x(i));cr.setAttribute("x2",x(i));pt.setAttribute("cx",x(i));pt.setAttribute("cy",y(cur[i]));cr.style.opacity=1;pt.style.opacity=1;
        const dl=new Date(labs[i]+"T12:00:00").toLocaleDateString(undefined,{weekday:"short",month:"short",day:"numeric"}),pv=prv[i],df=pv?Math.round((cur[i]-pv)/pv*100):null;
        tip(`<div class="tt-d">${dl}</div><div><b>${cur[i]}</b> ${name.toLowerCase()}${df===null?"":` <span class="tt-c">${df>=0?"+":""}${df}%</span>`}</div><div class="tt-p">${pv} in the previous period</div>`,e.clientX,e.clientY)};
      svg.addEventListener("pointermove",at);svg.addEventListener("pointerdown",at);
      svg.addEventListener("pointerleave",()=>{cr.style.opacity=0;pt.style.opacity=0;untip()})};
    return{html,bind}}

  /* The database API returns at most ~1000 rows per request, whatever .limit() says, so read in pages until a page comes back empty. */
  async function pageAll(make,max){const out=[];let from=0;
    while(from<max){const r=await make().range(from,from+999);if(r.error)return{data:out,error:r.error};const n=(r.data||[]).length;if(!n)break;out.push(...r.data);from+=n}
    return{data:out,error:null}}
  async function load(){
    const since=new Date(Date.now()-62*864e5).toISOString();
    const [vr,pr,nr,plr,br,er,fr,rr,qr]=await Promise.all([
      pageAll(()=>sb.from("docs").select("id,data").eq("col","visits").gte("updated_at",since).order("updated_at",{ascending:false}).order("id"),60000),
      pageAll(()=>sb.from("docs").select("col,updated_at,data").like("col","data/users/%").eq("id","progress").order("col"),20000),
      pageAll(()=>sb.from("docs").select("id,data").eq("col","names").order("id"),20000),
      pageAll(()=>sb.from("docs").select("id,data").eq("col","players").order("id"),20000),
      pageAll(()=>sb.from("docs").select("id,data").eq("col","billing").order("id"),20000),
      pageAll(()=>sb.from("docs").select("id,data").eq("col","subscribers").order("id"),60000),
      sb.from("docs").select("id,data,updated_at").eq("col","feedback").order("updated_at",{ascending:false}).limit(200),
      sb.from("docs").select("id,data").eq("col","reviews").limit(1000),
      sb.from("docs").select("id,data,updated_at").eq("col","requests").order("updated_at",{ascending:false}).limit(200)]);
    if(vr.error||pr.error)throw new Error((vr.error||pr.error).message);
    let acc=null;try{const tok=A.session&&A.session.access_token||(await sb.auth.getSession()).data.session.access_token;const r=await fetch("/.netlify/functions/owner-accounts",{headers:{Authorization:"Bearer "+tok}});if(r.ok)acc=(await r.json()).list}catch(e){}
    const V=(vr.data||[]).map(r=>Object.assign({vid:String(r.id).slice(11)},r.data||{}));
    const names={};(nr.data||[]).forEach(r=>names[r.id]=(r.data&&r.data.name)||"");
    const players={};(plr.data||[]).forEach(r=>players[r.id]=r.data||{});
    const DK=["daily","grades","resumeLog","drafts","explains","aiEdits","pathAi","xpLog","questXP"],isD=k=>/^\d{4}-\d{2}-\d{2}$/.test(k);
    const accts=(pr.data||[]).map(r=>{const d=r.data||{},set=new Set();DK.forEach(k=>{const o=d[k];if(o&&typeof o==="object")Object.keys(o).forEach(x=>{const y=x.replace(/^cb-(sp-)?/,"");if(isD(y))set.add(y)})});
      Object.keys(d.newsq||{}).forEach(x=>{const t=Date.parse(x);if(t)set.add(dayStr(new Date(t)))});const t=Date.parse(r.updated_at);if(t)set.add(dayStr(new Date(t)));
      const days=[...set].filter(x=>x>="2026-06-01").sort();return{uid:r.col.slice(11),t,days,first:days[0]||""}}).sort((a,b)=>b.t-a.t);
    /* "New accounts" = real sign-up date (Supabase Auth), not first saved progress. Accounts that never saved progress are included too. */
    if(acc){const byId={};acc.forEach(u=>{byId[u.id]=u});
      accts.forEach(a=>{a.firstActive=a.first;const u=byId[a.uid];if(u&&u.joined){a.signup=dayStr(new Date(u.joined));a.first=a.signup}});
      const have=new Set(accts.map(a=>a.uid));
      acc.forEach(u=>{if(!have.has(u.id)&&u.joined){const s=dayStr(new Date(u.joined));accts.push({uid:u.id,t:Date.parse(u.lastActive||u.lastSignIn||u.joined)||0,days:[s],first:s,signup:s,firstActive:""})}});
      accts.sort((a,b)=>b.t-a.t)}
    const bill=(br.data||[]).map(r=>r.data||{}).filter(b=>{const u=typeof b.until==="number"?b.until:(b.until?Date.parse(b.until):0);return (b.paid||/active|trialing|past_due/.test(b.status||""))&&(!u||u>Date.now())});const pro=bill.length;
    const subs=((er&&er.data)||[]).map(r=>r.data||{});
    return{acc,V,names,players,accts,pro,bill,reqs:((qr&&qr.data)||[]),billAll:Object.fromEntries((br.data||[]).map(r=>[r.id,r.data||{}])),trials:(br.data||[]).filter(r=>((r.data||{}).trialUntil||0)>Date.now()&&!/active|trialing|past_due/.test((r.data||{}).status||"")).length,trialsEver:(br.data||[]).filter(r=>(r.data||{}).trialStart).length,subs,fb:(fr&&fr.data)||[],rev:((rr&&rr.data)||[]).map(r=>r.data||{}).filter(r=>r.rating>=1),at:Date.now()}}

  async function openStats(){if(!owner)return;window.__maStatsOpen=true;
    openPanel(`<div class="label">Only you can see this</div><h2>Site stats</h2><div class="ms-sec" id="msLive"></div><div id="msBody"><p class="note" style="margin-top:18px">Loading…</p></div>`);
    try{panel.classList.add("wide")}catch(e){}
    drawLive();
    const obs=new MutationObserver(()=>{if(!document.getElementById("msLive")){window.__maStatsOpen=false;obs.disconnect()}});obs.observe(document.body,{childList:true,subtree:true});
    try{CACHE=await load()}catch(e){const b=document.getElementById("msBody");if(b)b.innerHTML=`<p class="note">Couldn't load stats: ${esc(e.message)}</p>`;return}
    draw()}


  /* ---------- holistic view: funnel, engagement, money, feedback, content, links ---------- */
  function holistic(cur,prev,N,cut){const C=CACHE,P=Object.values(C.players);
    const ppl=a=>new Set(a.map(v=>v.vid)).size,evP=(a,k)=>new Set(a.filter(v=>v.ev&&v.ev[k]).map(v=>v.vid)).size,evN=(a,k)=>a.reduce((n,v)=>n+((v.ev&&v.ev[k])||0),0);
    const newA=C.accts.filter(a=>a.first>=cut(N)).length,act7=C.accts.filter(a=>Date.now()-a.t<7*864e5).length;
    const subsA=(C.subs||[]).filter(x=>x.status==="active").length;
    const sawN=new Set(cur.filter(v=>v.ev&&Object.keys(v.ev).some(k=>/_shown$/.test(k))).map(v=>v.vid)).size,clkN=new Set(cur.filter(v=>v.ev&&Object.keys(v.ev).some(k=>/(_click)$/.test(k))).map(v=>v.vid)).size;
    const steps=[["Visitors",ppl(cur),"#2448D8"],["Saw a sign-up nudge",sawN,"#3a5fe0"],["Clicked a nudge",clkN,"#5b7be6"],[C.acc?"New accounts (signed up)":"New accounts (est.)",newA,"#c9a227"],["Paying Pro (now)",C.pro,"#1e8e3e"]];
    const top=Math.max(1,steps[0][1]);
    /* Dec 1, 2026: where people quit the sign-up wall (step events fire once per visit; leave = tab closed with the wall still up) */
    const wallSteps=[["Visitors",ppl(cur),"#2448D8"],["Went straight in (no wall)",evP(cur,"gate_auto_guest"),"#4b6cdc"],["Saw the wall",evP(cur,"gate_shown"),"#3a5fe0"],["Started the form",new Set(cur.filter(v=>v.ev&&["gate_step_name","gate_step_school","gate_step_year","gate_step_role"].some(k=>v.ev[k])).map(v=>v.vid)).size,"#5b7be6"],["Picked a year",evP(cur,"gate_step_year"),"#7d97ec"],["Picked a career",evP(cur,"gate_step_role"),"#9db0f1"],["Opened sign-up / Google",new Set(cur.filter(v=>v.ev&&(v.ev.gate_signup_open||v.ev.gate_google_click)).map(v=>v.vid)).size,"#c9a227"],["Skipped as guest",evP(cur,"gate_guest"),"#8a94a8"],["Left with the wall up",evP(cur,"gate_leave"),"#b3261e"],["Signed up",evP(cur,"signup"),"#1e8e3e"]];
    const wallTop=Math.max(1,wallSteps[0][1]);
    const wall=`<div class="ms-sec"><h3>Sign-up wall: where people quit <small>${N===1?"today":N+" days"} · people, not clicks · each step counts once per visit</small></h3>
      <div class="mx-fun">${wallSteps.map(([l,n,c])=>`<div class="mx-fs" data-tip="${l}: ${n} (${pct(n,wallTop)}% of visitors)"><div class="mx-fb" style="width:${Math.max(6,n/wallTop*100).toFixed(1)}%;background:${c}"><b>${n.toLocaleString()}</b></div><span>${l} · ${pct(n,wallTop)}%</span></div>`).join("")}</div></div>`;
    /* Tracking health + why people leave (Dec 1, 2026). Health must stay near 100% or the numbers can't be trusted. */
    const med=a=>{a=a.filter(x=>x>0).sort((x,y)=>x-y);return a.length?a[a.length>>1]:0};
    const nV=ppl(cur),setOf=f=>new Set(cur.filter(f).map(v=>v.vid)).size;
    const hv=[["Visitors with any event logged",setOf(v=>v.ev),nV],["Visitors with a traffic source",setOf(v=>v.src||v.ref),nV],["Visitors with a last place recorded",setOf(v=>v.last),nV],["Sign-ups tracked vs real accounts",evP(cur,"signup"),Math.max(newA,evP(cur,"signup"))]];
    const badge=(n,t)=>{const x=pct(n,t);return x>=95?`<b style="color:#1e8e3e">OK</b>`:x>=80?`<b style="color:#c9a227">LOW</b>`:`<b style="color:#b3261e">BROKEN</b>`};
    const lastMap={};cur.filter(v=>!(v.ev&&v.ev.signup)).forEach(v=>{if(v.last)lastMap[v.last]=(lastMap[v.last]||0)+1});
    const topLast=Object.entries(lastMap).sort((a,b)=>b[1]-a[1]).slice(0,6);
    const errMap={};cur.forEach(v=>(v.err||[]).forEach(m=>{errMap[m]=(errMap[m]||0)+1}));const topErr=Object.entries(errMap).sort((a,b)=>b[1]-a[1]).slice(0,4);
    const lcpAll=med(cur.map(v=>v.perf&&v.perf.lcp)),lcpIab=med(cur.filter(v=>v.iab).map(v=>v.perf&&v.perf.lcp)),lcpBr=med(cur.filter(v=>!v.iab).map(v=>v.perf&&v.perf.lcp));
    const iabN=setOf(v=>v.iab),sec=n=>n?(n/1000).toFixed(1)+"s":"n/a";
    const health=`<div class="ms-sec"><h3>Tracking health <small>${N===1?"today":N+" days"} · if any line isn't OK, the numbers above are missing people</small></h3>
      ${hv.map(([l,n,t])=>`<p style="margin:4px 0">${badge(n,t)} ${l}: ${n.toLocaleString()} of ${t.toLocaleString()} (${pct(n,t)}%)</p>`).join("")}</div>
      <div class="ms-sec"><h3>Why people leave <small>last place seen before they left (people who didn't sign up)</small></h3>
      ${topLast.length?topLast.map(([k,n])=>`<p style="margin:4px 0"><b>${n}</b> left from: ${esc(k)}</p>`).join(""):'<p style="margin:4px 0">Collecting. Fills in as new visits arrive.</p>'}
      <p style="margin:10px 0 4px"><b>Speed</b> (median biggest-paint time): all ${sec(lcpAll)} · in-app browsers ${sec(lcpIab)} · normal browsers ${sec(lcpBr)} · ${iabN} in-app visitors</p>
      <p style="margin:4px 0"><b>Site errors seen by visitors:</b> ${topErr.length?topErr.map(([m,n])=>`${n}× ${esc(m)}`).join(" · "):"none logged"}</p></div>`;
    /* Dec 1, 2026: split out visits that did nothing (no event, no time on page, no last place). Mostly link-preview/prefetch/bot hits, so they hide the real conversion rate. */
    const idleV=v=>!v.acct&&!(v.ev&&Object.keys(v.ev).length)&&!(v.time>0)&&!v.last;
    const idleSet=new Set(cur.filter(idleV).map(v=>v.vid));cur.forEach(v=>{if(!idleV(v))idleSet.delete(v.vid)});
    const nAll=ppl(cur),nIdle=idleSet.size,nReal=nAll-nIdle,signAll=evP(cur,"signup");
    const botRows={};cur.filter(v=>idleSet.has(v.vid)).forEach(v=>{const k=(v.ref||"direct").replace(/^https?:\/\//,"").split("/")[0]||"direct";botRows[k]=(botRows[k]||0)+1});
    const botTop=Object.entries(botRows).sort((x,y)=>y[1]-x[1]).slice(0,5).map(([k,n])=>esc(k)+" "+n).join(" · ")||"none";
    const real=`<div class="ms-sec"><h3>Real visitors vs likely bots <small>${N===1?"today":N+" days"} · "likely bot" = loaded the page, did nothing, no time on page</small></h3>
      <p class="note">All visitors <b>${nAll.toLocaleString()}</b> · likely bots/previews <b>${nIdle.toLocaleString()}</b> (${pct(nIdle,Math.max(1,nAll))}%) · <b>real ${nReal.toLocaleString()}</b></p>
      <p class="note">Sign-up rate: <b>${pct(signAll,Math.max(1,nAll))}%</b> of all visitors, but <b>${pct(signAll,Math.max(1,nReal))}%</b> of real visitors. Top sources of dead visits: ${botTop}</p></div>`;
    const funnel=real+wall+health+`<div class="ms-sec"><h3>Growth funnel <small>${N===1?"today":N+" days"} · arrows = % who made it from the step before (accounts: % of all visitors, since people sign up without clicking a nudge)</small></h3>
      <div class="mx-fun">${steps.map(([l,n,c],i)=>`${i?`<div class="mx-fa">↓ ${i===3?pct(n,top)+"% of all visitors":pct(n,steps[i-1][1])+"%"}</div>`:""}<div class="mx-fs" data-tip="${l}: ${n} (${pct(n,top)}% of visitors)"><div class="mx-fb" style="width:${Math.max(6,n/top*100).toFixed(1)}%;background:${c}"><b>${n.toLocaleString()}</b></div><span>${l}</span></div>`).join("")}</div></div>`;
    /* sign-up nudges: one sortable table instead of a wall of "0 → 0" tiles; only nudges that were shown */
    const NUD=[["prompt","Level pop-up"],["prompt0","Welcome-back pop-up"],["bar","\"Only on this device\" bar"],["guide_cta","Guide sign-up box"],["p_plan","Plan strip on Home"],["p_planpanel","Plan-ready screen"],["p_lb","Leaderboard row"],["p_school","School board strip"],["p_streak","Streak toast"],["p_score","Daily score toast"],["p_rapid","Rapid Fire toast"],["p_open","Deadline toast"],["p_deal","Save-deal button"],["p_fav","Favorite-stock toast"],["p_fav3","3-favorites toast"]]
      .map(([k,l])=>({l,sh:evN(cur,k+"_shown"),ck:evN(cur,k+"_click")})).filter(x=>x.sh).sort((a,b)=>b.ck/b.sh-a.ck/a.sh);
    const nmx=Math.max(1,...NUD.map(x=>x.ck/x.sh));
    const nudges=`<div class="ms-sec"><h3>Which sign-up nudges work <small>${N===1?"today":N+" days"} · best click rate first · ${evN(cur,"signup")} tracked sign-ups · ${evN(cur,"from_chatgpt")} visits from ChatGPT</small></h3>
      ${NUD.length?`<div style="overflow-x:auto"><table class="ms-tbl"><thead><tr><th>Nudge</th><th class="n">Shown</th><th class="n">Clicked</th><th>Click rate</th></tr></thead><tbody>${NUD.map(x=>`<tr><td>${esc(x.l)}</td><td class="n">${x.sh}</td><td class="n">${x.ck}</td><td><div class="mx-rate"><i style="width:${(x.ck/x.sh/nmx*100).toFixed(0)}%"></i><b>${(x.ck/x.sh*100).toFixed(1)}%</b></div></td></tr>`).join("")}</tbody></table></div>`:`<p class="note">No nudges shown in this range.</p>`}</div>`;
    const sum=(f)=>P.reduce((n,p)=>n+(+f(p)||0),0);
    const xpT=sum(p=>p.xp),lvT=sum(p=>p.levels),mockT=sum(p=>p.mockN),stk=P.filter(p=>(p.streak||0)>=3).length;
    const eng=`<div class="ms-sec"><h3>What members do <small>everyone on the leaderboard (${P.length})</small></h3>
      <div class="ms-tiles five"><div class="ms-tile"><b>${xpT.toLocaleString()}</b><span>Total XP earned</span></div><div class="ms-tile"><b>${P.length?Math.round(xpT/P.length):0}</b><span>Avg XP per member</span></div><div class="ms-tile"><b>${lvT}</b><span>Levels cleared</span></div><div class="ms-tile"><b>${mockT}</b><span>Mock interview answers</span></div><div class="ms-tile"><b>${stk}</b><span>On a 3+ day streak</span></div></div>
      <div class="ms-grid2"><div class="ms-sec"><h3>Recruiting for</h3>${rows(tally(P,p=>(p.target||"").trim(),6))}</div><div class="ms-sec"><h3>Graduation year</h3>${rows(tally(P,p=>String(p.grad||"").trim(),6))}</div></div></div>`;
    const PR={monthly:9.99,yearly:69.99/12,max:19.99,maxyearly:129.99/12,founding:49/12,season:29/4,trial:0};const mrr=(C.bill||[]).reduce((n,b)=>n+(PR[b.plan]??0),0);
    const money=`<div class="ms-sec"><h3>Money</h3><div class="ms-tiles five"><div class="ms-tile"><b>${C.pro}</b><span>Active Pro</span></div><div class="ms-tile"><b>$${mrr.toFixed(0)}</b><span>Est. monthly revenue</span></div><div class="ms-tile"><b>$${(mrr*12).toFixed(0)}</b><span>Est. yearly run rate</span></div><div class="ms-tile"><b>${C.accts.length?(C.pro/C.accts.length*100).toFixed(1):0}%</b><span>Accounts that pay</span></div><div class="ms-tile"><b>${subsA}</b><span>Email subscribers</span></div><div class="ms-tile"><b>${C.trials||0}</b><span>On free trial now (${C.trialsEver||0} ever)</span></div></div>
      ${(C.bill||[]).length?`<div style="margin-top:10px">${rows(tally(C.bill,b=>b.plan||"other",6))}</div>`:""}</div>`;
    const rv=C.rev||[],ravg=rv.length?(rv.reduce((n,r)=>n+r.rating,0)/rv.length).toFixed(1):"–";
    const fb=(C.fb||[]).map(r=>r.data||{}),fbN=fb.filter(f=>(f.at||"").slice(0,10)>=cut(N));
    const voice=`<div class="ms-sec"><h3>What people say <small>${rv.length} reviews · ${fb.length} feedback notes</small></h3>
      <div class="ms-tiles"><div class="ms-tile"><b>${ravg}★</b><span>Avg Pro review</span></div><div class="ms-tile"><b>${fbN.length}</b><span>Feedback, ${N===1?"today":N+" days"}</span></div><div class="ms-tile"><b>${fb.filter(f=>f.kind==="question").length}</b><span>Question reports (all time)</span></div><div class="ms-tile"><b>${fb.filter(f=>f.signedIn).length}</b><span>From signed-in users</span></div></div>
      ${fb.length?`<table class="ms-tbl" style="margin-top:10px"><thead><tr><th>When</th><th>Type</th><th>What they said</th><th>Where</th></tr></thead><tbody>${fb.slice(0,12).map(f=>`<tr><td>${esc((f.at||"").slice(5,10).replace("-","/"))}</td><td>${esc(f.kind==="question"?"Question: "+(f.reason||"report"):"Feedback")}</td><td>${esc((f.text||f.question||"").slice(0,160))}</td><td>${esc((f.where||f.page||"").slice(0,40))}</td></tr>`).join("")}</tbody></table>`:`<p class="note">No feedback yet.</p>`}</div>`;
    const g=cur.filter(v=>/^\/guides\//.test(v.p||"")),sch=g.filter(v=>/-investment-banking\/?$/.test(v.p||"")&&!/interview/.test(v.p||""));
    const dow=[0,0,0,0,0,0,0];cur.forEach(v=>{const d=new Date((v.d||"")+"T12:00:00");if(!isNaN(d))dow[d.getDay()]++});const dm=Math.max(1,...dow),DN=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];
    const content=`<div><div class="ms-sec"><h3>Guides &amp; search <small>visits that landed on a page</small></h3>
      <div class="ms-tiles"><div class="ms-tile"><b>${g.length}</b><span>Landed on a guide</span></div><div class="ms-tile"><b>${sch.length}</b><span>School guides</span></div></div>
      <div style="margin-top:8px">${rows(tally(g,v=>PAGE_NAME(v.p).replace("Guide: ",""),8))}</div></div>
      </div>
      <div class="ms-sec"><h3>Every guide visited <small>${(()=>{const n=new Set(g.map(v=>(v.p||"").replace(/\/$/,""))).size;return n+" guide"+(n===1?"":"s")+" · "+(N===1?"today":N+" days")})()}</small></h3>${(()=>{const gm={};g.forEach(v=>{const k=(v.p||"").replace(/\/$/,"");const o=gm[k]=gm[k]||{n:0,p:new Set(),s:{},ph:0};o.n++;o.p.add(v.vid);if(v.dev==="Phone")o.ph++;const c=srcName(v.src||v.ref);o.s[c]=(o.s[c]||0)+1});const L=Object.entries(gm).sort((a,b)=>b[1].n-a[1].n);return L.length?`<div style="max-height:460px;overflow:auto"><table class="ms-tbl"><thead><tr><th>Guide</th><th>Visits</th><th>People</th><th>Phones</th><th>Where they came from</th></tr></thead><tbody>${L.map(([k,o])=>`<tr><td><a href="${esc(k)}/" target="_blank" rel="noopener">${esc(PAGE_NAME(k).replace("Guide: ",""))}</a></td><td>${o.n}</td><td>${o.p.size}</td><td>${pct(o.ph,o.n)}%</td><td>${Object.entries(o.s).sort((a,b)=>b[1]-a[1]).slice(0,4).map(([c,n])=>esc(c)+" <b>"+n+"</b>").join(" · ")}</td></tr>`).join("")}</tbody></table></div>`:`<p class="note">No guide visits in this range yet.</p>`})()}<p class="note" style="margin-top:6px">Counts the first page each person opens per day, so this is where they landed from.</p></div>
      `;
    const L=[["Google Search Console","https://search.google.com/search-console?resource_id=sc-domain%3Amnaprep.com"],["Bing Webmaster","https://www.bing.com/webmasters/home?siteUrl=https://mnaprep.com/"],["Metricool (all socials)","https://app.metricool.com/evolution/web?blogId=7259200"],["TikTok Studio","https://www.tiktok.com/tiktokstudio"],["Instagram insights","https://www.instagram.com/mnaprep/"],["YouTube Studio","https://studio.youtube.com/channel/UCecz_zgUGiksG2HpJEt0cTg"],["Pinterest analytics","https://www.pinterest.com/business/hub/"],["Stripe","https://dashboard.stripe.com/"],["Netlify","https://app.netlify.com/"],["Supabase","https://supabase.com/dashboard/project/nbakxpnhcfzdosbzbupd"],["Resend (emails)","https://resend.com/emails"],["Discord server","https://discord.com/channels/1529231349494452365"],["Product Hunt","https://www.producthunt.com/products/m-a-prep"],["AlternativeTo","https://alternativeto.net/software/manda-prep/"],["Quora profile","https://www.quora.com/profile/Bekir-Kahook"]];
    const links=`<div class="ms-sec"><h3>Everything else <small>open the other dashboards</small></h3><div style="display:flex;flex-wrap:wrap;gap:8px">${L.map(([t,u])=>`<a class="btn sm" style="text-decoration:none" href="${u}" target="_blank" rel="noopener">${t} ↗</a>`).join("")}</div></div>`;
    const BA=C.billAll||{},proTil=u=>{const b=BA[u]||{};return Math.max(b.until||0,b.grantUntil||0,b.trialUntil||0,b.passUntil||0)};
    const reqs=(C.reqs||[]).map(r=>({uid:r.id,...(r.data||{})}));
    const reqSec=`<div class="ms-sec"><h3>Free Pro requests <small>${reqs.length} total · tap a button to give Pro</small></h3>${reqs.length?`<table class="ms-tbl"><thead><tr><th>When</th><th>Who</th><th>What they said</th><th>Pro until</th><th></th></tr></thead><tbody>${reqs.slice(0,40).map(q=>{const t=proTil(q.uid);return `<tr><td>${q.at?new Date(q.at).toLocaleDateString(undefined,{month:"numeric",day:"numeric"}):""}</td><td>${esc(C.names[q.uid]||q.name||"(no name)")}</td><td>${esc((q.note||"").slice(0,160))}</td><td>${t>Date.now()?new Date(t).toLocaleDateString(undefined,{month:"short",day:"numeric"}):"–"}</td><td style="white-space:nowrap"><button class="btn sm" data-grant="${esc(q.uid)}" data-days="30">+30 days</button> <button class="ghost outline sm" data-grant="${esc(q.uid)}" data-days="120">+4 months</button></td></tr>`}).join("")}</tbody></table>`:`<p class="note">No requests yet.</p>`}</div>`;
    return {funnel,nudges,money,eng,content,voice,links,reqSec}}
  /* owner: give Pro (server checks you're the owner) */
  document.addEventListener("click",async e=>{const b=e.target.closest&&e.target.closest("[data-grant]");if(!b)return;e.preventDefault();
    const days=+b.dataset.days;if(!confirm(days?`Give ${days} days of Pro?`:"Remove free Pro?"))return;b.disabled=true;
    try{const sb=window.MA_AUTH&&MA_AUTH.sb,s=sb&&(await sb.auth.getSession()).data.session;const r=await fetch("/.netlify/functions/grant",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+(s?s.access_token:"")},body:JSON.stringify({uid:b.dataset.grant,days})});
      const j=await r.json().catch(()=>({}));b.textContent=r.ok?"✓ Done":(j.error||"Failed")}catch(x){b.textContent="Failed"}});
  /* ---------- visuals: donut, day x hour heatmap, fact cards (Nov 24, 2026 redesign) ---------- */
  const PAL=["#2448D8","#c9a227","#1e8e3e","#d9534f","#7b4fd6","#1aa3b8","#e08a00","#8a94a6"];
  function donut(pairs,label){const tot=pairs.reduce((n,p)=>n+p[1],0);if(!tot)return "";let a=-Math.PI/2;const R=52,r=32,c=60;
    const arc=(a0,a1)=>{const big=a1-a0>Math.PI?1:0,p=(rr,t)=>[(c+rr*Math.cos(t)).toFixed(2),(c+rr*Math.sin(t)).toFixed(2)];const [x0,y0]=p(R,a0),[x1,y1]=p(R,a1),[x2,y2]=p(r,a1),[x3,y3]=p(r,a0);
      return `M${x0} ${y0}A${R} ${R} 0 ${big} 1 ${x1} ${y1}L${x2} ${y2}A${r} ${r} 0 ${big} 0 ${x3} ${y3}Z`};
    const segs=pairs.map(([k,v],i)=>{const a0=a,a1=a+(v/tot)*Math.PI*2-(pairs.length>1?.02:0);a+=(v/tot)*Math.PI*2;return `<path d="${pairs.length===1?`M${c} ${c-R}A${R} ${R} 0 1 1 ${c-.01} ${c-R}L${c-.01} ${c-r}A${r} ${r} 0 1 0 ${c} ${c-r}Z`:arc(a0,a1)}" fill="${PAL[i%PAL.length]}" data-tip="${esc(k)}: ${v} (${pct(v,tot)}%)"/>`}).join("");
    return `<div class="mx-dn"><svg viewBox="0 0 120 120" role="img" aria-label="${esc(label)}">${segs}<text x="60" y="58" text-anchor="middle" class="mx-dnt">${tot.toLocaleString()}</text><text x="60" y="73" text-anchor="middle" class="mx-dns">${esc(label)}</text></svg>
      <ul>${pairs.map(([k,v],i)=>`<li><i style="background:${PAL[i%PAL.length]}"></i><span>${esc(k)}</span><b>${pct(v,tot)}%</b></li>`).join("")}</ul></div>`}
  function heat(cur,N,cut){const DN=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],g=DN.map(()=>Array(24).fill(0)),occ=Array(7).fill(0);
    for(let i=0;i<N;i++){const d=new Date(Date.now()-i*864e5);occ[(new Date(dayStr(d)+"T12:00:00").getDay()+6)%7]++}
    cur.forEach(v=>{if(!v.t)return;const h=etHour(v.t),wd=(new Date((v.d||"")+"T12:00:00").getDay()+6)%7;if(h>=0&&wd>=0)g[wd][h]++});
    const avg=g.map((row,w)=>row.map(n=>occ[w]?n/occ[w]:0)),mx=Math.max(.0001,...avg.flat());let best=[0,0];avg.forEach((row,w)=>row.forEach((v,h)=>{if(v>avg[best[0]][best[1]])best=[w,h]}));
    const dayTot=avg.map(r=>r.reduce((a,b)=>a+b,0)),bd=dayTot.indexOf(Math.max(...dayTot));
    return {best:`${DN[best[0]]} ${hr(best[1])}–${hr((best[1]+1)%24)} ET`,bestDay:DN[bd],html:`<div class="mx-hm"><div></div>${Array.from({length:24},(_,h)=>`<span class="mx-hx">${h%3?"":hr(h)}</span>`).join("")}
      ${avg.map((row,w)=>`<span class="mx-hy">${DN[w]}</span>${row.map((v,h)=>`<i style="opacity:${v?(.12+.88*v/mx).toFixed(2):.05}" data-tip="${DN[w]} ${hr(h)}–${hr((h+1)%24)} ET: ${v.toFixed(1)} visits on an average ${DN[w]}"></i>`).join("")}`).join("")}</div>`}}
  const fact=(ic,big,txt,tone)=>`<div class="mx-fact${tone?" "+tone:""}"><span class="mx-fi" aria-hidden="true">${ic}</span><div><b>${big}</b><p>${txt}</p></div></div>`;
  const st3=document.createElement("style");st3.textContent=`
.mx-kpis{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin-top:16px}
#msAccts .mx-kpis{grid-template-columns:repeat(auto-fit,minmax(92px,1fr));margin-top:6px}#msAccts .mx-kpi b{font-size:24px}
.mx-kpi svg.sp{display:block;width:100%;height:22px;margin-top:6px}.mx-kpi svg.sp polyline{fill:none;stroke:var(--cobalt);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
#msBody .ch{display:inline-block;font-family:var(--mono);font-size:10.5px;padding:1px 5px;border-radius:5px}#msBody .ch.up{color:var(--good);background:color-mix(in srgb,var(--good) 12%,transparent)}#msBody .ch.dn{color:var(--bad);background:color-mix(in srgb,var(--bad) 12%,transparent)}
.mx-kpi{border:1px solid var(--rule);border-radius:10px;padding:14px 14px 10px;background:var(--paper)}.mx-kpi span{display:block;font-size:12px;color:var(--ink-2);font-weight:600}
.mx-kpi b{display:block;font-family:var(--mono);font-size:28px;font-weight:700;margin:4px 0 2px;color:var(--ink)}.mx-kpi .ch{margin-left:0}
.mx-facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.mx-fact{display:flex;gap:10px;align-items:flex-start;border:1px solid var(--rule);border-radius:10px;padding:12px;background:var(--paper)}
.mx-fact.up{border-left:3px solid var(--good)}.mx-fact.dn{border-left:3px solid var(--bad)}
.mx-fi{flex:none;width:34px;height:34px;border-radius:9px;display:grid;place-items:center;font-size:17px;background:color-mix(in srgb,var(--cobalt) 10%,transparent)}
.mx-fact>div>b{display:block;font-family:var(--mono);font-size:18px;color:var(--ink)}.mx-fact p b{color:var(--ink);font-weight:700}.mx-fact p{margin:2px 0 0;font-size:12.5px;line-height:1.4;color:var(--ink-2)}
.mx-fun{display:flex;flex-direction:column;align-items:center;gap:2px}.mx-fs{width:100%;display:flex;flex-direction:column;align-items:center}
.mx-fb{height:40px;border-radius:8px;display:grid;place-items:center;min-width:56px;transition:width .5s}.mx-fb b{color:#fff;font-family:var(--mono);font-size:15px}
.mx-fs span{font-size:12.5px;color:var(--ink-2);margin-top:3px}.mx-fa{font:700 11.5px var(--mono);color:var(--ink-2);padding:3px 0}
.mx-rate{display:flex;align-items:center;gap:8px}.mx-rate i{display:block;height:8px;border-radius:4px;background:var(--good);min-width:2px;flex:none;max-width:90px;width:0}@media(max-width:560px){.mx-rate i{display:none}}.mx-rate b{font-family:var(--mono);font-size:12.5px}
.mx-dn{display:flex;gap:14px;align-items:center;margin-bottom:10px}.mx-dn svg{width:120px;height:120px;flex:none}.mx-dn path{transition:opacity .12s}.mx-dn path:hover{opacity:.8}
.mx-dnt{font:700 17px var(--mono);fill:var(--ink)}.mx-dns{font:600 8.5px system-ui;fill:var(--ink-2)}
.mx-dn ul{list-style:none;margin:0;padding:0;flex:1;min-width:0;font-size:12.5px}.mx-dn li{display:flex;align-items:center;gap:6px;padding:2px 0}.mx-dn li i{width:9px;height:9px;border-radius:2px;flex:none}.mx-dn li span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.mx-dn li b{font-family:var(--mono)}
.mx-hm{display:grid;grid-template-columns:34px repeat(24,minmax(0,1fr));gap:2px;align-items:center}.mx-hm i{display:block;aspect-ratio:1;border-radius:3px;background:var(--cobalt)}
.mx-hx{font:9.5px var(--mono);color:var(--ink-2);text-align:center}.mx-hy{font:600 11px system-ui;color:var(--ink-2)}
.mx-more>summary{cursor:pointer;font-weight:700;font-size:15px;padding:14px 0;list-style:none}.mx-more>summary:before{content:"▸ ";color:var(--ink-2)}.mx-more[open]>summary:before{content:"▾ "}
@media (max-width:720px){.mx-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.mx-facts{grid-template-columns:1fr 1fr}.mx-kpi b{font-size:22px}.mx-hm{grid-template-columns:28px repeat(24,minmax(0,1fr));gap:1px}}
@media (max-width:420px){.mx-facts{grid-template-columns:1fr}}
#msBody .ms-tbl,#msLive .ms-tbl{display:block;max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch;white-space:nowrap}#msBody .ms-tbl td:nth-child(3),#msBody .ms-tbl td.wrap{white-space:normal}
@media (max-width:720px){#msBody .ms-tbl td{min-width:60px}}`;document.head.appendChild(st3);
  /* ---------- Accounts: first thing on the page (Bekir, Nov 24, 2026) ---------- */
  let AF="all",AQ="",ASORT="joined";
  const agoD=t=>{if(!t)return"–";const d=Math.floor((Date.now()-(typeof t==="number"?t:Date.parse(t)))/864e5);return d<=0?"today":d===1?"1 day ago":d+" days ago"};
  const SRCN=s=>{s=String(s||"").toLowerCase();if(!s)return"Direct";if(/tiktok/.test(s))return"TikTok";if(/instagram/.test(s))return"Instagram";if(/google/.test(s))return"Google";if(/chatgpt|openai/.test(s))return"ChatGPT";if(/linkedin|lnkd/.test(s))return"LinkedIn";if(/reddit/.test(s))return"Reddit";if(/bing/.test(s))return"Bing";if(/t\.co|x\.com|twitter/.test(s))return"X";if(/youtube/.test(s))return"YouTube";if(/discord/.test(s))return"Discord";return s};
  const proTxt=a=>a.paid?`<b style="color:var(--good)">Paid · ${esc(a.plan||"Pro")}</b>`:a.tier==="pro"?"Free Pro (you)":a.tier==="trial"?`Pro days till ${new Date(a.proUntil).toLocaleDateString(undefined,{month:"short",day:"numeric"})}`:a.tier==="club"?"Club seat":`Free${a.rewards.length?` <span class="note">(got ${esc(a.rewards.join(" + "))} day)</span>`:""}`;
  function acctSection(N,cut){const L=(CACHE&&CACHE.acc)||null;
    if(!L)return `<div class="ms-sec" id="msAccts"><h3>Accounts</h3><p class="note">Account details load from the server after the next deploy. Refresh in a minute.</p></div>`;
    const since=cut(N),isNew=a=>(a.joined||"").slice(0,10)>=since,dk=t=>Date.now()-Date.parse(t)<=0;
    const n=(ms)=>L.filter(a=>Date.now()-Date.parse(a.joined)<ms).length;
    const act=L.filter(a=>a.levels>=1).length,back=L.filter(a=>a.daysActive>=2).length,paid=L.filter(a=>a.paid).length;
    const newL=L.filter(isNew),srcT={};newL.forEach(a=>{const k=SRCN(a.src);srcT[k]=(srcT[k]||0)+1});
    const tile=(b,l,sub)=>`<div class="mx-kpi"><span>${l}</span><b>${b}</b>${sub?`<span class="note" style="font-weight:500">${sub}</span>`:""}</div>`;
    return `<div class="ms-sec" id="msAccts"><h3>Accounts <small>${L.length} total · newest first · tap a column to sort</small></h3>
      <div class="mx-kpis">${tile(L.length,"Total accounts")}${tile(n(864e5),"New today")}${tile(n(7*864e5),"New, 7 days")}${tile(n(30*864e5),"New, 30 days")}${tile(Math.round(act/Math.max(1,L.length)*100)+"%","Cleared Level 1",act+" of "+L.length)}${tile(Math.round(back/Math.max(1,L.length)*100)+"%","Came back a 2nd day",back+" of "+L.length)}${tile(paid,"Paying")}</div>
      ${newL.length?`<p class="ms-hint" style="margin-top:8px">New ${N===1?"today":"in the last "+N+" days"}: <b>${newL.length}</b>${Object.keys(srcT).length?" · from "+Object.entries(srcT).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`${esc(k)} ${v}`).join(", "):""}</p>`:""}
      <div class="ms-top" style="margin:10px 0 8px"><div class="ms-seg" role="group" aria-label="Filter accounts" id="acF">${[["all","All"],["new",N===1?"New today":`New, ${N} days`],["inactive","Never cleared a level"],["pro","Pro"],["noreview","Not reviewed"]].map(([k,l])=>`<button type="button" data-af="${k}" aria-pressed="${AF===k}">${l}</button>`).join("")}</div>
       <input class="ms-search" id="acQ" type="search" placeholder="Search name, email, school" value="${esc(AQ)}"></div>
      <div id="acT"></div></div>`}
  function acctRows(){const L=((CACHE&&CACHE.acc)||[]).slice(),N=RANGE,since=dayStr(new Date(Date.now()-(N-1)*864e5));
    let f=L.filter(a=>AF==="all"||(AF==="new"&&(a.joined||"").slice(0,10)>=since)||(AF==="inactive"&&a.levels<1)||(AF==="pro"&&(a.paid||a.tier!=="free"))||(AF==="noreview"&&!a.review));
    const q=AQ.toLowerCase().trim();if(q)f=f.filter(a=>(a.name+" "+a.email+" "+a.school+" "+a.target).toLowerCase().includes(q));
    const key={joined:a=>-Date.parse(a.joined),xp:a=>-a.xp,levels:a=>-a.levels,days:a=>-a.daysActive,last:a=>-(a.lastActive||0),name:a=>(a.name||a.email).toLowerCase()}[ASORT]||(a=>-Date.parse(a.joined));
    f.sort((a,b)=>{const x=key(a),y=key(b);return x<y?-1:x>y?1:0});
    const th=(k,l,c)=>`<th${c?` class="${c}"`:""}>${k?`<button type="button" data-as="${k}" style="all:unset;cursor:pointer">${l}${ASORT===k?" ▾":""}</button>`:l}</th>`;
    return f.length?`<table class="ms-tbl"><thead><tr>${th("joined","Joined")}${th("name","Name")}${th("","Email")}${th("","School · grad")}${th("","Going for")}${th("","Came from")}${th("levels","Levels","n")}${th("xp","XP","n")}${th("days","Days active","n")}${th("","Streak","n")}${th("","Friends","n")}${th("last","Last active")}${th("","Pro")}${th("","Review")}${th("","Sunday email")}${th("","")}</tr></thead><tbody>${f.map(a=>`<tr>
      <td>${new Date(a.joined).toLocaleDateString(undefined,{month:"short",day:"numeric"})} <span class="note">${agoD(a.joined)}</span>${(a.joined||"").slice(0,10)>=since?' <span class="ch up">new</span>':""}</td>
      <td><b>${esc(a.name||"(no name)")}</b>${a.confirmed?"":' <span class="ch dn" title="Email not confirmed">unconfirmed</span>'}</td><td>${esc(a.email)}</td>
      <td>${esc(a.school||"–")}${a.grad?` · ${esc(a.grad)}`:""}</td><td>${esc(a.target||"–")}</td>
      <td>${esc(SRCN(a.src))}${a.cmp?` · ${esc(a.cmp)}`:""}${a.nudge?` <span class="note">(${esc(a.nudge)})</span>`:""}${a.place?`<br><span class="note">${esc(a.place)}${a.device?" · "+esc(a.device):""}</span>`:""}</td>
      <td class="n">${a.levels}</td><td class="n">${a.xp.toLocaleString()}</td><td class="n">${a.daysActive}</td><td class="n">${a.streak?a.streak+"🔥":"–"}</td><td class="n">${a.friends}</td>
      <td>${agoD(a.lastActive||a.lastSignIn)}</td><td>${proTxt(a)}</td><td>${a.review?"★".repeat(a.review.rating)+(a.review.about?` <span class="note">${esc(a.review.about)}</span>`:""):"–"}</td>
      <td>${a.sunday==="active"?"✓":a.sunday?"unsubscribed":"–"}${a.promoOff?' <span class="note">no promos</span>':""}</td>
      <td><button class="ghost outline sm" data-grant="${esc(a.id)}" data-days="30">Give 30d Pro</button></td></tr>`).join("")}</tbody></table>`:`<p class="note">No accounts match.</p>`}
  function bindAccts(){const t=document.getElementById("acT");if(!t)return;const draw2=()=>{t.innerHTML=acctRows();t.querySelectorAll("[data-as]").forEach(b=>b.onclick=()=>{ASORT=b.dataset.as;draw2()})};draw2();
    document.querySelectorAll("#acF [data-af]").forEach(b=>b.onclick=()=>{AF=b.dataset.af;document.querySelectorAll("#acF [data-af]").forEach(x=>x.setAttribute("aria-pressed",x===b));draw2()});
    const q=document.getElementById("acQ");if(q)q.oninput=e=>{AQ=e.target.value;draw2()}}
  function draw(){const body=document.getElementById("msBody");if(!body||!CACHE)return;
    const {V:V0,names,players,accts,pro}=CACHE,N=RANGE,today=dayStr(new Date()),yest=dayStr(new Date(Date.now()-864e5));
    const cut=n=>dayStr(new Date(Date.now()-(n-1)*864e5));
    const fl=(a,skip)=>a.filter(v=>(skip==="src"||!FILT.src||srcName(v.src||v.ref)===FILT.src)&&(skip==="dev"||!FILT.dev||v.dev===FILT.dev));
    const V=fl(V0);
    const cur=V.filter(v=>v.d>=cut(N)),prev=V.filter(v=>v.d>=cut(2*N)&&v.d<cut(N));
    const people=a=>new Set(a.map(v=>v.vid)).size,fresh=a=>a.filter(v=>v.first===v.d).length;
    const signed=a=>a.filter(v=>v.acct).length,phone=a=>a.filter(v=>v.dev==="Phone").length;
    const CN=Math.max(N,7),dayS=i=>dayStr(new Date(Date.now()-i*864e5));
    const days=[];for(let i=CN-1;i>=0;i--){const d=dayS(i),dv=V.filter(v=>v.d===d);days.push([d,dv.length,fresh(dv),people(dv)])}
    const metOf=dv=>METRIC==="visits"?dv.length:METRIC==="people"?people(dv):fresh(dv);
    const curS=days.map(d=>METRIC==="visits"?d[1]:METRIC==="people"?d[3]:d[2]),prvS=[];for(let i=CN-1;i>=0;i--)prvS.push(metOf(V.filter(v=>v.d===dayS(i+CN))));
    const LC=lineChart(curS,prvS,days.map(d=>d[0]),MET[METRIC]);
    const hours=Array(24).fill(0);cur.forEach(v=>{const h=etHour(v.t);if(h>=0)hours[h]++});const hm=Math.max(1,...hours);
    const peak=hours.indexOf(Math.max(...hours));
    const srcs=tally(cur,v=>srcName(v.src||v.ref),8),srcsU=tally(fl(V0.filter(v=>v.d>=cut(N)),"src"),v=>srcName(v.src||v.ref),8),devsU=tally(fl(V0.filter(v=>v.d>=cut(N)),"dev"),v=>v.dev);
    const tk=cur.filter(v=>/tiktok/.test(v.src||v.ref||"")).length;
    const newAccts=accts.filter(a=>a.first>=cut(N)).length,prevAccts=accts.filter(a=>a.first>=cut(2*N)&&a.first<cut(N)).length;
    const act=ms=>accts.filter(a=>Date.now()-a.t<ms).length;
    const returning=cur.length-fresh(cur);
    /* plain-English takeaways */
    const ins=[];
    if(cur.length){ins.push(`<b>${people(cur)}</b> different people visited ${N===1?"today so far":"in the last "+N+" days"}${prev.length?`, ${people(cur)>=people(prev)?"up":"down"} from ${people(prev)} ${N===1?"yesterday (full day)":"the "+N+" days before"}`:""}.`);
      if(srcs[0])ins.push(`Most came from <b>${esc(srcs[0][0])}</b> (${pct(srcs[0][1],cur.length)}% of visits).`);
      if(tk)ins.push(`TikTok sent <b>${tk}</b> visits${CACHE&&cur.some(v=>v.cmp)?`. Best post: <b>${esc(tally(cur.filter(v=>v.cmp),v=>v.cmp,1)[0][0])}</b>`:""}.`);
      if(hours[peak])ins.push(`Busiest hour: <b>${hr(peak)}–${hr((peak+1)%24)} ET</b>.`);
      ins.push(`${pct(returning,cur.length)}% of visits were people coming back; ${pct(phone(cur),cur.length)}% were on phones.`)}
    /* "Today" vs yesterday up to the same time (comparing a partial day with a full one always looked like a drop) */
    const prevCmp=N===1?prev.filter(v=>!v.t||v.t<=Date.now()-864e5):prev;
    const facts=[];if(cur.length){
      const pc=people(cur),pp=people(prevCmp),dch=pp?Math.round((pc-pp)/pp*100):null;
      facts.push(fact("👥",pc.toLocaleString(),`people visited ${N===1?"today":"in "+N+" days"}${dch===null?"":`, ${dch>=0?"up":"down"} ${Math.abs(dch)}% vs ${N===1?"yesterday at this time":"the "+N+" days before"}`}`,dch===null?"":dch>=0?"up":"dn"));
      if(srcs[0])facts.push(fact("📣",pct(srcs[0][1],cur.length)+"%",`of visits came from <b>${esc(srcs[0][0])}</b>${srcs[1]?`, then ${esc(srcs[1][0])} (${pct(srcs[1][1],cur.length)}%)`:""}`));
      const inR=days.slice(-N);const bd=inR.reduce((m,d)=>d[1]>m[1]?d:m,["",0]);
      if(N>1&&bd[1])facts.push(fact("🏆",bd[1]+" visits",`best day: <b>${new Date(bd[0]+"T12:00:00").toLocaleDateString(undefined,{weekday:"short",month:"short",day:"numeric"})}</b>`));
      if(hours[peak])facts.push(fact("⏰",hr(peak)+"–"+hr((peak+1)%24),`busiest hour (ET), ${pct(hours[peak],cur.length)}% of visits`));
      const fr=fresh(cur);if(fr)facts.push(fact("✍️",pct(newAccts,fr)+"%",`of new visitors made an account (${newAccts} of ${fr})`,pct(newAccts,fr)>=5?"up":""));
      facts.push(fact("📱",pct(phone(cur),cur.length)+"%",`of visits were on phones`));
      facts.push(fact("🔁",pct(returning,cur.length)+"%",`of visits were people coming back`));
      const tg=tally(cur.filter(v=>/^\/guides\//.test(v.p||"")),v=>PAGE_NAME(v.p).replace("Guide: ",""),1)[0];
      if(tg)facts.push(fact("📘",tg[1]+" landings",`top guide: <b>${esc(tg[0])}</b>`))}
    const t5=(label,val,c,sp)=>`<div class="ms-tile"><b>${val}${c||""}</b><span>${label}</span>${sp||""}</div>`;
    const sp0=scroller(body),sc0=sp0?sp0.scrollTop:0;
    const H=holistic(cur,prev,N,cut),HM=heat(cur,N,cut);
    const PRc={monthly:9.99,yearly:69.99/12,max:19.99,maxyearly:129.99/12,founding:49/12,season:29/4,trial:0},mrr=(CACHE.bill||[]).reduce((n,b)=>n+(PRc[b.plan]??0),0);
    const kpi=(l,v,c,sp)=>`<div class="mx-kpi"><span>${l}</span><b>${v}</b>${c||""}${sp||""}</div>`;
    const range=N===1?"today":"last "+N+" days";
    body.innerHTML=`
     <div class="ms-top"><div class="ms-seg" role="group" aria-label="Date range">${[[1,"Today"],[7,"7 days"],[14,"14 days"],[30,"30 days"],[60,"60 days"]].map(([n,l])=>`<button type="button" data-r="${n}" aria-pressed="${n===N}">${l}</button>`).join("")}</div>
      <div style="display:flex;gap:8px"><button class="btn sm" id="msCsv">Download CSV</button><button class="btn sm" id="msRefresh">Refresh</button></div></div>
     ${(FILT.src||FILT.dev)?`<div class="ms-sec" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><span class="note" style="margin:0">Filtering visits (accounts and money aren't filtered):</span>${FILT.src?`<button type="button" class="ms-chip" data-clr="src">${esc(FILT.src)} ✕</button>`:""}${FILT.dev?`<button type="button" class="ms-chip" data-clr="dev">${esc(FILT.dev)} ✕</button>`:""}</div>`:`<p class="ms-hint">Tip: tap a traffic source or device below to filter the whole page.</p>`}

     ${acctSection(N,cut)}
     <div class="mx-kpis">${kpi("People",people(cur).toLocaleString(),chg(people(cur),people(prevCmp)),spark(days.map(d=>d[3])))}${kpi("New people",fresh(cur).toLocaleString(),chg(fresh(cur),fresh(prevCmp)),spark(days.map(d=>d[2])))}${kpi(CACHE.acc?"New accounts":"New accounts (est.)",newAccts,chg(newAccts,prevAccts))}${kpi("Paying Pro",pro)}${kpi("Est. monthly revenue","$"+mrr.toFixed(0))}</div>
     <p class="ms-hint" style="margin-top:6px">${range} · % change vs ${N===1?"yesterday up to this time":"the "+N+" days before"}</p>
     <div id="msPulse"></div>
     ${facts.length?`<div class="ms-sec"><h3>Key facts <small>${range}</small></h3><div class="mx-facts">${facts.join("")}</div></div>`:""}
     <div class="ms-sec"><h3>Traffic over time <small>last ${CN} days vs the ${CN} before · ET · hover or tap the chart</small></h3>
      <div class="ms-top" style="margin:12px 0 6px"><div class="ms-seg ms-mseg" role="group" aria-label="Chart metric">${Object.entries(MET).map(([k,l])=>`<button type="button" data-m="${k}" aria-pressed="${k===METRIC}">${l}</button>`).join("")}</div></div>
      ${LC.html}
      <div class="ms-leg"><span>${MET[METRIC]}</span><span class="pv">Previous ${CN} days</span></div></div>
     <div class="ms-sec"><h3>When people visit <small>average visits per weekday × hour, ET · ${N} days · darker = busier</small></h3>${HM.html}<p class="ms-hint">Busiest slot: <b>${HM.best}</b> · busiest day: <b>${HM.bestDay}</b>. Post on social just before these.</p></div>
     <div id="msPro"></div>
     <div id="msPartners"></div>
     ${H.funnel}
     <div class="ms-grid2">
      <div class="ms-sec"><h3>Where they come from <small>${N} days · tap to filter</small></h3>${donut(srcsU,"visits")}${rows(srcsU,0,"src")}</div>
      <div class="ms-sec"><h3>Sign-ups by post <small>${N} days · from utm_campaign link tags · most sign-ups first</small></h3>${(()=>{const m={};cur.filter(v=>v.cmp).forEach(v=>{const k=v.cmp+(v.src?" · "+v.src:"");const r=m[k]=m[k]||[0,0];r[0]++;if(v.ev&&v.ev.signup)r[1]++});
      const L=Object.entries(m).sort((x,y)=>y[1][1]-x[1][1]||y[1][0]-x[1][0]).slice(0,12);
      return L.length?`<table class="ms-tbl"><thead><tr><th>Post (topic · network)</th><th>Visits</th><th>Sign-ups</th><th>Rate</th></tr></thead><tbody>${L.map(([k,[vi,su]])=>`<tr><td>${esc(k)}</td><td>${vi}</td><td>${su}</td><td>${Math.round(100*su/vi)}%</td></tr>`).join("")}</tbody></table>`:`<p class="note">No tagged visits yet. Posts now link to mnaprep.com/?utm_source=tiktok&amp;utm_campaign=topic, so rows show up as tagged posts go live.</p>`})()}</div>
      <div class="ms-sec"><h3>First page they landed on</h3>${rows(tally(cur,v=>PAGE_NAME(v.p),8))}</div>
      <div class="ms-sec"><h3>Where they are</h3>${rows(tally(cur,v=>v.cc==="US"?(v.region||"United States"):(v.country||v.cc),8))}</div>
      <div class="ms-sec"><h3>Top cities</h3>${rows(tally(cur,v=>v.city?(v.city+(v.cc==="US"&&v.region?", "+v.region:"")):"",8))}</div>
      <div class="ms-sec"><h3>Device <small>tap to filter</small></h3>${donut(devsU,"visits")}${rows(devsU,0,"dev")}</div></div>
     ${H.nudges}
     ${(()=>{const agg={};let tot=0;const ppl=new Set();cur.forEach(v=>{if(!v.time)return;ppl.add(v.vid);for(const [k,x] of Object.entries(v.time)){const a=agg[k]=agg[k]||{s:0,p:new Set()};a.s+=+x||0;a.p.add(v.vid);tot+=+x||0}});
       const nice=k=>{const L=(typeof PANE_LABEL!=="undefined"&&PANE_LABEL)||{};const cap=w=>w.charAt(0).toUpperCase()+w.slice(1);return k.split(" › ").map((w,i)=>i?(L[w]||cap(w)):cap(w)).join(" › ")};
       const fm=x=>x>=3600?(x/3600).toFixed(1)+" hr":x>=60?Math.round(x/60)+" min":Math.round(x)+" sec";
       const list=Object.entries(agg).map(([k,a])=>({k,s:a.s,p:a.p.size,avg:a.s/a.p.size}));
       if(!list.length)return `<div class="ms-sec"><h3>Time spent <small>${N} days</small></h3><p class="note">No time data yet. It starts counting from today: active time per section, only while the page is open and being used.</p></div>`;
       const most=list.slice().sort((a,b)=>b.s-a.s).slice(0,8),least=list.slice().sort((a,b)=>a.s-b.s).slice(0,8),mx=Math.max(...most.map(x=>x.s));
       const row=x=>`<div class="ms-row" style="grid-template-columns:minmax(0,1fr) 80px 66px"><span title="${esc(x.k)}">${esc(nice(x.k))}</span><span class="tr"><i style="width:${Math.max(3,x.s/mx*100).toFixed(0)}%"></i></span><b>${fm(x.s)}</b></div><div class="note" style="margin:-4px 0 6px;font-size:11.5px">${x.p} ${x.p===1?"person":"people"} · ${fm(x.avg)} avg each</div>`;
       return `<div class="ms-sec"><h3>Time spent <small>${N} days · active time only</small></h3>
        <div class="ms-tiles"><div class="ms-tile"><b>${fm(tot/Math.max(1,ppl.size))}</b><span>Avg time per visitor</span></div><div class="ms-tile"><b>${fm(tot)}</b><span>Total time on site</span></div><div class="ms-tile"><b>${esc(nice(most[0].k).split(" › ").pop())}</b><span>Most-used section</span></div><div class="ms-tile"><b>${list.length}</b><span>Sections visited</span></div></div>
        <div class="ms-grid2" style="margin-top:12px"><div><h3 style="font-size:14px">🔥 Most time spent</h3>${most.map(row).join("")}</div><div><h3 style="font-size:14px">🧊 Least time spent</h3>${least.map(row).join("")}</div></div></div>`})()}
     ${H.money}
     <div class="ms-sec"><h3>Accounts</h3>
      <div class="ms-tiles five">${t5("Total accounts",accts.length)}${t5(`New, ${N} days`,newAccts,chg(newAccts,prevAccts))}${t5("Active 24h",act(864e5))}${t5("Active 7 days",act(7*864e5))}${t5("Paying Pro",pro)}</div>
      <p class="note" style="margin-top:8px">${cur.length?`About <b>${pct(newAccts,Math.max(1,fresh(cur)))}%</b> of new visitors made an account in this period.`:""}</p></div>
     <div class="ms-sec"><h3>Account history <small>rebuilt from saved progress · back to launch</small></h3>${(()=>{const all=[...new Set(accts.flatMap(a=>a.days))].sort();if(!all.length)return`<p class="note">No dated activity yet.</p>`;
       const start=all[0],list=[];for(let t=Date.parse(start+"T12:00:00");t<=Date.now();t+=864e5){const d=dayStr(new Date(t));list.push([d,accts.filter(a=>a.days.includes(d)).length,accts.filter(a=>a.first===d).length])}
       const L=list.slice(-Math.max(N,14)),m=Math.max(1,...L.map(x=>x[1]));const tot=accts.filter(a=>a.first).length;
       return `<div class="ms-tiles"><div class="ms-tile"><b>${start.slice(5).replace("-","/")}</b><span>First activity</span></div><div class="ms-tile"><b>${tot}</b><span>Accounts that used it</span></div><div class="ms-tile"><b>${Math.max(...list.map(x=>x[1]))}</b><span>Best day (active)</span></div><div class="ms-tile"><b>${(accts.reduce((n,a)=>n+a.days.length,0)/Math.max(1,tot)).toFixed(1)}</b><span>Avg days active</span></div></div>
       <div class="ms-bars" role="img" aria-label="Active accounts per day">${L.map(([d,n,f])=>`<div class="ms-bar" data-tip="${d}: ${n} active · ${f} new · ${n-f} returning"><em>${n||""}</em><span class="stk" style="height:${(n/m*100).toFixed(0)}%">${f?`<i class="nw" style="height:${(f/Math.max(1,n)*100).toFixed(0)}%"></i>`:""}<i style="flex:1"></i></span></div>`).join("")}</div>
       <div class="ms-days">${L.map(([d])=>`<span>${L.length>14?(+d.slice(8)%2?"":+d.slice(8)):+d.slice(8)}</span>`).join("")}</div>
       <div class="ms-leg"><span class="nw">New accounts</span><span>Returning accounts</span></div>`})()}</div>
     ${H.eng}
     <div class="ms-sec"><h3>Email list <small>Sunday curveball email</small></h3>${(()=>{const S2=CACHE.subs||[],act2=S2.filter(x=>x.status==="active"),nw=act2.filter(x=>(x.t||"").slice(0,10)>=cut(N)).length;
       return `<div class="ms-tiles"><div class="ms-tile"><b>${act2.length}</b><span>Subscribers</span></div><div class="ms-tile"><b>${nw}</b><span>New, ${N} days</span></div><div class="ms-tile"><b>${S2.length-act2.length}</b><span>Unsubscribed</span></div><div class="ms-tile"><b>${(tally(act2,x=>(x.src||"").split(":")[0],1)[0]||["–"])[0]}</b><span>Top signup spot</span></div></div>
       <div style="margin-top:10px;display:flex;gap:8px;align-items:center;flex-wrap:wrap"><button class="btn sm" id="msTestMail">Send me this week's email</button><span class="note" id="msTestMsg"></span> <button class="btn sm" type="button" id="msStuck">Stuck sign-ups</button><span class="note" id="msStuckMsg"></span></div>
       <div style="margin-top:14px;border-top:1px solid var(--rule);padding-top:12px"><b style="font-size:14px">"Review M&amp;A Prep, get 1 free Pro day" email</b><p class="note" style="margin:4px 0 8px">Goes to every confirmed account that hasn't reviewed, unsubscribed or already gotten it. Never sends twice.</p>
       <div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn sm" type="button" id="rvPrev">Preview</button><button class="ghost outline sm" type="button" id="rvTest">Send test to me</button><button class="ghost outline sm" type="button" id="rvSend" disabled>Send to everyone</button></div><div id="rvOut" class="note" style="margin-top:8px"></div></div>`})()}</div>
     ${H.voice}
     ${H.content}
     <details class="mx-more"><summary>More: free Pro requests, schools, other dashboards</summary>
     <div class="ms-sec"><h3>Top schools <small>players on the leaderboard</small></h3>${rows(tally(Object.values(players),p=>(p.school||"").trim(),8))}</div>
     ${H.reqSec}
     ${H.links}
     </details>
     <p class="note" style="margin-top:14px">Visits = one per person per day. Your own visits aren't counted. Counting started Nov 4, 2026. Loaded ${new Date(CACHE.at).toLocaleTimeString([],{hour:"numeric",minute:"2-digit"})}.</p>`;
    const accRows=q=>{q=(q||"").toLowerCase().trim();const L=accts.filter(a=>{if(!q)return true;const p=players[a.uid]||{};return((names[a.uid]||"")+" "+(p.school||"")).toLowerCase().includes(q)});
      return L.length?`<table class="ms-tbl"><thead><tr><th>Name</th><th>School</th><th class="n">XP</th><th class="n">Days active</th><th class="n">First seen</th><th class="n">Last seen</th><th></th></tr></thead><tbody>${L.slice(0,100).map(a=>{const p=players[a.uid]||{};return `<tr><td>${esc(names[a.uid]||"(no name)")}</td><td>${esc(p.school||"")}</td><td class="n">${p.xp||0}</td><td class="n">${a.days.length}</td><td class="n">${a.first?a.first.slice(5).replace("-","/"):""}</td><td class="n">${ago(a.t)}</td><td><button class="ghost outline sm" data-grant="${esc(a.uid)}" data-days="30" title="Give 30 days of Pro">+Pro</button></td></tr>`}).join("")}</tbody></table>${L.length>100?`<p class="note">Showing 100 of ${L.length}. Search to narrow it down.</p>`:""}`:`<p class="note">${q?"No matches.":"No accounts yet."}</p>`};
    
    bindAccts();
    body.querySelectorAll(".ms-seg [data-r]").forEach(b=>b.onclick=()=>{RANGE=+b.dataset.r;draw()});
    body.querySelectorAll(".ms-mseg button").forEach(b=>b.onclick=()=>{METRIC=b.dataset.m;draw()});
    body.querySelectorAll("[data-fk]").forEach(r=>{const go=()=>{const k=r.dataset.fk,v=r.dataset.fv;FILT[k]=FILT[k]===v?"":v;draw()};r.onclick=go;r.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();go()}}});
    body.querySelectorAll("[data-clr]").forEach(b=>b.onclick=()=>{FILT[b.dataset.clr]="";draw()});
    LC.bind(document.getElementById("msLine"));
    /* Dec 18, 2026: js/statspro.js draws the advanced sections (alerts, forecast, web vitals, retention, source quality) */
    try{document.dispatchEvent(new CustomEvent("ma-stats-drawn",{detail:{V0,V,cur,prev,N,cut,C:CACHE,FILT,h:{esc,rows,donut,srcName,pct,tally,PAGE_NAME,hr,etHour,dayStr}}}))}catch(e){}
    if(sp0)sp0.scrollTop=sc0;
    if(!matchMedia("(prefers-reduced-motion:reduce)").matches)body.querySelectorAll(".ms-tile b").forEach(b=>{const tn=b.firstChild;if(!tn||tn.nodeType!==3||!/^\d[\d,]*$/.test(tn.nodeValue))return;const to=+tn.nodeValue.replace(/,/g,""),com=tn.nodeValue.includes(","),t0=performance.now();if(to<2)return;const tk=t=>{const k=Math.min(1,(t-t0)/600),v=Math.round(to*(1-Math.pow(1-k,3)));tn.nodeValue=com?v.toLocaleString():String(v);if(k<1)requestAnimationFrame(tk)};requestAnimationFrame(tk)});
    document.getElementById("msRefresh").onclick=openStats;
    {const tb=document.getElementById("msTestMail");if(tb)tb.onclick=async()=>{const msg=document.getElementById("msTestMsg");tb.disabled=true;msg.textContent="Sending…";
      try{const tok=A.session&&A.session.access_token||(await sb.auth.getSession()).data.session.access_token;const r=await fetch("/.netlify/functions/email-test",{method:"POST",headers:{Authorization:"Bearer "+tok}});const j=await r.json().catch(()=>({}));
        msg.textContent=r.ok?`Sent to ${j.to}. Check your inbox.`:(j.error||"Couldn't send.")}catch(e){msg.textContent="Couldn't send."}tb.disabled=false}}
    {const tok=async()=>A.session&&A.session.access_token||(await sb.auth.getSession()).data.session.access_token;
      const call=async(fn,body)=>{const r=await fetch("/.netlify/functions/"+fn,{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+(await tok())},body:JSON.stringify(body)});return [r,await r.json().catch(()=>({}))]};
      const out=document.getElementById("rvOut"),pv=document.getElementById("rvPrev"),ts=document.getElementById("rvTest"),sd=document.getElementById("rvSend");let n=null;
      if(pv)pv.onclick=async()=>{out.textContent="Counting recipients…";try{const [r,j]=await call("review-email",{mode:"preview"});if(!r.ok){out.textContent=j.error||"Couldn't preview";return}
        n=j.willSend;const sk=j.skip||{};out.innerHTML=`<b>${j.willSend}</b> will get it (of ${j.accounts} accounts). Skipped: ${sk.reviewed||0} already reviewed, ${sk.optedOut||0} unsubscribed, ${sk.alreadySent||0} already sent, ${sk.unconfirmed||0} unconfirmed email, ${sk.banned||0} banned.${(j.missing||[]).length?`<br><b style="color:var(--bad)">Can't send yet. Missing Netlify settings: ${esc(j.missing.join(", "))}</b>`:""}<iframe title="Email preview" style="display:block;width:100%;height:520px;border:1px solid var(--rule);border-radius:6px;margin-top:8px;background:#fff" sandbox></iframe>`;
        out.querySelector("iframe").srcdoc=j.sample||"";sd.disabled=!!(j.missing||[]).length||!n;sd.textContent=n?`Send to ${n} people`:"Nobody to send to"}catch(e){out.textContent="Couldn't preview"}};
      if(ts)ts.onclick=async()=>{out.textContent="Sending you a test…";try{const [r,j]=await call("review-email",{mode:"test"});out.textContent=r.ok?`Test sent to ${j.to}. Check your inbox.`:(j.error||"Couldn't send")}catch(e){out.textContent="Couldn't send"}};
      if(sd)sd.onclick=async()=>{if(!n)return;const typed=prompt(`This emails ${n} people and can't be undone.\nType ${n} to confirm:`);if(String(typed||"").trim()!==String(n)){out.textContent="Cancelled. Nothing sent.";return}
        sd.disabled=true;try{const [r]=await call("review-email-background",{confirm:"SEND "+n});out.textContent=r.status===202||r.ok?`Sending to ${n} people in the background (a few minutes). Preview again later: the count drops as they go out.`:"Couldn't start the send"}catch(e){out.textContent="Couldn't start the send"}}}
    {const sb2=document.getElementById("msStuck");if(sb2)sb2.onclick=async()=>{const msg=document.getElementById("msStuckMsg");msg.textContent="Checking…";
      try{const tok=A.session&&A.session.access_token||(await sb.auth.getSession()).data.session.access_token;const r=await fetch("/.netlify/functions/stuck",{headers:{Authorization:"Bearer "+tok}});const j=await r.json();
        msg.textContent=r.ok?`${j.stuck} of ${j.total} accounts never got in${j.stuck?": "+j.list.map(x=>x.email).join(", "):""}`:(j.error||"Couldn't check.")}catch(e){msg.textContent="Couldn't check."}}}
    document.getElementById("msCsv").onclick=()=>{const cols=["d","t","p","src","cmp","ref","dev","country","region","city","first","acct"];
      const csv=[cols.join(",")].concat(cur.map(v=>cols.map(c=>`"${String(v[c]??"").replace(/"/g,'""')}"`).join(","))).join("\n");
      const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));a.download=`mnaprep-visits-${N}d-${today}.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}}
  window.maStats=()=>owner&&openStats();
  /* quiet reload for auto-refresh: no "Loading…" flash, keeps range, filters and scroll */
  window.__maStatsReload=async()=>{if(!owner||!document.getElementById("msBody"))return false;try{CACHE=await load();draw();return true}catch(e){return false}};

  /* ---------- Partners (Dec 22, 2026): every creator code, sign-ups, Pro conversions, money. Owner-only server call. ---------- */
  let PART=null,partAt=0,partBusy=false;
  async function partners(){const el=document.getElementById("msPartners");if(!el)return;
    const paint=()=>{if(!PART){el.innerHTML="";return}const L=PART,usd=c=>"$"+((c||0)/100).toFixed(2),T=L.reduce((t,r)=>{t.s+=r.signups;t.p+=r.pro;t.e+=r.earnedCents;t.v+=r.visitors30;return t},{s:0,p:0,e:0,v:0});
      el.innerHTML=`<div class="ms-sec"><h3>Partners <small>creator codes · sign-ups credited to each code · Pro = paid with the code · link visitors 30 days</small></h3>
      <p class="ms-hint">${L.length} codes · ${T.v} link visitors · <b>${T.s}</b> sign-ups · <b>${T.p}</b> Pro · ${usd(T.e)} earned by partners</p>
      <div style="overflow-x:auto"><table class="ms-t" style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr><th align="left">Code</th><th align="left">Name</th><th align="right">Visitors 30d</th><th align="right">Sign-ups</th><th align="right">30d</th><th align="right">Pro</th><th align="right">Earned</th><th align="right">Sent</th><th align="right">Owed</th><th></th></tr></thead><tbody>
      ${L.map(r=>`<tr><td><b>${esc(r.code)}</b>${r.claimed?"":` <small class="note">unclaimed</small>`}</td><td>${esc(r.name)}</td><td align="right">${r.visitors30}</td><td align="right">${r.signups}</td><td align="right">${r.signups30}</td><td align="right">${r.pro}</td><td align="right">${usd(r.earnedCents)}</td><td align="right">${usd(r.paidCents)}</td><td align="right">${usd(r.holdCents+r.readyCents)}</td><td><a href="/partner/?as=${encodeURIComponent(r.code)}" target="_blank" rel="noopener">View</a></td></tr>`).join("")}
      </tbody></table></div></div>`};
    paint();if(partBusy||(PART&&Date.now()-partAt<300000))return;partBusy=true;
    try{const tok=A.session&&A.session.access_token||(await sb.auth.getSession()).data.session.access_token;
      const r=await fetch("/.netlify/functions/partner",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+tok},body:JSON.stringify({action:"overview"})});
      const j=await r.json().catch(()=>({}));if(j.ok){PART=j.partners||[];partAt=Date.now()}}catch(e){}partBusy=false;paint()}
  document.addEventListener("ma-stats-drawn",()=>{try{partners()}catch(e){console.error(e)}});
})();

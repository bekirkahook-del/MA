/* Cloudflare Web Analytics: cookieless page-view counts. Skipped for the owner's browser and for GPC / Do Not Track visitors. */
(function(){
  try{
    if(localStorage.getItem("ma-notrack")||navigator.globalPrivacyControl||navigator.doNotTrack==="1")return;
    const s=document.createElement("script");s.defer=true;s.src="https://static.cloudflareinsights.com/beacon.min.js";
    s.setAttribute("data-cf-beacon",'{"token": "38fdc8ce664b46db9b6eae0572c776cc"}');document.head.appendChild(s);
  }catch(e){}
})();
/* Reliable sender (Dec 1, 2026): every analytics call goes through maSend. A send that fails is kept in localStorage and retried
   (next page load, or the moment the phone is back online). Each payload has a nonce so the server never counts a retry twice. */
(function(){
  try{
    const K="ma-outbox",rd=()=>{try{return JSON.parse(localStorage.getItem(K)||"[]")||[]}catch(e){return[]}},wr=a=>{try{localStorage.setItem(K,JSON.stringify(a.slice(-25)))}catch(e){}};
    const post=body=>fetch("/.netlify/functions/hit",{method:"POST",headers:{"Content-Type":"application/json"},body,keepalive:true}).then(r=>{if(r.status>=500)throw 0;return r});
    const keep=body=>{const q=rd();q.push(body);wr(q)};
    window.maSend=function(obj){try{obj.n=obj.n||Math.random().toString(36).slice(2,10);const body=JSON.stringify(obj);return post(body).catch(()=>keep(body))}catch(e){}};
    const drain=()=>{const q=rd();if(!q.length)return;wr([]);q.forEach(b=>post(b).catch(()=>keep(b)))};
    addEventListener("online",drain);setTimeout(drain,1500);
  }catch(e){}
})();
/* Counts one visit per visitor per day for the owner's stats page. No cookies, no third parties:
   a random id in localStorage, the page, where they came from, and the device type. */
(function(){
  try{
    if(localStorage.getItem("ma-notrack")||navigator.globalPrivacyControl||navigator.doNotTrack==="1")return; /* the owner's own browser */
    const day=new Date().toLocaleDateString("en-CA",{timeZone:"America/New_York"});
    let v=localStorage.getItem("ma-vid");if(!v){v=Math.random().toString(36).slice(2,10)+Date.now().toString(36);localStorage.setItem("ma-vid",v)}
    let f=localStorage.getItem("ma-vfirst");if(!f){f=day;localStorage.setItem("ma-vfirst",f)}
    if(localStorage.getItem("ma-vday")===day)return;
    const q=new URLSearchParams(location.search);
    const a=!!localStorage.getItem("sb-nbakxpnhcfzdosbzbupd-auth-token");
    /* remember where they came from (the wall and in-app browsers can lose the URL later) */
    try{const us=(q.get("utm_source")||"").toLowerCase().replace(/[^a-z0-9_-]/g,"").slice(0,20),uc=(q.get("utm_campaign")||"").toLowerCase().replace(/[^a-z0-9_-]/g,"").slice(0,40);
      if(us||uc)localStorage.setItem("ma-utm",JSON.stringify({s:us,c:uc,at:Date.now()}))}catch(e){}
    let U={};try{U=JSON.parse(localStorage.getItem("ma-utm")||"{}")||{}}catch(e){}
    const iab=/FBAN|FBAV|FB_IAB|FBIOS|Instagram|musical_ly|BytedanceWebview|TikTok|Snapchat|\bLine\/|Twitter|LinkedInApp/i.test(navigator.userAgent||"");
    const body=JSON.stringify({v,f,a,p:location.pathname,r:document.referrer,src:q.get("utm_source")||U.s||"",cmp:q.get("utm_campaign")||U.c||"",iab,sw:innerWidth,lang:navigator.language||""});
    const go=()=>fetch("/.netlify/functions/hit",{method:"POST",headers:{"Content-Type":"application/json"},body,keepalive:true})
      .then(r=>{if(r.ok)localStorage.setItem("ma-vday",day)}).catch(()=>{});
    if(document.prerendering)document.addEventListener("prerenderingchange",go,{once:true});else go();
  }catch(e){}
})();
/* Time spent: counts active seconds per section (only while the tab is visible and the visitor did something in the
   last minute) and sends small totals to the same counter. Used for the "time spent" ranking on the owner's stats. */
(function(){
  try{
    if(localStorage.getItem("ma-notrack")||navigator.globalPrivacyControl||navigator.doNotTrack==="1")return;
    const v=localStorage.getItem("ma-vid");if(!v)return;
    let last=Date.now(),buf={},n=0;
    ["mousemove","keydown","scroll","touchstart","click"].forEach(e=>addEventListener(e,()=>{last=Date.now()},{passive:true}));
    const where=()=>{try{
      if(/^\/guides\//.test(location.pathname))return "Guide: "+(location.pathname.split("/")[2]||"index").replace(/-/g," ");
      const view=document.querySelector(".view:not([hidden])"),vn=view?view.dataset.view:"page";
      const ov=document.getElementById("overlay");
      if(ov&&!ov.hidden){const lb=(ov.querySelector(".label")||{}).textContent||"";const h=(ov.querySelector("h2")||{}).textContent||"";
        const t=(lb.split("·")[0]||h).replace(/[0-9]+/g,"").replace(/\s+/g," ").trim().slice(0,40);return vn+" › "+(t||"pop-up")}
      const pane=view&&[...view.querySelectorAll("[data-pane]")].find(x=>!x.hidden);return vn+(pane?" › "+pane.dataset.pane:"")}catch(e){return "page"}};
    setInterval(()=>{if(document.visibilityState!=="visible"||Date.now()-last>60000)return;const k=where();buf[k]=(buf[k]||0)+5;n+=5;if(n>=120)flush()},5000);
    const flush=()=>{if(!n)return;let U={};try{U=JSON.parse(localStorage.getItem("ma-utm")||"{}")||{}}catch(e){}
      const o={v,time:buf,f:localStorage.getItem("ma-vfirst")||"",a:!!localStorage.getItem("sb-nbakxpnhcfzdosbzbupd-auth-token"),p:location.pathname,r:document.referrer,src:U.s||"",cmp:U.c||"",w:where()};buf={};n=0;
      try{window.maSend?window.maSend(o):fetch("/.netlify/functions/hit",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(o),keepalive:true}).catch(()=>{})}catch(e){}};
    addEventListener("visibilitychange",()=>{if(document.visibilityState==="hidden")flush()});addEventListener("pagehide",flush);
  }catch(e){}
})();

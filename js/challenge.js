/* Dec 18, 2026 (Bekir: "we must grow exponentially"). Share-and-challenge loop.
   Before this, invites were nearly zero: 5 ref landings ever for 39 accounts, and guests (most players) were never asked to share.
   1) Share: when anyone (guest or signed in) clears a level, the result panel gets "Challenge a friend". It shares a story card
      (phones) or the link, pointing at mnaprep.com/?ch=<track>-<level>&s=<stars>, plus ?ref=<code> for signed-in players, so the
      existing referral reward (3 friends who clear Level 1 = 7 days of Pro, refer.mjs) still pays the sharer.
   2) Land: a visitor on a ?ch= link goes straight into that level's brief (any browser), with "Your friend got N stars. Beat it."
      If that level isn't open for them yet, they start the same track's Level 1; if the track is locked, Level 1 of the site.
   3) Close the loop: when they finish the challenged level they see win / lose and get their own "Challenge someone" button.
   Events: ch_btn_shown, ch_share (+ ch_share_card / ch_share_link / ch_share_copy), ch_land, ch_open, ch_open_fallback,
   ch_done_win / ch_done_tie / ch_done_lose. The number to watch: ch_land per ch_share (and sign-ups from ch_land). */
(function(){
  const LSg=k=>{try{return localStorage.getItem(k)}catch(e){return null}},LSs=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
  const SSg=k=>{try{return sessionStorage.getItem(k)}catch(e){return null}},SSs=(k,v)=>{try{sessionStorage.setItem(k,v)}catch(e){}};
  const ev=n=>{(function f(k){if(window.maEv){try{maEv(n)}catch(e){}return}if(k<40)setTimeout(()=>f(k+1),250)})(0)};
  const has=()=>typeof TRACKS!=="undefined"&&typeof S!=="undefined";
  const trk=id=>{try{return TRACKS.find(t=>t.id===id)}catch(e){return null}};
  const stars=n=>"★".repeat(n)+"☆".repeat(Math.max(0,3-n));
  const st=document.createElement("style");
  st.textContent=`.ch-box{margin:14px 0 4px;padding:12px 14px;border:1px dashed var(--cobalt,#2448D8);border-radius:8px;text-align:center}
.ch-box p{margin:0 0 8px;font-size:14px;color:var(--ink-2,#4A5672)}.ch-box .ch-res{font-weight:700;color:var(--ink,#13203B);font-size:15px}
.ch-box button{font:inherit;font-weight:700;font-size:15px;background:var(--cobalt,#2448D8);color:#fff;border:0;border-radius:999px;padding:10px 20px;cursor:pointer}`;
  document.head.appendChild(st);

  let cur=null;
  /* ---------- 2) land: ?ch=<track>-<level>&s=<stars> ---------- */
  const q=new URLSearchParams(location.search),raw=(q.get("ch")||"").toLowerCase(),m=/^([a-z0-9]{1,6})-(\d{1,2})$/.exec(raw);
  if(m){const s=Math.max(0,Math.min(3,parseInt(q.get("s")||"0",10)||0));
    SSs("ma-ch",JSON.stringify({t:m[1],i:+m[2],s}));ev("ch_land");
    try{q.delete("ch");q.delete("s");history.replaceState(null,"",location.pathname+(q.toString()?"?"+q:"")+location.hash)}catch(e){}
    LSs("ma-iab-l1","1"); /* the challenge replaces the in-app Level 1 auto-start */
    const open=()=>{if(!has()||typeof showBrief!=="function"){return false}
      if(document.querySelector(".auth-ov")||!document.getElementById("panel"))return false;
      const c=JSON.parse(SSg("ma-ch")||"null");if(!c)return true;
      let tr=trk(c.t),i=c.i;
      const isOpen=(t,k)=>{try{return typeof levelOpen==="function"?levelOpen(t,k):k===0}catch(e){return k===0}};
      if(!tr||!tr.levels[i]){tr=null}
      if(tr&&!isOpen(tr,i)){i=0;if(!isOpen(tr,0))tr=null}
      if(!tr){const b=document.getElementById("landGo");if(b){try{b.click()}catch(e){}}ev("ch_open_fallback");SSs("ma-ch-key","");return true}
      SSs("ma-ch-key",tr.id+"-"+i);cur=tr.id+"-"+i;
      try{showBrief(tr,i);ev("ch_open")}catch(e){ev("ch_open_fallback");return true}
      setTimeout(()=>{try{if(c.s&&typeof toast==="function"&&tr.id===c.t&&i===c.i)toast(`Your friend got ${stars(c.s)} on this level. Beat it.`)}catch(e){}},500);
      return true};
    let n=0;(function tick(){let done=false;try{done=open()}catch(e){done=true}if(!done&&++n<40)setTimeout(tick,200)})();
  }

  /* ---------- 1) share + 3) result, on every level finish ---------- */
  /* the level being played: every level starts through showBrief(tr,i) */
  const wrapBrief=(k=0)=>{if(typeof window.showBrief==="function"&&!window.showBrief.__ch){const o=window.showBrief;
      const w=function(tr,i){try{if(tr&&tr.id!=null)cur=tr.id+"-"+i}catch(e){}return o.apply(this,arguments)};w.__ch=1;window.showBrief=w;try{showBrief=w}catch(e){}}
    else if(k<60)setTimeout(()=>wrapBrief(k+1),250)};
  wrapBrief();
  async function refCode(){try{const A=window.MA_AUTH,s=A&&A.sb&&(await A.sb.auth.getSession()).data.session;if(!s)return "";
      const c=LSg("ma-ch-ref");if(c)return c;const dk=window.maDevKeys?await maDevKeys():{};
      const r=await fetch("/.netlify/functions/refer",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+s.access_token},body:JSON.stringify({action:"code",...dk})});
      const j=await r.json().catch(()=>({}));if(j&&j.ok&&j.code&&/^[a-z0-9]{4,12}$/i.test(j.code)){LSs("ma-ch-ref",j.code);return j.code}}catch(e){}return ""}
  async function share(key,s,tr,i){ev("ch_share");const code=await refCode();
    const path=`/?ch=${encodeURIComponent(key)}&s=${s}${code?"&ref="+code:""}&utm_source=challenge`,url="https://mnaprep.com"+path;
    const text=`I got ${s}/3 stars on ${tr.name} Level ${i+1} (${tr.levels[i].n}) on M&A Prep. Can you beat me? 5 minutes, free: ${url}`;
    try{const f=new File([new Blob(["x"])],"x.png",{type:"image/png"});
      if(window.shareCard&&navigator.canShare&&navigator.canShare({files:[f]})){const r=await shareCard({kicker:"Interview challenge",big:s+"/3",title:`${tr.name} · Level ${i+1}`,sub:"Can you beat my score? 5 minutes, free.",path,short:"",file:"mnaprep-challenge.png",text});if(r==="shared")ev("ch_share_card");return}}catch(e){}
    try{if(navigator.share){await navigator.share({text,url});ev("ch_share_link");return}}catch(e){if(e&&e.name==="AbortError")return}
    try{await navigator.clipboard.writeText(text);ev("ch_share_copy");if(typeof toast==="function")toast("Challenge link copied. Paste it in a chat.")}catch(e){try{prompt("Copy your challenge link:",url)}catch(_){}}}
  /* Offer Readiness share (Pro sees the score): "I'm 72/100 ready for Evercore", with the sharer's ref link. Used by readiness.js. */
  window.maRefCode=refCode;
  window.maShareScore=async function(o){ev("rd_share");const code=await refCode();
    const path=`/?utm_source=readiness_share${code?"&ref="+code:""}`,url="https://mnaprep.com"+path;
    const text=`My Offer Readiness for ${o.firm}: ${o.score}/100 on M&A Prep. How ready are you? ${url}`;
    try{const f=new File([new Blob(["x"])],"x.png",{type:"image/png"});
      if(window.shareCard&&navigator.canShare&&navigator.canShare({files:[f]})){const r=await shareCard({kicker:"Offer readiness",big:String(o.score),title:`Ready for ${o.firm}`,sub:"How ready are you? Free to start.",path,short:"",file:"mnaprep-readiness.png",text});if(r==="shared")ev("rd_share_card");return}}catch(e){}
    try{if(navigator.share){await navigator.share({text,url});ev("rd_share_link");return}}catch(e){if(e&&e.name==="AbortError")return}
    try{await navigator.clipboard.writeText(text);ev("rd_share_copy");if(typeof toast==="function")toast("Copied. Paste it anywhere.")}catch(e){try{prompt("Copy this:",text)}catch(_){}}};
  function onLevelDone(){const key=cur;if(!key)return;const mm=/^(.+)-(\d+)$/.exec(key);if(!mm)return;
    const tr=trk(mm[1]),i=+mm[2];if(!tr||!tr.levels[i])return;const s=(S.best&&S.best[key])||0;
    let res="";const c=JSON.parse(SSg("ma-ch")||"null");
    if(c&&SSg("ma-ch-key")===key){const mine=Math.min(3,s),theirs=c.s||0;
      res=mine>theirs?`You beat your friend: ${stars(mine)} vs ${stars(theirs)}.`:mine===theirs?`Tied with your friend at ${stars(mine)}.`:`Your friend wins this one: ${stars(theirs)} vs your ${stars(mine)}.`;
      ev(mine>theirs?"ch_done_win":mine===theirs?"ch_done_tie":"ch_done_lose");SSs("ma-ch-key","")}
    let n=0;(function put(){const p=document.getElementById("panel");
      if(!p||!(p.querySelector("#retry")||p.querySelector("#nextL")||p.querySelector("#map"))){if(++n<20)setTimeout(put,150);return}
      if(p.querySelector(".ch-box"))return;
      const box=document.createElement("div");box.className="ch-box";
      box.innerHTML=`${res?`<p class="ch-res">${res}</p>`:""}<p>${res?"Pass it on.":"Think a friend can beat "+stars(s)+"?"}</p><button type="button">Challenge a friend</button>`;
      box.querySelector("button").onclick=()=>share(key,s,tr,i);
      const act=p.querySelector(".actions");if(act&&act.parentNode)act.parentNode.insertBefore(box,act);else p.appendChild(box);
      try{if(window.maLiAdd&&typeof clearedCount==="function"&&clearedCount(tr.id)===tr.levels.length)box.appendChild(maLiAdd("track",tr.id,null,"Add this track to LinkedIn"))}catch(e){}
      ev("ch_btn_shown")})()}
  const hook=(t=0)=>{if(has()&&typeof window.questEvt==="function"&&!window.questEvt.__ch){const orig=window.questEvt;
      const w=function(k){const r=orig.apply(this,arguments);try{if(k==="level")setTimeout(onLevelDone,250)}catch(e){}return r};
      for(const p in orig)try{w[p]=orig[p]}catch(e){}w.__ch=1;window.questEvt=w;try{questEvt=w}catch(e){}}
    else if(t<60)setTimeout(()=>hook(t+1),250)};
  hook();
})();

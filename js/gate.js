/* First visit (Bekir, Jan 1, 2027): "see the wall, be able to click skip as a guest, then go to the homepage ... push them
   towards the learn section." Beats the Dec 6 "no wall" rule and the Dec 17 auto-opened Level 1 (js/iabstart.js, deleted).
   1) Signed out, never chose before, on the home page -> sign-up wall: Google / email / "Skip, continue as a guest".
      index.html decides this before first paint (window.MA_WALL); links that ask for something else never see it.
   2) Skip (or sign up) -> Home. The choice is remembered on this device (ma-wall).
   3) On Home, one pop-up says what comes next: Learn first, then Practice or Career, or stay. The Learn tab keeps a
      "Start here" tag until they open it.
   The "Make my plan" form below is now only for signed-in students who edit their plan. */
(function(){
  if(!window.maInApp)window.maInApp=()=>/FBAN|FBAV|FB_IAB|FBIOS|Instagram|musical_ly|BytedanceWebview|TikTok|Snapchat|\bLine\/|Twitter|LinkedInApp/i.test(navigator.userAgent||"");
  const PEND="ma-pending-plan",WEL="ma-welcome",GUEST="ma-guest",WALL="ma-wall",NEXT="ma-next",TOK="sb-nbakxpnhcfzdosbzbupd-auth-token";
  const LS={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}},del:k=>{try{localStorage.removeItem(k)}catch(e){}}};
  /* gate.js runs before grow.js defines maEv, so early events (gate_shown!) are queued and sent the moment it exists */
  const evQ=[];let evT=0;
  const ev=n=>{try{if(window.maEv){window.maEv(n);return}evQ.push(n);if(!evT)evT=setInterval(()=>{if(window.maEv){clearInterval(evT);evQ.splice(0).forEach(x=>{try{window.maEv(x)}catch(e){}})}},100);setTimeout(()=>clearInterval(evT),15000)}catch(e){}};
  const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
  /* the plan now comes first: the old "profile setup first" popup for brand-new accounts is retired */
  LS.set("ma-prof-first","1");
  const YEARS=["Freshman","Sophomore","Junior","Senior","High school"],GRADES=["9th","10th","11th","12th"];
  const ROLES=[["Investment banking","Investment banking"],["Private equity","Private equity"],["Hedge funds & markets","Hedge funds"],["Restructuring","Restructuring"],["Consulting","Consulting"]];

  const st=document.createElement("style");
  st.textContent=`html.gate-pre body>*:not(#mkPlan):not(.auth-ov){visibility:hidden}
body.gate-on{overflow:hidden}
#mkPlan{position:fixed;inset:0;z-index:9995;overflow:auto;background:var(--paper,#EEF1F5);background:color-mix(in srgb,var(--paper,#EEF1F5) 72%,transparent);-webkit-backdrop-filter:blur(9px) saturate(1.1);backdrop-filter:blur(9px) saturate(1.1);color:var(--ink,#13203B);font-family:var(--body,system-ui,sans-serif);-webkit-overflow-scrolling:touch}
#mkPlan[hidden]{display:none}
.mp-wrap{max-width:560px;margin:0 auto;padding:calc(28px + env(safe-area-inset-top,0px)) 16px calc(40px + env(safe-area-inset-bottom,0px));box-sizing:border-box;min-height:100%;display:flex;flex-direction:column;justify-content:center}
.mp-top{display:flex;align-items:center;justify-content:space-between;margin:0 0 22px}
.mp-brand{font-weight:900;font-size:20px;letter-spacing:-.02em;color:var(--ink,#13203B)}.mp-brand span{color:var(--cobalt,#2448D8)}
.mp-in{font:inherit;font-size:14px;font-weight:600;background:none;border:1px solid var(--rule,#D3D9E4);color:var(--ink,#13203B);border-radius:999px;padding:7px 14px;cursor:pointer}
.mp-head{text-align:center;margin:0 0 18px}.mp-head .k{font:700 11.5px/1 var(--mono,monospace);letter-spacing:.14em;text-transform:uppercase;color:var(--cobalt,#2448D8)}
.mp-head h1{font-size:34px;line-height:1.1;margin:10px 0 8px;letter-spacing:-.02em}.mp-head p{margin:0;font-size:15.5px;color:var(--ink-2,#4A5672)}
.mp-card{background:var(--sheet,#fff);border:1px solid var(--rule,#D3D9E4);border-radius:8px;padding:22px 20px;box-shadow:0 14px 40px rgba(19,32,59,.08);display:flex;flex-direction:column;gap:18px}
.mp-f{display:flex;flex-direction:column;gap:8px}.mp-f>span{font-size:13px;font-weight:700;color:var(--ink-2,#4A5672);letter-spacing:.02em}
.mp-card input{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:12px 13px;border:1px solid var(--rule,#D3D9E4);border-radius:6px;background:var(--paper,#EEF1F5);color:var(--ink,#13203B)}
.mp-grid{display:grid;gap:8px}.mp-g5{grid-template-columns:repeat(5,1fr)}.mp-g4{grid-template-columns:repeat(4,1fr)}.mp-g2{grid-template-columns:1fr 1fr}.mp-g2 button:last-child{grid-column:1/-1}
.mp-grid button{font:inherit;font-size:14.5px;font-weight:600;min-height:46px;padding:8px 6px;border-radius:6px;border:1px solid var(--rule,#D3D9E4);background:var(--paper,#EEF1F5);color:var(--ink,#13203B);cursor:pointer;line-height:1.2}
#mkPlan .mp-grid button[aria-pressed=true]{background:var(--cobalt,#2448D8)!important;border-color:var(--cobalt,#2448D8)!important;color:#fff!important;opacity:1!important}
.mp-go{font:inherit;font-size:17px;font-weight:800;padding:15px;border:0;border-radius:6px;background:var(--cobalt,#2448D8);color:#fff;cursor:pointer;width:100%}
.mp-go:disabled{opacity:.45;cursor:not-allowed}
.mp-g{font:inherit;font-size:16px;font-weight:700;padding:13px;border:1px solid var(--rule,#D3D9E4);border-radius:6px;background:#fff;color:var(--ink,#13203B);cursor:pointer;width:100%;display:flex;align-items:center;justify-content:center;gap:10px}
.mp-g:disabled{opacity:.5;cursor:wait}
.mp-msg{min-height:18px;text-align:center;font-size:13.5px;color:#b3261e;margin:-6px 0 -8px}
.mp-foot{text-align:center;font-size:13px;color:var(--ink-2,#4A5672);margin:16px 0 0}
.mw-perks{list-style:none;margin:0;padding:0;display:grid;gap:9px;font-size:15px}.mw-perks li{display:flex;gap:10px;align-items:center}
.mw-perks li::before{content:"✓";flex:none;width:20px;height:20px;border-radius:50%;display:grid;place-items:center;background:#1b9a68;color:#fff;font-size:12px;font-weight:800}
.mw-b{display:grid;gap:10px}.mw-guest{font:inherit;font-size:16px;font-weight:700;min-height:50px;padding:13px;border:1px solid var(--rule,#D3D9E4);border-radius:6px;background:transparent;color:var(--ink,#13203B);cursor:pointer;width:100%}
.mw-guest:hover{border-color:var(--ink,#13203B)}.mw-fine{margin:0;font-size:12px;line-height:1.5;text-align:center;color:var(--ink-2,#4A5672)}.mw-fine a{color:inherit}
@media(max-width:560px){.mw .mp-wrap{justify-content:flex-start;padding-top:calc(16px + env(safe-area-inset-top,0px));padding-bottom:calc(24px + env(safe-area-inset-bottom,0px))}.mw .mp-top,.mw .mp-head{margin-bottom:14px}.mw .mp-card{gap:14px;padding:18px 16px}}
@media(max-width:560px) and (max-height:700px){.mw-perks{display:none}}
/* Bekir, Jan 1, 2027: "complete symphony and clear": one thing on screen, nothing showing through */
#mkPlan.mw{background:var(--paper,#EEF1F5);-webkit-backdrop-filter:none;backdrop-filter:none}.mw-fine button{font:inherit;color:inherit;background:none;border:0;padding:0;text-decoration:underline;cursor:pointer}
.nx{position:fixed;inset:0;z-index:9990;display:grid;place-items:center;overflow:auto;padding:16px 16px 84px;background:rgba(19,32,59,.5);animation:nxF .2s ease-out}
.nx .c{position:relative;max-width:430px;width:100%;box-sizing:border-box;background:var(--sheet,#fff);color:var(--ink,#13203B);border-radius:10px;padding:22px 20px 14px;box-shadow:0 20px 50px rgba(19,32,59,.3);animation:nxU .28s cubic-bezier(.2,.8,.2,1)}
.nx h2{font-size:25px;line-height:1.15;letter-spacing:-.02em;text-transform:none;margin:0 0 4px}.nx p{margin:0 0 14px;font-size:15px;color:var(--ink-2,#4A5672)}
.nx-o{display:grid;grid-template-columns:1fr auto;gap:10px;align-items:center;width:100%;text-align:left;font:inherit;padding:13px 14px;margin:0 0 8px;border:1px solid var(--rule,#D3D9E4);border-radius:8px;background:transparent;color:inherit;cursor:pointer}
.nx-o b{display:block;font-size:16px}.nx-o small{display:block;font-size:13.5px;color:var(--ink-2,#4A5672);margin-top:2px}.nx-o i{font-style:normal;font-weight:800}
.nx-o:hover{border-color:var(--cobalt,#2448D8)}.nx-o.main{background:var(--cobalt,#2448D8);border-color:var(--cobalt,#2448D8);color:#fff;padding:16px 14px}.nx-o.main b{font-size:18px}.nx-o.main small{color:#fff}
.nx-stay{display:block;width:100%;min-height:44px;font:inherit;font-size:14.5px;font-weight:600;background:none;border:0;color:var(--ink-2,#4A5672);cursor:pointer}
.tabs.nx-room{padding-top:14px}.tab.nx-here{position:relative}.tab.nx-here::after{content:"Start here";position:absolute;left:50%;top:-9px;transform:translateX(-50%);white-space:nowrap;font-size:11px;line-height:1;font-weight:700;padding:4px 7px;border-radius:99px;background:var(--cobalt,#2448D8);color:#fff;pointer-events:none}
@keyframes nxF{from{opacity:0}}@keyframes nxU{from{transform:translateY(18px);opacity:0}}
.mp-load{text-align:center;color:var(--ink-2,#4A5672);font-size:15px}
@media(max-width:560px){.mp-head h1{font-size:28px}.mp-g5{grid-template-columns:repeat(2,1fr)}.mp-g5 button:last-child{grid-column:1/-1}}
/* nudges and prompts never sit on top of the plan page */
body.gate-on .gw-tc,body.gate-on .gw-ov,body.gate-on .gw-bar,body.gate-on .ej-g,body.gate-on .em-sl,body.gate-on .rk-bar,body.gate-on .ra-card,body.gate-on .ux-hint,body.gate-on #overlay,body.gate-on .nx{display:none!important}
.mp-wel{border:1px solid var(--rule);background:var(--sheet);border-radius:8px;padding:18px 18px 16px;margin:14px 0;text-align:left}
.mp-wel h2{font-size:21px;margin:0 0 4px;letter-spacing:-.01em;text-transform:none}.mp-wel .sub{font-size:14px;color:var(--ink-2);margin:0 0 12px}
.mp-next{list-style:none;padding:0;margin:0;display:grid;gap:10px}
.mp-next li{display:grid;grid-template-columns:30px 1fr auto;gap:12px;align-items:center;padding:12px;border:1px solid var(--rule);border-radius:6px;background:var(--paper)}
.mp-next .n{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;background:var(--cobalt);color:#fff;font-weight:800;font-size:14px}
.mp-next b{display:block;font-size:15px;color:var(--ink)}.mp-next small{display:block;font-size:13px;color:var(--ink-2);margin-top:2px}
.mp-next button{font:inherit;font-size:13.5px;font-weight:700;white-space:nowrap;padding:8px 12px;border-radius:6px;border:1px solid var(--cobalt);background:var(--cobalt);color:#fff;cursor:pointer}
.mp-wel .mp-edit{font:inherit;font-size:13px;background:none;border:0;color:var(--ink-2);text-decoration:underline;cursor:pointer;padding:0;margin-top:10px}
.mp-tl{position:fixed;inset:0;z-index:9996;display:grid;place-items:center;padding:16px;background:rgba(19,32,59,.45)}
.mp-tl .c{max-width:440px;width:100%;background:var(--sheet,#fff);color:var(--ink,#13203B);border-radius:10px;padding:22px 20px;box-shadow:0 20px 50px rgba(19,32,59,.25)}
.mp-tl .k{font:700 11.5px/1 var(--mono,monospace);letter-spacing:.14em;text-transform:uppercase;color:var(--cobalt,#2448D8)}
.mp-tl .big{font-size:44px;font-weight:900;letter-spacing:-.03em;margin:8px 0 0}.mp-tl .s{font-size:14.5px;color:var(--ink-2,#4A5672);margin:2px 0 14px}
.mp-tl ol{margin:0 0 16px;padding-left:20px;font-size:14px}.mp-tl li{margin:0 0 8px}.mp-tl li b{display:block}
.mp-tl .go{font:inherit;font-size:16px;font-weight:800;width:100%;padding:13px;border:0;border-radius:6px;background:var(--cobalt,#2448D8);color:#fff;cursor:pointer}
.mp-tl a{display:block;text-align:center;font-size:13.5px;margin-top:10px;color:var(--ink-2,#4A5672)}
@media(max-width:560px){.mp-next li{grid-template-columns:30px 1fr}.mp-next button{grid-column:1/-1;width:100%}}`;
  document.head.appendChild(st);

  const shownOnce={};
  let state="checking";/* checking | gate | ok */
  const hasTok=()=>{try{const t=JSON.parse(LS.get(TOK)||"null");return !!(t&&(t.refresh_token||(t.currentSession&&t.currentSession.refresh_token)))}catch(e){return false}};
  const onboarded=()=>{try{return !!((S.onb&&S.onb.done)||(S.plan&&S.plan.order&&S.plan.year&&S.plan.target))&&complete()}catch(e){return false}};
  /* a name is required on every account; school and year are optional (Bekir, Nov 23, 2026) */
  const okName=v=>{v=String(v||"").replace(/[<>]/g,"").replace(/\s+/g," ").trim().slice(0,40);return v.length>=2&&/[a-z]/i.test(v)?v:""};
  const complete=()=>{try{const pr=S.profile||{};return !!okName(pr.name)}catch(e){return false}};
  const metaName=()=>{try{const u=window.MA_AUTH&&MA_AUTH.session&&MA_AUTH.session.user,md=(u&&u.user_metadata)||{};return okName(LS.get("ma-pending-name"))||okName(md.full_name||md.name)}catch(e){return ""}};
  const pending=()=>{try{return JSON.parse(LS.get(PEND)||"null")}catch(e){return null}};

  /* ---------- wall headline that matches the post they came from (Bekir, Nov 29, 2026) ----------
     Posts link to mnaprep.com/?utm_source=tiktok&utm_campaign=<topic>. The topic is kept for this visit. */
  const WT="ma-wall-topic";
  (function(){try{const q=new URLSearchParams(location.search),c=(q.get("utm_campaign")||"").toLowerCase().replace(/[^a-z0-9-]/g,"").slice(0,40),s=(q.get("utm_source")||"").toLowerCase().replace(/[^a-z]/g,"").slice(0,20);
    if(c||s)LS.set(WT,JSON.stringify({c,s,at:Date.now()}))}catch(e){}})();
  const UP={dcf:"DCF",lbo:"LBO",ib:"IB",pe:"PE",ev:"EV",eps:"EPS",irr:"IRR",moic:"MOIC",ebitda:"EBITDA",wacc:"WACC",ma:"M&A",gpa:"GPA",ai:"AI",ipo:"IPO",jpm:"JPMorgan",gs:"Goldman Sachs"};
  function wallHead(){try{const w=JSON.parse(LS.get(WT)||"null");if(!w||Date.now()-w.at>36e5*6)return null;
      const social=/tiktok|instagram|ig|facebook|fb|youtube|yt/.test(w.s||"");
      if(w.c&&!/^(bio|play|link|profile|schools)$/.test(w.c)){const topic=w.c.split("-").filter(Boolean).map(x=>UP[x]||x).join(" ");
        return {k:`From the video: ${esc(topic)}`,h:"Get the full breakdown",p:"Full lessons and real interview questions, free to start."}}
      if(social||w.s==="video")return {k:"From the video",h:"Pick up where the video left off",p:"Full lessons and real interview questions, free to start."};
    }catch(e){}return null}

  /* ---------- the Make my plan page ---------- */
  let root=null,signed=false,editing=false;
  function build(){if(root)return root;root=document.createElement("div");root.id="mkPlan";root.setAttribute("role","dialog");root.setAttribute("aria-modal","true");root.setAttribute("aria-labelledby","mpTitle");root.hidden=true;document.body.appendChild(root);return root}
  function draw(mode){build();
    if(mode==="loading"){root.innerHTML=`<div class="mp-wrap"><p class="mp-load">Loading your account…</p></div>`;return}
    const p=pending()||{},pr=(typeof S!=="undefined"&&S.profile)||{},pl=(typeof S!=="undefined"&&S.plan)||{};
    let name=p.name||okName(pr.name)||metaName()||"",school=p.school||pr.school||window.MA_PLAN_PARAM||"",year=p.year||(YEARS.includes(pr.year)?pr.year:"")||"",grade=p.grade||pr.grade||"",
      role=p.role||(ROLES.some(r=>r[0]===pl.target)?pl.target:"");
    const names=window.maSchoolNames||[];
    root.innerHTML=`<div class="mp-wrap">
      <div class="mp-top"><div class="mp-brand">M<span>&amp;</span>A Prep</div>${editing?`<button type="button" class="mp-in" id="mpBack">Back</button>`:""}</div>
      <div class="mp-head"><span class="k">Free · 30 seconds</span><h1 id="mpTitle">${editing?"Edit my plan":"Make my plan"}</h1><p>Your step-by-step path to an offer, built around your school and your year.</p></div>
      <form class="mp-card" id="mpForm" novalidate>
        <label class="mp-f"><span>Your name</span><input id="mpNm" maxlength="40" placeholder="First and last name" autocomplete="name" value="${esc(name)}"></label>
        <label class="mp-f"><span>School <small style="font-weight:500">(optional)</small></span><input id="mpSch" list="mpSchL" maxlength="80" placeholder="e.g. Ohio State" autocomplete="organization" value="${esc(school)}"></label>
        <datalist id="mpSchL">${names.map(n=>`<option value="${esc(n)}">`).join("")}</datalist>
        <div class="mp-f"><span id="mpYl">Year <small style="font-weight:500">(optional)</small></span><div class="mp-grid mp-g5" role="group" aria-labelledby="mpYl">${YEARS.map(y=>`<button type="button" data-y="${y}" aria-pressed="${y===year}">${y}</button>`).join("")}</div></div>
        <div class="mp-f" id="mpGr" ${year==="High school"?"":"hidden"}><span id="mpGl">Grade</span><div class="mp-grid mp-g4" role="group" aria-labelledby="mpGl">${GRADES.map(g=>`<button type="button" data-g="${g}" aria-pressed="${g===grade}">${g}</button>`).join("")}</div></div>
        <div class="mp-f"><span id="mpRl">What do you want to pursue?</span><div class="mp-grid mp-g2" role="group" aria-labelledby="mpRl">${ROLES.map(r=>`<button type="button" data-r="${esc(r[0])}" aria-pressed="${r[0]===role}">${esc(r[1])}</button>`).join("")}</div></div>
        <p class="mp-msg" id="mpMsg" role="alert"></p>
        <button type="submit" class="mp-go" id="mpGo">Save my plan →</button>
      </form>
      <p class="mp-foot">Saved to your account. You can change it any time.</p></div>`;
    const $=s=>root.querySelector(s),msg=$("#mpMsg");
    const pick=(sel,attr,val)=>root.querySelectorAll(sel).forEach(b=>b.setAttribute("aria-pressed",b.dataset[attr]===val));
    root.querySelectorAll("[data-y]").forEach(b=>b.onclick=()=>{year=b.dataset.y;pick("[data-y]","y",year);$("#mpGr").hidden=year!=="High school";if(year!=="High school")grade="";msg.textContent=""});
    root.querySelectorAll("[data-g]").forEach(b=>b.onclick=()=>{grade=b.dataset.g;pick("[data-g]","g",grade);msg.textContent=""});
    root.querySelectorAll("[data-r]").forEach(b=>b.onclick=()=>{role=b.dataset.r;pick("[data-r]","r",role);msg.textContent=""});
    const bk=$("#mpBack");if(bk)bk.onclick=()=>{editing=false;hide()};
    $("#mpForm").onsubmit=e=>{e.preventDefault();
      const sc=$("#mpSch").value.trim().replace(/[<>]/g,"").slice(0,80);
      const nm=okName($("#mpNm").value);
      if(!nm){msg.textContent="Add your name.";$("#mpNm").focus();return}
      if(year==="High school"&&!grade){msg.textContent="Pick your grade.";return}
      if(!role){msg.textContent="Pick what you want to pursue.";return}
      const m=sc&&window.maSchoolFind&&maSchoolFind(sc);
      const plan={name:nm,school:(m&&m[0])||sc,year,grade:year==="High school"?grade:"",role,at:Date.now()};
      ev("gate_plan_saved");finish(plan)}}

  /* ---------- the sign-up wall (signed-out first visit) ---------- */
  function drawWall(){build();root.classList.add("mw");const app=maInApp(),w=wallHead()||{k:"Free to start",h:"Sign up free to save your progress",p:"Interview prep for banking, private equity, hedge funds and consulting."},gpc=navigator.globalPrivacyControl||navigator.doNotTrack==="1";
    /* Google blocks its sign-in inside Instagram / TikTok / Facebook browsers, so only email shows there */
    root.innerHTML=`<div class="mp-wrap">
      <div class="mp-top"><div class="mp-brand">M<span>&amp;</span>A Prep</div><button type="button" class="mp-in" id="mwIn">Sign in</button></div>
      <div class="mp-head"><span class="k">${w.k}</span><h1 id="mpTitle">${w.h}</h1><p>${w.p}</p></div>
      <div class="mp-card"><ul class="mw-perks"><li>AI grading on mock interviews</li><li>Leaderboards, friends and school boards</li><li>Progress saved on every device</li></ul>
        <div class="mw-b">${app?"":`<button type="button" class="mp-g" id="mwGg"><svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.5 5.4 2.6 13.2l7.9 6.1C12.4 13.6 17.7 9.5 24 9.5z"/><path fill="#4285F4" d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.7c-.6 3-2.3 5.5-4.8 7.2l7.6 5.9c4.5-4.1 7-10.2 7-17.6z"/><path fill="#FBBC05" d="M10.5 28.7c-.5-1.5-.8-3-.8-4.7s.3-3.2.8-4.7l-7.9-6.1C.9 16.4 0 20.1 0 24s.9 7.6 2.6 10.8l7.9-6.1z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.6-5.9c-2.1 1.4-4.8 2.3-8.3 2.3-6.3 0-11.6-4.1-13.5-9.8l-7.9 6.1C6.5 42.6 14.6 48 24 48z"/></svg> Continue with Google</button>`}
          <button type="button" class="mp-go" id="mwUp">Sign up with email</button>
          <button type="button" class="mw-guest" id="mwSkip">Skip, continue as a guest →</button></div>
        <p class="mp-msg" id="mwMsg" role="alert" hidden></p>
        <p class="mw-fine">No card needed. By signing up you confirm you're 13 or older and agree to the <a href="/terms/" target="_blank" rel="noopener">Terms</a> and <a href="/privacy/" target="_blank" rel="noopener">Privacy Policy</a>.</p>
        ${LS.get("ma-notice")?"":`<p class="mw-fine" id="mwNote">No ad cookies. We save progress in your browser and count anonymous visits. ${gpc?"Your browser's privacy signal is on, so counting is off. ":""}<a href="/cookies/" target="_blank" rel="noopener">Cookie policy</a>${gpc?"":` · <button type="button" id="mwNo">Don't count me</button>`}</p>`}</div></div>`;
    document.querySelectorAll(".ma-cn").forEach(e=>e.remove());
    const $=q=>root.querySelector(q),say=t=>{const m=$("#mwMsg");m.hidden=!t;m.textContent=t||""};
    const auth=m=>{LS.set("ma-gw-from","wall");if(window.maOpenAuth)maOpenAuth(m);else say("Sign-up is still loading. Try again in a second.")};
    if($("#mwNo"))$("#mwNo").onclick=e=>{LS.set("ma-notrack","1");e.target.replaceWith("Not counting you")};
    $("#mwIn").onclick=()=>{ev("gate_signin");auth("in")};
    $("#mwUp").onclick=()=>{ev("gate_signup_open");auth("up")};
    $("#mwSkip").onclick=()=>{LS.set(WALL,"1");LS.set("ma-notice","1");LS.set(GUEST,"1");ev("gate_guest");open_();try{origShowTab("home")}catch(e){}
      const card=window.MA_PLAN_PARAM&&document.querySelector(".sp-card");/* school link: their school is already filled in on this card */
      if(card)card.scrollIntoView({block:"start"});else{scrollTo(0,0);setTimeout(nextUp,900)}here()};
    const gg=$("#mwGg");if(gg)gg.onclick=async()=>{const sbc=window.MA_AUTH&&MA_AUTH.sb;if(!sbc){say("Sign-up is still loading. Try again in a second.");return}
      ev("gate_google_click");ev("auth_oauth_google");LS.set("ma-gw-from","wall");gg.disabled=true;let r;try{r=await sbc.auth.signInWithOAuth({provider:"google",options:{redirectTo:location.origin+"/"}})}catch(e){r={error:e}}
      if(r&&r.error){gg.disabled=false;say(r.error.message||"Google sign-in failed. Try again.")}}}

  /* ---------- what comes next: one pop-up on Home, then a tag on the Learn tab until they open it ---------- */
  const fresh=()=>{try{return !Object.keys(S.best||{}).length}catch(e){return false}};
  const onHome=()=>{const v=document.querySelector('[data-view="home"]');return !!(v&&!v.hidden)};
  const learnTab=()=>document.querySelector('.tab[data-tab="learn"]');
  function here(){const t=learnTab();if(!t)return;const on=!!LS.get(NEXT)&&fresh();t.classList.toggle("nx-here",on);t.parentNode.classList.toggle("nx-room",on)}
  function learned(){if(LS.get(NEXT)){LS.del(NEXT);here()}}
  function nextUp(){if(LS.get(NEXT)!=="due"||state!=="ok"||!fresh()||!onHome()||document.querySelector(".nx,.auth-ov,.mp-tl,#overlay:not([hidden])"))return;
    LS.set(NEXT,"shown");ev("next_open");const back=document.activeElement,o=document.createElement("div");o.className="nx";o.setAttribute("role","dialog");o.setAttribute("aria-modal","true");o.setAttribute("aria-labelledby","nxT");
    o.innerHTML=`<div class="c"><h2 id="nxT">You're in. Start with Learn.</h2><p>Short levels teach you the basics. Or pick anything you like.</p>
      <button type="button" class="nx-o main" data-n="learn"><span><b>Learn the basics</b><small>Short levels, about 5 minutes each</small></span><i aria-hidden="true">→</i></button>
      <button type="button" class="nx-o" data-n="practice"><span><b>Practice questions</b><small>Rapid Fire and mock interviews</small></span><i aria-hidden="true">→</i></button>
      <button type="button" class="nx-o" data-n="career"><span><b>Plan my recruiting</b><small>Deadlines, openings and networking</small></span><i aria-hidden="true">→</i></button>
      <button type="button" class="nx-stay" data-n="stay">Stay on the homepage</button></div>`;
    const close=n=>{document.removeEventListener("keydown",key,true);o.remove();ev("next_"+n);if(n!=="stay")showTab(n);else try{back&&back.focus({preventScroll:true})}catch(e){}};
    const key=e=>{if(e.key==="Escape"){e.stopPropagation();close("stay");return}if(e.key!=="Tab")return;const b=[...o.querySelectorAll("button")],i=b.indexOf(document.activeElement);e.preventDefault();b[(i+(e.shiftKey?b.length-1:1)+(i<0&&e.shiftKey?1:0))%b.length].focus()};
    o.onclick=e=>{const b=e.target.closest("[data-n]");if(b)close(b.dataset.n);else if(e.target===o)close("stay")};
    document.addEventListener("keydown",key,true);document.body.appendChild(o);o.querySelector(".main").focus({preventScroll:true})}

  /* ---------- save the plan to the profile ---------- */
  function apply(p){S.profile=S.profile||{};if(okName(p.name)){S.profile.name=okName(p.name);try{myName=S.profile.name}catch(e){}
      try{MA_AUTH.pushName&&MA_AUTH.pushName(S.profile.name)}catch(e){}LS.del("ma-pending-name");
      try{const u=MA_AUTH.session.user,md=u.user_metadata||{};if(md.full_name!==S.profile.name)MA_AUTH.sb.auth.updateUser({data:{full_name:S.profile.name,name:S.profile.name}})}catch(e){}}
    if(p.school)S.profile.school=p.school;if(p.year)S.profile.year=p.year;if(p.grade)S.profile.grade=p.grade;else delete S.profile.grade;
    S.profile.target=(ROLES.find(r=>r[0]===p.role)||[p.role,p.role])[1];S.profile._t=Date.now();
    const order=(typeof PLAN_ORDER!=="undefined"&&PLAN_ORDER[p.role])||(S.plan&&S.plan.order)||["f","b","ib"];
    S.plan={...(S.plan||{}),year:p.year||(S.plan&&S.plan.year)||"",target:p.role,order,focus:order.length,perWeek:(S.plan&&S.plan.perWeek)||5,created:(S.plan&&S.plan.created)||new Date().toISOString().slice(0,10)};
    S.onb={done:true,at:Date.now()};S.onboardSkip=false;
    try{maRoadBust()}catch(e){}try{save()}catch(e){}try{syncSoon()}catch(e){}}
  function gradYear(p){const n=new Date(),A=n.getMonth()>=7?n.getFullYear():n.getFullYear()-1,i=["Freshman","Sophomore","Junior","Senior"].indexOf(p.year);
    if(i>=0)return A+4-i;if(p.year==="High school"){const g=["12th","11th","10th","9th"].indexOf(p.grade);return g>=0?A+5+g:null}return null}
  function timeline(p){try{const G=gradYear(p);if(!G)return;const F=G-4,d=(y,m)=>new Date(y,m,1),M=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],lab=a=>M[a.getMonth()]+" "+a.getFullYear();
      const key={"Investment banking":"ib","Restructuring":"ib","Private equity":"pe","Hedge funds & markets":"st","Consulting":"mc"}[p.role]||"ib";
      const W={ib:[d(F+1,9),d(F+2,5),"main IB application window"],pe:[d(F+1,9),d(F+2,5),"IB recruiting window (the usual road into PE)"],st:[d(F+1,10),d(F+2,6),"markets application window"],mc:[d(F+2,5),d(F+2,7),"top consulting firms' application window"]}[key];
      const now=new Date();if(now>W[1])return;const open=now>=W[0],mo=Math.max(1,Math.round((W[0]-now)/(30.44*864e5)));
      const steps=[];try{const g=ROAD.find(x=>x.y===p.year)||ROAD[0];roadItems(g).slice(0,3).forEach(it=>steps.push(it.t))}catch(e){}
      const o=document.createElement("div");o.className="mp-tl";o.setAttribute("role","dialog");o.setAttribute("aria-modal","true");o.setAttribute("aria-labelledby","mpTlH");
      o.innerHTML=`<div class="c"><span class="k">Your recruiting timeline</span><div class="big" id="mpTlH">${open?"Open now":mo+" month"+(mo===1?"":"s")}</div><p class="s">${open?`Your ${W[2]} runs about ${lab(W[0])} to ${lab(W[1])}. Every week of prep counts right now.`:`Until your ${W[2]} opens, around ${lab(W[0])}. Recent cycles have opened this early.`}</p>${steps.length?`<ol>${steps.map(s=>`<li>${esc(s)}</li>`).join("")}</ol>`:""}<button type="button" class="go">Start my plan →</button><a href="/tools/recruiting-timeline-calculator/">See the full month-by-month timeline</a></div>`;
      const close=()=>{o.remove();ev("gate_timeline_close")};o.querySelector(".go").onclick=close;o.addEventListener("click",e=>{if(e.target===o)close()});
      document.body.appendChild(o);ev("gate_timeline_shown");o.querySelector(".go").focus()}catch(e){}}
  function finish(p){const first=!editing;apply(p);LS.del(PEND);if(!editing)LS.set(WEL,"1");editing=false;ev("gate_onboarded");if(first){LS.del(WT);setTimeout(()=>timeline(p),400)}
    ["render","renderHome","renderRoad","renderPlan"].forEach(f=>{try{typeof window[f]==="function"&&window[f]()}catch(e){}});
    open_();try{origShowTab("home")}catch(e){}try{scrollTo(0,0)}catch(e){}}

  /* ---------- show / hide + guard ---------- */
  function inert(on){[...document.body.children].forEach(el=>{if(el.id==="mkPlan"||el.classList.contains("auth-ov")||el.classList.contains("ma-cn")||el.tagName==="SCRIPT"||el.tagName==="STYLE")return;
    if(on){if(!el.hasAttribute("inert")){el.setAttribute("inert","");el.dataset.gateInert="1"}}else if(el.dataset.gateInert){el.removeAttribute("inert");delete el.dataset.gateInert}})}
  function show(mode){build();if(mode==="wall")drawWall();else{root.classList.remove("mw");draw(mode)}root.hidden=false;document.body.classList.add("gate-on");document.documentElement.classList.remove("gate-pre");inert(true);
    if(mode!=="loading"){state=editing?"ok":"gate";const k=editing?"gate_edit_open":"gate_shown";if(!shownOnce[k]){shownOnce[k]=1;ev(k)}}}
  document.addEventListener("visibilitychange",()=>{try{if(document.visibilityState==="hidden"&&root&&!root.hidden&&!signed&&!editing&&state==="gate")ev("gate_leave")}catch(e){}});
  function hide(){if(root)root.hidden=true;document.body.classList.remove("gate-on");document.documentElement.classList.remove("gate-pre");inert(false)}
  function open_(){state="ok";hide();try{if(/^#plan$/.test(location.hash))history.replaceState(null,"","/"+location.search+"#home")}catch(e){}}
  window.maEditPlan=()=>{editing=true;signed=true;show("form")};

  const origShowTab=window.showTab;
  if(typeof origShowTab==="function"){window.showTab=function(){if(state!=="ok")return;const r=origShowTab.apply(this,arguments);try{if(location.hash==="#learn"||arguments[0]==="track")learned()}catch(e){}return r};showTab=window.showTab}
  /* the old one-question-at-a-time onboarding popup is replaced by this page (forced calls like "change year" still work) */
  if(typeof window.onboarding==="function"){const o=window.onboarding;window.onboarding=function(force){if(!force)return;return o.apply(this,arguments)};onboarding=window.onboarding}

  /* ---------- decide ---------- */
  if(!hasTok()){signed=false;
    if(window.MA_WALL){LS.set(NEXT,"due");show("wall")}
    else{state="ok";if(LS.get(GUEST)!=="1"){LS.set(GUEST,"1");ev("gate_auto_guest")}document.documentElement.classList.remove("gate-pre");here()}}
  else show("loading");
  setTimeout(()=>document.documentElement.classList.remove("gate-pre"),6000);
  const A=window.MA_AUTH;
  (A&&A.ready?A.ready:Promise.resolve(null)).then(s=>{signed=!!s;
    if(!s){if(state==="gate")return;LS.set(GUEST,"1");state="ok";hide();return}
    LS.del(GUEST);if(window.MA_WALL)LS.set("ma-notice","1");LS.set(WALL,"1");
    /* signed in: wait for the account's progress to come down from the cloud before judging onboarding (new device) */
    const t0=Date.now();(function wait(){let done=true;try{done=typeof cloudState==="undefined"||cloudOn||cloudState==="error"||cloudState==="toobig"}catch(e){}
      if(!done&&Date.now()-t0<7000){setTimeout(wait,150);return}
      const p=pending();
      /* Dec 6, 2026 (Bekir): anyone signed in (Google, LinkedIn, Microsoft, Apple, email) goes straight into the site, never stuck on the plan page */
      if(p&&p.role){const nm=okName(p.name)||okName((S.profile||{}).name)||metaName();if(nm)p.name=nm;else delete p.name;finish(p);return}
      if(!okName((S.profile||{}).name)){const nm=metaName();if(nm){S.profile=S.profile||{};S.profile.name=nm;try{myName=nm}catch(e){}try{save()}catch(e){}}}
      ev("gate_signed_in_straight");open_();here();setTimeout(nextUp,900)})()}).catch(()=>{if(state==="gate")return;LS.set(GUEST,"1");open_()});
  /* failsafe: a signed-in visitor never waits on the loading screen or the plan page */
  setTimeout(()=>{try{if(hasTok()&&state!=="ok"&&!editing)open_()}catch(e){}},9000);

  /* ---------- Home: welcome + what's next (from the plan) ---------- */
  function trackFor(){try{const order=(S.plan&&S.plan.order)||["f"];for(const id of order){const tr=T(id);if(!tr)continue;let ok=true;try{ok=trackUnlocked(tr)}catch(e){}if(!ok)continue;
      for(let i=0;i<tr.levels.length;i++)if(!cleared(tr.id,i))return {tr,i}}}catch(e){}return null}
  function roadNext(){try{const yr=S.plan.year;const g=ROAD.find(g=>g.y===yr)||ROAD[0];const its=roadItems(g);return its.find(it=>!(S.road&&S.road[it.id]))||null}catch(e){return null}}
  /* Bekir, Nov 22, 2026: "Don't add something to the home page unless I say" - the welcome card is off */
  const WELCOME_CARD=false;
  function welcome(){const old=document.getElementById("mpWel");if(!WELCOME_CARD){if(old)old.remove();return}if(state!=="ok")return;const view=document.querySelector('[data-view="home"]');if(!view)return;let c=document.getElementById("mpWel");
    if(!(S.plan&&S.plan.year)){if(c)c.remove();return}
    /* first thing on Home: above the hero (new members) and above "Continue" (everyone) */
    const anchor=view.querySelector(".hero")||document.getElementById("continue");if(!anchor)return;
    if(!c){c=document.createElement("section");c.id="mpWel";c.className="mp-wel";c.setAttribute("aria-label","What's next")}
    if(anchor.previousElementSibling!==c)anchor.parentNode.insertBefore(c,anchor);
    const first=LS.get(WEL)==="1";let nm="";try{nm=((typeof myName!=="undefined"&&myName)||(S.profile&&S.profile.name)||"").split(" ")[0]}catch(e){}
    const pr=S.profile||{},yr=S.plan.year+(pr.grade?` (${pr.grade})`:""),role=(ROLES.find(r=>r[0]===S.plan.target)||[0,S.plan.target])[1];
    const lv=trackFor(),rd=roadNext();
    const items=[];
    if(lv)items.push({n:`${lv.tr.name}: Level ${lv.i+1}`,s:"5 minutes. Learn it, then answer real interview questions.",b:"Start",go:()=>{try{showBrief(lv.tr,lv.i)}catch(e){showTab("learn")}}});
    if(rd)items.push({n:rd.t,s:`Next step on your ${esc(pr.school||"")} roadmap`,b:"Open roadmap",go:()=>showTab("recruit")});
    const PL={"Freshman":"freshmen","Sophomore":"sophomores","Junior":"juniors","Senior":"seniors"};
    items.push({n:`Openings for ${S.plan.year==="High school"?"high schoolers (early insight)":PL[S.plan.year]||"your year"}`,s:"What's open now and what's closing soon",b:"See openings",go:()=>{showTab("career");try{showSub("career","open")}catch(e){}}});
    c.innerHTML=`<h2>${first?`Welcome to M&amp;A Prep${nm?", "+esc(nm):""}!`:`Welcome back${nm?", "+esc(nm):""}`}</h2>
      <p class="sub">Your plan: <b>${esc(role)}</b> · ${esc(yr)} · ${esc(pr.school||"")}. Here's what's next.</p>
      <ol class="mp-next">${items.slice(0,3).map((it,i)=>`<li><span class="n">${i+1}</span><span><b>${esc(it.n)}</b><small>${it.s}</small></span><button type="button" data-i="${i}">${it.b} →</button></li>`).join("")}</ol>
      <button type="button" class="mp-edit" id="mpEdit">Change my plan</button>`;
    c.querySelectorAll("[data-i]").forEach(b=>b.onclick=()=>{ev("welcome_next_"+b.dataset.i);LS.del(WEL);items[+b.dataset.i].go()});
    c.querySelector("#mpEdit").onclick=()=>window.maEditPlan()}
  (function hook(n){if(typeof renderHome!=="function"){if(n<40)setTimeout(()=>hook(n+1),250);return}if(renderHome.__mp)return;
    const o=renderHome;renderHome=function(){const r=o.apply(this,arguments);try{welcome()}catch(e){}return r};renderHome.__mp=1;window.renderHome=renderHome;try{welcome()}catch(e){}})(0);
  const _open=open_;open_=function(){_open();try{welcome()}catch(e){}};
})();

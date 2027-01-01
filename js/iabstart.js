/* Dec 17, 2026 (Bekir: "make the sign up rate go higher").
   Instagram / Facebook / TikTok in-app visitors almost never stayed: Nov 13 - Dec 16, 658 of 725 left the Home page
   within 5 seconds, and organic Instagram (537 visits) produced 0 lesson_open. Page speed was fine (median load ~0.7 s),
   so the problem was the first screen: a form (school / role / year) instead of the product.
   Now a brand-new, signed-out visitor in one of those in-app browsers lands straight in Level 1's brief, one tap from the
   first question. Once per device; returning visitors, people with a plan or any finished level, and links that carry
   their own intent (?plan=, ?ref=, ?signup=, any #view) are left alone.
   Events: iab_l1_auto (opened), iab_l1_skip_<why> (not opened). Revert = remove the script tag in index.html.
   Fix Dec 18: app.js writes #home before this runs, so "#home" counts as no hash (the first version never fired). */
(function(){
  try{
    const ua=navigator.userAgent||"",play=/[?&]l1=1(&|$)/.test(location.search);
    /* mnaprep.com/play (said in every video) opens Level 1 in any browser */
    if(!play&&!/FBAN|FBAV|FB_IAB|FBIOS|Instagram|musical_ly|BytedanceWebview|TikTok|Snapchat/i.test(ua))return;
    if(location.pathname!=="/"||(location.hash.length>1&&location.hash!=="#home")||/[?&](plan|ref|signup|invite|ch|mock)=/.test(location.search))return;
    if(window.MA_PLAN_PARAM)return; /* Jan 1, 2027: schoolplan.js strips ?plan= from the URL before this runs, so Level 1 was opening on top of the plan they asked for */
    if(localStorage.getItem("ma-iab-l1"))return;
    localStorage.setItem("ma-iab-l1","1");
  }catch(e){return}
  try{if(/[?&]l1=1(&|$)/.test(location.search)){const q=new URLSearchParams(location.search);q.delete("l1");history.replaceState(null,"",location.pathname+(q.toString()?"?"+q:""))}}catch(e){}
  const ev=n=>{(function fire(k){if(window.maEv){try{maEv(n)}catch(e){}return}if(k<40)setTimeout(()=>fire(k+1),250)})(0)};
  const fresh=()=>{try{if(typeof S==="undefined")return false;
    if(S.plan&&S.plan.order)return false;
    if(S.best&&Object.keys(S.best).length)return false;return true}catch(e){return false}};
  const go=()=>{const b=document.getElementById("landGo");if(!b)return false;
    if(!fresh()){ev("iab_l1_skip_progress");return true}
    if(document.querySelector(".auth-ov,.panel.open,#overlay:not([hidden])")){ev("iab_l1_skip_busy");return true}
    try{b.click();ev("iab_l1_auto")}catch(e){ev("iab_l1_skip_err")}return true};
  const start=()=>{let n=0;(function tick(){if(go())return;if(++n<40)setTimeout(tick,150);else ev("iab_l1_skip_nobtn")})()};
  (function wait(k){const A=window.MA_AUTH;
    if(A&&A.ready){A.ready.then(s=>{if(s){ev("iab_l1_skip_signed");return}setTimeout(start,400)}).catch(()=>setTimeout(start,400));return}
    if(k<40)setTimeout(()=>wait(k+1),150);else setTimeout(start,400)})(0);
})();

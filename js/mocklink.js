/* Dec 18, 2026: one link straight into the free voice mock interview (the Superday's first interview is free).
   mnaprep.com/?mock=1 -> signed in: the interview starts. Signed out: sign-up opens with a short note, and the interview
   starts the moment the account exists. Used by /tools/ai-mock-interview/. Events: mock_land, mock_auth_shown, mock_start. */
(function(){
  /* signing in reloads the page (js/backend.js), and a confirm-email link opens a new one: remember the interview for an hour */
  const K="ma-mock-go",q=new URLSearchParams(location.search),land=!!q.get("mock");
  let kept=0;try{kept=+localStorage.getItem(K)||0}catch(e){}
  if(!land&&!(kept>Date.now()))return;
  const ev=n=>{try{window.maEv&&maEv(n)}catch(e){}};
  if(land){ev("mock_land");try{localStorage.setItem(K,String(Date.now()+36e5))}catch(e){}}
  try{localStorage.setItem("ma-iab-l1","1")}catch(e){} // don't auto-start Level 1 over the interview
  q.delete("mock");try{history.replaceState(null,"",location.pathname+(q.toString()?"?"+q:"")+location.hash)}catch(e){}
  let asked=false,n=0;
  (function wait(){
    const A=window.MA_AUTH;
    if(A&&A.session&&typeof window.maSuperday==="function"){try{localStorage.removeItem(K)}catch(e){}ev("mock_start");try{maSuperday()}catch(e){}return}
    if(land&&A&&!A.session&&!asked&&typeof window.maOpenAuth==="function"&&n>6){asked=true;ev("mock_auth_shown");
      try{maOpenAuth("up")}catch(e){}
      try{toast("Make a free account and your AI interview starts right away")}catch(e){}}
    if(++n<1200)setTimeout(wait,500); // keeps waiting up to 10 minutes for the sign-up to finish
  })();
})();

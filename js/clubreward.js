/* M&A: club Pro reward. Start a club, get one other real person to join and clear Level 1: both get 7 days of Pro (once per person).
   The server (netlify/functions/club-reward.mjs) decides everything; this file just reports in and shows the result. */
(function(){
  if(typeof S==="undefined"||typeof renderClub!=="function")return;
  const KEY="ma-clubrw",now=()=>Date.now();
  const rd=()=>{try{return JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){return{}}};
  const wr=o=>{try{localStorage.setItem(KEY,JSON.stringify(o))}catch(e){}};
  let busy=false;
  async function call(action,code){
    const A=window.MA_AUTH;if(!A||!A.sb)return null;
    try{const s=(await A.sb.auth.getSession()).data.session;if(!s)return null;
      const dk=window.maDevKeys?await maDevKeys():{};
      const r=await fetch("/.netlify/functions/club-reward",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+s.access_token},body:JSON.stringify({action,code,...dk})});
      return await r.json().catch(()=>null)}catch(e){return null}}
  async function check(){
    if(busy||!S.club||!S.club.code)return;
    const st=rd(),code=S.club.code,owner=!!S.club.officer,key=(owner?"o:":"m:")+code;
    if(st[key]==="done"||now()-(st[key+":t"]||0)<10*60e3)return; /* ask at most every 10 min per club */
    busy=true;st[key+":t"]=now();wr(st);
    try{const j=await call(owner?"mine":"settle",code);
      if(!j)return;
      if(j.paid){try{if(typeof toast==="function")toast("🎉 1 week of Pro unlocked: your club got a new member")}catch(e){}
        try{if(window.maClubClaim)maClubClaim()}catch(e){}
        const s3=rd();s3["rw:"+code]=1;wr(s3)}
      if(j.drop||j.paid){const s2=rd();if(!owner||j.paid)s2[key]="done";wr(s2)}
    }finally{busy=false}}
  const _rc=renderClub;
  renderClub=function(){_rc.apply(this,arguments);try{
    const el=document.getElementById("clubCard");if(!el||!S.club||!S.club.code||el.querySelector(".cr-note"))return;
    const done=rd()["rw:"+S.club.code];if(done)return;
    const n=document.createElement("p");n.className="note cr-note";
    n.textContent=S.club.officer?"Bonus: when 1 friend joins your club and clears Level 1, you both get 1 week of Pro.":"Bonus: clear Level 1 and you and your club's founder each get 1 week of Pro.";
    el.appendChild(n);setTimeout(check,2500)}catch(e){console.error(e)}};
  try{renderClub()}catch(e){}
})();

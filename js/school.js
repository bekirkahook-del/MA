/* "Your school" card on Compete → Friends. Real numbers only, from the public leaderboard (players).
   Counts show once a school has enough people to mean something; before that it's an invite prompt. */
(function(){
  const MIN=5;
  const norm=s=>String(s||"").toLowerCase().replace(/[^a-z0-9]+/g," ").replace(/\b(the|university|univ|of|college)\b/g,"").replace(/\s+/g," ").trim();
  const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const css=`.sc-card{border:1px solid var(--rule);border-radius:6px;background:var(--sheet);padding:18px 20px;margin-bottom:20px}
.sc-k{font-family:var(--mono);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--brass)}
.sc-h{font-size:22px;font-weight:700;margin:6px 0 4px;color:var(--ink);line-height:1.25}.sc-h b{color:var(--cobalt)}
.sc-sub{font-size:13.5px;color:var(--ink-2);margin:0}
.sc-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:14px 0}
.sc-stat{border:1px solid var(--rule);border-radius:4px;padding:10px 12px;background:var(--paper)}.sc-stat b{display:block;font-family:var(--mono);font-size:20px;color:var(--ink)}.sc-stat span{font-size:11.5px;color:var(--ink-2)}
.sc-top{display:flex;flex-direction:column;gap:6px;margin:4px 0 14px}.sc-top div{display:flex;justify-content:space-between;font-size:14px}.sc-top em{font-style:normal;font-family:var(--mono);color:var(--ink-2)}
.sc-btn{font:inherit;font-size:14px;font-weight:600;padding:9px 16px;border-radius:4px;border:1px solid var(--ink);background:var(--ink);color:var(--paper);cursor:pointer}
@media(max-width:520px){.sc-stats{grid-template-columns:1fr 1fr}}`;
  const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
  const players=()=>{try{return Array.isArray(PLAYERS)?PLAYERS:[]}catch(e){return[]}};
  const mySchool=()=>{try{return (S&&S.profile&&S.profile.school)||""}catch(e){return""}};
  const me=()=>{try{return myId}catch(e){return null}};
  let last="";
  function draw(){const pane=document.querySelector('[data-pane="friends"]');if(!pane)return;
    let el=document.getElementById("schoolCard");if(!el){el=document.createElement("div");el.id="schoolCard";pane.insertBefore(el,pane.firstChild)}
    const school=mySchool(),P=players(),key=norm(school);
    const by={};P.forEach(p=>{const k=norm(p.school);if(!k)return;(by[k]=by[k]||{name:p.school,list:[]}).list.push(p)});
    const ranked=Object.values(by).filter(s=>s.list.length>=MIN).sort((a,b)=>b.list.length-a.list.length);
    const mine=key&&by[key],n=mine?mine.list.length:0;
    let html;
    if(!school){html=`<div class="sc-k">Your school</div><div class="sc-h">See who from your school is training</div><p class="sc-sub">Add your school in your profile to join its team on the leaderboard.</p>`}
    else if(n<MIN){html=`<div class="sc-k">School league</div><div class="sc-h">Put ${esc(school)} on the board</div><p class="sc-sub">Schools join the league at ${MIN} students. ${n?`${esc(school)} has <b>${n}</b>. ${MIN-n} more`:`Be one of the first ${MIN}`} and you're ranked against every other school.</p><div style="height:8px;border-radius:99px;background:var(--paper);border:1px solid var(--rule);margin:12px 0;overflow:hidden"><i style="display:block;height:100%;width:${Math.round(n/MIN*100)}%;background:var(--cobalt)"></i></div><button class="sc-btn" id="scInvite">Recruit classmates</button><p class="sc-sub" style="margin-top:10px">Run a finance club? <a href="/ambassadors/?utm_source=school_league" style="color:var(--cobalt)">Become an ambassador</a> and earn $2.50 for every new paying member.</p>`}
    else{const xp=mine.list.reduce((a,p)=>a+(+p.xp||0),0),rank=ranked.findIndex(s=>norm(s.name)===key)+1;
      const top=mine.list.slice().sort((a,b)=>(b.xp||0)-(a.xp||0)).slice(0,3);
      html=`<div class="sc-k">Your school</div><div class="sc-h"><b>${n}</b> students from ${esc(school)} are training on M&A Prep</div><p class="sc-sub">${rank===1?"Your school is #1 right now. Keep it there.":rank?`Your school is #${rank} of ${ranked.length} schools.`:""}</p>
        <div class="sc-stats"><div class="sc-stat"><b>${n}</b><span>Students</span></div><div class="sc-stat"><b>${xp.toLocaleString()}</b><span>Team XP</span></div><div class="sc-stat"><b>${rank?"#"+rank:"–"}</b><span>School rank</span></div></div>
        <div class="sc-top">${top.map((p,i)=>`<div><span>${["🥇","🥈","🥉"][i]} ${esc((()=>{try{return displayName(p.id)}catch(e){return"Student"}})())}</span><em>${(+p.xp||0).toLocaleString()} XP</em></div>`).join("")}</div>
        <button class="sc-btn" id="scInvite">Invite friends to your team</button>`}
    const sig=html;if(sig===last)return;last=sig;el.className="sc-card";el.innerHTML=html;
    const b=document.getElementById("scInvite");if(b)b.onclick=async()=>{let code="";try{code=window.maRefCode?await maRefCode():""}catch(e){}const url="https://mnaprep.com/?utm_source=school_league"+(school?"&sch="+encodeURIComponent(school.slice(0,60)):"")+(code?"&ref="+code:"");try{window.maEv&&maEv("league_invite")}catch(e){}const text=`I'm training for finance interviews on M&A Prep. Help put ${school||"our school"} on the M&A Prep school league:`;
      try{if(navigator.share){await navigator.share({title:"M&A Prep",text,url});return}}catch(e){return}
      try{await navigator.clipboard.writeText(text+" "+url);b.textContent="Link copied ✓";setTimeout(()=>{b.textContent="Invite friends"},2000)}catch(e){}}}
  /* league invite landing: ?sch=<school> fills an empty profile school (editable in the profile).
     Guests only: a signed-in device may not have loaded its saved profile yet, and a link must never replace the school in it. */
  try{const q=new URLSearchParams(location.search),sc=(q.get("sch")||"").replace(/[<>]/g,"").trim().slice(0,60);let tok=false;try{tok=!!localStorage.getItem("sb-nbakxpnhcfzdosbzbupd-auth-token")}catch(e){};if(sc){try{window.maEv&&maEv("league_land")}catch(e){}
    const fill=(k)=>{if(typeof S==="undefined"||!S.profile){if(k<40)setTimeout(()=>fill(k+1),250);return}
      if(!tok&&!S.profile.school&&!(S.settings&&S.settings.noSchool)){S.profile.school=sc;try{save()}catch(e){}try{toast&&toast(`You're on the ${sc} team. Change it anytime in your profile.`)}catch(e){}}};fill(0);
    q.delete("sch");try{history.replaceState(null,"",location.pathname+(q.toString()?"?"+q:"")+location.hash)}catch(e){}}}catch(e){}
  setTimeout(draw,1500);setInterval(()=>{const p=document.querySelector('[data-pane="friends"]');if(p&&!p.hidden)draw()},4000);
  document.addEventListener("click",()=>setTimeout(draw,300));
})();

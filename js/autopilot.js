/* Recruiting autopilot (Pro): the next 14 days planned for the student, rebuilt from their own data every time it
   opens (application deadlines, contact follow-ups, target firms with no contact yet, weakest quiz levels, a weekly
   Superday and coffee chat). Tasks are checked off in S.apDone. Free: today's tasks; the full 2 weeks is Pro.
   Plan math lives in recruitcore.js (MARecruit.plan); actions run through maRecruitGo (readiness.js). */
(function(){
  "use strict";
  if(!window.MARecruit)return;
  const R=window.MARecruit,$=s=>document.querySelector(s);
  const env=()=>({TRACKS,qKey,today:today()});
  const ICON={apply:"📝",network:"🤝",interview:"🎤",study:"📚"};
  const css=`.ap-day{margin:12px 0 4px;font-family:var(--mono);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--brass)}
.ap-t{display:grid;grid-template-columns:auto 1fr auto;gap:2px 10px;align-items:center;border:1px solid var(--rule);border-radius:6px;padding:9px 12px;margin:6px 0;background:var(--sheet)}
.ap-t input{width:20px;height:20px;grid-row:1/3}.ap-t span{font-size:12.5px;color:var(--ink-2)}.ap-t .btn{grid-row:1/3;grid-column:3}.ap-t.done b{text-decoration:line-through;opacity:.55}
.ap-sum{display:flex;gap:22px;flex-wrap:wrap;margin:8px 0 4px}.ap-sum div{display:flex;flex-direction:column}.ap-sum b{font-size:22px}.ap-sum span{font-size:12.5px;color:var(--ink-2)}`;
  const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
  const ev=n=>{try{window.maEv&&maEv(n)}catch(e){}};
  const dayName=(k,t)=>{const d=R.daysBetween(t,k);if(d===0)return "Today";if(d===1)return "Tomorrow";const [y,m,dd]=k.split("-").map(Number);return new Date(y,m-1,dd).toLocaleDateString(undefined,{weekday:"long",month:"short",day:"numeric"})};

  function open(){ev("autopilot_open");const t=today(),pro=isPro(),all=R.plan(S,env(),14),done=S.apDone=S.apDone||{};
    /* forget check marks older than 3 weeks */
    for(const k of Object.keys(done))if(typeof done[k]==="string"&&R.daysBetween(done[k],t)>21)delete done[k];
    const shown=pro?all:all.filter(x=>x.date===t),hidden=all.length-shown.length,todayN=all.filter(x=>x.date===t).length,todayDone=all.filter(x=>x.date===t&&done[x.id]).length;
    const days=[...new Set(shown.map(x=>x.date))];
    const tg=R.targets(S);
    openPanel(`<div class="label">Recruiting autopilot</div><h2>${pro?"Your next 14 days":"Today's plan"}</h2>
    <p class="sub">Built from your applications, contacts, target firms and weakest topics. It re-plans itself every time you open it, so just do today's list.</p>
    <div class="ap-sum"><div><b>${todayDone}/${todayN}</b><span>done today</span></div><div><b>${all.length}</b><span>tasks in 2 weeks</span></div><div><b>${tg.length}</b><span>target firm${tg.length===1?"":"s"}</span></div></div>
    ${tg.length?"":`<p class="note">Add target firms in <a href="#" id="apRd">Offer Readiness</a> or your Applications and the plan gets specific.</p>`}
    ${days.map(d=>`<div class="ap-day">${esc(dayName(d,t))}</div>${shown.filter(x=>x.date===d).map(x=>`<label class="ap-t${done[x.id]?" done":""}"><input type="checkbox" data-id="${x.id}"${done[x.id]?" checked":""}><b>${ICON[x.kind]||""} ${esc(x.text)}</b><span>${esc(x.why||"")}</span>${x.act?`<button class="btn sm" type="button" data-go="${x.id}">Go</button>`:""}</label>`).join("")}`).join("")}
    ${!pro&&hidden?`<div class="rd-lock"><b>${hidden} more tasks planned for the next 2 weeks</b><p class="note" style="margin:6px 0 10px">Pro plans every day up to your deadlines: follow-ups, applications, Superdays and what to study.</p><button class="btn" id="apPro">See my full plan</button></div>`:""}
    <div class="actions"><button class="ghost" id="apRd2">Offer Readiness</button></div>`);
    panel.classList.add("wide");
    panel.querySelectorAll("[data-id]").forEach(c=>c.onchange=()=>{const id=c.dataset.id;if(c.checked){done[id]=t;ev("autopilot_done")}else delete done[id];save();c.closest(".ap-t").classList.toggle("done",c.checked);
      const n=all.filter(x=>x.date===t&&done[x.id]).length;const sb=panel.querySelector(".ap-sum b");if(sb)sb.textContent=`${n}/${todayN}`});
    panel.querySelectorAll("[data-go]").forEach(b=>b.onclick=e=>{e.preventDefault();const x=all.find(y=>y.id===b.dataset.go);if(x&&window.maRecruitGo)maRecruitGo(x.act,x.arg)});
    const p=$("#apPro");if(p)p.onclick=()=>{ev("autopilot_upsell");upgrade("Your full recruiting plan is part of Pro")};
    const rd=()=>window.maReadiness&&maReadiness();const a=$("#apRd");if(a)a.onclick=e=>{e.preventDefault();rd()};$("#apRd2").onclick=rd}
  window.maAutopilot=open;
})();

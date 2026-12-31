/* Offer Readiness Score (Pro north star): a 0-100 score per target bank built from the student's own data
   (technicals, Superdays, networking, application), what drags it down, and the next 3 fixes (Pro).
   Free: do the work (quizzes, Superdays, coffee chats) and see what counts, but the scores stay locked; Pro reveals
   every score, its breakdown and the 3 fixes. A locked score is never written into the page, not even blurred.
   Math lives in recruitcore.js (window.MARecruit). Also adds the "Recruiting HQ" card under the Practice toolkit
   and a readiness card on the Pro page. Fires maEv("readiness_up") at most once a week when a score went up. */
(function(){
  "use strict";
  if(!window.MARecruit)return;
  const R=window.MARecruit,$=s=>document.querySelector(s);
  const env=()=>({TRACKS,qKey,today:today()});
  const trackNames=ids=>ids.map(id=>(TRACKS.find(t=>t.id===id)||{}).name).filter(Boolean).join(", ");
  const col=v=>v<50?"#e5484d":v<75?"#f5a524":"#30a46c";
  const ev=n=>{try{window.maEv&&maEv(n)}catch(e){}};
  const css=`.rd-list{display:flex;flex-direction:column;gap:8px;margin:10px 0 14px}
.rd-row{display:grid;grid-template-columns:1fr 64px;gap:4px 12px;align-items:center;text-align:left;width:100%;border:1px solid var(--rule);border-radius:6px;background:var(--sheet);padding:11px 14px;font:inherit;color:var(--ink);cursor:pointer}
.rd-row:hover{border-color:var(--cobalt)}.rd-row b{font-size:16px}.rd-row small{display:block;font-size:12.5px;color:var(--ink-2)}
.rd-row em{font-style:normal;font-weight:800;font-size:22px;text-align:right;grid-row:1/3;grid-column:2}
.rd-bar{height:7px;background:var(--rule);border-radius:4px;overflow:hidden}.rd-bar i{display:block;height:100%;border-radius:4px}
.rd-chg{font-size:12px;font-weight:700;margin-left:6px}.rd-big{font-size:44px;font-weight:800;line-height:1;margin:6px 0 2px}
.rd-parts{display:flex;flex-direction:column;gap:10px;margin:12px 0}.rd-part{display:grid;grid-template-columns:1fr auto;gap:3px 10px;font-size:14px}.rd-part .rd-bar{grid-column:1/3}.rd-part span{font-size:12.5px;color:var(--ink-2);grid-column:1/3}
.rd-fix{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:center;border:1px solid var(--rule);border-radius:6px;padding:10px 12px;margin:6px 0;background:var(--paper)}.rd-fix span{font-size:12.5px;color:var(--ink-2)}.rd-fix .btn{grid-row:1/3;grid-column:2}
.rd-hid{letter-spacing:2px;color:var(--ink-2)!important}.rd-barlk i{width:100%!important;background:repeating-linear-gradient(45deg,var(--rule),var(--rule) 6px,transparent 6px,transparent 12px)!important}
.rd-lock{border:1px dashed var(--rule);border-radius:6px;padding:14px;text-align:center;margin:8px 0;background:var(--paper)}
.rd-add{display:flex;gap:8px;margin:6px 0}.rd-add input{flex:1;font:inherit;font-size:16px;padding:10px 12px;border:1px solid var(--rule);border-radius:4px;background:var(--sheet);color:var(--ink)}
.rhq{border:1px solid var(--rule);border-radius:6px;background:var(--sheet);padding:16px 18px;margin:0 0 20px}.rhq .kit{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:8px}
.rhq .kit button{display:flex;flex-direction:column;align-items:flex-start;gap:3px;text-align:left;border:1px solid var(--rule);border-radius:6px;background:var(--paper);padding:12px;font:inherit;color:var(--ink);cursor:pointer}.rhq .kit button:hover{border-color:var(--cobalt)}.rhq .kit span{font-size:13px;color:var(--ink-2)}
@media(max-width:560px){.rhq .kit{grid-template-columns:1fr}}`;
  const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);

  /* one place that turns a fix or autopilot task into an action */
  function go(act,arg){ev("recruit_go_"+act);
    const career=sub=>{closePanel();showTab("career");showSub("career",sub)};
    try{
      if(act==="superday"){if(!window.maSuperday)return toast("Loading…");maSuperday();if(arg)setTimeout(()=>{const i=document.getElementById("sdFirm");if(i&&!i.value)i.value=String(arg).slice(0,40)},0)}
      else if(act==="coffee"){closePanel();window.maCoffee?maCoffee():showSub("practice","coffee")}
      else if(act==="crm"){if(isPro()&&window.MA_KIT)MA_KIT.crmHome();else career("net")}
      else if(act==="contacts")career("net");
      else if(act==="apps")career("apps");
      else if(act==="level"){closePanel();showTrack(arg[0]);const tr=TRACKS.find(x=>x.id===arg[0]);if(tr&&typeof showBrief==="function")showBrief(tr,arg[1])}
      else if(act==="track"){closePanel();showTrack(arg)}
      else if(act==="autopilot")window.maAutopilot&&maAutopilot();
    }catch(e){console.error(e)}}
  window.maRecruitGo=go;

  const weekKey=()=>{const d=new Date();d.setHours(0,0,0,0);d.setDate(d.getDate()-((d.getDay()+6)%7));return R.dkey(d)};
  /* score every target, store today's value, report the north-star event once a week */
  function scoreAll(){const t=today(),list=R.targets(S).map(f=>{const sc=R.score(S,f,env());R.record(S,f,sc.total,t);sc.chg=R.weekChange(S,f,t);return sc});
    if(list.some(x=>x.chg>0)&&S.rdUpWk!==weekKey()){S.rdUpWk=weekKey();ev("readiness_up")}
    try{save()}catch(e){}return list}
  const chg=c=>c==null?"":`<span class="rd-chg" style="color:${c>0?"#30a46c":c<0?"#e5484d":"var(--ink-2)"}">${c>0?"▲ "+c:c<0?"▼ "+(-c):"±0"} this week</span>`;
  const LOCK=`<em class="rd-hid" aria-label="Score locked">🔒</em>`,lockBar=`<div class="rd-bar rd-barlk"><i></i></div>`;
  const unlock=firm=>{ev("readiness_upsell");upgrade(firm?`See your ${firm} readiness score with Pro`:"See your readiness scores with Pro")};
  const bar=(v,max)=>`<div class="rd-bar"><i style="width:${Math.max(3,Math.round(v/max*100))}%;background:${col(v/max*100)}"></i></div>`;

  function home(){ev("readiness_open");const list=scoreAll(),pro=isPro(),manual=(S.rdTargets||[]).length;
    if(list.length&&!pro)ev("readiness_locked_view");
    openPanel(`<div class="label">Offer Readiness</div><h2>${list.length?(pro?"How ready you are for each bank":"Your readiness scores are ready"):"Which banks are you aiming for?"}</h2>
    <p class="sub">${list.length?(pro?"One score per firm, out of 100, from your own practice: technicals, Superdays, networking and your application. Tap a firm to see what's holding it back.":"We scored you out of 100 for each firm from your quizzes, mock Superdays, coffee chats, contacts and applications. Unlock Pro to see your scores and the fixes that raise them."):"Add the firms you want an offer from. Your score for each one comes from your quizzes, mock Superdays, coffee chats, contacts and applications."}</p>
    ${list.length?`<div class="rd-list">${list.map((x,k)=>`<button class="rd-row" data-rdk="${k}"><div><b>${esc(x.firm)}</b><small>${esc(x.arch.name)} style${pro?chg(x.chg):""}</small></div>${pro?`<em style="color:${col(x.total)}">${x.total}</em>${bar(x.total,100)}`:LOCK+lockBar}</button>`).join("")}</div>
    ${pro?"":`<div class="actions" style="margin-top:0"><button class="btn" id="rdUnlock">Unlock my scores</button><button class="ghost" id="rdTest">Take the readiness test</button></div>`}`:""}
    <label class="note" for="rdIn">Add a target firm</label><div class="rd-add"><input id="rdIn" maxlength="40" placeholder="e.g. Evercore, Goldman Sachs, Blackstone"><button class="btn" id="rdAdd">Add</button></div>
    <p class="note" style="font-size:12.5px">Firms in your Applications are added automatically. Styles (bulge bracket, elite boutique, PE, markets…) shape which skills count most; they aren't claims about what any real firm asks.</p>
    <div class="actions"><button class="ghost" id="rdAuto">Open my recruiting autopilot</button></div>`);
    panel.classList.add("wide");
    panel.querySelectorAll("[data-rdk]").forEach(b=>b.onclick=()=>detail(list[+b.dataset.rdk].firm));
    {const u=$("#rdUnlock");if(u)u.onclick=()=>unlock();const tt=$("#rdTest");if(tt)tt.onclick=()=>go("superday",list[0].firm)}
    const add=()=>{const v=($("#rdIn").value||"").trim().replace(/[<>]/g,"").slice(0,40);if(!v)return;
      if(!pro&&manual>=1&&!(S.rdTargets||[]).some(f=>R.sameFirm(f,v))){upgrade("Track readiness for more firms with Pro");return}
      S.rdTargets=(S.rdTargets||[]).filter(f=>!R.sameFirm(f,v)).concat(v);ev("readiness_target");save();detail(v)};
    $("#rdAdd").onclick=add;$("#rdIn").onkeydown=e=>{if(e.key==="Enter")add()};$("#rdAuto").onclick=()=>go("autopilot");}

  function detail(firm){const t=today(),sc=R.score(S,firm,env());R.record(S,firm,sc.total,t);sc.chg=R.weekChange(S,firm,t);try{save()}catch(e){}
    const P=sc.parts,pro=isPro(),fx=R.fixes(sc,env()),manual=(S.rdTargets||[]).some(f=>R.sameFirm(f,firm));
    const rows=[["Technicals",P.tech,P.tech.n?`${Math.round(P.tech.acc*100)}% right on ${P.tech.n} answers in ${esc(trackNames(sc.arch.tracks))}${P.tech.n<40?" (full weight after 40)":""}`:"No answers yet on the tracks this kind of firm tests"],
      ["Interviews",P.interview,P.interview.n?`Average ${P.interview.avg.toFixed(1)}/10 over your last ${P.interview.n>1?P.interview.n+" Superdays":"Superday"}${P.interview.matched?"":" (none in this style yet, counted at 80%)"}`:"No mock Superdays yet"],
      ["Networking",P.network,`${P.network.contacts.length?`${P.network.contacts.length} contact${P.network.contacts.length>1?"s":""} here, best stage: ${esc(P.network.contacts.map(c=>c.stage).filter(Boolean)[0]||"contact")}`:"Nobody at this firm in your contacts"} · coffee-chat best ${P.network.coffee||0}/10`],
      ["Application",P.apply,P.apply.app?`Stage: ${esc(P.apply.app.stage)}${P.apply.app.d?` · deadline ${esc(P.apply.app.d)}`:""}`:"Not in your applications yet"]];
    /* free: say what was counted, never the score or the percentages behind it */
    if(!pro){ev("readiness_locked_view");rows[0][2]=P.tech.n?`${P.tech.n} answers counted from ${esc(trackNames(sc.arch.tracks))}`:"No answers yet on the tracks this kind of firm tests";
      rows[1][2]=P.interview.n?`${P.interview.n>1?P.interview.n+" mock Superdays":"1 mock Superday"} counted`:"No mock Superdays yet";
      rows[2][2]=`${P.network.contacts.length?`${P.network.contacts.length} contact${P.network.contacts.length>1?"s":""} here`:"Nobody at this firm in your contacts"} · ${(S.coffee||[]).length?"coffee chats counted":"no coffee chats yet"}`;
      rows[3][2]=P.apply.app?`In your applications (${esc(P.apply.app.stage)})`:"Not in your applications yet"}
    const low=rows.slice().sort((a,b)=>a[1].pts/a[1].max-b[1].pts/b[1].max)[0];
    openPanel(`<div class="label">Offer Readiness · ${esc(sc.arch.name)} style</div><h2>${esc(firm)}</h2>
    ${pro?`<div class="rd-big" style="color:${col(sc.total)}">${sc.total}<small style="font-size:18px;color:var(--ink-2)">/100</small></div>${chg(sc.chg)}`
      :`<div class="rd-lock"><div class="rd-big">🔒<small style="font-size:18px;color:var(--ink-2)"> /100</small></div><b>Your ${esc(firm)} score is ready</b><p class="note" style="margin:6px 0 10px">Pro shows your score, how it changes each week, and the 3 fixes that raise it most.</p><button class="btn" id="rdUnlock">Unlock my score</button></div>`}
    <div class="rd-parts">${rows.map(([n,p,d])=>`<div class="rd-part"><b>${n}</b><b>${pro?`${p.pts}/${p.max}`:`🔒 /${p.max}`}</b>${pro?bar(p.pts,p.max):lockBar}<span>${d}</span></div>`).join("")}</div>
    <p class="sub"><b>Holding you back most:</b> ${low[0].toLowerCase()}.</p>
    <div class="label" style="margin-top:14px">Your next ${fx.length} fixes</div>
    ${pro?fx.map((f,k)=>`<div class="rd-fix"><b>${esc(f.text)} <small style="color:#30a46c">+${f.gain} pts max</small></b><span>${esc(f.why)}</span><button class="btn sm" data-fx="${k}">Go</button></div>`).join("")
      :`<p class="note">${fx.length} fixes are ranked for you, by how many points each one adds. They unlock with your score.</p>`}
    <div class="actions"><button class="${pro?"btn":"ghost"}" id="rdSd">${pro?`Run a Superday in ${esc(firm)} style`:"Take the readiness test"}</button>${pro&&sc.total>=50&&window.maShareScore?`<button class="ghost" id="rdShare">Share my score</button>`:""}<button class="ghost" id="rdBack">All firms</button>${manual?`<button class="ghost" id="rdDel">Remove</button>`:""}</div>`);
    panel.classList.add("wide");
    panel.querySelectorAll("[data-fx]").forEach(b=>b.onclick=()=>{const f=fx[+b.dataset.fx];go(f.act,f.arg)});
    {const u=$("#rdUnlock");if(u)u.onclick=()=>unlock(firm)}
    $("#rdSd").onclick=()=>go("superday",firm);{const sh=$("#rdShare");if(sh)sh.onclick=()=>maShareScore({firm,score:sc.total})}$("#rdBack").onclick=home;
    const d=$("#rdDel");if(d)d.onclick=()=>{S.rdTargets=(S.rdTargets||[]).filter(f=>!R.sameFirm(f,firm));save();home()};}

  window.maReadiness=firm=>firm?detail(firm):home();

  /* Practice page: "Recruiting HQ" card under the toolkit */
  function drawHQ(){const anchor=$("#toolkitCard")||$("#weakCard");if(!anchor)return;let el=$("#recruitHQ");if(!el){el=document.createElement("div");el.id="recruitHQ";el.className="rhq";anchor.after(el)}
    const tg=R.targets(S),top=tg.length?R.score(S,tg[0],env()):null,P=isPro()?"":` <i style="font-style:normal;font-size:.7em;border:1px solid currentColor;border-radius:99px;padding:0 6px;opacity:.7">Pro</i>`;
    let todayN=0;try{const t=today();todayN=R.plan(S,env(),14).filter(x=>x.date===t&&!(S.apDone||{})[x.id]).length}catch(e){}
    el.innerHTML=`<div class="label">Recruiting HQ</div><div class="kit"><button data-hq="rd"><b>Offer Readiness${top?`: ${esc(top.firm)} ${isPro()?top.total+"/100":"🔒"}`:""}</b><span>${top?(isPro()?"See what's holding your score back":"Your score is ready. Unlock it with Pro"):"A 0-100 score for every bank you want"}</span></button><button data-hq="ap"><b>Recruiting autopilot${P}</b><span>${todayN?`${todayN} thing${todayN>1?"s":""} to do today`:"Your next 14 days, planned for you"}</span></button></div>`;
    el.querySelectorAll("[data-hq]").forEach(b=>b.onclick=()=>b.dataset.hq==="rd"?home():go("autopilot"))}
  try{const _rw=renderWeakCard;renderWeakCard=function(){_rw.apply(this,arguments);try{drawHQ()}catch(e){console.error(e)}}}catch(e){console.error(e)}
  try{drawHQ()}catch(e){}

  /* Pro page: readiness card right under the north-star section */
  function drawPro(){const page=$("#proPage");if(!page)return;const pro=isPro();const tg=R.targets(S),list=tg.slice(0,3).map(f=>R.score(S,f,env()));
    const sec=document.createElement("section");sec.className="pro-ns";sec.id="proRd";sec.setAttribute("aria-label","Offer Readiness");
    sec.innerHTML=`<span class="label">Offer Readiness</span><h2>Know how ready you are for each bank</h2>
      <p>A 0-100 score for every firm you're targeting, built from your practice, Superdays, networking and applications. ${pro?"Your next 3 fixes are one tap away.":"Free accounts get scored too; Pro shows the scores and the next 3 things that raise them."}</p>
      ${list.length?`<div class="rd-list">${list.map(x=>`<button class="rd-row" data-f="${esc(x.firm)}"><div><b>${esc(x.firm)}</b><small>${esc(x.arch.name)} style</small></div>${pro?`<em style="color:${col(x.total)}">${x.total}</em>${bar(x.total,100)}`:LOCK+lockBar}</button>`).join("")}</div>`:""}
      <button class="btn" type="button" id="proRdGo">${list.length?(pro?"See my readiness":"Unlock my scores"):"Score my target banks"}</button>`;
    const old=$("#proRd");if(old)old.remove();const ns=page.querySelector(".pro-ns");ns?ns.after(sec):page.prepend(sec);
    sec.querySelectorAll("[data-f]").forEach(b=>b.onclick=()=>detail(b.dataset.f));$("#proRdGo").onclick=()=>{ev("pro_readiness");list.length&&!pro?unlock():home()}}
  try{const _rp=renderPro;renderPro=function(){_rp.apply(this,arguments);try{drawPro()}catch(e){console.error(e)}}}catch(e){console.error(e)}
  try{drawPro()}catch(e){}
})();

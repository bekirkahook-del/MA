/* ================= M&A: Career Ladder rewards + redesigned Pro page ================= */
(function(){
  if(typeof RANKS==="undefined"||typeof S==="undefined")return;
  const PRESTIGE_STEP=400,TOP=RANKS[RANKS.length-1][1];
  /* what each promotion unlocks (index = rank index) */
  const LADDER=[
    {ring:0,perks:[["🎓","Your training starts","Every track, the daily question and Rapid Fire. Free forever."]]},
    {ring:1,accent:"emerald",perks:[["🥉","Bronze ring","A bronze ring around your photo everywhere you appear."],["🎨","Emerald theme","A new accent color for the whole site."]]},
    {ring:1,shields:1,perks:[["🛡️","1 Streak Shield","Miss a day and your streak survives. Used automatically."]]},
    {ring:2,accent:"plum",perks:[["🥈","Silver ring","Upgrade from bronze. Shows on every board."],["🎨","Plum theme","Another accent color to make it yours."]]},
    {ring:2,shields:2,perks:[["🛡️","2 more Streak Shields","Protects your streak through a busy week."]]},
    {ring:3,accent:"crimson",perks:[["🥇","Gold ring","Rare air. Only a few reach Director."],["🎨","Crimson theme","A bold new accent color."]]},
    {ring:4,accent:"gold",pass:3,shields:3,perks:[["💎","Animated MD ring","The top ring on the site."],["⭐","3 days of Pro, free","Three days of every Pro feature, plus 20 AI uses a day."],["🛡️","3 more Streak Shields","Plus 1 more every Prestige level after this."]]}
  ];
  const ACCENTS={cobalt:["Cobalt",0,"#2448D8","#E3E9FC","#7C97FF","#1E2A52"],emerald:["Emerald",1,"#0F7A55","#DDF3EA","#4FD1A0","#123A2D"],plum:["Plum",3,"#7A2FB5","#F0E4FA","#C79BFF","#33204A"],crimson:["Crimson",5,"#C0283C","#FBE3E6","#FF7D8C","#4A1A22"],gold:["Gold",6,"#A87B10","#F6ECD2","#E6BE5A","#3D3114"]};
  const RW=()=>{S.rw=S.rw||{};S.rw.got=S.rw.got||{};S.rw.shields=S.rw.shields||0;S.rw.used=S.rw.used||[];return S.rw};
  const myRank=()=>rankOf(totalXP());
  const prestige=x=>x>=TOP?Math.floor((x-TOP)/PRESTIGE_STEP):0;
    const ringTier=r=>(LADDER[r]||LADDER[0]).ring||0;
  const passLeft=()=>Math.max(0,Math.ceil(((RW().passUntil||0)-Date.now())/864e5));

  /* grant rewards for every rank reached (works retroactively for existing players) */
  function grant(){const w=RW(),r=myRank(),x=totalXP(),got=[];
    for(let i=1;i<=r;i++){if(w.got[i])continue;w.got[i]=Date.now();const L=LADDER[i];
      if(L.shields)w.shields+=L.shields;
      if(L.pass)w.passUntil=Math.max(w.passUntil||0,Date.now())+L.pass*864e5;
      got.push(i)}
    const pr=prestige(x);if((w.prestige||0)<pr){w.shields+=pr-(w.prestige||0);w.prestige=pr;got.push("p"+pr)}
    if(got.length){save();if(got.some(i=>LADDER[i]&&LADDER[i].pass))setTimeout(()=>{try{syncBilling()}catch(e){}},500)}return got}

  /* Streak Shields: fill missed days right before today so the streak survives */
  function useShields(){const w=RW();if(!w.shields)return;const D=S.daily||{},key=d=>d.toLocaleDateString("en-CA");
    const d=new Date();d.setDate(d.getDate()-1);const miss=[];
    while(!(key(d)in D)&&miss.length<=w.shields&&miss.length<4){miss.push(key(d));d.setDate(d.getDate()-1)}
    if(!miss.length||miss.length>w.shields||!(key(d)in D))return;
    let run=0;const c=new Date(d);while(key(c)in D&&run<3){run++;c.setDate(c.getDate()-1)}if(run<2)return;
    miss.forEach(k=>{D[k]="shield";w.used.unshift(k)});w.shields-=miss.length;w.used=w.used.slice(0,20);save();
    setTimeout(()=>{try{toast(`🛡️ Streak Shield used. Your ${streak()}-day streak is safe.`)}catch(e){}},1200)}

  /* Pro pass from ranking up */
  {const _ip=isPro;isPro=function(){return _ip()||((S.rw&&S.rw.passUntil||0)>Date.now())};
   const _pl=proLabel;proLabel=function(){if(!_ip()&&passLeft())return `Pro pass · ${passLeft()} day${passLeft()===1?"":"s"} left`;return _pl()}}

  /* rings around avatars */
  {const _av=avatar;avatar=function(id,name,size){let h=_av(id,name,size);let r=0;
    try{if(id===myId||id==="me")r=myRank();else{const p=(typeof PLAYERS!=="undefined"?PLAYERS:[]).find(q=>q.id===id);r=p?p.rank||0:0}}catch(e){}
    const t=ringTier(r);return t?h.replace('class="av','class="av rr'+t):h}}

  /* accent themes */
  function applyAccent(){const k=RW().accent||"cobalt",a=ACCENTS[k]||ACCENTS.cobalt;let st=document.getElementById("rwAccent");
    if(!st){st=document.createElement("style");st.id="rwAccent";document.head.appendChild(st)}
    /* !important + attribute selectors: the light/dark setting sets --cobalt on :root[data-theme], which used to win */
    st.textContent=k==="cobalt"?"":`:root,:root[data-theme],:root[data-theme="light"]{--cobalt:${a[2]}!important;--cobalt-soft:${a[3]}!important}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--cobalt:${a[4]}!important;--cobalt-soft:${a[5]}!important}}
:root[data-theme="dark"]{--cobalt:${a[4]}!important;--cobalt-soft:${a[5]}!important}`}

  /* ---------- confetti ---------- */
  function confetti(){if(fxCalm())return;const box=document.createElement("div");box.className="rw-conf";
    const cols=["var(--cobalt)","var(--brass)","var(--good)","#ff7d8c","#c79bff"];
    for(let i=0;i<70;i++){const p=document.createElement("i");p.style.cssText=`left:${Math.random()*100}%;background:${cols[i%5]};--dx:${(Math.random()-.5)*240}px;--r:${Math.random()*720-360}deg;animation-delay:${Math.random()*.35}s;animation-duration:${1.6+Math.random()*1.2}s;width:${6+Math.random()*6}px;height:${8+Math.random()*8}px`;box.appendChild(p)}
    document.body.appendChild(box);setTimeout(()=>box.remove(),3400)}

  /* promotion popup: show what unlocked */
  {const _fx=fxRankUp;fxRankUp=function(from,to){_fx(from,to);try{const i=RANKS.findIndex(r=>r[0]===to),L=LADDER[i];grant();
      const card=document.querySelector(".rankup .ru-card");if(!card||!L)return;
      const box=document.createElement("div");box.className="rw-unl";
      box.innerHTML=`<div class="label">Unlocked</div>${L.perks.map((p,j)=>`<div class="rw-u" style="--j:${j}"><span>${p[0]}</span><div><b>${esc(p[1])}</b><small>${esc(p[2])}</small></div></div>`).join("")}${L.accent?`<button class="ghost outline sm" id="rwTry">Try the ${ACCENTS[L.accent][0]} theme</button>`:""}`;
      card.querySelector(".ru-sub").after(box);
      const t=box.querySelector("#rwTry");if(t)t.onclick=()=>{RW().accent=L.accent;save();applyAccent();t.textContent="Theme on ✓"};
      setTimeout(confetti,600)}catch(e){console.error(e)}}}

  /* ---------- rewards panel ---------- */
  window.maRewards=function(){grant();const x=totalXP(),r=myRank(),w=RW(),pr=prestige(x);
    const rows=RANKS.map((k,i)=>{const L=LADDER[i],have=i<=r,next=i===r+1;const need=k[1]-x;
      return `<li class="rw-step ${have?"have":""} ${next?"next":""}" style="--i:${i}"><div class="rw-dot">${have?"✓":i+1}</div><div class="rw-body"><div class="rw-h"><b>${esc(k[0])}</b><span>${have?"Unlocked":`${k[1].toLocaleString()} XP${next?` · ${need.toLocaleString()} to go`:""}`}</span></div>
        <div class="rw-perks">${L.perks.map(p=>`<span class="rw-chip" title="${esc(p[2])}">${p[0]} ${esc(p[1])}</span>`).join("")}</div></div></li>`}).join("");
    const unl=Object.entries(ACCENTS).filter(([,a])=>r>=a[1]);
    openPanel(`<div class="label">Career ladder</div><h2>Rank up, unlock rewards</h2><p class="sub">Every promotion gives you something real. Nothing here can be bought.</p>
      <div class="rw-stats"><div><b>${w.shields}</b><span>Streak Shields</span></div><div><b>${LADDER.slice(1,r+1).reduce((a,l)=>a+(l.pass||0),0)}</b><span>Pro days earned</span></div><div><b>${passLeft()||"–"}</b><span>Pro pass days left</span></div><div><b>${pr?"★"+pr:"–"}</b><span>Prestige</span></div></div>
      <ol class="rw-ladder">${rows}<li class="rw-step ${pr?"have":""}" style="--i:7"><div class="rw-dot">★</div><div class="rw-body"><div class="rw-h"><b>Prestige</b><span>Every ${PRESTIGE_STEP} XP after MD</span></div><div class="rw-perks"><span class="rw-chip">★ Prestige star on your profile</span><span class="rw-chip">🛡️ +1 Streak Shield each level</span></div></div></li></ol>
      <div class="rw-themes"><div class="label">Your themes</div><div class="rw-sw">${Object.entries(ACCENTS).map(([k,a])=>{const ok=r>=a[1];return `<button class="rw-swatch ${(w.accent||"cobalt")===k?"on":""}" ${ok?"":"disabled"} data-acc="${k}" style="--c:${a[2]}" title="${ok?a[0]:`Unlocks at ${RANKS[a[1]][0]}`}"><i></i><span>${a[0]}${ok?"":" 🔒"}</span></button>`}).join("")}</div></div>`);
    panel.classList.add("wide");
    document.querySelectorAll("[data-acc]").forEach(b=>b.onclick=()=>{RW().accent=b.dataset.acc;save();applyAccent();maRewards()});
    void unl};

  /* ---------- home card: next reward ---------- */
  function homeCard(){const view=document.querySelector('[data-view="home"]');if(!view||view.classList.contains("home-new"))return;
    const x=totalXP(),r=myRank(),nx=RANKS[r+1];let el=$("#rwHome");
    if(!el){el=document.createElement("button");el.id="rwHome";el.className="rw-home";el.type="button";const duo=$("#homeDuo");(duo||$("#continue")).after(el);el.onclick=()=>maRewards()}
    if(nx){const base=RANKS[r][1],pct=Math.round((x-base)/(nx[1]-base)*100),L=LADDER[r+1];
      el.innerHTML=`<div class="rw-hl"><span class="label">Next promotion · ${esc(nx[0])}</span><span class="rw-go">All rewards →</span></div>
        <div class="rw-bar"><i style="width:${pct}%"></i></div><div class="rw-hm"><span><b>${(nx[1]-x).toLocaleString()} XP</b> to go</span><span>${pct}%</span></div>
        <div class="rw-perks">${L.perks.map(p=>`<span class="rw-chip">${p[0]} ${esc(p[1])}</span>`).join("")}</div>`}
    else{const pr=prestige(x),nxt=TOP+(pr+1)*PRESTIGE_STEP,pct=Math.round((x-(TOP+pr*PRESTIGE_STEP))/PRESTIGE_STEP*100);
      el.innerHTML=`<div class="rw-hl"><span class="label">Prestige ${pr?"★"+pr:""} · next ★${pr+1}</span><span class="rw-go">All rewards →</span></div><div class="rw-bar"><i style="width:${pct}%"></i></div><div class="rw-hm"><span><b>${(nxt-x).toLocaleString()} XP</b> to go</span><span>${pct}%</span></div><div class="rw-perks"><span class="rw-chip">🛡️ +1 Streak Shield</span><span class="rw-chip">★ Prestige star</span></div>`}}
  {const _rh=renderHome;renderHome=function(){_rh.apply(this,arguments);try{grant();homeCard()}catch(e){console.error(e)}}}

  /* ---------- new-member deal (Dec 14, 2026): only with the account's code (?code= from the email, or typed in); the server checks it ---------- */
  const setCode=c=>{c=String(c||"").trim().toUpperCase();if(!/^NEW[0-9A-F]{6}$/.test(c))return false;try{localStorage.setItem("maOffer",JSON.stringify({c,t:Date.now()+14*864e5}))}catch(e){}return true};
  try{setCode(new URLSearchParams(location.search).get("code"))}catch(e){}
  const dealCode=()=>{try{const o=JSON.parse(localStorage.getItem("maOffer")||"null");return o&&o.c&&o.t>Date.now()&&!(S.pro&&S.pro.paid)?o.c:""}catch(e){return""}};
  const offerOn=()=>!!dealCode();
  const offerOff=()=>{try{localStorage.removeItem("maOffer")}catch(e){}};
  /* Partner codes (Dec 16, 2026): arjun50, kenzo50, naram50 = 50% off the first month of Pro Monthly. The server checks it again at checkout. */
  /* tools/add_partner.py adds new codes here and in netlify/functions/_lib/partner.mjs */
  const PARTNER_CODES=["arjun50","kenzo50","naram50","jamari50","anna50"];
  /* Dec 21, 2026: codes can also live in the database (made for followers, no deploy). Any well-formed code is kept; js/promo.js asks the server and drops it if it isn't real, and checkout checks it again. */
  const setPromo=c=>{c=String(c||"").trim().toLowerCase();if(!PARTNER_CODES.includes(c)&&!/^[a-z][a-z0-9]{2,23}$/.test(c))return false;try{let o=null;try{o=JSON.parse(localStorage.getItem("maPromo")||"null")}catch(e){}localStorage.setItem("maPromo",JSON.stringify({c,t:Date.now()+14*864e5,...(o&&o.c===c&&o.s?{s:o.s}:{})}))}catch(e){}return true};
  try{setPromo(new URLSearchParams(location.search).get("promo"))}catch(e){}
  const promoCode=()=>{try{const o=JSON.parse(localStorage.getItem("maPromo")||"null");return o&&o.c&&o.t>Date.now()&&!(S.pro&&S.pro.paid)?o.c:""}catch(e){return""}};
  /* ---------- Season Pass first (Dec 31, 2026) ----------
     Through Mar 31, 2027 (recruiting season) Pro prompts and the Pro page lead with the $29 Season Pass. On Apr 1 ET the old order comes back by itself.
     A new-member deal code keeps its own prices first. The pass's AI limit (40 a day) is on the card because Monthly has 100. */
  const SEASON_ENDS=Date.parse("2027-04-01T04:00:00Z");
  const seasonOn=(now=Date.now())=>now<SEASON_ENDS;
  window.maSeasonOn=seasonOn;
  /* ---------- redesigned Pro page ---------- */
  renderPro=function(){const el=$("#proPage");if(!el)return;const pro=isPro(),plan=S.pro&&S.pro.plan,r=myRank();
    const deal=!pro&&offerOn(),lead=!deal&&seasonOn(),top=lead?"season":"yearly";
    const plans=[deal?["monthly","Monthly","$4.49","first month","New-member price. Then $9.99 a month. Cancel whenever.","New member deal"]:["monthly","Monthly","$9.99","/month","Full Pro with 100 AI uses a day. Cancel whenever.",null],deal?["yearly","Yearly","$44.90","first year","New-member price. Then $69.99 a year.","New member deal"]:["yearly","Yearly","$69.99","/year","Works out to $5.83 a month. Covers a full recruiting cycle.","Save 42%"],["season","Season Pass","$29","one time","4 months of Pro for recruiting season. Never renews.",null],["max","Max","$19.99","/month","Heavy prep: 400 AI uses a day, 4x Pro.","Most AI"],["maxyearly","Max Yearly","$129.99","/year","Works out to $10.83 a month. Save 46%.",null]];
    if(lead){const at=plans.findIndex(x=>x[0]==="season"),sp=plans.splice(at,1)[0];sp[4]="4 months of Pro, 40 AI uses a day. One payment, never renews.";sp[5]="Recruiting season";plans.unshift(sp)}
    const rows=[["Every training track, all 1,500+ questions",1,1],["Daily question, Rapid Fire, weekly Gauntlet",1,1],["Profile, friends, clubs, leaderboards",1,1],["LBO and DCF builders, pay ladders, The Wire",1,1],["AI uses per day (all AI features combined)","1","100","400"],["AI-graded mock interviews","Within your 1 daily AI use",1],["AI feedback on Superday debriefs and case judging, plus mistake explanations","Limited",1],["AI resume review, plus networking email and profile drafts","1 a day each",1],["Interview bank","Basic + Intermediate","Every level"],["Final rounds (Superday)","Self-graded","AI-graded"],["Firm-style packs: EB, PE, RX, markets",0,1],["Weekly plan that targets your weak spots",0,1],["Graded modeling library (cell-by-cell)","5","All 52"],["Flashcards (every question, spaced repetition)",1,1],["Weak-concept report from your quizzes and cards",0,1],["Networking CRM with follow-up dates and email drafts",0,1],["AI banker coach: ask anything about recruiting",0,1],["Six track desks: bids, LBO screens, stock pitches, research notes, recoveries and case decks, with PowerPoint, Word and Excel export",0,1],["Plan your path (full planner)","Sample only",1],["Recruiting: openings, calendar, applications","Sample only",1],["Cheat sheet (in the app)","Sample only",1],["Who viewed your profile","Count","Names"],["Pro League + profile banners",0,1]];
    const cell=v=>v===1?'<span class="yes">✓</span>':v===0?'<span class="no">–</span>':esc(v);
    const promise=[["📚","Learning stays free","Every track and question is free forever. Pro never locks lessons."],["🏆","Pro can't buy rank","Leaderboards are earned. Pro gives you reps, not points."],["🖱️","Cancel in one click","No emails, no calls, no guilt trip."]];
    el.innerHTML=`<section class="pro2-hero">
      <div class="pro2-glow" aria-hidden="true"></div>
      <span class="pro2-pill">${pro?proBadge()+" "+esc(proLabel()):"M&A Pro"}</span>
      <h1>Learn for free.<br><em>Go Pro for the final stretch.</em></h1>
      <p>Free gets you ready. Pro adds AI that grades every answer and tells you exactly what to fix, so you walk into your Superday having already done it 50 times.</p>
      ${pro?"":`<div class="pro2-cta">${lead?`<button class="btn pro2-go" type="button" data-plan="season">Get the $29 Season Pass</button><span>4 months of Pro for recruiting season · one payment, never renews</span><button class="ghost outline" type="button" id="proTrial">Or try Pro free for 3 days, no card</button>`:`<button class="btn pro2-go" id="proTrial">Try Pro free for 3 days</button><span>No card needed · nothing to cancel</span>`}</div>`}
    </section>
    ${(()=>{const h=(S.superdays||[]).filter(x=>x.sim),offers=h.filter(x=>x.decision==="Offer").length,best=h.reduce((m,x)=>Math.max(m,x.overall||0),0),last=h.slice(-6);
      const pts=last.map((x,k)=>{const w=last.length>1?k/(last.length-1):0.5;return [8+w*184,52-(x.overall||0)*4.6]});
      const spark=pts.length>1?`<svg class="sd-spark" viewBox="0 0 200 60" width="200" height="60" role="img" aria-label="Your last ${last.length} Superday scores"><polyline fill="none" stroke="var(--cobalt)" stroke-width="2.5" points="${pts.map(q=>q.join(",")).join(" ")}"/>${pts.map(q=>`<circle cx="${q[0]}" cy="${q[1]}" r="3.5" fill="var(--cobalt)"/>`).join("")}</svg>`:"";
      return `<section class="pro-ns" aria-label="Your north star"><span class="label">Your north star</span><h2>Land the Superday offer</h2>
      <p>Everything in Pro points at one result: an <b>Offer</b> from a full back-to-back Superday (4 or 6 interviewers, a follow-up from each, a closing round, then a panel decision). Practice it until the panel says yes.</p>
      ${h.length?`<div class="pro-ns-stats"><div><b>${h.length}</b><span>Superdays run</span></div><div><b>${offers}</b><span>Offers</span></div><div><b>${best}/10</b><span>Best score</span></div></div>${spark}`:`<p class="note">You haven't run one yet. The first is free to try.</p>`}
      <button class="btn" type="button" id="proNS">${h.length?"Run another Superday":"Start my first Superday"}</button></section>`})()}
    ${pro?"":`<section class="pro3-sum" aria-label="What Pro adds"><h3>Pro</h3>
      <ul><li>Everything in Free</li><li>AI grading on every answer</li><li>Deeper practice and full mock Superdays</li></ul>
      <div class="pro3-fb"><b>Example feedback</b><span>Missing: depreciation is non-cash, so add it back.</span><span>Strong answer: “Cash rises 2.50 from the tax shield.”</span></div>
      <div class="pro3-chips">${lead?`<span class="best">$29 Season Pass · 4 months, never renews</span><span>$9.99 / month</span><span>$69.99 / year · $5.83 a month</span><span>Max from $19.99 / month</span>`:`<span>$9.99 / month</span><span class="best">$69.99 / year · $5.83 a month</span><span>Max from $19.99 / month</span><span>$29 Season Pass · 4 months, never renews</span>`}</div>
      <p class="pro3-terms">3-day free trial: no card, nothing to cancel. If you pick a plan, Monthly ($9.99), Yearly ($69.99), Max ($19.99 a month) and Max Yearly ($129.99) renew until you cancel in Settings. Season Pass never renews.</p>
      <button class="btn pro3-go" type="button" id="proTrial2">Start 3-day free trial</button></section>`}
    ${deal?`<p class="note" style="margin:0 0 10px;text-align:center;font-size:15px"><b>Code ${esc(dealCode())} applied:</b> Pro for $4.49 your first month (then $9.99) or $44.90 your first year (then $69.99).</p>`:pro?"":`<p class="note" style="margin:0 0 10px;text-align:center;font-size:14px">Have a deal code? <input id="dealIn" maxlength="9" placeholder="NEW…" style="width:110px;text-transform:uppercase" aria-label="Deal code"> <button class="ghost outline" type="button" id="dealGo">Apply</button></p>`}
    <section><div class="sec-head"><h2>Simple, student pricing</h2></div>
     <div class="plans pro2-plans">${plans.map(([k,n,p,per,d,tag])=>`<div class="plan ${k===top?"best":""}">${tag?`<span class="plan-tag">${tag}</span>`:""}<div class="label">${n}</div><div class="price">${p}<span>${per}</span></div><p>${d}</p><button class="${k===top?"btn":"ghost outline"}" data-plan="${k}">${pro&&plan===k?"Current plan":"Choose "+n}</button></div>`).join("")}</div>
     <p class="note pay-fine" style="margin:10px 0 14px;text-align:center;font-size:13px">Monthly, Yearly, Max and Max Yearly plans renew automatically at the same price until you cancel. Cancel anytime in Settings. Season Pass is a one-time payment. By continuing you agree to the <a href="/terms/" target="_blank" rel="noopener">Terms</a>; see <a href="/refund/" target="_blank" rel="noopener">Refunds</a>. Prices in USD, taxes added where required.</p></section>
    <section class="pro2-why">${[["∞","AI grading on every answer","Every mock interview answer gets a score out of 10 and specific feedback on what to fix.","Most-used Pro feature"],["4×","Real Superday rounds","Back-to-back interviewers, timed, then a full debrief across all 4 rounds.","Closest thing to the real day"],["🎯","A plan built on your gaps","Pro tracks your scores by section and builds each week around your weakest topics.","Adapts every week"]].map(([n,t,d,tag],i)=>`<div class="pro2-card" style="--i:${i}"><div class="pro2-n">${n}</div><b>${t}</b><p>${d}</p><span>${tag}</span></div>`).join("")}</section>
    <section class="pro2-earn"><div><span class="label">Or earn it</span><b>Rank up and Pro is on us</b><p>Reach Managing Director and get 3 days of Pro, free. You're ${esc(RANKS[r][0])} now.</p></div><button class="ghost outline" id="proLadder">See the career ladder</button></section>
    <section class="pro2-earn"><div><span class="label">Invite friends</span><b>Invite 3 friends, get a week of Pro</b><p>Share your link, or tell friends to type your email or invite code when they sign up. Every 3 friends who join and clear Level 1 earns you 7 days of Pro (up to 4 weeks). <span id="refStat"></span></p></div><button class="ghost outline" id="refBtn">Copy my invite link</button></section>
    <section class="pro2-promise"><div class="sec-head"><h2>Our promise</h2></div><div class="pro2-pg">${promise.map(([i,t,d])=>`<div><span>${i}</span><b>${t}</b><p>${d}</p></div>`).join("")}</div></section>
    <section><div class="sec-head"><h2>Free vs Pro vs Max</h2></div><div class="tbl-wrap"><table class="cmp"><thead><tr><th>Feature</th><th>Free</th><th>Pro</th><th>Max</th></tr></thead><tbody>${rows.map(([f,a,b,m])=>`<tr><td>${f}</td><td>${cell(a)}</td><td>${cell(b)}</td><td>${cell(m===undefined?b:m)}</td></tr>`).join("")}</tbody></table></div><p class="note">Free members get 1 AI use a day and can check any answer against the key points. Pro raises the daily AI limit to 100, Max raises it to 400, and the Season Pass includes 40. The 3-day trial and Pro days you earn by ranking up include 20 AI uses a day.</p></section>
    <div class="club"><div><div class="label">For finance clubs</div><b>Club plan · priced by your member count</b><p>Every member gets Pro (15 AI uses a day each), plus a club leaderboard and an officer view. Get a quote for your club.</p></div><button class="ghost outline" id="clubBtn">Get a quote</button></div>
    <div id="reviews" class="reviews"></div>
    <div class="faq">${[["Can I cancel anytime?","Yes. One click in Settings. You keep Pro until the end of what you paid for."],["Will Pro charge extra for new content?","No. New tracks, packs and features are included as they launch."],["Does Pro help my leaderboard rank?","Never. Rankings are earned. Pro gets you reps and feedback, not points."],["Is the free version limited?","Every track, the daily question, Rapid Fire, the Gauntlet, friends, clubs and your profile stay free forever. AI features are capped at 1 use a day."]].map(([q,a])=>`<details><summary>${q}<span class="chev"></span></summary><p>${a}</p></details>`).join("")}</div>`;
    if($("#proTrial"))$("#proTrial").onclick=()=>startPlan("trial");
    {const nb=$("#proNS");if(nb)nb.onclick=()=>{try{window.maEv&&maEv("pro_northstar")}catch(e){}try{window.maSuperday?maSuperday():toast("Loading…")}catch(e){}}}
    {const dg=$("#dealGo"),di=$("#dealIn");if(dg&&di){const go=()=>{if(setCode(di.value)||setPromo(di.value)){renderPro();toast("Code saved. The deal price shows at checkout.")}else toast("That doesn't look like a deal code")};dg.onclick=go;di.onkeydown=e=>{if(e.key==="Enter")go()}}}
    el.querySelectorAll("[data-plan]").forEach(b=>b.onclick=()=>maCheckout(b.dataset.plan,b));
    $("#proLadder").onclick=()=>maRewards();
    $("#refBtn").onclick=async()=>{const A=window.MA_AUTH;if(!(A&&A.session)){toast("Make a free account first so your invites count");window.maOpenAuth&&maOpenAuth("up");return}
      const b=$("#refBtn");b.disabled=true;const x=await authed("refer",{action:"code"});b.disabled=false;
      if(!x.j||!x.j.ok){toast((x.j&&x.j.error)||"Couldn't get your link. Try again.");return}
      const url="https://mnaprep.com/?ref="+x.j.code,txt="Free finance interview prep, like a game. Join me on M&A Prep: "+url;
      if($("#refStat"))$("#refStat").textContent=x.j.capped?`${x.j.joined} joined. You've earned the max.`:`${x.j.joined} joined so far, ${x.j.toNext} more for your next week.`;
      try{if(navigator.share){await navigator.share({text:txt});return}}catch(e){if(e&&e.name==="AbortError")return}
      try{await navigator.clipboard.writeText(url);toast("Invite link copied")}catch(e){toast(url)}};
    $("#clubBtn").onclick=()=>window.maClubQuote();
    try{renderReviews()}catch(e){}};

  /* ---------- Stripe checkout + billing sync ---------- */
  /* ---------- Club plan: a yearly quote based on member count (server re-computes the price at checkout; keep in sync with netlify/functions/_lib/clubprice.mjs) ---------- */
  const CLUB_CENTS=600,CLUB_MIN=10,CLUB_MAX=500;
  function clubQuote(members){const n=Math.floor(Number(members));if(!isFinite(n)||n<1)return{ok:false,error:"Enter how many members your club has."};
    if(n>CLUB_MAX)return{ok:false,contact:true,error:"Clubs over "+CLUB_MAX+" members get a custom quote. Email us."};
    const seats=Math.max(n,CLUB_MIN);return{ok:true,members:n,seats,perMemberCents:CLUB_CENTS,totalCents:seats*CLUB_CENTS}}
  window.maClubQuote_calc=clubQuote;
  const money=c=>"$"+(c/100).toLocaleString("en-US",{minimumFractionDigits:c%100?2:0,maximumFractionDigits:2});
  window.maClubQuote=async function(){
    const club=S.club&&S.club.code?S.club:null,seen=(typeof clubMembers==="function"&&club)?clubMembers().length:0;
    const start=Math.max(seen,CLUB_MIN);
    openPanel(`<div class="label">Club plan</div><h2>Your club's quote</h2><p class="sub">Pro for every member (15 AI uses a day each), a private leaderboard, a weekly club Gauntlet and an officer view.</p>
      <label class="label" for="cqN" style="margin-top:12px;display:block">How many members?</label>
      <input id="cqN" type="number" inputmode="numeric" min="1" max="${CLUB_MAX}" value="${start}" style="width:120px">
      <div id="cqOut" class="tbl-wrap" style="margin-top:12px" aria-live="polite"></div>
      <div class="actions" style="margin-top:14px"><button class="btn" id="cqGo">Subscribe</button></div>
      <p class="note" id="cqNote" style="margin-top:10px"></p>
      <p class="note" style="margin-top:6px">Billed monthly to the officer and renews automatically until canceled. Cancel anytime. Minimum ${CLUB_MIN} seats. Members take a seat by joining with your club code. If someone leaves, their seat frees up. See the <a href="/terms/">Terms</a> and <a href="/refund/">Refund Policy</a>.</p>`);
    const out=$("#cqOut"),inp=$("#cqN"),go=$("#cqGo"),note=$("#cqNote");
    let planActive=false;
    const draw=()=>{const q=clubQuote(inp.value);
      if(!q.ok){out.innerHTML=`<p class="note">${q.error}</p>`;go.disabled=!q.contact;go.textContent=q.contact?"Email us for a quote":"Subscribe";go.dataset.contact=q.contact?"1":"";return}
      go.disabled=false;go.dataset.contact="";go.textContent="Subscribe · "+money(q.totalCents)+" a month";
      out.innerHTML=`<table class="cmp"><tbody><tr><td>${q.seats} seats${q.seats>q.members?" (10-seat minimum)":""}</td><td><b>${money(q.totalCents)} / month</b></td></tr><tr><td>That works out to</td><td>${money(q.totalCents*12)} a year</td></tr></tbody></table>`;
      if(planActive){go.disabled=true;go.textContent="Plan active"}};
    inp.oninput=draw;draw();
    if(!club){note.textContent="First create your club in Compete → Club so members have a code to join with. Then come back here.";go.disabled=true}
    else if(!club.officer){note.textContent="Only your club's officer can subscribe. Send this quote to them.";go.disabled=true}
    go.onclick=async()=>{if(go.dataset.contact){location.href="mailto:hello@mnaprep.com?subject="+encodeURIComponent("Club plan quote")+"&body="+encodeURIComponent("Club: "+(club&&club.name||"")+"\nMembers: "+inp.value);return}
      if(!(window.MA_AUTH&&MA_AUTH.session)){toast("Create a free account first so the plan is tied to you");window.maOpenAuth&&maOpenAuth("up");return}
      const t=go.textContent;go.disabled=true;go.textContent="Opening checkout…";
      try{try{if(typeof syncProfile==="function")await syncProfile()}catch(e){}
        const r=await authed("checkout",{plan:"club",members:+inp.value,code:club.code});
        if(r.j&&r.j.url){location.href=r.j.url;return}
        note.textContent=(r.j&&r.j.error)||"Couldn't open checkout. Try again."}
      catch(e){note.textContent="Couldn't open checkout. Try again."}
      go.disabled=false;go.textContent=t};
    // officers who already pay: show seats used and renewal
    if(club&&club.officer&&window.MA_AUTH&&MA_AUTH.session){const r=await authed("club",{action:"status"}),c=r.j&&r.j.clubs&&r.j.clubs.find(x=>x.code===club.code);
      if(c&&c.until>Date.now()&&c.status!=="canceled"){note.innerHTML=`<b>Your plan is active:</b> ${c.used} of ${c.seats} seats used, ${c.cancelAtEnd?"ends":"renews"} ${new Date(c.until).toLocaleDateString()}.${c.canBill?` <a href="#" id="cqManage">Manage billing</a>`:" Billing is handled by the officer who subscribed."}`;
        if(!c.cancelAtEnd){planActive=true;draw()}
        const m=$("#cqManage");if(m)m.onclick=e=>{e.preventDefault();maPortal()}}}};
  async function authed(path,body){const A=window.MA_AUTH;const s=A&&A.sb&&(await A.sb.auth.getSession()).data.session;if(!s)return{status:401};
    const r=await fetch("/.netlify/functions/"+path,{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+s.access_token},body:JSON.stringify(body||{})});
    return{status:r.status,j:await r.json().catch(()=>({}))}}
  window.maCheckout=async function(plan,btn){if(S.pro&&S.pro.paid&&isPro()){maPortal();return}
    if(!(window.MA_AUTH&&MA_AUTH.session)){toast("Create a free account first so Pro is tied to you");window.maOpenAuth&&maOpenAuth("up");return}
    const t=btn&&btn.textContent;if(btn){btn.disabled=true;btn.textContent="Opening checkout…"}
    (n=>{try{window.maEv&&maEv(n)}catch(e){}})("checkout_start_"+String(plan||"x").replace(/[^a-z0-9_]/g,"").slice(0,20));
    try{const r=await authed("checkout",{plan,...(plan==="monthly"&&promoCode()?{promo:promoCode()}:offerOn()&&(plan==="monthly"||plan==="yearly")?{code:dealCode()}:{})});if(r.j&&r.j.url){location.href=r.j.url;return}
      if(r.j&&(r.j.code==="offer_ineligible"||r.j.code==="offer_badcode")){offerOff();try{renderPro()}catch(e){}}
      if(r.j&&String(r.j.code||"").startsWith("promo_")){try{localStorage.removeItem("maPromo")}catch(e){}}
      toast(r.status===503?"Payments are almost live. Start the free trial for now.":(r.j&&r.j.error)||"Couldn't open checkout. Try again.")}
    catch(e){toast("Couldn't open checkout. Try again.")}
    if(btn){btn.disabled=false;btn.textContent=t}};
  window.maPortal=async function(){try{const r=await authed("portal");if(r.j&&r.j.url){location.href=r.j.url;return}toast((r.j&&r.j.error)||"Couldn't open billing.")}catch(e){toast("Couldn't open billing.")}};
  /* the billing record (written only by the server) decides the tier: free / trial / season / pro */
  const tierOf=b=>{b=b||{};const now=Date.now();if((b.paid||["active","trialing","past_due"].includes(b.status))&&(b.until||0)>now)return b.plan==="season"?"season":(b.plan==="max"||b.plan==="maxyearly")?"max":"pro";if((b.grantUntil||0)>now||(b.clubUntil||0)>now)return"pro";if((b.trialUntil||0)>now||(b.passUntil||0)>now)return"trial";return"free"};
  /* Pro days earned by ranking up are recorded on the server once per rank */
  async function claimPasses(b){const w=RW();let n=0;for(const i of Object.keys(w.got||{})){const L=LADDER[i];if(!L||!L.pass||(b.passes||{})[i])continue;if(Date.now()-w.got[i]>=L.pass*864e5)continue;const r=await authed("pass",{rank:+i,at:w.got[i]});if(r.status===200)n++}return n}
  window.MA_TIER="free";let proSeen=null;
  window.maClubClaim=function(){try{localStorage.removeItem("maClubTry")}catch(e){}return syncBilling()}; /* called by clubmod.js after joining / approval */
  async function syncBilling(again){const A=window.MA_AUTH;if(!A||!A.sb)return;const s=await A.ready;if(!s)return;
    try{const {data}=await A.sb.from("docs").select("data").eq("col","billing").eq("id",s.user.id).maybeSingle();const b=(data&&data.data)||{};
      if(!again&&await claimPasses(b))return syncBilling(true);
      if(!again&&S.club&&S.club.code&&tierOf(b)==="free"&&Date.now()-(+localStorage.getItem("maClubTry")||0)>6e4){try{localStorage.setItem("maClubTry",Date.now())}catch(e){}
        const cr=await authed("club",{action:"claim",code:S.club.code});if(cr.j&&cr.j.ok)return syncBilling(true);if(cr.j&&cr.j.reason==="full")toast("Your club's seats are full. Ask your officer to give you one or add more.");else if(cr.j&&cr.j.reason==="held")toast("Your officer has the Pro seat for someone else. Ask them for one.")}
      const tier=tierOf(b);window.MA_TIER=tier;const live=(tier==="pro"||tier==="max"||tier==="season")&&!(((b.grantUntil||0)>Date.now()||(b.clubUntil||0)>Date.now())&&!((b.until||0)>Date.now()));
      if(!live&&(b.clubUntil||0)>Date.now()&&(b.clubUntil||0)>=(b.grantUntil||0)){S.pro={plan:"club",start:b.start||Date.now(),paid:true,until:b.clubUntil};S.proEver=true}
      else if(!live&&(b.grantUntil||0)>Date.now()){S.pro={plan:"granted",start:b.grantStart||Date.now(),paid:true,until:b.grantUntil};S.proEver=true}
      else if(live){S.pro={plan:b.plan,start:b.start||Date.now(),paid:true,until:b.until,cancelAtEnd:!!b.cancelAtEnd,founder:!!b.founder};S.proEver=true}
      else if((b.trialUntil||0)>Date.now()){S.pro={plan:"trial",start:b.trialStart,until:b.trialUntil,srv:true};S.trialUsed=b.trialStart;S.proEver=true}
      else if(S.pro&&S.pro.plan==="trial"&&!b.trialStart&&!again&&(Date.now()-(S.pro.start||0))<7*864e5){ // trial started before trials moved to the server: keeps its 7 days
        const r=await authed("trial",{legacyStart:S.pro.start});if(r.status===200)return syncBilling(true);S.pro={}}
      else if(S.pro&&(S.pro.paid||S.pro.plan==="trial"))S.pro={};
      if(b.trialStart)S.trialUsed=b.trialStart;
      if((b.passUntil||0)>(RW().passUntil||0))RW().passUntil=b.passUntil;
      save();applyProUI();renderPro();try{render()}catch(e){}
      /* Pro just turned on or off: redraw the pages that show locks (a member used to keep seeing PRO locks until a reload) */
      {const p=isPro();if(proSeen!==p){proSeen=p;["renderPlan","renderDeals","renderChal","renderOpenings","renderCal","renderApps","renderCRM","renderClub","renderDuel"].forEach(f=>{try{if(typeof window[f]==="function"&&!(document.activeElement&&/INPUT|TEXTAREA/.test(document.activeElement.tagName)&&document.activeElement.value))window[f]()}catch(e){}})}}
      gateAI();return live||tier==="trial"||(b.clubUntil||0)>Date.now()}catch(e){}}
  {const _ip2=isPro;isPro=function(){if(S.pro&&S.pro.paid&&(S.pro.until||0)<Date.now()&&!((S.rw&&S.rw.passUntil||0)>Date.now()))return false;return _ip2()}}
  document.addEventListener("click",e=>{const c=e.target.closest&&e.target.closest("#proCancel");if(c&&S.pro&&S.pro.paid){e.preventDefault();e.stopImmediatePropagation();maPortal()}},true);
  (async()=>{const q=new URLSearchParams(location.search).get("checkout");
    if(q)history.replaceState(null,"",location.pathname+location.hash);
    if(q==="success"){(n=>{try{window.maEv&&maEv(n)}catch(e){}})("checkout_success");toast("Payment received. Unlocking Pro…");let ok=false;for(let i=0;i<8&&!ok;i++){ok=await syncBilling();if(!ok)await new Promise(r=>setTimeout(r,2000))}
      if(ok){confetti();toast("Welcome to Pro 🎉")}else toast("Payment went through. Pro will unlock in a minute. Refresh if it doesn't.")}
    else{if(q==="cancel"){(n=>{try{window.maEv&&maEv(n)}catch(e){}})("checkout_cancel");toast("Checkout canceled. Nothing was charged.")}syncBilling()}})();

  /* AI is Pro-only: hide the AI client from non-Pro users */
  /* AI works for every signed-in account; the server caps uses per day by tier (free 1, trial 20, season 40, pro 100, max 400) */
  let REAL_AI=null;const AI_WRAP={async json(p,o){try{return await REAL_AI.json(p,o)}catch(e){if(e.code==="limit"){(n=>{try{window.maEv&&maEv(n)}catch(e){}})("ai_limit_hit");try{upgrade(MA_TIER==="free"?(seasonOn()&&!offerOn()?"You've used today's free AI uses. Get 40 a day":"You've used today's free AI uses. Pro gives you 100 a day"):(S.pro&&S.pro.plan==="club"?"You've used today's 15 club AI uses. They reset tomorrow":(MA_TIER==="pro"?"You've hit today's 100 Pro AI uses. Max gives 400 a day":"You've hit today's AI limit for your plan")))}catch(x){}}throw e}}};
  function gateAI(){try{SAMPLE=REAL_AI&&window.MA_AUTH&&MA_AUTH.session?AI_WRAP:null}catch(e){}}
  samplePromise.then(s=>{REAL_AI=s;gateAI()});setInterval(gateAI,1500);
  /* paid plans always go through Stripe; the free trial works once per account */
  {const _sp=startPlan;startPlan=async function(plan){
    if(plan!=="trial"){maCheckout(plan);return}
    if(!(window.MA_AUTH&&MA_AUTH.session)){toast("Make a free account to start your 3-day trial");window.maOpenAuth&&maOpenAuth("up");return}
    if(isPro()){toast("You already have Pro");return}
    const r=await authed("trial");
    if(r.status===200){await syncBilling(true);try{confetti()}catch(e){}toast("Your 3-day free trial has started. No card, nothing to cancel.");return}
    if(r.status===409){toast((r.j&&r.j.code)==="paid"?"You already have Pro":"You've already used your free trial. Pick a plan to keep Pro.");try{showTab("pro")}catch(e){}return}
    toast((r.j&&r.j.error)||"Couldn't start the trial. Try again.")}}
  /* clean up old "preview" Pro from before payments were live */
  if(S.pro&&S.pro.plan&&S.pro.plan!=="trial"&&!S.pro.paid){S.pro={};save();try{applyProUI()}catch(e){}}
  if(S.pro&&S.pro.plan==="trial"&&!S.trialUsed){S.trialUsed=S.pro.start||Date.now();save()}

  /* quiet Pro: no popups when someone taps a Pro feature, just a soft hint */
  /* Through Mar 31 the hint names the Season Pass, stays up 5 seconds and opens the Pro page when tapped */
  upgrade=function(reason){const sp=seasonOn()&&!offerOn()&&!isPro();
    try{toast(sp?`${reason}. $29 Season Pass: 4 months of Pro, never renews`:`${reason}. You can try it free anytime.`);
      if(sp){const t=$(".toast");t.style.cursor="pointer";t.onclick=()=>{t.hidden=true;showTab("pro")};clearTimeout(toastT);toastT=setTimeout(()=>t.hidden=true,5000)}}catch(e){}
    const b=$("#proBtn");if(b){b.classList.remove("pro-hint");void b.offsetWidth;b.classList.add("pro-hint")}};

  /* ---------- styles ---------- */
  const st=document.createElement("style");st.textContent=`
.ai-lock{color:var(--ink-2)}.ai-lock a{color:var(--ink-2);text-decoration:underline;text-underline-offset:3px}.ai-lock a:hover{color:var(--cobalt)}
.probtn:not(.on){border:0!important;color:var(--ink-2)!important;background:none!important;font-weight:500!important;padding:4px 6px!important}
.probtn:not(.on):hover{color:var(--ink)!important}
.probtn.pro-hint{animation:proHint 1.4s ease 2}
@keyframes proHint{0%,100%{color:var(--ink-2)}50%{color:var(--brass)}}
.upsell{border:1px dashed var(--rule)!important;background:var(--paper)}
.upsell b{font-weight:600}
.gopro{color:var(--ink-2)!important;font-weight:500;text-decoration:underline;text-decoration-color:var(--rule);text-underline-offset:3px}
.gopro:hover{color:var(--brass)!important}
.av.rr1{box-shadow:0 0 0 2px var(--sheet),0 0 0 4px #B07A45}
.av.rr2{box-shadow:0 0 0 2px var(--sheet),0 0 0 4px #9EA7B8}
.av.rr3{box-shadow:0 0 0 2px var(--sheet),0 0 0 4px #D9A825,0 0 12px rgba(217,168,37,.45)}
.av.rr4{position:relative;box-shadow:0 0 0 2px var(--sheet)}
.av.rr4::before{content:"";position:absolute;inset:-4px;border-radius:50%;background:conic-gradient(from var(--a,0deg),#7C97FF,#C79BFF,#FF7D8C,#E6BE5A,#4FD1A0,#7C97FF);z-index:-1;animation:rwSpin 4s linear infinite}
.av.rr4{isolation:isolate}
@property --a{syntax:"<angle>";inherits:false;initial-value:0deg}
@keyframes rwSpin{to{--a:360deg}}
.rw-home{display:flex;flex-direction:column;gap:8px;text-align:left;width:100%;margin-top:12px;border:1px solid var(--rule);border-radius:6px;padding:14px 16px;background:linear-gradient(135deg,var(--cobalt-soft),transparent 60%),var(--sheet);font:inherit;color:inherit;cursor:pointer;transition:border-color .2s,transform .2s cubic-bezier(.2,.8,.2,1),box-shadow .2s;animation:plSwap .45s cubic-bezier(.2,.8,.2,1) both}
.rw-home:hover{border-color:var(--cobalt);transform:translateY(-2px);box-shadow:0 10px 24px color-mix(in srgb,var(--cobalt) 18%,transparent)}
.rw-hl{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
.rw-go{font-size:12.5px;color:var(--cobalt);white-space:nowrap}
.rw-bar{height:10px;border-radius:6px;background:var(--paper);overflow:hidden;border:1px solid var(--rule)}
.rw-bar i{display:block;height:100%;border-radius:6px;background:linear-gradient(90deg,var(--cobalt),color-mix(in srgb,var(--cobalt) 55%,var(--brass)));transform-origin:left;animation:plGrow .9s cubic-bezier(.2,.8,.2,1) both}
.rw-hm{display:flex;justify-content:space-between;font-size:12.5px;color:var(--ink-2)}.rw-hm b{color:var(--ink)}
.rw-perks{display:flex;flex-wrap:wrap;gap:6px}
.rw-chip{font-size:12px;border:1px solid var(--rule);background:var(--sheet);border-radius:99px;padding:3px 10px;white-space:nowrap}
.rw-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:14px 0}
.rw-stats div{border:1px solid var(--rule);border-radius:4px;padding:10px;text-align:center;display:flex;flex-direction:column}
.rw-stats b{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums}.rw-stats span{font-size:11.5px;color:var(--ink-2)}
.rw-ladder{list-style:none;margin:0;padding:0;position:relative}
.rw-ladder::before{content:"";position:absolute;left:15px;top:16px;bottom:16px;width:2px;background:var(--rule)}
.rw-step{display:flex;gap:12px;padding:8px 0;position:relative;animation:plIn .4s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--i)*45ms)}
.rw-dot{flex:none;width:32px;height:32px;border-radius:50%;display:grid;place-items:center;font-size:12px;font-weight:700;background:var(--sheet);border:2px solid var(--rule);color:var(--ink-2);z-index:1}
.rw-step.have .rw-dot{background:var(--good);border-color:var(--good);color:#fff}
.rw-step.next .rw-dot{border-color:var(--cobalt);color:var(--cobalt);box-shadow:0 0 0 4px var(--cobalt-soft)}
.rw-body{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}
.rw-h{display:flex;justify-content:space-between;gap:8px;align-items:baseline}.rw-h span{font-size:12px;color:var(--ink-2)}
.rw-step:not(.have):not(.next) .rw-chip{opacity:.65}
.rw-step.next .rw-chip{border-color:var(--cobalt)}
.rw-themes{margin-top:16px}.rw-sw{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.rw-swatch{display:flex;align-items:center;gap:6px;border:1px solid var(--rule);background:var(--sheet);color:var(--ink);border-radius:99px;padding:5px 12px 5px 6px;font:inherit;font-size:13px;cursor:pointer}
.rw-swatch i{width:18px;height:18px;border-radius:50%;background:var(--c)}
.rw-swatch.on{border-color:var(--ink);font-weight:600}.rw-swatch:disabled{opacity:.5;cursor:default}
.rw-unl{text-align:left;display:flex;flex-direction:column;gap:8px;margin:0 0 18px;padding:14px;border:1px solid var(--rule);border-radius:4px;background:var(--paper)}
.rw-u{display:flex;gap:10px;align-items:flex-start;animation:plIn .45s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--j)*140ms + 900ms)}
.rw-u>span{font-size:22px;line-height:1}.rw-u b{display:block;font-size:14px}.rw-u small{font-size:12.5px;color:var(--ink-2)}
.rw-unl .ghost{align-self:flex-start}
.rw-conf{position:fixed;inset:0;pointer-events:none;z-index:80;overflow:hidden}
.rw-conf i{position:absolute;top:-20px;border-radius:2px;animation:rwFall linear forwards}
@keyframes rwFall{to{transform:translate(var(--dx),110vh) rotate(var(--r));opacity:.9}}
.pro-ns{border:1px solid var(--rule);border-radius:6px;padding:18px 18px 16px;margin:14px 0;background:var(--paper)}.pro-ns h2{margin:2px 0 6px}.pro-ns p{margin:6px 0}.pro-ns-stats{display:flex;gap:22px;flex-wrap:wrap;margin:10px 0 4px}.pro-ns-stats div{display:flex;flex-direction:column}.pro-ns-stats b{font-size:24px;line-height:1.1}.pro-ns-stats span{font-size:12.5px;color:var(--muted,#667)}.pro-ns .btn{margin-top:10px}
.pro2-hero{position:relative;text-align:center;padding:36px 16px 28px;border-radius:6px;overflow:hidden;background:linear-gradient(160deg,var(--cobalt-soft),transparent 70%);border:1px solid var(--rule)}
.pro2-glow{position:absolute;inset:-40% -10% auto;height:120%;background:radial-gradient(closest-side,color-mix(in srgb,var(--cobalt) 22%,transparent),transparent);pointer-events:none}
.pro2-pill{position:relative;display:inline-flex;gap:6px;align-items:center;font-size:12.5px;font-weight:600;border:1px solid var(--rule);background:var(--sheet);border-radius:99px;padding:4px 12px}
.pro2-hero h1{position:relative;font-family:var(--body);font-weight:700;font-stretch:100%;text-transform:none;font-size:clamp(28px,4.6vw,44px);line-height:1.12;margin:14px 0 10px;letter-spacing:-.01em}
.pro2-hero h1 em{font-style:normal;color:var(--cobalt)}
.pro2-hero p{position:relative;color:var(--ink-2);max-width:52ch;margin:0 auto;font-size:15.5px}
.pro2-cta{position:relative;display:flex;flex-direction:column;align-items:center;gap:8px;margin-top:20px}.pro2-cta span{font-size:12.5px;color:var(--ink-2)}
.pro2-go{padding:13px 24px!important;font-size:15.5px;font-weight:600;background:var(--cobalt)!important;color:#fff!important;border-radius:4px;box-shadow:0 10px 26px color-mix(in srgb,var(--cobalt) 38%,transparent)}
.pro2-why{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:18px 0}
.pro2-card{border:1px solid var(--rule);border-radius:6px;padding:18px;background:var(--sheet);display:flex;flex-direction:column;gap:6px;animation:plIn .5s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--i)*90ms)}
.pro2-n{font-size:30px;font-weight:800;color:var(--cobalt);line-height:1}.pro2-card b{font-size:16px}.pro2-card p{margin:0;font-size:13.5px;color:var(--ink-2);flex:1}
.pro2-card>span{font-size:11.5px;font-family:var(--mono);color:var(--brass);text-transform:uppercase;letter-spacing:.06em}
.pro2-earn{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;border:1px dashed var(--brass);background:var(--brass-soft);border-radius:6px;padding:16px 18px;margin-bottom:20px}
.pro2-earn b{display:block;font-size:16px}.pro2-earn p{margin:2px 0 0;font-size:13.5px;color:var(--ink-2)}
.pro2-plans{margin-bottom:14px}
.pro2-promise{margin:22px 0}.pro2-pg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:12px}
.pro2-pg div{border:1px solid var(--rule);border-radius:6px;padding:14px;display:flex;flex-direction:column;gap:4px}
.pro2-pg span{font-size:22px}.pro2-pg b{font-size:14.5px}.pro2-pg p{margin:0;font-size:13px;color:var(--ink-2)}
@media (max-width:860px){.pro2-pg{grid-template-columns:1fr 1fr}}
@media (max-width:760px){.pro2-why{grid-template-columns:1fr}.rw-stats{grid-template-columns:1fr 1fr}}
@media (max-width:480px){.pro2-pg{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){.av.rr4::before,.rw-step,.rw-u,.pro2-card,.rw-home,.rw-bar i{animation:none}}`;document.head.appendChild(st);

  /* boot */
  try{grant();useShields();applyAccent();renderHome();renderPro();applyProUI()}catch(e){console.error(e)}
  setInterval(()=>{try{const g=grant();if(g.some(x=>String(x).startsWith("p"))){confetti();toast(`★ Prestige ${prestige(totalXP())}! +1 Streak Shield`)}}catch(e){}},5000);
})();

/* Pro summary card (redesign v2, Nov 21): styles + its button reuses the existing trial button */
(function(){try{var st=document.createElement("style");st.textContent=".pro3-sum{border:1.5px solid var(--cobalt,#2448D8);border-radius:10px;background:var(--sheet,#fff);padding:22px 20px;margin:6px auto 26px;max-width:640px}\n.pro3-sum h3{font-size:24px;margin:0 0 8px;color:var(--ink)}\n.pro3-sum ul{margin:0 0 14px;padding-left:20px;color:var(--ink-2);font-size:15.5px;line-height:1.8}\n.pro3-fb{display:flex;flex-direction:column;gap:2px;border:1px solid var(--rule);border-radius:8px;background:var(--paper);padding:14px 16px;font-size:15px;color:var(--ink)}\n.pro3-fb b{margin-bottom:2px}\n.pro3-chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 10px}\n.pro3-chips span{font-size:14px;font-weight:600;border:1px solid var(--rule);border-radius:999px;padding:6px 12px;color:var(--ink-2);background:var(--paper)}\n.pro3-chips span.best{color:#1f7a4a;border-color:#9fd6b6;background:#e9f7ef}\n:root[data-theme=\"dark\"] .pro3-chips span.best{color:#79D6A2;border-color:#2f5c47;background:#15291f}\n.pro3-terms{font-size:13px;color:var(--ink-2);margin:0 0 14px;line-height:1.5}\n.pro3-go{width:100%;font-size:16px;padding:13px 16px}";document.head.appendChild(st);
  document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest("#proTrial2");if(!b)return;var t=document.getElementById("proTrial");if(t)t.click()})}catch(e){}})();

/* ---------- Pro-only tabs: free users see a faded SAMPLE they can't touch, with an upgrade card on top ----------
   Plan your path, Recruiting (openings, calendar, applications) and Cheat sheet. The page still renders for everyone,
   so the sample is the real thing. Pro (or trial) removes the lock. UI gate only; the public /cheat-sheet/ page stays free. */
(function(){try{
  const LOCKS={renderPath:["#pathPlan","Plan your path","This is a sample plan. Pro lets you edit every step and see what each move costs and pays."],
    renderCheats:["#cheats","Cheat sheet","This is a sample of the cheat sheet. Pro unlocks every term and the plain-English explainers."],
    renderOpenings:["#openings","Recruiting: openings","This is a sample of the openings list. Pro unlocks the full list."],
    renderCal:["#cal","Recruiting: calendar","This is a sample of the recruiting calendar. Pro unlocks your deadlines calendar."],
    renderApps:["#apps","Recruiting: applications","This is a sample of the application tracker. Pro lets you track your applications."]};
  const st=document.createElement("style");st.textContent=".prolocked{max-height:460px;overflow:hidden;opacity:.9;pointer-events:none;user-select:none;-webkit-mask-image:linear-gradient(#000 55%,transparent);mask-image:linear-gradient(#000 55%,transparent)}"+
   ".prolock-card{border:1px solid var(--rule,#D3D9E4);border-top:4px solid var(--cobalt,#2448D8);border-radius:6px;background:var(--sheet,#fff);padding:18px 16px;margin:0 0 14px;text-align:center}"+
   ".prolock-card .k{display:inline-block;font-size:11.5px;letter-spacing:.1em;font-weight:700;text-transform:uppercase;color:var(--cobalt,#2448D8)}"+
   ".prolock-card b{display:block;font-size:19px;margin:4px 0}.prolock-card p{margin:0 0 12px;font-size:14.5px;color:var(--ink-2,#4A5672)}";
  document.head.appendChild(st);
  function lockOne(sel,title,msg){const el=document.querySelector(sel);if(!el||!el.parentNode)return;
    const free=!(typeof isPro==="function"&&isPro());let card=el.parentNode.querySelector(':scope > .prolock-card[data-for="'+sel+'"]');
    if(free){el.classList.add("prolocked");try{el.inert=true}catch(e){}el.setAttribute("aria-label","Sample, Pro feature");
      if(!card){card=document.createElement("div");card.className="prolock-card";card.dataset.for=sel;
        card.innerHTML='<span class="k">Pro feature</span><b></b><p></p><button class="btn" type="button">See Pro plans</button>';
        card.querySelector("b").textContent=title;card.querySelector("p").textContent=msg;
        card.querySelector("button").onclick=()=>{try{showTab("pro")}catch(e){}};el.parentNode.insertBefore(card,el)}}
    else{el.classList.remove("prolocked");try{el.inert=false}catch(e){}el.removeAttribute("aria-label");if(card)card.remove()}}
  function refresh(){for(const k in LOCKS){const [s,t,m]=LOCKS[k];try{lockOne(s,t,m)}catch(e){}}}
  for(const k in LOCKS){const orig=window[k];if(typeof orig!=="function")continue;
    window[k]=function(){const r=orig.apply(this,arguments);try{lockOne(...LOCKS[k])}catch(e){}return r}}
  if(typeof window.applyProUI==="function"){const o=window.applyProUI;window.applyProUI=function(){const r=o.apply(this,arguments);try{refresh()}catch(e){}return r}}
  setTimeout(refresh,0);setTimeout(refresh,1500);
}catch(e){console.warn("prolock",e)}})();

/* Pro funnel events (Nov 29, 2026): Pro page views, so pro_view -> checkout_start -> checkout_success can be measured */
(function(){const w=()=>{if(typeof showTab!=="function"||showTab.__pv){if(typeof showTab!=="function")setTimeout(w,300);return}
  const o=showTab;showTab=function(n){try{if(n==="pro")window.maEv&&maEv("pro_view")}catch(e){}return o.apply(this,arguments)};showTab.__pv=1;window.showTab=showTab};setTimeout(w,1500)})();

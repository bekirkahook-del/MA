/* Recruiting core (no DOM): firm styles, the Offer Readiness Score and the autopilot plan.
   Pure functions over the saved state S, so they can be tested in Node (tests/recruitcore.test.mjs).
   Every number comes from the student's own data (quiz answers, flashcards, Superdays, coffee chats, contacts,
   applications). Firm styles are interview archetypes, never claims about what a real firm asks. */
(function(){
  "use strict";
  /* interview archetypes: which question categories and tracks matter, and how the interviewer behaves */
  const ARCH={
    bb:{name:"Bulge bracket",cats:["Accounting","Enterprise Value","Valuation & DCF","M&A"],tracks:["f","ib","t"],pack:null,
      voice:"Bulge-bracket style: broad technicals at a quick pace, crisp fit answers, checks you can handle the hours and a big team."},
    eb:{name:"Elite boutique",cats:["Valuation & DCF","M&A","Enterprise Value"],tracks:["ib","t","f"],pack:0,
      voice:"Elite-boutique style: fewer questions but deeper ones, pushes hard on valuation and M&A judgment, wants real interest in deals."},
    mm:{name:"Middle market",cats:["Accounting","Enterprise Value","Valuation & DCF"],tracks:["f","ib","t"],pack:null,
      voice:"Middle-market style: rock-solid fundamentals, hustle, and why a lean deal team suits you."},
    pe:{name:"Private equity",cats:["LBO & PE","Valuation & DCF","Accounting"],tracks:["pe","f","t"],pack:2,
      voice:"Buy-side style: LBO math, returns drivers, and whether you would actually invest in the business."},
    rx:{name:"Restructuring",cats:["Restructuring","Accounting","Valuation & DCF"],tracks:["rx","f","ib"],pack:3,
      voice:"Restructuring style: capital structure, liquidity, what happens to each creditor when a company is in distress."},
    mk:{name:"Markets",cats:["Markets & Hedge Funds","Brain Teasers"],tracks:["pm","f"],pack:4,
      voice:"Markets style: fast mental math, a market view you can defend, and how you react when you're wrong."},
    cons:{name:"Consulting",cats:["Consulting","Brain Teasers"],tracks:["mc","b"],pack:null,
      voice:"Consulting style: structured thinking out loud, quick estimates, and a clear recommendation."}};
  /* order matters: "bain capital" is checked before "bain" */
  const KW=[
    ["pe",["bain capital","blackstone","kkr","apollo","carlyle","tpg","warburg","advent","thoma bravo","vista equity","hellman","silver lake","general atlantic","private equity","buyout","capital partners"]],
    ["mk",["citadel","jane street","two sigma","millennium","point72","susquehanna","hudson river","d. e. shaw","de shaw","bridgewater","optiver","hedge fund","trading","capital management","asset management"]],
    ["rx",["houlihan","alvarez","ducera","restructuring"]],
    ["cons",["mckinsey","bain","boston consulting","bcg","oliver wyman","kearney","deloitte","accenture","consulting"]],
    ["eb",["evercore","centerview","lazard","moelis","pjt","perella","qatalyst","guggenheim","greenhill","ardea"]],
    ["mm",["william blair","harris williams","baird","jefferies","raymond james","piper","lincoln international","stifel","kbw","cowen","rbc","lincoln"]],
    ["bb",["goldman","morgan stanley","jpmorgan","jp morgan","j.p. morgan","bank of america","bofa","citi","barclays","ubs","deutsche","wells fargo"]]];
  const PATHARCH={"Private equity":"pe","Hedge funds & markets":"mk","Restructuring":"rx","Consulting":"cons"};
  const norm=s=>String(s||"").toLowerCase().replace(/[^a-z0-9 .&]/g," ").replace(/\s+/g," ").trim();
  function archKey(firm,target){const f=norm(firm);if(f)for(const [k,list] of KW)if(list.some(w=>f.includes(w)))return k;return PATHARCH[target]||"bb"}
  const arch=(firm,target)=>Object.assign({key:archKey(firm,target)},ARCH[archKey(firm,target)]);
  /* loose firm match: "Goldman" matches "Goldman Sachs" both ways */
  const sameFirm=(a,b)=>{const x=norm(a),y=norm(b);return !!x&&!!y&&(x===y||x.includes(y)||y.includes(x))};
  const DAY=864e5;
  const dkey=d=>{const x=new Date(d);return x.getFullYear()+"-"+String(x.getMonth()+1).padStart(2,"0")+"-"+String(x.getDate()).padStart(2,"0")};
  const addDays=(key,n)=>{const [y,m,d]=key.split("-").map(Number);return dkey(new Date(y,m-1,d+n))};
  const daysBetween=(a,b)=>{const p=k=>{const [y,m,d]=k.split("-").map(Number);return new Date(y,m-1,d).getTime()};return Math.round((p(b)-p(a))/DAY)};
  const hash=s=>{let h=5381;for(const c of String(s))h=((h<<5)+h+c.charCodeAt(0))|0;return (h>>>0).toString(36)};

  /* ---------- Superday firm style ---------- */
  /* swaps the technical rounds' questions for ones in the firm's archetype (keeps the fit rounds as they are) */
  function sdQs(firm,target,R,qs,MOCK_QS,prev,pro,PACKS){
    const A=arch(firm,target),seen=new Set(prev||[]),used=new Set();
    return qs.map((q,j)=>{const r=R[j]&&R[j].r||"";if(/Managing Director|Director/.test(r)||(q&&q.custom))return q;
      const want=j===0?1:2,inPack=x=>A.pack!=null&&pro&&x.f&&x.f===(PACKS||[])[A.pack];
      const ok=x=>A.cats.includes(x.c)&&!used.has(x.q);
      let pool=MOCK_QS.filter(x=>ok(x)&&(inPack(x)||!x.f)&&x.d>=want&&!seen.has(x.q));
      if(!pool.length)pool=MOCK_QS.filter(x=>ok(x)&&!x.f);
      if(!pool.length){used.add(q&&q.q);return q}
      /* prefer a firm-pack question for one round when the student has Pro */
      const pk=pool.filter(inPack),pickFrom=pk.length&&j===1?pk:pool,n=pickFrom[Math.floor(Math.random()*pickFrom.length)];
      used.add(n.q);return n})}
  const sdVoice=(firm,target)=>firm?" "+arch(firm,target).voice:"";

  /* ---------- Offer Readiness Score (0-100 per target firm) ---------- */
  const NCRM_PTS=[4,7,9,12,14,16],CONTACT_PTS={"Emailed":4,"Follow up":6,"Chatted":12,"Referred":16},APP_PTS={"Planning":3,"Applied":8,"Online test":10,"First round":12,"Superday":14,"Offer":15,"Rejected":0};
  const MAX={tech:40,interview:25,network:20,apply:15};
  function techStats(S,trackIds,env){const qs=S.qstat||{},fs=S.fcs||{};let r=0,w=0;const lv=[];
    for(const tr of env.TRACKS||[]){if(!trackIds.includes(tr.id))continue;
      (tr.levels||[]).forEach((L,i)=>{let lr=0,lw=0;(L.q||[]).forEach(q=>{const k=env.qKey(q[0]),a=qs[k],b=fs[k];if(a){lr+=a.r||0;lw+=a.w||0}if(b){lr+=b.r||0;lw+=b.w||0}});
        r+=lr;w+=lw;if(lr+lw>=3)lv.push({tr:tr.id,trName:tr.name,i,name:L.n,acc:lr/(lr+lw),n:lr+lw})})}
    lv.sort((a,b)=>a.acc-b.acc||b.n-a.n);return {n:r+w,acc:r+w?r/(r+w):0,weak:lv.filter(x=>x.acc<0.8)}}
  function score(S,firm,env){
    const A=arch(firm,S.plan&&S.plan.target),parts={};
    /* technicals: accuracy on the tracks this kind of firm tests, scaled by how much you've practiced (40+ answers = full weight) */
    const T=techStats(S,A.tracks,env),conf=Math.min(1,T.n/40);
    parts.tech={pts:Math.round(MAX.tech*T.acc*conf),max:MAX.tech,n:T.n,acc:T.acc,weak:T.weak};
    /* interviews: last 3 Superdays for this firm or the same style (others count at 80%) */
    const sd=(S.superdays||[]).filter(x=>x.sim&&typeof x.overall==="number"),mine=sd.filter(x=>sameFirm(x.firm,firm)||(x.firm&&archKey(x.firm)===A.key));
    const use=(mine.length?mine:sd).slice(-3),avg=use.length?use.reduce((m,x)=>m+x.overall,0)/use.length:0;
    parts.interview={pts:Math.round(MAX.interview*(avg/10)*Math.min(1,use.length/2)*(mine.length?1:0.8)),max:MAX.interview,n:use.length,avg,matched:mine.length};
    /* networking: best relationship with someone at the firm, plus coffee-chat practice (best score) */
    const nc=(S.ncrm||[]).filter(c=>sameFirm(c.firm,firm)),ct=(S.contacts||[]).filter(c=>!c.ex&&sameFirm(c.firm,firm));
    const rel=Math.max(0,...nc.map(c=>NCRM_PTS[Math.max(0,["Reached out","Replied","Call booked","Call done","Thank-you sent","Referral / intro"].indexOf(c.stage))]||4),...ct.map(c=>CONTACT_PTS[c.status]||3));
    const cbest=(S.coffee||[]).reduce((m,h)=>Math.max(m,h.sc||0),0);
    const people=nc.map(c=>({name:c.name,stage:c.stage,next:c.next,id:c.id,src:"ncrm"})).concat(ct.map(c=>({name:c.name,stage:c.status,next:c.next,src:"contacts"})));
    parts.network={pts:Math.min(MAX.network,rel+Math.round(cbest*0.4)),max:MAX.network,contacts:people,coffee:cbest};
    /* application: where it stands in the pipeline */
    const app=(S.apps||[]).filter(a=>sameFirm(a.f,firm)).sort((a,b)=>(APP_PTS[b.stage]||0)-(APP_PTS[a.stage]||0))[0]||null;
    parts.apply={pts:app?(APP_PTS[app.stage]??3):0,max:MAX.apply,app};
    const total=Object.values(parts).reduce((m,p)=>m+p.pts,0);
    return {firm,arch:A,total,parts}}

  /* the next 3 things that would raise the score most */
  function fixes(sc,env){const P=sc.parts,f=[],firm=sc.firm,t=env&&env.today;
    const gap=k=>P[k].max-P[k].pts;
    if(P.tech.n<40)f.push({k:"tech",gain:gap("tech"),act:"track",arg:sc.arch.tracks[0],text:`Answer ${40-P.tech.n} more practice questions for this firm`,why:`Only ${P.tech.n} answers so far, so this part counts at partial weight.`});
    else if(P.tech.weak.length){const w=P.tech.weak[0];f.push({k:"tech",gain:gap("tech"),act:"level",arg:[w.tr,w.i],text:`Drill ${w.name}`,why:`${Math.round(w.acc*100)}% right on ${w.n} answers (${w.trName}).`})}
    if(!P.interview.n)f.push({k:"interview",gain:gap("interview"),act:"superday",arg:firm,text:`Run a mock Superday in ${firm} style`,why:"No Superdays yet. This part is a quarter of the score."});
    else if(P.interview.avg<8||!P.interview.matched)f.push({k:"interview",gain:gap("interview"),act:"superday",arg:firm,text:P.interview.matched?`Run another ${firm} Superday`:`Run a Superday in ${firm} style`,why:P.interview.matched?`Your recent average is ${P.interview.avg.toFixed(1)}/10. 8+ is offer level.`:`Your Superdays so far weren't in this firm's style.`});
    if(!P.network.contacts.length)f.push({k:"network",gain:Math.min(gap("network"),16),act:"crm",arg:firm,text:`Add someone at ${firm} to your contacts and reach out`,why:"No contacts at this firm yet."});
    else{const due=P.network.contacts.filter(c=>c.next&&t&&c.next<=t)[0],c=due||P.network.contacts[0];
      if(P.network.pts<16)f.push({k:"network",gain:gap("network"),act:"crm",arg:firm,text:`Follow up with ${c.name}`,why:`Stage: ${c.stage||"contact"}. A call or referral raises this most.`})}
    if(P.network.coffee<7)f.push({k:"coffee",gain:Math.max(1,Math.round((10-P.network.coffee)*0.4)),act:"coffee",text:"Practice a mock coffee chat",why:P.network.coffee?`Best so far: ${P.network.coffee}/10.`:"You haven't practiced one yet."});
    if(!P.apply.app)f.push({k:"apply",gain:gap("apply"),act:"apps",arg:firm,text:`Add ${firm} to your applications`,why:"Track the deadline so it can't slip."});
    else if(P.apply.app.stage==="Planning")f.push({k:"apply",gain:5,act:"apps",arg:firm,text:`Submit your ${firm} application${P.apply.app.d?` (due ${P.apply.app.d})`:""}`,why:"Still in Planning."});
    return f.sort((a,b)=>b.gain-a.gain).slice(0,3)}

  /* firms the student is aiming at: applications (not rejected), added targets, then firms from past Superdays */
  function targets(S){const out=[],add=f=>{f=String(f||"").trim();if(f&&!out.some(x=>sameFirm(x,f)))out.push(f)};
    (S.rdTargets||[]).forEach(add);(S.apps||[]).filter(a=>a.stage!=="Rejected").forEach(a=>add(a.f));(S.superdays||[]).slice(-6).forEach(x=>add(x.firm));
    return out.slice(0,8)}

  /* weekly history: one entry per day per firm; change = now vs the newest entry at least 7 days old */
  function record(S,firm,total,todayKey){S.rdHist=S.rdHist||{};const k=norm(firm),h=S.rdHist[k]=(S.rdHist[k]||[]).filter(x=>x[0]!==todayKey);h.push([todayKey,total]);if(h.length>60)h.splice(0,h.length-60);return h}
  function weekChange(S,firm,todayKey){const h=(S.rdHist||{})[norm(firm)]||[];if(!h.length)return null;
    const now=h[h.length-1][1],old=h.filter(x=>daysBetween(x[0],todayKey)>=7).pop()||null;return old?now-old[1]:null}

  /* ---------- Recruiting autopilot: a 14-day plan rebuilt from the state every time it opens ---------- */
  function plan(S,env,days){days=days||14;const t=env.today,end=addDays(t,days-1),tasks=[];
    const add=(date,kind,text,act,arg,why)=>{if(date<t)date=t;if(date>end)return;tasks.push({id:hash(date+"|"+text),date,kind,text,act,arg,why})};
    const tg=targets(S),top=tg[0]||null;
    /* applications due in the window: submit 3 days early */
    (S.apps||[]).filter(a=>a.stage==="Planning"&&a.d&&a.d>=t&&a.d<=end).forEach(a=>add(addDays(a.d,-3),"apply",`Submit ${a.f}${a.r?" "+a.r:""} application`,"apps",a.f,`Due ${a.d}.`));
    /* follow-ups that are due */
    (S.ncrm||[]).filter(c=>c.next&&c.next<=end&&c.stage!=="Referral / intro").forEach(c=>add(c.next,"network",`Follow up with ${c.name}${c.firm?" ("+c.firm+")":""}`,"crm",c.firm,`Stage: ${c.stage}.`));
    (S.contacts||[]).filter(c=>!c.ex&&c.next&&c.next<=end&&c.status!=="Referred").forEach(c=>add(c.next,"network",`Follow up with ${c.name}${c.firm?" ("+c.firm+")":""}`,"contacts",c.firm,`Status: ${c.status}.`));
    /* a first contact at every target firm with nobody yet, spread over the first week */
    tg.filter(f=>!(S.ncrm||[]).some(c=>sameFirm(c.firm,f))&&!(S.contacts||[]).some(c=>!c.ex&&sameFirm(c.firm,f))).slice(0,5).forEach((f,i)=>add(addDays(t,i),"network",`Reach out to someone at ${f}`,"crm",f,"No contacts there yet."));
    /* daily study on the weakest levels for the top target's style (or the student's path) */
    const A=arch(top,S.plan&&S.plan.target),T=techStats(S,A.tracks,env),weak=T.weak.slice(0,5);
    for(let d=0;d<days;d++){const date=addDays(t,d);
      /* with fewer than 3 weak levels, every other day is fresh practice so the plan doesn't repeat one drill */
      const slot=weak.length>=3?d:(d%2?-1:Math.floor(d/2));
      if(weak.length&&slot>=0){const w=weak[slot%weak.length];add(date,"study",`Drill ${w.name}`,"level",[w.tr,w.i],`${Math.round(w.acc*100)}% right so far (${w.trName}).`)}
      else add(date,"study",`Answer 15 practice questions`,"track",A.tracks[d%A.tracks.length],T.n<40?`${T.n} answers so far; the plan gets sharper after 40.`:weak.length?"Fresh questions between drills.":"Keep the streak going.")}
    /* interview reps: a Superday every week, a coffee chat every week */
    [2,9].forEach(d=>add(addDays(t,d),"interview",top?`Mock Superday in ${top} style`:"Mock Superday","superday",top,"One full Superday a week."));
    [4,11].forEach(d=>add(addDays(t,d),"interview","Mock coffee chat","coffee",null,"Practice the call before the real one."));
    const order={apply:0,network:1,interview:2,study:3};
    return tasks.sort((a,b)=>a.date.localeCompare(b.date)||order[a.kind]-order[b.kind])}

  const api={ARCH,archKey,arch,sameFirm,sdQs,sdVoice,score,fixes,targets,record,weekChange,plan,addDays,daysBetween,dkey,MAX};
  if(typeof window!=="undefined"){window.MARecruit=api;
    /* hooks the Superday reads (superday.js): firm-style questions and interviewer voice */
    /* app.js globals (S, MOCK_QS, FIRM_PACKS) are top-level consts in a classic script: reachable by name, not via window */
    const G=n=>{try{return ({S:typeof S!=="undefined"?S:null,MOCK_QS:typeof MOCK_QS!=="undefined"?MOCK_QS:[],FIRM_PACKS:typeof FIRM_PACKS!=="undefined"?FIRM_PACKS:[]})[n]}catch(e){return null}};
    const tgt=()=>{const s=G("S");return s&&s.plan&&s.plan.target};
    window.maFirmStyle={qs:(firm,R,qs,prev)=>{try{return sdQs(firm,tgt(),R,qs,G("MOCK_QS")||[],prev,typeof isPro==="function"&&isPro(),G("FIRM_PACKS"))}catch(e){return qs}},
      voice:firm=>{try{return sdVoice(firm,tgt())}catch(e){return ""}},
      name:firm=>arch(firm).name}}
})();

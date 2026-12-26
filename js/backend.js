/* M&A backend shim: gives the app the same window.claude.use() surface it had on claude.ai,
   backed by Supabase (auth + database) and a Netlify Function (AI). */
window.MA_START_HASH=location.hash; /* before the app rewrites it */
(function(){
  const SB_URL="https://nbakxpnhcfzdosbzbupd.supabase.co";
  const SB_KEY="sb_publishable_-2q58P2-fXrY-q1y4GQ8jw_58OrzsDu";
  const OWNER_HASHES=["13d8e795a85caa1b6668d51dd5c74b25aa7ed1c1a508336292a3078fcbe47fc6","00ad2d945215513b412199ba5c23dc5ecb8decd47866582041d1eccd0bb12d93"]; /* sha-256 of the owner emails (first = founder badge account) */
  const PUBLIC_COLS=["players","reviews","views","avatars","names"];
  /* Progress belongs to an account. Runs before the app reads localStorage: if the saved progress
     was synced to a different account (or someone signed out), start this browser fresh. The account's
     own progress then loads from the cloud. Display settings like theme are kept. */
  try{const KEY="ma-progress-v1",raw=localStorage.getItem(KEY);
    let uid=null;try{const t=JSON.parse(localStorage.getItem("sb-nbakxpnhcfzdosbzbupd-auth-token")||"null");uid=(t&&(t.user||(t.currentSession&&t.currentSession.user))||{}).id||null}catch(e){}
    if(raw){const loc=JSON.parse(raw);
      if(loc&&loc._synced&&loc._synced!==uid){localStorage.setItem(KEY,JSON.stringify({settings:loc.settings||{},seeded:true,onboardSkip:true}));
        ["ma-notif-v1"].forEach(k=>{try{localStorage.removeItem(k)}catch(e){}})}}}catch(e){}
  let sb=null;try{sb=window.supabase&&window.supabase.createClient(SB_URL,SB_KEY,{auth:{persistSession:true,autoRefreshToken:true,detectSessionInUrl:true},global:{fetch:(u,o)=>{o=o||{};const n=typeof o.body==="string"?o.body.length:0;/* keepalive lets a save finish even if the tab is closing (browser limit ~64KB) */return fetch(u,n&&n<60000?Object.assign({},o,{keepalive:true}):o)}}})}catch(e){console.warn("Supabase init failed",e)}
  /* catch the reset-link event before anything else subscribes (Supabase fires it once, then wipes the URL hash) */
  if(sb)try{sb.auth.onAuthStateChange(ev=>{if(ev==="PASSWORD_RECOVERY")window.MA_RECOVERY=1})}catch(e){}
  /* Email links (reset / magic) put tokens in the URL hash. The app can rewrite the hash to #home before Supabase
     reads it, so if no session came through, sign in from the hash saved at page start. */
  const hp=new URLSearchParams(String(window.MA_START_HASH||"").replace(/^#/,""));
  /* Sign-in / reset email links land on /?th=<token hash>&tt=magiclink|recovery (see netlify/functions/_lib/mail.mjs).
     Redeem the token here, then clean the URL. */
  const sq=new URLSearchParams(location.search),th=sq.get("th"),tt=sq.get("tt");
  const linkIn=(sb&&th)?sb.auth.verifyOtp({token_hash:th,type:tt==="recovery"?"recovery":"magiclink"}).then(x=>{
      if(x.error)window.MA_LINK_ERR=x.error.message||"expired";else if(tt==="recovery")window.MA_RECOVERY=1;
      try{sq.delete("th");sq.delete("tt");const q=sq.toString();history.replaceState(null,"",location.pathname+(q?"?"+q:"")+location.hash)}catch(e){}
    }).catch(()=>{window.MA_LINK_ERR="failed"}):Promise.resolve();
  const ready=sb?linkIn.then(()=>sb.auth.getSession()).then(async r=>{let s=r.data&&r.data.session||null;
      const at=hp.get("access_token"),rt=hp.get("refresh_token");
      if(!s&&at&&rt){try{const x=await sb.auth.setSession({access_token:at,refresh_token:rt});s=x.data&&x.data.session||null}catch(e){}}
      if(s&&hp.get("type")==="recovery")window.MA_RECOVERY=1;
      return s}).catch(()=>null):Promise.resolve(null);
  window.MA_AUTH={sb,ready,session:null};
  let loadUid=null,reloading=false;
  ready.then(s=>{window.MA_AUTH.session=s;loadUid=s?s.user.id:null;
    /* only reload when the signed-in person actually changes (sign in / sign out), never on token refresh or tab focus */
    if(sb)sb.auth.onAuthStateChange((ev,ns)=>{window.MA_AUTH.session=ns;const nu=ns?ns.user.id:null;
      if(!reloading&&nu!==loadUid&&(ev==="SIGNED_IN"||ev==="SIGNED_OUT")){reloading=true;setTimeout(()=>location.reload(),60)}})});

  const split=path=>{const i=path.lastIndexOf("/");return [path.slice(0,i),path.slice(i+1)]};
  const mkDoc=(id,data)=>({id,exists:!!data,data:()=>data||undefined});
  const listeners=new Map();let chan=null;
  function ensureChannel(){if(chan||!sb)return;try{chan=sb.channel("docs-live").on("postgres_changes",{event:"*",schema:"public",table:"docs"},p=>{const col=(p.new&&p.new.col)||(p.old&&p.old.col);(listeners.get(col)||[]).forEach(f=>f())}).subscribe()}catch(e){}}
  function watch(col,fn){ensureChannel();if(!listeners.has(col))listeners.set(col,new Set());listeners.get(col).add(fn);const t=setInterval(fn,45000);return()=>{listeners.get(col).delete(fn);clearInterval(t)}}
  function bump(col){setTimeout(()=>(listeners.get(col)||[]).forEach(f=>f()),150)}

  function docRef(col,id){return{
    async get(){const {data,error}=await sb.from("docs").select("data").eq("col",col).eq("id",id).maybeSingle();if(error)throw error;return mkDoc(id,data&&data.data)},
    async set(d){const uid=(window.MA_AUTH.session||{}).user?.id;const {error}=await sb.from("docs").upsert({col,id,data:d,uid,updated_at:new Date().toISOString()});if(error)throw error;bump(col)},
    async update(d){const cur=await this.get();return this.set({...(cur.data()||{}),...d})},
    async delete(){const {error}=await sb.from("docs").delete().eq("col",col).eq("id",id);if(error)throw error;bump(col)},
    onSnapshot(cb,err){let last;const run=()=>this.get().then(d=>{const k=JSON.stringify(d.data()||null);if(k===last)return;last=k;cb(d)},e=>err&&err(e));run();return watch(col,run)}}}
  function colRef(col,lim=1000){return{
    limit(n){return colRef(col,n)},
    doc(id){return docRef(col,id)},
    async get(){const {data,error}=await sb.from("docs").select("id,data").eq("col",col).order("updated_at",{ascending:false}).limit(lim);if(error)throw error;return{docs:(data||[]).map(r=>mkDoc(r.id,r.data))}},
    onSnapshot(cb,err){let last;const run=()=>this.get().then(r=>{const k=JSON.stringify(r.docs.map(d=>[d.id,d.data()]).sort((a,b)=>a[0]<b[0]?-1:1));if(k===last)return;last=k;cb(r)},e=>err&&err(e));run();return watch(col,run)}}}

  async function makeDB(){const s=await ready;if(!sb||!s)return null;
    return{collection:p=>colRef(p),doc:p=>{const [c,i]=split(p);return docRef(c,i)}}}
  async function makeUser(){const s=await ready;if(!sb||!s)return null;const u=s.user;
    const nm=()=>{try{const st=JSON.parse(localStorage.getItem("ma-progress-v1")||"{}");if(st.profile&&st.profile.name)return st.profile.name}catch(e){}return (u.user_metadata&&(u.user_metadata.full_name||u.user_metadata.name))||""};
    const pushName=async n=>{if(!n)return;try{await sb.from("docs").upsert({col:"names",id:u.id,data:{name:n},uid:u.id,updated_at:new Date().toISOString()})}catch(e){}};
    pushName(nm());window.MA_AUTH.pushName=pushName;
    let owner=false,founder=false;try{const h=await crypto.subtle.digest("SHA-256",new TextEncoder().encode((u.email||"").toLowerCase()));const hx=[...new Uint8Array(h)].map(b=>b.toString(16).padStart(2,"0")).join("");owner=OWNER_HASHES.includes(hx);founder=hx===OWNER_HASHES[0]}catch(e){}
    return{id:async()=>u.id,me:async()=>({name:nm(),email:u.email}),isOwner:()=>owner,isFounder:()=>founder,can:async()=>true,
      async profiles(ids){const out={};if(!ids.length)return out;const {data}=await sb.from("docs").select("id,data").eq("col","names").in("id",ids.slice(0,500));(data||[]).forEach(r=>out[r.id]={name:(r.data&&r.data.name)||""});return out}}}
  /* AI answers sometimes come back as JSON with a field missing or in the wrong shape ("8/10", one string where a list belongs).
     Every feature runs its answer through this first: nums must be real numbers (or it counts as a failed answer, so nobody is
     shown a made-up 1/10), lists always end up as lists. Dotted names reach inside: "parts.thesis", "answers[].score". */
  window.maAiShape=function(r,nums,lists){const bad=()=>{const e=new Error("The AI's answer came back incomplete. Try again.");e.code="incomplete";return e};
    if(!r||typeof r!=="object"||Array.isArray(r))throw bad();
    const each=(path,fn)=>{const p=path.split("."),k=p.pop();let at=[r];
      p.forEach(s=>{const arr=/\[\]$/.test(s),n=s.replace("[]","");at=at.flatMap(o=>{const v=o&&o[n];if(arr)return Array.isArray(v)?v.filter(x=>x&&typeof x==="object"):[];return v&&typeof v==="object"?[v]:[]})});
      return at.map(o=>fn(o,k)).length};
    (nums||[]).forEach(p=>{if(!each(p,(o,k)=>{const v=parseFloat(o[k]);if(!isFinite(v))throw bad();o[k]=v}))throw bad()});
    (lists||[]).forEach(p=>each(p,(o,k)=>{const v=o[k];o[k]=Array.isArray(v)?v.filter(x=>x!==null&&x!==undefined&&x!==""):typeof v==="string"&&v.trim()?[v]:[]}));
    return r};
  async function makeSample(){const s=await ready;if(!s)return null;
    const once=async(prompt,opts)=>{const cur=(await sb.auth.getSession()).data.session;const r=await fetch("/.netlify/functions/ai",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+(cur?cur.access_token:"")},body:JSON.stringify({prompt,json:true,tier:(opts&&opts.modelTier)||"default"})});
      const j=await r.json().catch(()=>({}));if(!r.ok){const e=new Error(j.error||(r.status>=500?"AI took too long. Try again.":"AI request failed"));e.code=j.code||r.status;throw e}return j.result};
    return{async json(prompt,opts){try{return await once(prompt,opts)}catch(e){if(e.code!=="auth")throw e;await new Promise(r=>setTimeout(r,2500));return once(prompt,opts)}}}}
  const downloads={async save({filename,data}){const url=URL.createObjectURL(data instanceof Blob?data:new Blob([data]));const a=document.createElement("a");a.href=url;a.download=filename||"download";document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(url);a.remove()},500)}};
  window.claude={use(name){
    if(name==="db")return makeDB();if(name==="user")return makeUser();if(name==="sample")return makeSample();
    if(name==="downloads")return Promise.resolve(downloads);return Promise.resolve(null)}};

  /* AI is a Pro feature: friendly lock message used wherever AI would run */
  window.aiLock=function(name){const signed=!!(window.MA_AUTH&&window.MA_AUTH.session);
    return signed?`<span class="ai-lock">${name} comes with Pro. <a href="#" data-ai-pro>Try it free</a></span>`
      :`<span class="ai-lock">${name} comes with Pro. <a href="#" data-ai-auth>Try it free</a></span>`};
  document.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("[data-ai-pro],[data-ai-auth]");if(!a)return;e.preventDefault();
    if(a.hasAttribute("data-ai-auth")){window.maOpenAuth&&window.maOpenAuth("up");return}
    try{if(typeof closePanel==="function")closePanel()}catch(x){}try{showTab("pro")}catch(x){}});
})();

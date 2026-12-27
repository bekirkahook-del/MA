/* The Wire, live. News, prices, deals and internship openings live in data/wire.json in the public
   GitHub repo. The scheduled refresh commits only that file; netlify.toml skips the deploy for it, and
   this loader reads it straight from GitHub. Updates reach the site within minutes and cost no deploys.
   The copy built into index.html is the fallback if GitHub can't be reached. */
(function(){
  const SRC="https://raw.githubusercontent.com/bekirkahook-del/MA/main/data/wire.json";
  const CK="ma-wire-v1";
  const ts=w=>Date.parse(w&&w.updated)||0;
  const okNews=n=>n&&typeof n.h==="string"&&typeof n.w==="string"&&typeof n.k==="string"&&Array.isArray(n.s);
  const okTick=t=>Array.isArray(t)&&typeof t[0]==="string"&&typeof t[1]==="string";
  /* the refresh sometimes leaves itself a note ("Sources read this run give only the headline terms") where the deal logic goes; students shouldn't see it */
  const NOTE=/\b(this run|sources? read|no strategic rationale)\b/i;
  function apply(w){
    try{
      if(!w||typeof w!=="object"||ts(w)<=(Date.parse(WIRE_UPDATED)||0))return false;
      const news=Array.isArray(w.NEWS)?w.NEWS.filter(okNews):[],tick=Array.isArray(w.TICKER)?w.TICKER.filter(okTick):[];
      if(news.length<3||tick.length<5)return false;
      NEWS=news;TICKER=tick;
      if(w.NEWS_DATE)NEWS_DATE=String(w.NEWS_DATE);
      if(w.TICKER_DATE)TICKER_DATE=String(w.TICKER_DATE);
      if(Array.isArray(w.NEWS_QUIZ)&&w.NEWS_QUIZ.length)NEWS_QUIZ=w.NEWS_QUIZ.filter(q=>Array.isArray(q)&&Array.isArray(q[1])&&q[1].length>=2);
      if(Array.isArray(w.DEALS)&&w.DEALS.length){DEALS=w.DEALS.filter(d=>d&&d.id&&d.buyer&&d.target).map(d=>NOTE.test(d.why||"")?{...d,why:""}:d);if(w.DEALS_DATE)DEALS_DATE=String(w.DEALS_DATE)}
      if(Array.isArray(w.APP_OPEN)&&w.APP_OPEN.length){APP_OPEN=w.APP_OPEN.filter(a=>Array.isArray(a)&&a.length>=6);if(w.APP_OPEN_DATE)APP_OPEN_DATE=String(w.APP_OPEN_DATE)}
      RECAP=w.RECAP&&typeof w.RECAP.t==="string"?w.RECAP:null;
      CAL=Array.isArray(w.CAL)?w.CAL.filter(c=>Array.isArray(c)&&c.length>=3):[];
      if(Array.isArray(w.EARN)){EARN=w.EARN.filter(e=>Array.isArray(e)&&/^\d{4}-\d{2}-\d{2}$/.test(e[0])&&e[1]);EARN_SRC=Array.isArray(w.EARN_SRC)?w.EARN_SRC:[]}
      WIRE_UPDATED=w.updated;return true}catch(e){return false}}
  function refresh(){const safe=f=>{try{f()}catch(e){}};
    safe(()=>render());safe(()=>renderTape());safe(()=>renderBriefing());
    safe(()=>{const w=document.getElementById("wire");if(w&&!w.hidden)renderNews()});safe(()=>wireDot())}
  /* Deals, openings and the calendar are drawn once at start-up from the copy built into app.js, so they have to be
     redrawn when newer data arrives. Only on new data (not every price tick), and never under someone's typing. */
  function refreshData(){const safe=f=>{try{f()}catch(e){}},busy=id=>{const b=document.getElementById(id),a=document.activeElement;return !!(b&&a&&b.contains(a)&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))};
    refresh();
    safe(()=>{const open=[...document.querySelectorAll("#deals details[open] [data-deal]")].map(b=>b.dataset.deal);renderDeals();
      open.forEach(id=>{const b=document.querySelector(`#deals [data-deal="${CSS.escape(id)}"]`);if(b)b.closest("details").open=true})});
    safe(()=>renderOpenings());safe(()=>{if(!busy("cal"))renderCal()});safe(()=>{if(!busy("apps"))renderApps()})}
  /* last copy this browser saw, so a returning visitor gets fresh news instantly */
  try{const c=JSON.parse(localStorage.getItem(CK)||"null");if(apply(c))refreshData()}catch(e){}
  try{wireDot()}catch(e){}
  let last=0;
  async function pull(){last=Date.now();
    try{const r=await fetch(SRC+"?t="+Math.floor(Date.now()/300000),{cache:"no-store"});if(!r.ok)return;
      const w=await r.json();if(apply(w)){try{const c=JSON.parse(localStorage.getItem(TK)||"null");if(c&&Date.now()-c.at<4*864e5)mergeTape(c)}catch(e){}refreshData();if(liveAt)live();try{localStorage.setItem(CK,JSON.stringify(w))}catch(e){}}}catch(e){}}
  setTimeout(pull,300);
  /* Live prices: /.netlify/functions/ticker returns current quotes (cached 30s at Netlify's edge).
     They overwrite the prices from wire.json, so the tape is never stale. Refreshes every 30s while visible. */
  const ET=d=>d.toLocaleString("en-US",{timeZone:"America/New_York",month:"short",day:"numeric"});
  const ETT=d=>d.toLocaleString("en-US",{timeZone:"America/New_York",hour:"numeric",minute:"2-digit"}).replace(" ","").toLowerCase();
  let liveAt=0;const TK="ma-tape";
  /* Merge a live tape ({asOf,tape}) into TICKER. Used for fresh data and for the copy saved from the last visit,
     so the weeks-old prices in wire.json never show, not even for the half second before live prices arrive. */
  function mergeTape(j){if(!j||!Array.isArray(j.tape)||j.tape.length<5)return false;
    const base=new Set(["DOW","S&P 500","NASDAQ","RUSSELL 2000","VIX","10Y YIELD","WTI","GOLD","SILVER","BITCOIN"]);
    const m=new Map(j.tape.filter(okTick).map(t=>[t[0],t]));
    const next=TICKER.map(t=>m.get(t[0])||t);TICKER.forEach(t=>m.delete(t[0]));
    /* core stocks the wire file didn't have go right after the indexes */
    const at=next.findIndex(t=>!base.has(t[0]));const add=[...m.values()];
    if(add.length)next.splice(at<0?next.length:at,0,...add);
    TICKER=next;
    if(j.asOf){const d=new Date(j.asOf),fresh=Date.now()-d<20*60000;
      TICKER_DATE=fresh?ET(d)+", "+ETT(d)+" ET":ET(d);window.TAPE_LIVE=fresh}
    return true}
  try{const c=JSON.parse(localStorage.getItem(TK)||"null");if(c&&Date.now()-c.at<4*864e5&&mergeTape(c))refresh()}catch(e){}
  async function live(){liveAt=Date.now();
    try{const base=new Set(["DOW","S&P 500","NASDAQ","RUSSELL 2000","VIX","10Y YIELD","WTI","GOLD","SILVER","BITCOIN"]);
      /* The server always returns the indexes + CORE stocks. Only ask for symbols beyond those, sorted, so almost
         every visitor hits the same URL and shares one cached response (each different URL is a separate paid run). */
      const CORE=new Set(["AAPL","MSFT","NVDA","AMZN","GOOGL","META","TSLA","JPM","GS","MS","ANT"]);
      const extra=[...new Set(TICKER.map(t=>t[0]).filter(s=>!base.has(s)&&!CORE.has(s)&&/^[A-Z][A-Z.\-]{0,6}$/.test(s)))].sort().slice(0,12);
      const r=await fetch("/.netlify/functions/ticker"+(extra.length?"?s="+encodeURIComponent(extra.join(",")):""));if(!r.ok)return;
      const j=await r.json();if(!mergeTape(j))return;
      try{localStorage.setItem(TK,JSON.stringify({asOf:j.asOf,tape:j.tape,at:Date.now()}))}catch(e){}
      refresh()}catch(e){}}
  setTimeout(live,600);
  setInterval(()=>{if(!document.hidden&&Date.now()-liveAt>29000)live()},5000);

  document.addEventListener("visibilitychange",()=>{if(!document.hidden&&Date.now()-last>15*60000)pull()});
})();

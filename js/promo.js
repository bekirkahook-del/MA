/* Partner links (Dec 21, 2026). Partner links go to /join/<code> first; that page sends people here with
   ?promo=<code>&auth=up|in. rewards.js stores the code. This file:
   1) shows a banner so people can see the discount is applied,
   2) opens sign-up / sign-in when ?auth= is set,
   3) after sign-in, goes to the Pro page (promo) or back to /partner/ (?next=partner). */
(function(){
  var q;try{q=new URLSearchParams(location.search)}catch(e){return}
  var auth=q.get("auth"),next=q.get("next");
  try{if(next==="partner")localStorage.setItem("maNext",JSON.stringify({p:"/partner/",t:Date.now()+2*36e5}));
    if(q.get("promo")&&auth)localStorage.setItem("maPromoGo","1")}catch(e){}
  /* tidy the address bar so a reload doesn't reopen the sign-in box */
  if(auth||next){try{q.delete("auth");q.delete("next");var s=q.toString();history.replaceState(null,"",location.pathname+(s?"?"+s:"")+location.hash)}catch(e){}}

  function promo(){try{var o=JSON.parse(localStorage.getItem("maPromo")||"null");return o&&o.c&&o.t>Date.now()?o.c:""}catch(e){return""}}
  function paid(){try{return !!(window.S&&S.pro&&S.pro.paid)}catch(e){return false}}
  function toPro(){try{if(typeof showTab==="function"){showTab("pro");scrollTo(0,0);return}}catch(e){}location.hash="pro"}

  /* Built-in codes are known here; database codes (Dec 21, 2026) are checked with the server once per page load. */
  var BUILTIN=["arjun50","kenzo50","naram50","jamari50","anna50"],checked={};
  function verify(c,cb){if(BUILTIN.indexOf(c)>=0||checked[c]===true)return cb(true);if(checked[c]===false)return cb(false);
    fetch("/.netlify/functions/partner-code?c="+encodeURIComponent(c)).then(function(r){return r.ok}).catch(function(){return null}).then(function(ok){
      if(ok===false){checked[c]=false;try{localStorage.removeItem("maPromo")}catch(e){}}else checked[c]=true;cb(ok!==false)})}
  function banner(){var c=promo();if(!c||paid()||document.getElementById("maPromoBar"))return;
    if(checked[c]===undefined&&BUILTIN.indexOf(c)<0){verify(c,function(ok){if(ok)banner()});return}
    if(checked[c]===false)return;
    try{if(sessionStorage.getItem("maPromoX"))return}catch(e){}
    var name=c.replace(/\d+$/,"");name=name.charAt(0).toUpperCase()+name.slice(1);
    var st=document.createElement("style");st.textContent="#maPromoBar{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:9000;display:flex;align-items:center;gap:12px;max-width:calc(100% - 24px);background:#13203B;color:#fff;border-radius:12px;padding:10px 10px 10px 16px;box-shadow:0 14px 40px rgba(10,20,60,.35);font:14px/1.35 'IBM Plex Sans',system-ui,sans-serif}#maPromoBar b{color:#7CE0AE}#maPromoBar button{font:inherit;font-weight:700;border:0;border-radius:8px;padding:8px 12px;cursor:pointer;white-space:nowrap}#maPromoBar .g{background:#2448D8;color:#fff}#maPromoBar .x{background:transparent;color:#9AA6C2;padding:8px}";
    document.head.appendChild(st);
    var d=document.createElement("div");d.id="maPromoBar";d.setAttribute("role","status");
    var t=document.createElement("span");t.innerHTML="<b>"+c.toUpperCase()+"</b> applied: 50% off your first month of Pro ("+"$4.99"+")";
    t.title=name+"'s code";
    var g=document.createElement("button");g.className="g";g.textContent="Get Pro";g.onclick=function(){
      if(window.MA_AUTH&&MA_AUTH.session){toPro()}else{try{localStorage.setItem("maPromoGo","1")}catch(e){}if(window.maOpenAuth)maOpenAuth("up");else toPro()}};
    var x=document.createElement("button");x.className="x";x.setAttribute("aria-label","Hide");x.textContent="×";x.onclick=function(){d.remove();try{sessionStorage.setItem("maPromoX","1")}catch(e){}};
    d.appendChild(t);d.appendChild(g);d.appendChild(x);document.body.appendChild(d);
    /* sit above the cookie notice (.ma-cn) while it's on screen */
    (function lift(){var cn=document.querySelector(".ma-cn");if(!document.body.contains(d))return;
      d.style.bottom=cn&&cn.getClientRects().length&&getComputedStyle(cn).display!=="none"?(cn.getBoundingClientRect().height+24)+"px":"16px";setTimeout(lift,800)})()}

  /* Sign-up attribution (Dec 22, 2026): once signed in, report the partner link this browser came from, once per code.
     The server only counts it for an account made in the last 7 days, first partner wins, and never the partner's own account. */
  function attribute(){var c=promo();if(!c)return;try{if(localStorage.getItem("maRefSent")===c)return}catch(e){}
    var src="";try{src=(JSON.parse(localStorage.getItem("maPromo")||"{}")||{}).s||""}catch(e){}
    var sb=window.MA_AUTH&&MA_AUTH.sb;if(!sb)return;
    sb.auth.getSession().then(function(r){var ses=r&&r.data&&r.data.session;if(!ses)return;
      return fetch("/.netlify/functions/partner",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+ses.access_token},body:JSON.stringify({action:"attribute",code:c,src:src})})
        .then(function(x){if(x.ok)try{localStorage.setItem("maRefSent",c)}catch(e){}})}).catch(function(){})}
  function after(s){
    if(s){attribute();var n=null;try{n=JSON.parse(localStorage.getItem("maNext")||"null")}catch(e){}
      if(n&&n.p&&n.t>Date.now()){try{localStorage.removeItem("maNext")}catch(e){}location.href=n.p;return}
      try{if(localStorage.getItem("maPromoGo")){localStorage.removeItem("maPromoGo");if(promo()&&!paid())setTimeout(toPro,400)}}catch(e){}
    }else if(auth==="up"||auth==="in"){
      var tries=0;(function open(){if(window.maOpenAuth){maOpenAuth(auth);return}if(++tries<40)setTimeout(open,150)})()}
    setTimeout(banner,1200)}

  function start(){var A=window.MA_AUTH;if(A&&A.ready&&A.ready.then)A.ready.then(after,function(){after(null)});else after(null)}
  if(document.readyState==="complete")start();else addEventListener("load",start);
})();

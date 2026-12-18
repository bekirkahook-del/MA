/* Dec 18, 2026 (Bekir: certificates + league). "Add to LinkedIn" for what players finish:
   - Pro certification exams (S.certs[track]) -> "<Track> Certification"
   - Finishing every level of a track (free) -> "<Track> Track: Completed"
   Opens LinkedIn's own add-certification form, pre-filled, with a link back to a public page on mnaprep.com/cert/,
   so every certificate on a profile is seen by that student's network (recruiters, alumni, classmates).
   The cert page is shareable proof, not a verified credential: it shows what the link says.
   Events: li_btn_shown, li_add_click (+ _cert / _track). */
(function(){
  const ev=n=>{try{window.maEv&&maEv(n)}catch(e){}};
  const st=document.createElement("style");
  st.textContent=`.li-add{display:inline-flex;align-items:center;gap:8px;font:inherit;font-size:14px;font-weight:700;background:#0A66C2;color:#fff!important;border:0;border-radius:999px;padding:9px 16px;cursor:pointer;text-decoration:none;margin:8px 6px 0 0}
.li-add svg{width:16px;height:16px;fill:#fff}.cert .li-add{font-size:12.5px;padding:6px 12px;margin-top:8px}`;
  document.head.appendChild(st);
  const IN='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>';
  const nm=()=>{try{return String((typeof myName!=="undefined"&&myName)||(S.profile&&S.profile.name)||"").trim().slice(0,40)}catch(e){return ""}};
  const tname=t=>{try{const x=TRACKS.find(r=>r.id===t);return x?x.name:""}catch(e){return ""}};
  function url(kind,t,date){
    const d=new Date((date||new Date().toISOString().slice(0,10))+"T12:00:00");
    const title=kind==="cert"?`${tname(t)} Certification`:`${tname(t)} Track: Completed`;
    const id=`MNA-${t.toUpperCase()}-${kind==="cert"?"C":"T"}-${d.getFullYear()}${String(d.getMonth()+1).padStart(2,"0")}`;
    const cq=new URLSearchParams({k:kind,t,d:d.toISOString().slice(0,10)});const n=nm();if(n)cq.set("n",n);
    const certUrl="https://mnaprep.com/cert/?"+cq.toString()+"&utm_source=linkedin_cert";
    const q=new URLSearchParams({startTask:"CERTIFICATION_NAME",name:"M&A Prep: "+title,organizationName:"M&A Prep",issueYear:String(d.getFullYear()),issueMonth:String(d.getMonth()+1),certUrl,certId:id});
    return "https://www.linkedin.com/profile/add?"+q.toString()}
  function btn(kind,t,date,label){const a=document.createElement("a");a.className="li-add";a.target="_blank";a.rel="noopener";
    a.href=url(kind,t,date);a.innerHTML=IN+(label||"Add to LinkedIn");a.onclick=()=>{ev("li_add_click");ev("li_add_click_"+kind)};ev("li_btn_shown");return a}
  window.maLiAdd=btn;

  /* certifications list: a button on every earned cert */
  const decorate=()=>{try{const el=document.getElementById("certs");if(!el)return;
    el.querySelectorAll(".cert.got").forEach(c=>{if(c.querySelector(".li-add"))return;const b=c.querySelector("b");const name=b&&b.textContent.trim();
      const t=Object.keys(S.certs||{}).find(k=>tname(k)===name);if(!t)return;c.appendChild(btn("cert",t,S.certs[t].date))})}catch(e){}};
  const wrap=(k=0)=>{if(typeof window.renderCerts==="function"&&!window.renderCerts.__li){const o=window.renderCerts;
      const w=function(){const r=o.apply(this,arguments);decorate();return r};w.__li=1;window.renderCerts=w;try{renderCerts=w}catch(e){}decorate()}
    else if(k<60)setTimeout(()=>wrap(k+1),250)};
  wrap();
  /* exam just passed: the result panel gets the button next to "Share your card" */
  const watch=()=>{const p=document.getElementById("panel");if(!p){setTimeout(watch,500);return}
    new MutationObserver(()=>{try{const s=p.querySelector("#ceShare");if(!s||p.querySelector(".li-add"))return;
      const lab=p.querySelector(".result .label"),name=lab?lab.textContent.replace(/ certification$/,"").trim():"";
      const t=Object.keys(S.certs||{}).find(k=>tname(k)===name);if(!t)return;s.parentNode.insertBefore(btn("cert",t,S.certs[t].date),s.nextSibling)}catch(e){}}).observe(p,{childList:true,subtree:true})};
  watch();
})();

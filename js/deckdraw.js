/* Track desks, drawing. One layout description per slide (spec) in points on a 960 x 540 page. The screen, the PDF and the
   PowerPoint file (js/deckout.js) all draw from it, so what you see is what you download. doc() does the same for the write-up. */
(function(root){
"use strict";
const M=root.MA_DECKMATH;
const E=t=>String(t==null?"":t).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const THEMES={
  navy:{name:"Navy",dark:"13203B",accent:"2448D8",text:"34405A",muted:"65718A",soft:"E3E9FC",warn:"7D590E",up:"1F7A50",down:"B3261E"},
  forest:{name:"Forest",dark:"0F3B2E",accent:"1F8A5B",text:"2F3E39",muted:"5F7069",soft:"DDF1E7",warn:"8A5A00",up:"1F8A5B",down:"B3261E"},
  slate:{name:"Charcoal & red",dark:"1F2328",accent:"C8102E",text:"3A3F45",muted:"6A7077",soft:"F6DDE1",warn:"8A5A00",up:"4B6B52",down:"C8102E"}};
const th=d=>THEMES[d.theme]||THEMES.navy;
const warn=v=>/^(Assumption|Check):/i.test(v||"");

/* ---------- text fitting: same estimate everywhere, so the font size never differs between screen and file ---------- */
const CH=.52,LH=1.22;
const rows=(t,w,z)=>String(t||" ").split("\n").reduce((s,l)=>{let n=1,x=0;l.split(/\s+/).forEach(o=>{const k=(o.length+1)*z*CH;if(x&&x+k-z*CH>w){n++;x=0}x+=k;while(x>w+z*CH){n++;x-=w}});return s+n},0);
const hOf=(t,w,z)=>rows(t,w,z)*z*LH;
function fit(list,w,h,max,min,gap){for(let z=max;z>min;z-=.5)if(list.reduce((s,t)=>s+hOf(t,w,z),0)+(gap||0)*(list.length-1)<=h)return z;return min}

/* ---------- charts as plain boxes, lines and labels ---------- */
const wrap=(t,n)=>{const L=[""];String(t).split(/\s+/).forEach(o=>{const l=L[L.length-1];if(l&&(l+" "+o).length>n)L.push(o);else L[L.length-1]=l?l+" "+o:o});return L.length>2?[L[0],L.slice(1).join(" ").slice(0,n-1)+"…"]:L};
function geo(c,w,h,T){const o=[],R=(x,y,w,h,c)=>o.push({k:"r",x,y,w:Math.max(w,1),h:Math.max(h,1),c}),L=(x1,y1,x2,y2,c,d)=>o.push({k:"l",x1,y1,x2,y2,c,d}),X=(x,y,w,t,z,c,al,b)=>o.push({k:"t",x,y,w,h:z*LH,t,z,c,al:al||"center",b:!!b});
  const I=c.items;
  if(c.kind==="range"){const lab=Math.min(180,w*.24),mk=c.marks||[],top=mk.length?46:8,all=I.flatMap(i=>[i.lo,i.hi]).concat(mk.map(m=>m.v)),lo=Math.min(...all),hi=Math.max(...all),a=lab+58,b=w-58,px=v=>a+(hi===lo?.5:(v-lo)/(hi-lo))*(b-a),rh=(h-top)/I.length,bh=Math.min(30,rh*.5);
    I.forEach((i,j)=>{const y=top+rh*j+(rh-bh)/2,z=11.5,ls=wrap(i.k,Math.floor(lab/(z*CH)));ls.forEach((t,q)=>X(0,y+bh/2-ls.length*z*LH/2+q*z*LH,lab,t,z,T.dark,"left",true));
      R(px(i.lo),y,px(i.hi)-px(i.lo),bh,T.accent);i.y=y});
    const at=mk.map((m,j)=>({...m,j,x:px(m.v)})).sort((p,q)=>p.x-q.x);
    at.forEach((m,j)=>{const lv=j%2;L(m.x,16+lv*17,m.x,h,T.warn,true);X(Math.max(lab,Math.min(w-190,m.x-95)),lv*17,190,m.t,11,T.warn,"center",true)});
    /* range labels go on last, on a white patch where a bid line would run through them */
    const tag=(x,y,t,al)=>{const tw=String(t).length*11*CH+4,a=al==="right"?x+54-tw:x;if(at.some(m=>m.x>a-3&&m.x<a+tw+3))R(a-1,y,tw+2,14,"FFFFFF");X(x,y,54,t,11,T.text,al)};
    I.forEach(i=>{tag(px(i.lo)-58,i.y+bh/2-7,i.a,"right");tag(px(i.hi)+4,i.y+bh/2-7,i.b,"left");delete i.y});return o}
  const n=I.length,cw=w/n,bw=Math.min(cw*.66,84),top=20,bot=34,H=h-top-bot;let run=0;
  const B=I.map(i=>{if(c.kind!=="bridge")return {...i,a:0,b:i.v};if(i.total){run=i.v;return {...i,a:0,b:i.v}}const a=run;run+=i.v;return {...i,a,b:run}});
  const hi=Math.max(0,...B.map(b=>Math.max(b.a,b.b))),lo=Math.min(0,...B.map(b=>Math.min(b.a,b.b))),y=v=>top+(hi===lo?0:(hi-v)/(hi-lo))*H;
  B.forEach((b,j)=>{const x=cw*j+(cw-bw)/2,t=Math.min(y(b.a),y(b.b)),bt=Math.max(y(b.a),y(b.b)),col=c.kind==="bridge"?(b.total?T.dark:b.v<0?T.down:T.up):b.base?T.muted:T.accent;R(x,t,bw,bt-t,col);
    const under=b.v<0&&(c.kind!=="bridge"||b.total);X(cw*j,under?bt+2:t-16,cw,b.t||String(b.v),n>7?9.5:11.5,T.text,"center",true);
    const z=n>6?9.5:11,ls=wrap(b.k,Math.max(6,Math.floor(cw/(z*CH))));ls.forEach((q,m)=>X(cw*j,h-bot+6+m*z*LH,cw,q,z,T.muted));
    if(c.kind==="bridge"&&j<n-1)L(x+bw,y(b.b),cw*(j+1)+(cw-bw)/2,y(b.b),T.muted)});
  L(0,y(0),w,y(0),"B9C1CF");return o}
const svg=(c,w,h,T)=>`<svg viewBox="0 0 ${w} ${h}" width="100%" height="100%" role="img" aria-label="${E(c.label||"Chart")}: ${E(c.items.map(i=>`${i.k} ${i.t||i.v||`${i.a} to ${i.b}`}`).join(", "))}" font-family="Calibri,Carlito,Arial,sans-serif">${geo(c,w,h,T).map(p=>p.k==="r"?`<rect x="${p.x.toFixed(1)}" y="${p.y.toFixed(1)}" width="${p.w.toFixed(1)}" height="${p.h.toFixed(1)}" fill="#${p.c}"/>`:p.k==="l"?`<line x1="${p.x1.toFixed(1)}" y1="${p.y1.toFixed(1)}" x2="${p.x2.toFixed(1)}" y2="${p.y2.toFixed(1)}" stroke="#${p.c}" stroke-width="${p.d?1.5:1}"${p.d?' stroke-dasharray="5 4"':""}/>`:`<text x="${(p.al==="center"?p.x+p.w/2:p.al==="right"?p.x+p.w:p.x).toFixed(1)}" y="${(p.y+p.z*.95).toFixed(1)}" font-size="${p.z}" fill="#${p.c}" text-anchor="${p.al==="center"?"middle":p.al==="right"?"end":"start"}"${p.b?' font-weight="700"':""}>${E(p.t)}</text>`).join("")}</svg>`;
const num=v=>(+v).toLocaleString("en-US",{maximumFractionDigits:2});
/* the AI's own simple chart (case numbers only) in the same shape as a calculated one */
const own=c=>({kind:"bar",label:[(c.label||"")+(c.unit?` (${c.unit})`:""),c.check?"Check figures":""].filter(Boolean).join(" · ").trim(),check:c.check,items:c.items.map(x=>({k:x.k,v:x.v,t:num(x.v)}))});

/* ---------- table sizing ---------- */
function table(head,body,w,h,max){const n=head.length,len=head.map((x,j)=>Math.max(String(x).length*.9,...body.map(r=>String(r[j]||"").length))),wt=len.map(l=>Math.pow(Math.min(Math.max(l,7),70),.62)),tot=wt.reduce((a,b)=>a+b,0),cw=wt.map(x=>x/tot*w);
  const rh=(r,z)=>Math.max(...r.map((c,j)=>hOf(c,cw[j]-14,z)))+10;let z=max||14;for(;z>8.5;z-=.5)if(rh(head,z)+body.reduce((s,r)=>s+rh(r,z),0)<=h)break;
  const hs=[rh(head,z)].concat(body.map(r=>rh(r,z)));return {cw,z,hs,h:hs.reduce((a,b)=>a+b,0)}}

/* ---------- one slide as a list of boxes. p = where an edit is saved ---------- */
const W=960,H=540,L0=36,BW=W-72,Y0=104,Y1=488;
function spec(d,s,i){const T=th(d),o=[],tr=M.TRACKS[M.track(d.track)];
  const t=(x,y,w,h,v,p,z,m)=>o.push(Object.assign({k:"text",x,y,w,h,t:v,p,z,c:warn(v)?T.warn:T.text,it:warn(v)},m||{},warn(v)&&!(m&&m.keep)?{c:T.warn}:{}));
  const r=(x,y,w,h,c,m)=>o.push(Object.assign({k:"rect",x,y,w,h,c},m||{}));
  const list=(x,y,w,h,a,max,air)=>{const L=a.filter(b=>b.t);let g=8;if(!L.length)return;const z=fit(L.map(b=>b.t),w-18,h,max||18,11,g);if(air)g=Math.min(air,Math.max(8,(h-L.reduce((s,b)=>s+hOf(b.t,w-18,z),0))/L.length));o.push({k:"list",x,y,w,h,items:L.map(b=>({...b,c:warn(b.t)?T.warn:T.text,it:warn(b.t)})),z,gap:g})};
  /* short tables get taller rows so the slide doesn't end halfway */
  const tab=(x,y,w,h,v,m)=>{const q=table(v.head,v.rows,w,h,m&&m.max),add=Math.min(24,Math.max(0,(h-q.h)/q.hs.length));q.hs=q.hs.map((a,j)=>a+(j?add:Math.min(6,add)));q.h=q.hs.reduce((a,b)=>a+b,0);o.push(Object.assign({k:"table",x,y,w,head:v.head,rows:v.rows,hi:v.hi,hiRow:v.hiRow},q,m||{}));return q.h};
  const kpis=(a,y,h,path)=>{const n=a.length,g=22,w=(BW-g*(n-1))/n;a.forEach((k,j)=>{const x=L0+j*(w+g);r(x,y,3,h,T.accent);t(x+12,y,w-12,h*.54,k.v,path&&`${path}.${j}.v`,fit([k.v],w-12,h*.54,23,11),{b:true,c:T.dark,va:"middle"});t(x+12,y+h*.55,w-12,h*.45,k.l,path&&`${path}.${j}.l`,fit([k.l],w-12,h*.45,11.5,8.5),{c:T.muted})})};
  const B=(s.b||[]).map((v,j)=>({t:v,p:`${i}.b.${j}`}));
  if(i===0||s.type==="title"){r(0,0,W,H,T.dark,{bg:true});t(56,118,848,22,tr.deck.toUpperCase(),null,12,{c:"C9D3EA",b:true,sp:1.5});r(56,146,64,5,T.accent);
    t(56,164,848,112,d.title,"title",fit([d.title],848,112,40,22),{b:true,c:"FFFFFF",keep:true});t(56,288,848,96,d.answer,"answer",fit([d.answer],848,96,20,13),{c:"E6EAF3",keep:true});if(d.who)t(56,460,848,26,d.who,null,14,{c:"C9D3EA"});return o}
  r(0,0,W,8,T.accent);t(L0,18,BW,72,s.h,`${i}.h`,fit([s.h],BW,72,27,15),{b:true,c:T.dark,va:"middle"});
  const v=M.isCalc(s.type)?M.view(d.track,s.type,d.model):null,kind=M.kind(s.type);
  if(v){let y=Y0,end=v.note?Y1-18:Y1;if(v.kpis&&v.kpis.length){kpis(v.kpis,y,58);y+=72}
    const wide=v.table&&v.table.head.length>5,side=B.some(b=>b.t)&&!wide,w=side?BW-286:BW;
    if(v.cap||v.chart){t(L0,y,w,16,v.cap||v.chart.label,null,11.5,{b:true,c:T.dark});y+=20}
    if(v.table){const h=tab(L0,y,w,end-y-(wide&&B.length?76:0),v.table,{max:15});if(wide&&B.length&&end-y-h>56)list(L0,y+h+12,BW,end-y-h-14,B.slice(0,2),15)}
    else o.push({k:"chart",x:L0,y,w,h:end-y-4,chart:v.chart});
    if(side){const x=L0+BW-262;r(x,y,262,end-y-4,T.soft);t(x+14,y+12,234,18,"What it means",null,12.5,{b:true,c:T.accent});list(x+14,y+38,234,end-y-54,B.slice(0,3),16.5,16)}
    if(v.note)t(L0,Y1-14,BW,14,v.note,null,9,{c:T.muted})}
  else if(kind==="calc"){t(L0,Y0,BW,50,"Not enough numbers for this one yet. Add them under The numbers.",null,14,{c:T.warn});list(L0,Y0+60,BW,300,B)}
  else if(kind==="pillars"){let y=Y0;if(s.type==="exec"){r(L0,y,BW,76,T.soft);t(L0+16,y,BW-32,76,d.answer,"answer",fit([d.answer],BW-32,68,19,12),{b:true,c:T.dark,va:"middle"});y+=100}
    const a=B.slice(0,3),w=(BW-40)/3,h=Y1-y-6;a.forEach((b,j)=>{const x=L0+j*(w+20);r(x,y,w,h,T.soft);r(x,y,w,5,T.accent);t(x+16,y+22,w-32,h-32,b.t,b.p,Math.min(...a.map(q=>fit([q.t],w-32,h-60,20,11))),{lead:!warn(b.t)})})}
  else if(s.table){const h=tab(L0,Y0,BW,Y1-Y0-(B.length?84:0),s.table,{p:`${i}.t`,max:16});if(B.length&&Y1-Y0-h>70)list(L0,Y0+h+18,BW,Y1-Y0-h-20,B.slice(0,2),17,12)}
  else if(s.phases){const P=s.phases,g=14,w=(BW-g*(P.length-1))/P.length,z=Math.min(...P.map(p=>fit([p.d],w-28,270,18,10.5)));
    P.forEach((p,j)=>{const x=L0+j*(w+g);r(x,Y0+62,w-6,Y1-Y0-68,T.soft);r(x,Y0+4,w,50,j?T.accent:T.dark,{chev:true});t(x+12,Y0+4,w-34,50,p.t,`${i}.ph.${j}.t`,fit([p.t],w-34,44,15,9),{b:true,c:"FFFFFF",keep:!warn(p.t),va:"middle",on:warn(p.t)});t(x+11,Y0+74,w-28,20,p.when,`${i}.ph.${j}.when`,fit([p.when],w-28,20,14,9),{b:true,c:T.muted});t(x+11,Y0+100,w-28,Y1-Y0-112,p.d,`${i}.ph.${j}.d`,z)})}
  else if(s.tree){const R=s.tree,g=12,y=Y0+20,h=(Y1-y-g*(R.length-1))/R.length,my=y+(Y1-y)/2;
    [["The question",L0,190],["Split into",266,196],["What to check",478,232],["What the case shows",726,198]].forEach(([q,x,w])=>t(x,Y0-4,w,16,q,null,10.5,{c:T.muted,b:true}));
    r(L0,my-56,190,112,T.dark);const q=d.q||d.title;t(L0+12,my-56,166,112,q,null,fit([q],166,100,15,9.5),{b:true,c:"FFFFFF",va:"middle"});o.push({k:"line",x1:246,y1:y+h/2,x2:246,y2:y+(h+g)*(R.length-1)+h/2,c:"9AA5BA"},{k:"line",x1:226,y1:my,x2:246,y2:my,c:"9AA5BA"});
    R.forEach((b,j)=>{const a=y+j*(h+g);o.push({k:"line",x1:246,y1:a+h/2,x2:266,y2:a+h/2,c:"9AA5BA"});r(266,a,196,h,T.accent);t(278,a,172,h,b.t,`${i}.tr.${j}.t`,fit([b.t],172,h-12,15,10),{b:true,c:"FFFFFF",keep:!warn(b.t),va:"middle"});
      list(478,a+4,232,h-6,b.sub.map((v,q)=>({t:v,p:`${i}.tr.${j}.sub.${q}`})),13.5);r(726,a,198,h,T.soft);t(738,a,174,h,b.a,`${i}.tr.${j}.a`,fit([b.a],174,h-12,14,10),{va:"middle"})})}
  else{let y=Y0+4;if(s.kpis&&s.kpis.length){kpis(s.kpis,y,64,`${i}.k`);y+=86}
    if(s.chart){list(L0,y,470,Y1-y,B,20,22);t(536,y,388,18,own(s.chart).label,null,12,{b:true,c:s.chart.check?T.warn:T.dark});o.push({k:"chart",x:536,y:y+22,w:388,h:Y1-y-26,chart:own(s.chart),native:s.chart})}
    else list(L0,y,BW,Y1-y,B,24,30)}
  const src=v?"Case data, team analysis":s.src;if(src)t(L0,508,640,16,"Source: "+src.replace(/^source:\s*/i,""),v?null:`${i}.src`,9.5,{c:T.muted});
  t(W-L0-230,508,230,16,(d.who?d.who+"   ":"")+(i+1),null,9.5,{c:T.muted,al:"right"});return o}

/* ---------- screen + PDF ---------- */
const U=x=>`calc(${+x.toFixed(2)}*var(--u))`, box=b=>`left:${U(b.x)};top:${U(b.y)};width:${U(b.w)};`+(b.h?`height:${U(b.h)};`:"");
const lead=v=>{const m=/^([^:]{2,44}:)\s+([\s\S]+)$/.exec(v||"");return m?[m[1],m[2]]:null};
function slideHTML(d,s,i,edit){const ce=p=>edit&&p?` contenteditable="true" spellcheck="true" data-p="${p}"`:"",T=th(d);
  return `<div class="cd-s"><div class="cd-i">${spec(d,s,i).map(b=>{
    if(b.k==="rect")return `<div class="cd-b" style="${box(b)}background:#${b.c};${b.chev?"clip-path:polygon(0 0,calc(100% - 14*var(--u)) 0,100% 50%,calc(100% - 14*var(--u)) 100%,0 100%);":""}"></div>`;
    if(b.k==="line")return `<div class="cd-b" style="${box({x:Math.min(b.x1,b.x2),y:Math.min(b.y1,b.y2),w:Math.max(1,Math.abs(b.x2-b.x1)),h:Math.max(1,Math.abs(b.y2-b.y1))})}background:#${b.c}"></div>`;
    if(b.k==="chart")return `<div class="cd-b" style="${box(b)}">${svg(b.chart,Math.round(b.w),Math.round(b.h),T)}</div>`;
    if(b.k==="list")return `<ul class="cd-b" style="${box(b)}font-size:${U(b.z)}">${b.items.map(x=>`<li${ce(x.p)} style="margin-bottom:${U(b.gap)};color:#${x.c}${x.it?";font-style:italic":""}">${E(x.t)}</li>`).join("")}</ul>`;
    if(b.k==="table")return `<table class="cd-b cd-tb" style="${box(b)}font-size:${U(b.z)}"><colgroup>${b.cw.map(w=>`<col style="width:${(w/b.w*100).toFixed(2)}%">`).join("")}</colgroup><tr>${b.head.map(h=>`<th style="background:#${T.dark}">${E(h)}</th>`).join("")}</tr>${b.rows.map((r,ri)=>`<tr${b.hiRow===ri?` style="background:#${T.soft}"`:""}>${r.map((c,ci)=>`<td${ce(b.p&&`${b.p}.${ri}.${ci}`)} style="color:#${warn(c)?T.warn+";font-style:italic":T.text}${b.hi&&b.hi[0]===ri&&b.hi[1]===ci?`;background:#${T.soft};font-weight:700`:""}${ci===0||b.hiRow===ri?";font-weight:700":""}">${E(c)}</td>`).join("")}</tr>`).join("")}</table>`;
    const L=b.lead&&lead(b.t);
    return `<div class="cd-b cd-t" style="${box(b)}font-size:${U(b.z)};color:#${b.c};${b.b?"font-weight:700;":""}${b.it?"font-style:italic;":""}${b.al?`text-align:${b.al};`:""}${b.sp?`letter-spacing:${U(b.sp)};`:""}${b.va==="middle"?"justify-content:center;":""}"><div${ce(b.p)}>${L?`<b style="color:#${T.dark};display:block">${E(L[0])}</b> ${E(L[1])}`:E(b.t)}</div></div>`}).join("")}</div></div>`}
const CSS=`.cd-s{position:relative;aspect-ratio:16/9;background:#fff;overflow:hidden;container-type:inline-size;border:1px solid var(--rule,#d9dde6);border-radius:3px;font-family:Calibri,Carlito,Arial,sans-serif;text-align:left}
.cd-i{--u:.1041667cqw;position:absolute;inset:0;line-height:1.22}.cd-b{position:absolute;box-sizing:border-box}.cd-t{display:flex;flex-direction:column}.cd-t>div{min-width:0;overflow-wrap:anywhere;outline:none}
.cd-s ul{margin:0;padding:0 0 0 calc(18*var(--u))}.cd-s li{outline:none;padding:0;list-style:disc}.cd-tb{border-collapse:collapse;table-layout:fixed}.cd-tb th,.cd-tb td{text-align:left;vertical-align:middle;padding:calc(5*var(--u)) calc(7*var(--u));outline:none;overflow-wrap:anywhere;border:0;font-size:inherit;line-height:1.22;letter-spacing:0;text-transform:none}
.cd-tb th{color:#fff;font-weight:700}.cd-tb td{border-bottom:1px solid #D3D9E4}.cd-s [contenteditable]:hover{box-shadow:0 0 0 1px rgba(36,72,216,.35)}.cd-s [contenteditable]:focus{box-shadow:0 0 0 2px rgba(36,72,216,.75);background:rgba(255,247,214,.35)}`;

/* ---------- the write-up (memo, pitch, research note): same content, laid out as a document ---------- */
function doc(d){const T=M.TRACKS[M.track(d.track)],o=[{k:"kick",t:T.deck},{k:"h1",t:d.title,p:"title"},{k:"by",t:[d.who,new Date(d.at||Date.now()).toLocaleDateString("en-US",{year:"numeric",month:"long",day:"numeric"})].filter(Boolean).join("  |  ")},{k:"call",t:d.answer,p:"answer"}];
  d.slides.forEach((s,i)=>{if(!i)return;const v=M.isCalc(s.type)?M.view(d.track,s.type,d.model):null,B=(s.b||[]).map((t,j)=>({t,p:`${i}.b.${j}`})).filter(b=>b.t);
    o.push({k:"h2",t:s.h,p:`${i}.h`,i});if(s.notes)o.push({k:"p",t:s.notes,p:`${i}.notes`});
    if(v){if(v.kpis&&v.kpis.length)o.push({k:"kpis",a:v.kpis});if(v.cap||v.chart)o.push({k:"cap",t:v.cap||v.chart.label});if(v.table)o.push({k:"table",...v.table});if(v.chart)o.push({k:"chart",chart:v.chart});if(B.length)o.push({k:"ul",items:B});if(v.note)o.push({k:"note",t:v.note});return}
    if(s.kpis&&s.kpis.length)o.push({k:"kpis",a:s.kpis,p:`${i}.k`});if(B.length)o.push({k:"ul",items:B});
    if(s.table)o.push({k:"table",...s.table,p:`${i}.t`});
    if(s.phases)o.push({k:"table",head:["Step","When","What happens"],rows:s.phases.map(p=>[p.t,p.when,p.d]),pp:(r,c)=>`${i}.ph.${r}.${["t","when","d"][c]}`});
    if(s.tree)o.push({k:"table",head:["Question","What to check","What the case shows"],rows:s.tree.map(b=>[b.t,b.sub.join("; "),b.a])});
    if(s.chart){const c=own(s.chart);o.push({k:"cap",t:c.label},{k:"chart",chart:c})}});
  if(d.qa&&d.qa.length)o.push({k:"h2",t:"Questions to expect"},...d.qa.flatMap((q,j)=>[{k:"p",t:q.q,p:`qa.${j}.q`,b:true},{k:"p",t:q.a,p:`qa.${j}.a`}]));
  return o}
function docHTML(d,edit){const T=th(d),ce=p=>edit&&p?` contenteditable="true" data-p="${p}"`:"",w=t=>warn(t)?` style="color:#${T.warn};font-style:italic"`:"";
  return `<div class="cd-doc" style="--a:#${T.accent};--d:#${T.dark};--s:#${T.soft}">${doc(d).map(b=>b.k==="kick"?`<p class="k">${E(b.t)}</p>`:b.k==="h1"?`<h3${ce(b.p)}${w(b.t)}>${E(b.t)}</h3>`:b.k==="by"?`<p class="by">${E(b.t)}</p>`:b.k==="call"?`<p class="call"${ce(b.p)}${w(b.t)}>${E(b.t)}</p>`:b.k==="h2"?`<h4${ce(b.p)}${w(b.t)}${b.i?` data-sec="${b.i}"`:""}>${E(b.t)}</h4>`:b.k==="p"?`<p${ce(b.p)}${b.b?' class="q"':""}${w(b.t)}>${E(b.t)}</p>`:b.k==="ul"?`<ul>${b.items.map(x=>`<li${ce(x.p)}${w(x.t)}>${E(x.t)}</li>`).join("")}</ul>`
    :b.k==="kpis"?`<div class="kp">${b.a.map((x,j)=>`<div><b${ce(b.p&&`${b.p}.${j}.v`)}${w(x.v)}>${E(x.v)}</b><span${ce(b.p&&`${b.p}.${j}.l`)}>${E(x.l)}</span></div>`).join("")}</div>`:b.k==="cap"?`<p class="cap">${E(b.t)}</p>`:b.k==="note"?`<p class="nt">${E(b.t)}</p>`:b.k==="chart"?`<div class="ch">${svg(b.chart,600,b.chart.kind==="range"?Math.max(150,60+b.chart.items.length*42):240,T)}</div>`
    :b.k==="table"?`<div class="tw"><table><tr>${b.head.map(h=>`<th>${E(h)}</th>`).join("")}</tr>${b.rows.map((r,ri)=>`<tr${b.hiRow===ri?' class="hi"':""}>${r.map((c,ci)=>`<td${ce(b.pp?b.pp(ri,ci):b.p&&`${b.p}.${ri}.${ci}`)}${b.hi&&b.hi[0]===ri&&b.hi[1]===ci?' class="hi"':""}${w(c)}>${E(c)}</td>`).join("")}</tr>`).join("")}</table></div>`:"").join("")}</div>`}
const DOCCSS=`.cd-doc{background:#fff;color:#2C3445;font:15px/1.55 Calibri,Carlito,Arial,sans-serif;padding:min(7%,56px);border:1px solid var(--rule,#d9dde6);border-radius:3px;max-width:820px;margin:0 auto;box-sizing:border-box}.cd-doc *{letter-spacing:0;font-family:inherit}
.cd-doc p{margin:0 0 10px;font-size:15px;color:inherit}.cd-doc .k{color:var(--a);font-weight:700;font-size:13px;margin:0}.cd-doc h3{font-size:28px;line-height:1.2;margin:4px 0 6px;color:var(--d);font-weight:700}.cd-doc .by{color:#65718A;font-size:13px}.cd-doc .call{background:var(--s);color:var(--d);font-weight:700;font-size:16.5px;padding:12px 16px;margin:14px 0 6px}
.cd-doc h4{font-size:18px;line-height:1.3;color:var(--d);margin:24px 0 8px;font-weight:700}.cd-doc ul{margin:0 0 12px;padding-left:22px}.cd-doc li{margin:0 0 5px;font-size:15px}.cd-doc .kp{display:flex;flex-wrap:wrap;gap:10px 26px;margin:8px 0 14px}.cd-doc .kp div{border-left:3px solid var(--a);padding-left:10px;max-width:230px}.cd-doc .kp b{display:block;font-size:19px;line-height:1.2;color:var(--d)}.cd-doc .kp span{font-size:12.5px;color:#65718A}
.cd-doc .cap{font-weight:700;font-size:13.5px;margin:8px 0 5px;color:var(--d)}.cd-doc .nt{font-size:12px;color:#65718A}.cd-doc .q{font-weight:700;margin-bottom:2px;color:var(--d)}.cd-doc .tw{overflow-x:auto;margin:6px 0 12px}.cd-doc table{border-collapse:collapse;width:100%;font-size:13.5px}.cd-doc th{background:var(--d);color:#fff;text-align:left;padding:6px 8px;font-size:13px;text-transform:none}.cd-doc td{text-align:left;padding:6px 8px;border-bottom:1px solid #D3D9E4;vertical-align:top}.cd-doc .hi{background:var(--s);font-weight:700}
.cd-doc [contenteditable]{outline:none}.cd-doc [contenteditable]:hover{box-shadow:0 0 0 1px rgba(36,72,216,.3)}.cd-doc [contenteditable]:focus{box-shadow:0 0 0 2px rgba(36,72,216,.7)}`;

root.MA_DECKDRAW={E,THEMES,th,warn,fit,rows,geo,svg,own,table,spec,slideHTML,doc,docHTML,CSS,DOCCSS,lead,num,W,H};
})(typeof globalThis!=="undefined"?globalThis:window);

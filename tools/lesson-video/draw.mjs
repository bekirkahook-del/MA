/* Draws one frame. A slide is laid out once (it shrinks until it fits, and says so if it can't), then drawn with
   reveal(i) = 0..1 for each item, so items appear when the host talks about them. */
import {createCanvas,GlobalFonts} from "@napi-rs/canvas";import path from "path";import {fileURLToPath} from "url";
import {jake,bella} from "./hosts.mjs";
const HERE=path.dirname(fileURLToPath(import.meta.url));
for(const w of[500,600,700,800,900])GlobalFonts.registerFromPath(path.join(HERE,`node_modules/@fontsource/inter/files/inter-latin-${w}-normal.woff2`),"I"+w);
export const W=720,H=1280;const G="#22C55E",Y="#FACC15",WH="#FFFFFF",GR="#97A3CC",BX="#101B40",BD="#2E3F7E";
/* small track colour in the background and card edge, so each track's videos look like its page on the site */
const LOOK={rx:{glow:"#5A1226",edge:"#8A3A4E",art:"crack"},mc:{glow:"#07505A",edge:"#1E7F8B",art:"dots"}};
const F=(w,s)=>`${w>=700?"bold ":""}${s}px I${w}, "Segoe UI"`;
const M=createCanvas(8,8).getContext("2d");
const tw=(t,w,s)=>{M.font=F(w,s);return M.measureText(t).width};
const greedy=(t,w,s,max)=>{const out=[];let l="";for(const x of t.split(" ")){const n=l?l+" "+x:x;if(tw(n,w,s)<=max||!l)l=n;else{out.push(l);l=x}}if(l)out.push(l);return out};
/* wraps text into lines of about the same length, so no line is left with one lonely word. "Chapter 7" stays together. */
export function wrap(t,w,s,max){t=String(t).replace(/(Chapter|Level|Day) (\d)/g,"$1\u00a0$2");const g=greedy(t,w,s,max);if(g.length<2)return g;let lo=max/g.length*.7,hi=max;for(let i=0;i<9;i++){const m=(lo+hi)/2,r=greedy(t,w,s,m);if(r.length<=g.length&&r.every(l=>tw(l,w,s)<=m))hi=m;else lo=m}return greedy(t,w,s,hi)}
/* a takeaway made of 2 or 3 short sentences gets one line per sentence */
export const bySentence=(t,w,s,max)=>{const p=t.match(/[^.?!]+[.?!]+/g)||[t];return p.length>1&&p.length<4&&p.every(x=>tw(x.trim(),w,s)<=max)?p.map(x=>x.trim()):atComma(t,w,s,max,wrap(t,w,s,max))};
/* two lines: break after a comma if there is one that fits, else keep the even split */
function atComma(t,w,s,max,L){if(L.length!==2)return L;let best=null;for(const m of t.matchAll(/, /g)){const x=t.slice(0,m.index+1),y=t.slice(m.index+2),a=tw(x,w,s),b=tw(y,w,s);if(a<=max&&b<=max&&(!best||Math.abs(a-b)<best.d))best={d:Math.abs(a-b),L:[x,y]}}return best?best.L:L}
const T=(c,t,x,y,w,s,col,al="left")=>{c.font=F(w,s);c.fillStyle=col;c.textAlign=al;c.textBaseline="alphabetic";c.fillText(t,x,y)};
const lines=(c,L,x,y,w,s,col,al,lh=1.26)=>L.forEach((l,i)=>T(c,l,x,y+s*.8+i*s*lh,w,s,col,al));
const box=(c,x,y,w,h,r,fill,st,lw=2.5)=>{c.beginPath();c.roundRect(x,y,w,h,r);if(fill){c.fillStyle=fill;c.fill()}if(st){c.strokeStyle=st;c.lineWidth=lw;c.stroke()}};
const dot=(c,x,y,r,f)=>{c.beginPath();c.arc(x,y,r,0,7);c.fillStyle=f;c.fill()};
const check=(c,x,y,r,bg=G)=>{dot(c,x,y,r,bg);c.strokeStyle="#07130B";c.lineWidth=r*.26;c.lineCap="round";c.lineJoin="round";c.beginPath();c.moveTo(x-r*.42,y+r*.03);c.lineTo(x-r*.1,y+r*.36);c.lineTo(x+r*.46,y-r*.32);c.stroke()};
const ease=p=>1-Math.pow(1-Math.max(0,Math.min(1,p)),3);
const show=(c,p,y,h,fn)=>{if(p<=0)return;const e=ease(p);c.save();c.globalAlpha*=e;c.translate(0,(1-e)*18);fn(e);c.restore()};
const CX=30,CY=264,CW=660,CH=614,IX=CX+36,IW=CW-72;

/* footer note inside the card */
const foot=(t,s)=>{if(!t)return{h:0,d(){}};const L=wrap(t,700,24*s,IW-40),h=L.length*30*s+32*s;return{h:h+18*s,d(c,y,p){show(c,p,y,h,()=>{box(c,IX,y+18*s,IW,h,18,"#211B06",Y);lines(c,L,W/2,y+18*s+15*s,700,24*s,Y,"center",1.25)})}}};
const TYPES={
two(S,s){const cw=(IW-18)/2,inner=cw-36;const cols=S.cols.map(([hd,bs])=>({hd,L:bs.map(b=>({q:/^["“]/.test(b),l:wrap(b,/^["“]/.test(b)?600:600,24*s,inner-(/^["“]/.test(b)?0:18))}))}));
  const hh=c=>70*s+c.L.reduce((a,b)=>a+b.l.length*30*s+14*s,0)+12*s,h=Math.max(...cols.map(hh)),ft=foot(S.foot,s);const bad=cols.some(c=>tw(c.hd,800,31*s)>inner+16);
  return{h:h+ft.h,bad,n:2,d(c,y,r,f){cols.forEach((k,i)=>show(c,r(i),y,h,()=>{const x=IX+i*(cw+18),co=S.vs?(i?G:"#F87171"):i?Y:G;box(c,x,y,cw,h,20,BX,co);T(c,k.hd,x+cw/2,y+44*s,800,31*s,co,"center");let yy=y+70*s;k.L.forEach(b=>{if(!b.q)dot(c,x+21,yy+12*s,4.5*s,co);lines(c,b.l,x+(b.q?18:34),yy,600,24*s,WH);yy+=b.l.length*30*s+14*s})}));ft.d(c,y+h,f)}}},
list(S,s,time){const it=S.items.map(([a,b])=>{const A=wrap(a,800,28*s,IW-96),B=b?wrap(b,600,22*s,IW-96):[];return{A,B,h:A.length*34*s+B.length*28*s+30*s}}),gap=(time?16:13)*s,h=it.reduce((a,b)=>a+b.h+gap,-gap),ft=foot(S.foot,s);
  return{h:h+ft.h,n:it.length,d(c,y,r,f){let yy=y;it.forEach((b,i)=>{const y0=yy;show(c,r(i),y0,b.h,()=>{if(time&&i){c.fillStyle=G;c.fillRect(IX+34*s-2.5,y0-gap,5,gap)}box(c,IX,y0,IW,b.h,18,BX,time?BD:null);if(!time){c.save();c.beginPath();c.roundRect(IX,y0,IW,b.h,18);c.clip();c.fillStyle=G;c.fillRect(IX,y0,8,b.h);c.restore()}
     dot(c,IX+36*s,y0+b.h/2,20*s,G);T(c,String(i+1),IX+36*s,y0+b.h/2+8*s,900,22*s,"#07130B","center");lines(c,b.A,IX+74*s,y0+15*s,800,28*s,time?WH:G,"left",1.2);lines(c,b.B,IX+74*s,y0+15*s+b.A.length*34*s,600,22*s,time?GR:WH,"left",1.26)});yy+=b.h+gap});ft.d(c,y+h,f)}}},
time(S,s){return TYPES.list(S,s,true)},
term(S,s){const A=wrap(S.term,900,50*s,IW-20),B=wrap(S.def,600,29*s,IW-60),h1=A.length*58*s,h2=B.length*39*s+50*s,ft=foot(S.foot,s);
  return{h:h1+24*s+h2+ft.h,n:0,d(c,y,r,f){lines(c,A,W/2,y,900,50*s,WH,"center",1.16);box(c,IX,y+h1+24*s,IW,h2,20,BX,G);lines(c,B,W/2,y+h1+24*s+28*s,600,29*s,"#DCE4FF","center",1.34);ft.d(c,y+h1+24*s+h2,f)}}},
chat(S,s){const me=S.lines[0][0],it=S.lines.map(([w,t])=>{const L=wrap(t,600,27*s,IW*.72-44);return{w,me:w===me,L,bw:Math.max(...L.map(l=>tw(l,600,27*s)))+44*s,h:L.length*35*s+28*s+28*s}}),h=it.reduce((a,b)=>a+b.h+14*s,-14*s);
  return{h,n:it.length,d(c,y,r){let yy=y;it.forEach((b,i)=>{const y0=yy;show(c,r(i),y0,b.h,()=>{const x=b.me?IX:IX+IW-b.bw;T(c,b.w,b.me?x+6:x+b.bw-6,y0+18*s,800,18*s,b.me?G:Y,b.me?"left":"right");box(c,x,y0+28*s,b.bw,b.h-28*s,22,b.me?"#14532D":"#2A3A80");lines(c,b.L,x+22*s,y0+28*s+14*s,600,27*s,WH,"left",1.3)});yy+=b.h+14*s})}}},
calc(S,s){const rh=88*s,g=14*s,n=S.rows.length,bad=S.rows.some(([a,b])=>tw(a,700,28*s)+tw(b,800,33*s)>IW-(b?74:48));
  return{h:n*(rh+g)-g,n,bad,d(c,y,r){S.rows.forEach(([a,b],i)=>{const y0=y+i*(rh+g),hot=i===S.hot;show(c,r(i),y0,rh,()=>{box(c,IX,y0,IW,rh,18,hot?"#211B06":BX,hot?Y:BD);T(c,a,b?IX+26:W/2,y0+rh/2+10*s,700,28*s,hot?Y:WH,b?"left":"center");if(b)T(c,b,IX+IW-26,y0+rh/2+11*s,800,33*s,hot?Y:G,"right")})})}}},
water(S,s){const mx=Math.max(...S.rows.map(r=>r[1])),rh=112*s,g=15*s,n=S.rows.length,bw=IW-44;
  return{h:n*(rh+g)-g,n,d(c,y,r){S.rows.forEach(([a,owed,paid,tag],i)=>{const y0=y+i*(rh+g),p=r(i);show(c,p,y0,rh,e=>{box(c,IX,y0,IW,rh,18,BX,tag?Y:BD);T(c,a,IX+22,y0+38*s,800,28*s,WH);if(tag){const w=tw(tag,900,17*s)+22,x=IX+34+tw(a,800,28*s);box(c,x,y0+15*s,w,29*s,8,Y);T(c,tag,x+w/2,y0+36*s,900,17*s,"#1A1403","center")}
     T(c,owed?`owed $${owed}M`:"last in line",IX+IW-22,y0+37*s,600,22*s,GR,"right");const full=owed?bw*(.26+.34*owed/mx):bw*.26;box(c,IX+22,y0+60*s,full,30*s,9,"#1B2858");if(paid)box(c,IX+22,y0+60*s,Math.max(18,full*paid/owed*e),30*s,9,tag?Y:G);
     T(c,paid?`$${paid}M · ${Math.round(paid/owed*100)}%`:"$0",IX+IW-22,y0+84*s,800,25*s,paid?(tag?Y:G):"#F87171","right")})})}}},
bars(S,s){const ah=320*s,n=S.vals.length,mx=Math.max(...S.vals.map(v=>v[1])),bw=IW/n;
  return{h:ah+84*s,n,d(c,y,r){const by=y+ah+36*s;S.vals.forEach(([l,v],i)=>{const e=ease(r(i));if(e<=0)return;const h=(ah-10)*v/mx*e,x=IX+i*bw+bw*.17,hot=i===S.hot;c.globalAlpha=Math.min(1,e*2);box(c,x,by-h,bw*.66,h,[10,10,0,0],hot?Y:G);const inside=S.floor&&v<S.floor;T(c,String(v),x+bw*.33,inside?by-h+34*s:by-h-12*s,900,29*s,inside?"#1A1403":hot?Y:WH,"center");wrap(l,700,20*s,bw).forEach((t,k)=>T(c,t,x+bw*.33,by+28*s+k*23*s,700,20*s,GR,"center"));c.globalAlpha=1});
     c.fillStyle=BD;c.fillRect(IX,by,IW,3);const e=ease(r(n-1));if(S.floor&&e>0){const fy=by-(ah-10)*S.floor/mx;c.globalAlpha=e;c.strokeStyle="#F87171";c.lineWidth=3;c.setLineDash([10,8]);c.beginPath();c.moveTo(IX,fy);c.lineTo(IX+IW*e,fy);c.stroke();c.setLineDash([]);const w=tw(`Floor ${S.floor}`,800,20*s)+20;box(c,IX+IW-w,fy-37*s,w,29*s,8,"#7F1D1D");T(c,`Floor ${S.floor}`,IX+IW-w/2,fy-16*s,800,20*s,"#fff","center");c.globalAlpha=1}}}},
goals(S,s){const it=S.items.map(t=>{const L=wrap(t,700,28*s,IW-100);return{L,h:L.length*36*s+40*s}}),h=it.reduce((a,b)=>a+b.h+20*s,-20*s);
  return{h,n:it.length,d(c,y,r){let yy=y;it.forEach((b,i)=>{const y0=yy;show(c,r(i),y0,b.h,()=>{box(c,IX,y0,IW,b.h,20,"#0C2030",G);check(c,IX+42*s,y0+b.h/2,21*s);lines(c,b.L,IX+80*s,y0+20*s+3*s,700,28*s,WH,"left",1.28)});yy+=b.h+20*s})}}},
quiz(S,s){const Q=wrap(S.q,800,31*s,IW-10),qh=Q.length*39*s+22*s,it=S.o.map(o=>{const L=wrap(o,700,26*s,IW-94);return{L,h:L.length*32*s+34*s}}),g=13*s,ah=it.reduce((a,b)=>a+b.h+g,-g),An=S.ans,W2=An?wrap(S.why,600,24*s,IW-40):[],wh=An?W2.length*31*s+30*s+18*s:30*s;
  return{h:(An?0:qh)+ah+wh,n:0,d(c,y,r,f,x){let yy=y;if(!An){lines(c,Q,W/2,y,800,31*s,WH,"center",1.26);yy+=qh}it.forEach((b,i)=>{const ok=An&&i===S.a;c.globalAlpha=An&&!ok?.5:1;box(c,IX,yy,IW,b.h,18,ok?"#0B3A22":BX,ok?G:BD);if(ok)check(c,IX+38,yy+b.h/2,19*s);else{dot(c,IX+38,yy+b.h/2,19*s,"#2A3A80");T(c,"ABCD"[i],IX+38,yy+b.h/2+8*s,800,21*s,WH,"center")}lines(c,b.L,IX+72,yy+17*s+2*s,700,26*s,WH,"left",1.23);c.globalAlpha=1;yy+=b.h+g});
     if(An)show(c,f,yy,wh,()=>{box(c,IX,yy+5*s,IW,wh-18*s,18,"#211B06",Y);lines(c,W2,W/2,yy+5*s+15*s,600,24*s,WH,"center",1.29)});else if(x.timer>=0){box(c,IX+16,yy+8*s,IW-32,11,6,"#1B2858");if(x.timer>0)box(c,IX+16,yy+8*s,Math.max(11,(IW-32)*x.timer),11,6,Y)}}}},
recap(S,s){const A=bySentence(S.take,900,45*s,IW-10),h1=A.length*54*s+34*s,it=S.chips,ch=66*s,g=14*s,bad=it.some(t=>tw(t,700,27*s)>IW-40);
  return{h:h1+it.length*(ch+g)-g,n:it.length,bad,d(c,y,r){lines(c,A,W/2,y,900,45*s,Y,"center",1.2);it.forEach((t,i)=>{const y0=y+h1+i*(ch+g);show(c,r(i),y0,ch,()=>{box(c,IX,y0,IW,ch,18,BX,BD);T(c,t,W/2,y0+ch/2+10*s,700,27*s,WH,"center")})})}}},
pay(S,s){let fs=92*s;while(tw(S.fig,900,fs)>IW&&fs>40)fs-=2;const B=wrap(S.sub,700,29*s,IW-30),N=wrap(S.next,800,27*s,IW-60),nh=N.length*34*s+62*s,h=fs*1.15+18*s+B.length*38*s+46*s+nh;
  return{h,n:0,d(c,y,r,f,x){const e=ease(x.t/.35),k=.8+.2*e+.05*Math.sin(Math.min(1,x.t/.5)*Math.PI);c.save();c.translate(W/2,y+fs*.6);c.scale(k,k);T(c,S.fig,0,fs*.3,900,fs,Y,"center");c.restore();lines(c,B,W/2,y+fs*1.15+18*s,700,29*s,WH,"center",1.31);const y2=y+h-nh;show(c,(x.t-1.1)/.35,y2,nh,()=>{box(c,IX+20,y2,IW-40,nh,20,"#0C2030",G);T(c,S.nextLabel||"UP NEXT",W/2,y2+31*s,800,18*s,G,"center");lines(c,N,W/2,y2+42*s,800,27*s,WH,"center",1.25)})}}},
hello(S,s){const A=wrap(S.name,900,62*s,IW-10),B=wrap(S.sub,700,29*s,IW-20),Q=wrap(S.stay,700,27*s,IW-50),h=40*s+A.length*72*s+14*s+B.length*37*s+30*s,qh=Q.length*35*s+66*s;
  return{h:h+qh,n:0,d(c,y){T(c,`LEVEL ${S.n}`,W/2,y+22*s,800,29*s,G,"center");lines(c,A,W/2,y+44*s,900,62*s,WH,"center",1.16);lines(c,B,W/2,y+54*s+A.length*72*s,700,29*s,GR,"center",1.27);box(c,IX,y+h,IW,qh,20,"#211B06",Y);T(c,"STAY TO THE END",W/2,y+h+36*s,800,24*s,Y,"center");lines(c,Q,W/2,y+h+50*s,700,27*s,WH,"center",1.3)}}},
end(S,s){const h=130*s+66*s+46*s,it=S.items,bh=it.length*42*s+64*s;
  return{h:h+bh,n:it.length,d(c,y,r,f,x){check(c,W/2,y+58*s,58*s*(.7+.3*ease(x.t/.4)));T(c,"Track complete",W/2,y+184*s,900,56*s,WH,"center");T(c,S.name.toUpperCase(),W/2,y+222*s,800,28*s,G,"center");box(c,IX,y+h,IW,bh,20,"#211B06",Y);T(c,"YOU CAN NOW",W/2,y+h+36*s,800,24*s,Y,"center");it.forEach((t,i)=>show(c,r(i),0,0,()=>T(c,t,W/2,y+h+78*s+i*42*s,700,28*s,WH,"center")))}}}
};
const TOP=58; /* room for the card's yellow heading */
export function layout(S,warn){let s=1.06,L;for(;s>=.7;s-=.02){L=TYPES[S.t](S,s);if(L.h<=CH-TOP-44&&!L.bad)break}if(s<.7)warn(`"${S.title}" does not fit its card`);else if(s<.8)warn(`"${S.title}" had to shrink to ${s.toFixed(2)}`);L.s=s;L.y=CY+TOP+(CH-TOP-26-L.h)/2;return L}

export function backdrop(track){const c=createCanvas(W,H),x=c.getContext("2d"),K=LOOK[track]||{glow:"#0F2A5A",edge:"#2E3F7E"};let g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,"#050A1C");g.addColorStop(.55,"#0A1230");g.addColorStop(1,"#0C1738");x.fillStyle=g;x.fillRect(0,0,W,H);
  g=x.createRadialGradient(560,1130,20,560,1130,520);g.addColorStop(0,K.glow);g.addColorStop(1,"rgba(0,0,0,0)");x.globalAlpha=.75;x.fillStyle=g;x.fillRect(0,0,W,H);x.globalAlpha=1;
  x.strokeStyle="rgba(120,150,230,.06)";x.lineWidth=1;for(let i=0;i<=W;i+=60){x.beginPath();x.moveTo(i,0);x.lineTo(i,H);x.stroke()}for(let i=0;i<=H;i+=60){x.beginPath();x.moveTo(0,i);x.lineTo(W,i);x.stroke()}
  if(K.art==="crack"){x.lineJoin="round";x.strokeStyle="#E9B658";for(const[p,w]of[[[720,905,610,948,640,1040,540,1090,575,1210,520,1280],3],[[640,1040,720,1075],2.4],[[540,1090,430,1062,372,1120,280,1105],2.2],[[575,1210,680,1180,720,1200],2]]){x.globalAlpha=.3;x.lineWidth=w;x.beginPath();x.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)x.lineTo(p[i],p[i+1]);x.stroke()}x.globalAlpha=1}
  if(K.art==="dots"){x.fillStyle="rgba(120,220,230,.17)";for(let i=285;i<W;i+=26)for(let j=905;j<1250;j+=26){x.beginPath();x.arc(i,j,1.9,0,7);x.fill()}}
  box(x,CX,CY,CW,CH,30,"rgba(9,14,38,.94)",K.edge,3);return c}

const COL=["#FACC15","#22C55E","#60A5FA","#F472B6","#FFFFFF"];
/* st: {S slide, L layout, reveal(i), foot 0..1, x:{t,timer}, enter 0..1, level, total, track name, host, mouth, blink, wave, bob, wow, cap:[lines], prog 0..1, confetti} */
export function frame(c,bg,st){const {S,L}=st;c.globalAlpha=1;c.drawImage(bg,0,0);
  c.fillStyle=G;c.fillRect(0,0,W*st.prog,6);dot(c,46,46,10,G);T(c,"M&A PREP",66,55,900,25,WH);T(c,st.track.toUpperCase(),690,54,700,21,GR,"right");
  for(let i=0;i<10;i++)box(c,64+i*60,85,53,12,6,i<st.level-1?G:i===st.level-1?Y:"#26315F");
  let top=st.done?"ALL 10 LEVELS":`LEVEL ${st.level} · MINI LESSON · ${st.lname.toUpperCase()}`,ts=21;while(tw(top,700,ts)>650&&ts>14)ts-=.5;T(c,top,W/2,145,700,ts,GR,"center");
  if(st.confetti>=0){c.save();c.beginPath();c.roundRect(CX,CY,CW,CH,30);c.clip();for(let i=0;i<70;i++){const r=k=>{const v=Math.sin(i*127.1+k*311.7)*43758.5453;return v-Math.floor(v)},t=st.confetti-r(4)*.9;if(t<0)continue;const x=CX+r(1)*CW+Math.sin(t*2+i)*20,y=CY-20+t*(150+r(2)*150);if(y>CY+CH)continue;c.save();c.translate(x,y);c.rotate(t*(2+r(3)*4));c.globalAlpha=Math.max(0,Math.min(1,(5-t)/1.2));c.fillStyle=COL[i%5];c.fillRect(-5,-3.5,10,7);c.restore()}c.restore()}
  const e=ease(st.enter);c.save();c.globalAlpha=e;let hs=47;while(tw(S.title,900,hs)>650)hs-=1;T(c,S.title,W/2,206,900,hs,WH,"center");
  c.beginPath();c.roundRect(CX,CY,CW,CH,30);c.clip();c.translate((1-e)*46,0);if(S.kicker){let k=25;while(tw(S.kicker,800,k)>IW)k-=.5;T(c,S.kicker,W/2,CY+48,800,k,Y,"center")}L.d(c,L.y,st.reveal,st.foot,st.x);c.restore();
  const nm=st.host.toUpperCase()+" · YOUR HOST",nw=tw(nm,800,15.5)+34;box(c,20,888,nw,29,15,"#07261A",G,2);T(c,nm,20+nw/2,908,800,15.5,G,"center");
  c.save();c.beginPath();c.rect(0,918,W,322);c.clip();(st.host==="Jake"?jake:bella)(c,st);c.restore();c.fillStyle="#1B2A5C";c.fillRect(0,1238,W,3);
  if(st.cap&&st.cap.length){const n=st.cap.length,lh=52;st.cap.forEach((l,i)=>{const y=1096-(n-1)*lh/2+i*lh;c.font=F(900,st.capSize||42);c.textAlign="center";c.lineJoin="round";c.strokeStyle="#000";c.lineWidth=11;c.strokeText(l,482,y);c.fillStyle="#fff";c.fillText(l,482,y)})}
  T(c,"AI voices. Educational only. Not financial advice. mnaprep.com",W/2,1264,500,15.5,"#7684B5","center")}
export const capFit=(t,sz)=>{const L=wrap(t,900,sz,420);return{L,ok:L.length<=3&&L.every(l=>tw(l,900,sz)<=436)}};

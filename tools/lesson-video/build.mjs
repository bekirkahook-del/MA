/* Makes the mini-lesson videos.  node build.mjs rx            all of a track
                                  node build.mjs rx 1 4 done   just these
                                  add --sheet for a picture of every slide instead of a video (fast check) */
import fs from "fs";import path from "path";import {spawn,spawnSync} from "child_process";import {fileURLToPath} from "url";import {createCanvas} from "@napi-rs/canvas";
import {W,H,layout,backdrop,frame,capFit} from "./draw.mjs";import {speak,SR} from "./voice.mjs";import {shown,spoken,leftover} from "./say.mjs";
const HERE=path.dirname(fileURLToPath(import.meta.url)),ROOT=path.resolve(HERE,"../.."),FPS=24,N10=["","one","two","three","four","five","six","seven","eight","nine","ten"];
const args=process.argv.slice(2),SHEET=args.includes("--sheet"),[track,...only]=args.filter(a=>!a.startsWith("--"));if(!track){console.log("Which track? Example: node build.mjs rx");process.exit(1)}
const D=(await import(`./scripts/${track}.mjs`)).default,OUT=path.join(ROOT,"video",track),TMP=path.join(HERE,"out");fs.mkdirSync(TMP,{recursive:true});if(!SHEET)fs.mkdirSync(OUT,{recursive:true});
/* ffmpeg: FFMPEG=path, or the one on PATH, or the copy inside CapCut on Windows */
function ffmpeg(){const c=[process.env.FFMPEG,"ffmpeg"].filter(Boolean),b=path.join(process.env.LOCALAPPDATA||"","CapCut/Apps");if(fs.existsSync(b))for(const v of fs.readdirSync(b).sort().reverse())c.push(path.join(b,v,"ffmpeg.exe"));return c.find(f=>spawnSync(f,["-version"]).status===0)}
const FF=SHEET?null:ffmpeg();if(!SHEET&&!FF)throw new Error("No ffmpeg found. Set FFMPEG=/path/to/ffmpeg");
const works=e=>spawnSync(FF,["-hide_banner","-loglevel","error","-f","lavfi","-i","testsrc=size=720x1280:rate=24:duration=0.5","-pix_fmt","nv12","-c:v",e,"-f","null","-"]).status===0;
const ENC=SHEET?null:["libx264","h264_nvenc","h264_qsv","h264_amf"].find(works);const Q={libx264:["-crf","23","-preset","medium"],h264_nvenc:["-cq","25"],h264_qsv:["-global_quality","24","-preset","slower"],h264_amf:["-qp_i","24","-qp_p","24"]}[ENC];

const sayName=n=>n.replace("Chapter 11 vs. Chapter 7","Chapter eleven versus Chapter seven").replace("Chapter 11","Chapter eleven").replace("13-Week","thirteen week").replace("DIP","dip").replace(" / PEI","").replace(/ & /g," and ").replace(/[?!]$/,"");
/* caption pieces: whole phrases where possible; a long phrase is cut into equal parts, never right after a small word.
   Each piece is timed by how long its words take to say. */
const WEAK=/^(a|an|the|of|to|and|or|with|in|is|for|by|at|on|that|its|your|you|chapter|level|not|if|from|it's|what|how)$/i;
function captions(t,t0,dur){const tok=(t.match(/\{[^}]*\}\S*|\S+/g)||[]).map(m=>({s:shown(m),w:spoken(m).replace(/[^A-Za-z0-9 ]/g,"").length+1.6+(/[,;:]$/.test(m)?3.5:/[.?!]$/.test(m)?5:0)})),len=a=>a.reduce((n,k)=>n+k.s.length+1,-1);
  let ph=[],cur=[];for(const k of tok){cur.push(k);if(/[,.;:?!]["']?$/.test(k.s)){ph.push(cur);cur=[]}}if(cur.length)ph.push(cur);
  ph=ph.reduce((o,p)=>{const l=o[o.length-1];if(l&&!/[.?!]["']?$/.test(l[l.length-1].s)&&len(l)+len(p)<34)l.push(...p);else o.push([...p]);return o},[]);
  const cut=(p,n)=>{if(n<2)return{c:0,o:[p]};const want=len(p)/n;let best=null;for(let i=1;i<=p.length-n+1;i++){const h=p.slice(0,i),r=cut(p.slice(i),n-1),c=(len(h)-want)**2+(WEAK.test(h[i-1].s)?60:0)+r.c;if(!best||c<best.c)best={c,o:[h,...r.o]}}return best};
  const parts=ph.flatMap(p=>cut(p,Math.min(p.length,Math.ceil(len(p)/36))).o),sum=tok.reduce((a,k)=>a+k.w,0);let at=0;return parts.map(p=>{const a=t0+dur*at/sum;at+=p.reduce((n,k)=>n+k.w,0);return{a,b:t0+dur*at/sum,s:p.map(k=>k.s).join(" ")}})}

function slidesOf(L,n){if(n==="done")return[{t:"end",title:"Nice Work",kicker:"",name:D.name,items:D.done.items,say:D.done.say.map((s,i)=>i===1?[s,D.done.items.length-1]:s),wave:1}];
  const host=n%2?"Jake":"Bella",nx=D.levels[n];
  return[{t:"hello",title:"Welcome",kicker:"",n,name:L.name,sub:L.sub,stay:L.stay,say:[L.hook[0],`I'm ${host}, and this is ${D.name}, level ${N10[n]}: {${L.name}|${L.said||spoken(sayName(L.name))}}.`,...L.hook.slice(1)],wave:1},
  {t:"goals",title:"Goals",kicker:"BY THE END, YOU'LL BE ABLE TO",items:L.goals.items,say:[[L.goals.say[0],0],...L.goals.say.slice(1)]},...L.slides,
  {t:"quiz",title:"Quick Check",kicker:"QUICK CHECK",...L.quiz,ans:0,say:L.quiz.ask,think:3.2},{t:"quiz",title:"Answer",kicker:"THE ANSWER",...L.quiz,ans:1,say:L.quiz.ans,wave:1,ding:1},
  {t:"recap",title:"Recap",kicker:"KEY TAKEAWAY",...L.recap},...(L.post||[]),
  {t:"pay",title:"The Payoff",kicker:"THE PAYOFF",...L.pay,nextLabel:nx?"UP NEXT":"LAST LEVEL",next:nx?`Level ${n+1} · ${nx.name}`:`Finish it to complete ${D.name}`,wave:1,ding:1,party:1}]}

async function make(n){const id=`${track}_${n}`,L=D.levels[n-1],host=n==="done"||n%2?"Jake":"Bella",other=host==="Jake"?"Bella":"Jake",warns=[],warn=m=>warns.push(m);
  const slides=slidesOf(L,n),clips=[];let t=.25;
  for(const S of slides){S.L=layout(S,m=>warn(m));S.t0=t;S.rev=[];S.caps=[];const me=S.t==="chat"&&S.lines[0][0];if(clips.length)t+=.32;
    for(let k=0;k<S.say.length;k++){if(typeof S.say[k]==="number"){(S.waits=S.waits||[]).push([t,S.say[k]]);t+=S.say[k];continue}const[txt,r]=Array.isArray(S.say[k])?S.say[k]:[S.say[k],-1],off=S.t==="chat"&&S.lines[r]&&S.lines[r][0]!==me;const odd=leftover(txt);if(odd.length)warn(`the voice may stumble on ${odd.join(" ")} in: ${txt}`);const a=await speak(spoken(txt),off?other:host),d=a.length/SR;clips.push({a,t,off});
      if(r>=0)for(let i=0;i<=r;i++)if(S.rev[i]==null)S.rev[i]=t+.05+Math.max(0,i-(S.rev.filter(v=>v!=null).length))*.12;
      if(k===S.say.length-1){S.footT=S.say.length===1?t+d*.5:t+Math.min(.35,d*.2);if(S.t==="recap")for(let i=0;i<S.L.n;i++)if(S.rev[i]==null)S.rev[i]=t+.2+i*.15}
      if(S.t!=="chat")S.caps.push(...captions(txt,t,d));t+=d+(/,$/.test(txt)?.1:S.t==="chat"?.34:.24)}
    for(let i=0;i<S.L.n;i++)if(S.rev[i]==null)warn(`"${S.title}" item ${i+1} never appears`);
    if(S.think){S.think0=t;t+=S.think}else t+=.18;S.t1=t}
  t+=n==="done"?1.4:1.9;slides[slides.length-1].t1=t;const total=t;
  for(const S of slides)for(const c of S.caps){let sz=42,f;for(;sz>=32;sz-=2){f=capFit(c.s,sz);if(f.ok)break}c.L=f.L;c.sz=sz;if(!f.ok)warn(`caption too wide: ${c.s}`)}
  if(n!=="done"&&(total<70||total>135))warn(`length ${total.toFixed(0)} s`);
  const bg=backdrop(track),cv=createCanvas(W,H),c=cv.getContext("2d");
  /* sound */
  const pcm=new Float32Array(Math.ceil(total*SR)),talk=new Float32Array(Math.ceil(total*FPS)+2);for(const k of clips){const o=Math.round(k.t*SR);for(let i=0;i<k.a.length&&o+i<pcm.length;i++)pcm[o+i]+=k.a[i];if(!k.off)for(let i=0;i<k.a.length;i+=SR/FPS){let e=0,m=0;for(let j=i|0;j<Math.min(k.a.length,i+SR/FPS);j++){e+=k.a[j]**2;m++}const f=Math.round((k.t+i/SR)*FPS);if(f<talk.length)talk[f]=Math.max(talk[f],Math.sqrt(e/(m||1)))}}
  const tone=(at,f,d,v)=>{const o=Math.round(at*SR);for(let i=0;i<d*SR&&o+i<pcm.length;i++){const u=i/SR;pcm[o+i]+=v*Math.sin(6.2832*f*u)*Math.exp(-u*6/d)*Math.min(1,u*200)}};
  for(const S of slides){if(S.ding){tone(S.t0+.02,784,.5,.035);tone(S.t0+.12,1175,.6,.03)}for(const[w,d]of S.waits||[])for(let i=0;i<d-.3;i++)tone(w+.1+i,620,.09,.025);if(S.think0)for(let i=0;i<3;i++)tone(S.think0+.2+i,620,.09,.025)}
  const state=(S,at)=>{const f=Math.min(talk.length-1,Math.max(0,Math.round(at*FPS))),m=Math.max(0,Math.min(1,((talk[f]*2+(talk[f-1]||0)+(talk[f+1]||0))/4-.012)/.13)),cap=S.caps.find(k=>at>=k.a-.02&&at<k.b+.06),bl=(at+.7*(host==="Jake"?0:1))%3.7,wv=S.wave?Math.min(1,S===slides[0]?1:(at-S.t0)/.25)*Math.min(1,Math.max(0,(S===slides[slides.length-1]?99:S.t1-at)/.25)):0,off=clips.some(k=>k.off&&at>=k.t&&at<k.t+k.a.length/SR+.2);
    return{S,L:S.L,reveal:i=>S.rev[i]==null?1:(at-S.rev[i])/.3,foot:S.footT==null?1:(at-S.footT)/.3,x:{t:at-S.t0,timer:S.think0&&at>=S.think0?Math.max(0,1-(at-S.think0)/(S.think-.2)):S.think0?1:-1},enter:S===slides[0]?1:(at-S.t0)/.28,level:n==="done"?11:n,done:n==="done",lname:L?L.name:"",track:D.name,host,mouth:m,blink:bl>3.55,wave:Math.max(0,wv),bob:Math.sin(at*2.1)*1.6+m*-2.2,wow:off,cap:cap&&cap.L,capSize:cap&&cap.sz,prog:at/total,confetti:S.party?at-S.t0:-1}};
  if(SHEET){const cols=6,rows=Math.ceil(slides.length/cols),sh=createCanvas(cols*300,rows*534),x=sh.getContext("2d");slides.forEach((S,i)=>{const lc=S.caps[S.caps.length-1],at=S===slides[0]?.3:S.t==="pay"||S.t==="end"?S.t1-1.95:lc?(lc.a+lc.b)/2:S.t1-.25;frame(c,bg,{...state(S,Math.max(at,Math.max(0,...S.rev.filter(Boolean))+.31)),foot:1});x.drawImage(cv,(i%cols)*300,Math.floor(i/cols)*534,300,533)});const f=path.join(TMP,id+".png");fs.writeFileSync(f,sh.toBuffer("image/png"));return{id,total,warns,f}}
  const wav=path.join(TMP,id+".wav"),b=Buffer.alloc(44+pcm.length*2);b.write("RIFF",0);b.writeUInt32LE(36+pcm.length*2,4);b.write("WAVEfmt ",8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(SR,24);b.writeUInt32LE(SR*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write("data",36);b.writeUInt32LE(pcm.length*2,40);for(let i=0;i<pcm.length;i++)b.writeInt16LE(Math.max(-32767,Math.min(32767,pcm[i]*32767))|0,44+i*2);fs.writeFileSync(wav,b);
  const f=path.join(OUT,id+".mp4"),p=spawn(FF,["-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",`${W}x${H}`,"-r",FPS,"-i","-","-i",wav,"-c:v",ENC,...Q,"-profile:v","high","-g","48","-pix_fmt",ENC==="libx264"?"yuv420p":"nv12","-af","highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100","-ac","1","-c:a","aac","-b:a","96k","-movflags","+faststart","-t",total.toFixed(3),f].map(String),{stdio:["pipe","inherit","inherit"]});
  const done=new Promise((r,j)=>p.on("close",k=>k?j(new Error("ffmpeg "+k)):r()));let si=0;for(let i=0;i<total*FPS;i++){const at=i/FPS;while(si<slides.length-1&&at>=slides[si].t1)si++;frame(c,bg,state(slides[si],at));const px=Buffer.from(c.getImageData(0,0,W,H).data.buffer);if(!p.stdin.write(px))await new Promise(r=>p.stdin.once("drain",r))}
  p.stdin.end();await done;fs.rmSync(wav);return{id,total,warns,f}}

const list=(only.length?only:[...D.levels.map((_,i)=>i+1),"done"]).map(x=>x==="done"?x:+x);let bad=0;
for(const n of list){const t0=Date.now(),r=await make(n);bad+=r.warns.length;console.log(`${r.id}  ${r.total.toFixed(1)} s  ${(fs.statSync(r.f).size/1e6).toFixed(1)} MB  made in ${((Date.now()-t0)/1e3).toFixed(0)} s${r.warns.length?"\n   ! "+r.warns.join("\n   ! "):""}`)}
console.log(bad?`${bad} thing(s) to fix`:"All good");

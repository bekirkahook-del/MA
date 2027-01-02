/* The two hosts, drawn in code. st = {mouth 0..1, blink, wave 0..1, bob, wow} */
const SK="#F3C79F",SK2="#E8AE82",TEE="#25282E",TEE2="#33373F",G="#22C55E";
const el=(c,x,y,rx,ry,f,r=0)=>{c.beginPath();c.ellipse(x,y,rx,ry,r,0,7);c.fillStyle=f;c.fill()};
const rr=(c,x,y,w,h,r,f)=>{c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=f;c.fill()};
function arm(c,wave,sx,sy){ /* right arm: hangs down, or waves */
  if(wave<.02){rr(c,sx+4,sy+36,19,82,9,SK);return}
  const a=wave,ex=sx+20*a,ey=sy-4-62*a,hx=ex+7,hy=ey-46*a-8;
  c.lineCap="round";c.strokeStyle=TEE;c.lineWidth=27;c.beginPath();c.moveTo(sx-6,sy+34);c.lineTo(ex,ey+10);c.stroke();
  c.strokeStyle=SK;c.lineWidth=16;c.beginPath();c.moveTo(ex,ey+6);c.lineTo(hx,hy);c.stroke();
  el(c,hx,hy-4,12,15,SK);c.lineWidth=7;c.beginPath();c.moveTo(hx+1,hy-12);c.lineTo(hx+3,hy-32);c.stroke()}
function mouth(c,x,y,m,wow){
  if(wow&&m<.15){el(c,x,y+3,8,10,"#7A1F2B");return}
  if(m<.12){c.strokeStyle="#9C4A3C";c.lineWidth=3.4;c.lineCap="round";c.beginPath();c.arc(x,y-9,15,.2*Math.PI,.8*Math.PI);c.stroke();return}
  const w=12+7*m,h=4+14*m;c.save();c.beginPath();c.ellipse(x,y+h*.25,w,h,0,0,7);c.clip();c.fillStyle="#7A1F2B";c.fillRect(x-30,y-30,60,60);
  if(m>.35){c.fillStyle="#fff";c.fillRect(x-w,y-h,w*2,h*.62)}el(c,x,y+h*1.15,w*.62,h*.55,"#E2697A");c.restore()}
function tee(c,x,y,w,h,word){rr(c,x-w/2,y,w,h+30,34,TEE);c.strokeStyle=TEE2;c.lineWidth=5;c.lineCap="round";c.beginPath();c.arc(x,y-6,27,.15*Math.PI,.85*Math.PI);c.stroke();
  c.textAlign="center";c.textBaseline="alphabetic";c.fillStyle="#fff";c.font="27px I800";c.fillText("FINANCE",x,y+56);c.fillStyle=G;c.font="41px I900";c.fillText(word,x,y+95)}
export function jake(c,st){const x=146,b=st.bob||0,y=1000+b;
  rr(c,36,1128,19,82,9,SK);arm(c,st.wave,232,1092);rr(c,x-19,1048+b,38,34,10,SK2);tee(c,x,1070,184,136,"BRO");
  el(c,x-79,y+6,10,20,SK2);el(c,x+79,y+6,10,20,SK2);el(c,x,y,76,68,SK);
  c.save();c.beginPath();c.ellipse(x,y-6,80,71,0,Math.PI,0);c.lineTo(x+80,y-8);c.bezierCurveTo(x+58,y-42,x+18,y-32,x,y-40);c.bezierCurveTo(x-24,y-32,x-58,y-40,x-80,y-8);c.closePath();c.fillStyle="#5A3B2A";c.fill();
  c.strokeStyle="#7A5642";c.lineWidth=5;c.lineCap="round";c.beginPath();c.moveTo(x-52,y-46);c.lineTo(x-20,y-59);c.moveTo(x-6,y-60);c.lineTo(x+30,y-56);c.stroke();c.restore();
  c.strokeStyle="#5A3B2A";c.lineWidth=5;c.beginPath();const br=st.wow?-7:0;c.moveTo(x-45,y-15+br);c.lineTo(x-22,y-18+br);c.moveTo(x+22,y-18+br);c.lineTo(x+45,y-15+br);c.stroke();
  for(const s of[-32,32])if(st.blink){c.strokeStyle="#2A1B14";c.lineWidth=4;c.beginPath();c.moveTo(x+s-10,y+6);c.lineTo(x+s+10,y+6);c.stroke()}else{const k=st.wow?1.18:1;el(c,x+s,y+5,9.5*k,12.5*k,"#2A1B14");el(c,x+s+3,y,3.4,4,"#fff")}
  c.globalAlpha=.6;el(c,x-52,y+25,13,8,"#F08C8C");el(c,x+52,y+25,13,8,"#F08C8C");c.globalAlpha=1;mouth(c,x,y+42,st.mouth,st.wow)}
export function bella(c,st){const x=146,b=st.bob||0,y=998+b,H="#5C341F",H2="#7D4C30";
  c.beginPath();c.moveTo(x-76,1112);c.bezierCurveTo(x-88,y+10,x-84,y-76,x,y-78);c.bezierCurveTo(x+84,y-76,x+88,y+10,x+76,1112);c.closePath();c.fillStyle=H;c.fill();
  rr(c,36,1128,19,82,9,SK);arm(c,st.wave,232,1092);rr(c,x-16,1048+b,32,34,10,SK2);tee(c,x,1070,184,136,"GIRL");
  c.fillStyle=H;c.beginPath();c.roundRect(x-78,y+14,24,70,12);c.roundRect(x+54,y+14,24,70,12);c.fill();
  el(c,x,y,62,65,SK);
  c.beginPath();c.moveTo(x-66,y+16);c.bezierCurveTo(x-74,y-68,x-22,y-78,x+4,y-76);c.bezierCurveTo(x+54,y-74,x+70,y-34,x+66,y+16);c.bezierCurveTo(x+58,y-16,x+44,y-30,x+20,y-42);c.bezierCurveTo(x-10,y-26,x-52,y-20,x-66,y+16);c.closePath();c.fillStyle=H;c.fill();
  c.strokeStyle=H2;c.lineWidth=4;c.lineCap="round";c.beginPath();c.moveTo(x-34,y-42);c.quadraticCurveTo(x-10,y-62,x+16,y-64);c.moveTo(x-50,y-24);c.quadraticCurveTo(x-28,y-46,x-6,y-52);c.stroke();
  const br=st.wow?-6:0;c.strokeStyle=H;c.lineWidth=4.5;c.beginPath();c.moveTo(x-40,y-10+br);c.quadraticCurveTo(x-28,y-17+br,x-14,y-11+br);c.moveTo(x+14,y-11+br);c.quadraticCurveTo(x+28,y-17+br,x+40,y-10+br);c.stroke();
  for(const s of[-26,26])if(st.blink){c.strokeStyle="#2A1B14";c.lineWidth=4;c.beginPath();c.arc(x+s,y+2,11,.15*Math.PI,.85*Math.PI);c.stroke()}else{const k=st.wow?1.15:1;el(c,x+s,y+7,14*k,13*k,"#fff");el(c,x+s,y+8,8.5,9.5,"#5A3822");el(c,x+s,y+8,4.5,5,"#1B110B");el(c,x+s+3,y+4,2.8,3,"#fff");
    c.strokeStyle="#2A1B14";c.lineWidth=3.2;c.beginPath();c.arc(x+s,y+8,14*k,1.12*Math.PI,1.9*Math.PI);c.moveTo(x+s+Math.sign(s)*13,y+1);c.lineTo(x+s+Math.sign(s)*18,y-4);c.stroke()}
  c.globalAlpha=.6;el(c,x-41,y+27,11,7,"#F08C8C");el(c,x+41,y+27,11,7,"#F08C8C");c.globalAlpha=1;mouth(c,x,y+40,st.mouth*.92,st.wow)}

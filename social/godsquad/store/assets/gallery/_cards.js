const {chromium}=require('playwright');const fs=require('fs');
const out='/home/user/MA/social/godsquad/store/assets/gallery/';
const raw=fs.readFileSync('desc.txt','utf8').split('===== ').slice(1);
const items=raw.map(b=>{const L=b.split('\n').map(s=>s.trim()).filter(Boolean);const [h,price]=L[0].split(' ');
 const name=L[1].replace(/:$/,'');const tag=L[2].replace(/^[:\s]+/,'');const rest=L.slice(3);
 const note=rest.filter(x=>/Educational|consult|General career|Sample company|General organization/.test(x));
 const bullets=rest.filter(x=>!note.includes(x));return {h,price,name,tag,bullets,note:note.join(' ')}});
const css=`*{margin:0;box-sizing:border-box}body{width:1600px;height:1600px;font-family:Helvetica,Arial,sans-serif;background:#fff;border:28px solid #1d4ed8;padding:110px 110px;display:flex;flex-direction:column;color:#0b1f3a}
.k{font-weight:800;letter-spacing:4px;color:#1d4ed8;font-size:34px}.h{font-size:96px;font-weight:900;line-height:1.02;margin:36px 0 18px}.t{font-size:40px;color:#1d4ed8;margin-bottom:50px}
ul{list-style:none;font-size:46px;line-height:1.3}li{padding:18px 0 18px 58px;position:relative;border-bottom:2px solid #e5e9f2}li:before{content:'';position:absolute;left:0;top:34px;width:24px;height:24px;background:#1d4ed8}
.f{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font-size:30px;color:#5b6b85}.pill{background:#1d4ed8;color:#fff;font-weight:800;padding:14px 30px;font-size:32px}
.big{font-size:150px;font-weight:900}.row{display:flex;justify-content:space-between;font-size:50px;padding:22px 0;border-bottom:2px solid #e5e9f2}`;
const page=(body)=>`<html><head><style>${css}</style></head><body>${body}</body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:1600}});let n=0;
for(const it of items){
 const inside=page(`<div class=k>WHAT'S INSIDE</div><div class=h>${it.name}</div><div class=t>${it.tag}</div><ul>${it.bullets.map(x=>`<li>${x}</li>`).join('')}</ul><div class=f><span>${it.note}</span><span class=pill>DIGITAL DOWNLOAD</span></div>`);
 await p.setContent(inside);await p.screenshot({path:out+it.h+'-inside.png'});n++;
 const how=page(`<div class=k>HOW IT WORKS</div><div class=h>Digital file. Yours to keep.</div><ul><li>Digital product: a file you keep</li><li>${/Excel/.test(it.name+it.bullets.join())?'Opens in Excel; most features work in Google Sheets':'Printable PDF, read on any device'}</li><li>No shipping, nothing to wait for</li></ul><div class=f><span>Blue Chip Financial</span><span class=pill>$${it.price}</span></div>`);
 await p.setContent(how);await p.screenshot({path:out+it.h+'-how.png'});n++;}
const by={};items.forEach(i=>by[i.h]=+i.price);
const parts=[['Stock Pitch Pro Model',by['stock-pitch-template-excel']],['Finance Internship Kit',by['finance-internship-kit-tracker-resume-guide']],['Beginner Investing Playbook',by['beginner-investing-cheat-sheet-pdf']],['Budget + Net Worth System',by['budget-net-worth-tracker-excel']],['Stock Pitch Lite',0]];
const sum=parts.reduce((a,x)=>a+x[1],0);
await p.setContent(page(`<div class=k>BUNDLE MATH (LIVE STORE PRICES)</div><div class=h>Bought one by one</div>${parts.map(([a,v])=>`<div class=row><span>${a}</span><span>$${v.toFixed(2)}</span></div>`).join('')}<div class=row><b>Separately</b><b>$${sum.toFixed(2)}</b></div><div class=row style="color:#1d4ed8"><b>Starter Bundle</b><b>$29.00</b></div><div class=f><span>Plus a START HERE guide with a first-week plan. Educational only.</span><span class=pill>SAVE $${(sum-29).toFixed(2)}</span></div>`));
await p.screenshot({path:out+'finance-student-starter-bundle-all-5-files-math.png'});n++;
console.log(n,'images, separate sum',sum);await b.close();})();

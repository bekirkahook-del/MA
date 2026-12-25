/* Every track has its own look (Bekir, Dec 23, 2026: "every track needs its own decoration style").
   One idea per track, taken from the job itself:
     f  Foundations          blueprint: grid paper, three statement columns on a brick base, square nodes
     ib Investment Banking   deal tombstones and a skyline, navy + gold pinstripe, tombstone nodes, serif
     pe Private Equity       the value-creation stack: debt shrinks, equity grows, stacked-coin nodes
     pm Public Markets       trading screen: candles and a moving average, candle nodes, mono
     rx Restructuring        broken and repaired: cracks filled with gold, chipped nodes
     mc Consulting           whiteboard: issue tree, 2x2 and sticky notes, sticky-note nodes
     b  Behavioral           conversation: speech bubbles, bubble nodes
     t  Technical Questions  chalkboard: formulas in chalk, dashed chalk nodes
     x  Excel Shortcuts      spreadsheet: cells, headers and keycaps, keycap nodes
   Where it shows: the rows on Learn, the track's own page, and the bar on top of every level and lesson (lvChrome in app.js).
   CSS only. Hooks: details.track[data-tr], #trackPage[data-tk], #panel[data-tk]. To restyle a track, edit its entry in K.
     c  = solid fill (white text sits on it)   a / d = accent text in light / dark mode   g = gradient behind the art */
(function(){
"use strict";
const W=(o,s)=>`<g fill="none" stroke="#fff" stroke-opacity="${o}">${s}</g>`;
const rnd=(seed=>()=>(seed=(seed*16807)%2147483647)/2147483647);
const T=(x,y,s,o)=>{o=o||{};return `<text x="${x}" y="${y}" font-family="${o.f||"ui-monospace,Menlo,Consolas,monospace"}" font-size="${o.z||12}" font-weight="${o.w||600}" fill="${o.c||"#fff"}" fill-opacity="${o.o==null?.7:o.o}" text-anchor="${o.a||"start"}"${o.r?` transform="rotate(${o.r} ${x} ${y})"`:""}>${s}</text>`};

/* ---------- the art, one drawing per track, 560 x 240, main subject kept to the right ---------- */
const ART={
f(){
  const col=(x,l)=>`<rect x="${x}" y="78" width="52" height="92"/><path d="M${x-6} 78h64M${x-6} 170h64M${x+17} 84v80M${x+35} 84v80"/>`+T(x+26,188,l,{a:"middle",z:9,o:.75});
  let br="";for(let r=0;r<2;r++)for(let k=0;k<9;k++){const x=262+k*30-(r?15:0);br+=`<rect x="${Math.max(256,x)}" y="${196+r*14}" width="${x<256?30-(256-x):30}" height="14"/>`}
  return W(.55,`<g stroke-width="1.6">${col(290,"INCOME")}${col(372,"BALANCE")}${col(454,"CASH")}<path d="M272 72 398 30 524 72Z"/>${br}</g>`)+
    W(.4,`<g stroke-width="1" stroke-dasharray="4 4"><path d="M398 14v216M244 72h-34M244 224h-34M218 72v152"/></g><path d="M218 72l-4 8M218 72l4 8M218 224l-4-8M218 224l4-8"/><circle cx="398" cy="54" r="6"/>`)+T(204,152,"BASE",{z:9,r:-90,o:.6})},
ib(){
  const R=rnd(41);let b="",w="";[[196,120,34],[234,84,42],[280,132,30],[314,60,44],[362,100,36],[402,38,48],[454,88,40],[498,118,34],[536,70,30]].forEach(([x,y,wd])=>{b+=`<rect x="${x}" y="${y}" width="${wd}" height="${240-y}" fill="#fff" fill-opacity=".09"/>`;
    for(let yy=y+10;yy<226;yy+=13)for(let xx=x+6;xx<x+wd-6;xx+=9)if(R()>.52)w+=`<rect x="${xx}" y="${yy}" width="4" height="6" fill="#E8C36A" fill-opacity="${(.25+R()*.55).toFixed(2)}"/>`});
  const tomb=(x,y,s,t,v)=>`<g transform="translate(${x} ${y}) scale(${s})"><path d="M0 96V26Q0 0 34 0T68 26V96Z" fill="#0C1738" fill-opacity=".94" stroke="#E8C36A" stroke-width="1.8"/><path d="M5 91V28Q5 5 34 5T63 28V91Z" fill="none" stroke="#E8C36A" stroke-opacity=".45"/>`+T(34,33,t,{a:"middle",z:8.5,f:"Georgia,serif",c:"#E8C36A",o:1})+T(34,53,v,{a:"middle",z:15,f:"Georgia,serif",o:1})+`<path d="M18 65h32M22 73h24M26 81h16" stroke="#fff" stroke-opacity=".45"/></g>`;
  return `<path d="M402 38l24-26 24 26M426 12V0" fill="none" stroke="#fff" stroke-opacity=".2"/>`+b+w+tomb(286,128,1.06,"M&amp;A","$2.4B")+tomb(372,112,1.22,"IPO","$900M")+tomb(470,134,1,"DEBT","$1.1B")},
pe(){
  const lay=(x,y,h,f,o,l)=>`<rect x="${x}" y="${y}" width="86" height="${h}" rx="3" fill="${f}" fill-opacity="${o}" stroke="#fff" stroke-opacity=".5"/>`+T(x+43,y+h/2+4,l,{a:"middle",z:11,o:.95});
  return W(.25,`<path d="M216 206h330" stroke-width="1.5"/>`)+
    lay(262,84,56,"#fff",.16,"Senior")+lay(262,140,30,"#fff",.26,"Mezz")+lay(262,170,36,"#7BE3B5",.62,"Equity")+
    lay(430,40,24,"#fff",.16,"Senior")+lay(430,64,142,"#7BE3B5",.62,"Equity")+
    `<path d="M354 150C386 146 394 104 422 92" fill="none" stroke="#F3D27A" stroke-width="3" stroke-linecap="round"/><path d="M410 88l14 3-7 13" fill="none" stroke="#F3D27A" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`+
    T(389,88,"5 yrs",{a:"middle",z:11,c:"#F3D27A",o:1})+T(305,226,"ENTRY",{a:"middle",z:10})+T(473,226,"EXIT",{a:"middle",z:10})},
pm(){
  const R=rnd(97);let c="",y=158,ma="",up=0;const P=[];
  for(let k=0;k<21;k++){const o=y,d=(R()-.4)*40;y=Math.max(46,Math.min(192,y-d));const hi=Math.min(o,y)-4-R()*12,lo=Math.max(o,y)+4+R()*12,g=y<=o,x=204+k*17,f=g?"#4FE0A2":"#FF7A90";P.push([x+4.5,(o+y)/2]);if(g)up++;
    c+=`<path d="M${x+4.5} ${hi.toFixed(1)}V${lo.toFixed(1)}" stroke="${f}" stroke-opacity=".85"/><rect x="${x}" y="${Math.min(o,y).toFixed(1)}" width="9" height="${Math.max(3,Math.abs(o-y)).toFixed(1)}" fill="${f}" fill-opacity=".85"/>`}
  for(let k=2;k<P.length;k++){const a=P.slice(Math.max(0,k-4),k+1),m=a.reduce((s,p)=>s+p[1],0)/a.length;ma+=(ma?"L":"M")+P[k][0]+" "+m.toFixed(1)}
  let v="";for(let k=0;k<21;k++)v+=`<rect x="${204+k*17}" y="${(228-6-R()*16).toFixed(1)}" width="9" height="24" fill="#fff" fill-opacity=".14"/>`;
  return W(.14,`<path d="M190 40h366M190 86h366M190 132h366M190 178h366" stroke-dasharray="2 5"/>`)+v+c+`<path d="${ma}" fill="none" stroke="#FFD36B" stroke-width="2.2" stroke-linejoin="round"/>`},
rx(){
  const gold=(d,w)=>`<path d="${d}" stroke="#7A1427" stroke-opacity=".55" stroke-width="${w+5}"/><path d="${d}" stroke="#F0BE62" stroke-width="${w}"/><path d="${d}" stroke="#FFE9B8" stroke-width="${w*.35}"/>`;
  return `<g fill="#fff"><path d="M320 0l40 70-52 58 46 112H560V0Z" fill-opacity=".07"/><path d="M360 70l96-26 44 72-70 40-122-28Z" fill-opacity=".07"/><path d="M430 156l70-40 60 30v94H410Z" fill-opacity=".08"/></g>`+
    `<g fill="none" stroke-linejoin="round" stroke-linecap="round">${gold("M320 0 360 70 308 128 354 240",4.2)}${gold("M360 70 456 44 500 116 560 96",3.4)}${gold("M308 128 430 156 500 116",3.4)}${gold("M430 156 410 240",3)}${gold("M456 44 470 0",2.6)}${gold("M500 116 534 178 560 186",2.4)}${gold("M308 128 236 112 204 60",2.4)}${gold("M236 112 196 150",1.8)}</g>`},
mc(){
  const bx=(x,y,w,l)=>`<rect x="${x}" y="${y}" width="${w}" height="26" rx="5" fill="#fff" fill-opacity=".14" stroke="#fff" stroke-opacity=".75" stroke-width="1.5"/>`+T(x+w/2,y+17,l,{a:"middle",z:11,o:.95});
  const st=(x,y,r,f,l)=>`<g transform="rotate(${r} ${x+27} ${y+27})"><path d="M${x} ${y}h54v42l-12 12h-42Z" fill="${f}"/><path d="M${x+54} ${y+42}h-12v12Z" fill="#000" fill-opacity=".18"/>${T(x+25,y+32,l,{a:"middle",z:12,c:"#17323A",o:.9,w:700})}</g>`;
  return W(.6,`<path d="M278 120h22M300 58v124M300 58h20M300 120h20M300 182h20M396 58h14M410 40v36M410 40h12M410 76h12" stroke-width="1.6"/>`)+
    bx(198,107,80,"Profit?")+bx(320,45,76,"Revenue")+bx(320,107,76,"Costs")+bx(320,169,76,"Market")+bx(422,27,60,"Price")+bx(422,63,60,"Volume")+
    W(.6,`<path d="M430 118h96v96h-96zM478 118v96M430 166h96" stroke-width="1.5"/>`)+`<circle cx="506" cy="138" r="7" fill="#FFD84D"/><circle cx="452" cy="146" r="4.5" fill="#fff" fill-opacity=".7"/><circle cx="460" cy="192" r="4.5" fill="#fff" fill-opacity=".7"/>`+st(500,20,8,"#FFD84D","80/20")},
b(){
  const bub=(x,y,w,h,f,o,t)=>{const r=16,l=t?`M${x+r} ${y+h}l-10 16 28-16`:`M${x+w-r-18} ${y+h}l28 16-10-16`;return `<g fill="${f}" fill-opacity="${o}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}"/><path d="${l}Z"/></g>`};
  const ln=(x,y,w,c)=>`<path d="M${x} ${y}h${w}" stroke="${c||"#fff"}" stroke-opacity=".75" stroke-width="5" stroke-linecap="round"/>`;
  const L=["S","T","A","R"].map((c,k)=>`<circle cx="${350+k*44}" cy="160" r="16" fill="#fff" fill-opacity=".95"/>`+T(350+k*44,166,c,{a:"middle",z:17,w:800,c:"#B53C0B",o:1,f:"Archivo,Arial,sans-serif"})).join("");
  return bub(228,34,150,54,"#fff",.2,1)+ln(248,54,96)+ln(248,69,62)+bub(400,22,128,72,"#FFE2C9",.95,0)+T(464,72,"&#8220;Why us?&#8221;",{a:"middle",z:17,w:700,c:"#8A2E08",o:1,f:"Archivo,Arial,sans-serif"})+bub(322,130,184,60,"#fff",.24,1)+L+`<g fill="#fff" fill-opacity=".85"><circle cx="248" cy="158" r="5"/><circle cx="264" cy="158" r="5" fill-opacity=".6"/><circle cx="280" cy="158" r="5" fill-opacity=".35"/></g>`+bub(228,136,72,42,"#fff",.16,0)},
t(){
  const f="Chalkduster,'Segoe Print','Bradley Hand',cursive",C=(x,y,s,z,r,c,o)=>T(x,y,s,{f,z,r,c:c||"#fff",o:o||.82,w:400});
  return C(214,62,"EV = Equity + Debt &#8722; Cash",19,-2,"#FFE58A",.95)+C(330,112,"FCF",19,1)+W(.8,`<path d="M320 121c26-2 50 1 76-1" stroke-width="2" stroke-linecap="round"/>`)+C(318,144,"r &#8722; g",19,-1)+C(268,128,"TV =",19,0)+
    C(424,176,"&#916;NWC",17,-6,"#9BE0D0")+W(.55,`<path d="M430 128v-46M430 128h104M432 126c22-2 32-34 52-38s30 4 46-2" stroke-width="2.2" stroke-linecap="round"/>`)+C(232,196,"D&amp;A &#8593;  &#8594;  NI &#8595;  &#8594;  Cash &#8593;",16,1)+
    W(.5,`<path d="M222 208c70-3 150 4 226-1" stroke-width="2" stroke-linecap="round" stroke-dasharray="1 7"/><circle cx="514" cy="196" r="17" stroke-width="2" stroke-dasharray="3 4"/>`)+C(514,203,"?",20,0,"#FFE58A",1).replace('text-anchor="start"','text-anchor="middle"')},
x(){
  let g="";for(let k=0;k<6;k++)g+=`<path d="M${238+k*62} 30v210"/>`;for(let k=0;k<8;k++)g+=`<path d="M206 ${30+k*28}h354"/>`;
  let h=`<rect x="206" y="6" width="354" height="24" fill="#fff" fill-opacity=".16"/><rect x="206" y="30" width="32" height="210" fill="#fff" fill-opacity=".1"/>`;["A","B","C","D","E","F"].forEach((c,k)=>h+=T(269+k*62,22,c,{a:"middle",z:11}));for(let k=1;k<8;k++)h+=T(222,48+(k-1)*28,k,{a:"middle",z:10});
  const num=[["B",0,"1,240"],["B",1,"1,310"],["B",2,"1,455"],["B",3,"1,602"]].map(r=>T(355,48+r[1]*28,r[2],{a:"end",z:11,o:.85})).join("");
  const key=(x,y,w,l)=>`<rect x="${x}" y="${y+4}" width="${w}" height="32" rx="7" fill="#0B3A20" fill-opacity=".55"/><rect x="${x}" y="${y}" width="${w}" height="32" rx="7" fill="#fff" fill-opacity=".96"/>`+T(x+w/2,y+21,l,{a:"middle",z:12,c:"#14532D",o:1,w:700});
  return h+W(.22,g)+num+`<rect x="300" y="30" width="62" height="112" fill="#fff" fill-opacity=".16" stroke="#fff" stroke-width="2.4"/><rect x="358" y="138" width="8" height="8" fill="#fff"/>`+key(384,156,54,"Ctrl")+T(446,177,"+",{z:14,a:"middle",o:1})+key(455,156,54,"Shift")+T(517,177,"+",{z:14,a:"middle",o:1})+key(525,156,32,"&#8595;")}
};
/* small glyphs for the row tile, 24 x 24 */
const IC={
f:'<path d="M4 20h16M6 20V9M12 20V9M18 20V9M3 9l9-5 9 5z"/>',
ib:'<path d="M5 21V9.5C5 5.5 8 3 12 3s7 2.500 7 6.500V21zM9 11h6M9 14.500h6M10.500 18h3"/>',
pe:'<path d="M12 3 3.500 7.500 12 12l8.500-4.500zM3.500 12 12 16.500 20.500 12M3.500 16.500 12 21l8.500-4.500"/>',
pm:'<path d="M6 4v3M6 15v4M4 7h4v8H4zM12 2v4M12 12v4M10 6h4v6h-4zM18 8v3M18 18v3M16 11h4v7h-4z"/>',
rx:'<path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM13.500 3.200 10 9l4 3.500-4 3 1.500 5.300"/>',
mc:'<path d="M3 9.500h5v5H3zM16 3h5v5h-5zM16 9.500h5v5h-5zM16 16h5v5h-5zM8 12h8M12 5.500v13M12 5.500h4M12 18.500h4"/>',
b:'<path d="M4 4h12a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2H9l-4 3.500V13H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM21 10.500V16a2 2 0 0 1-2 2v3l-3.500-3H12"/>',
t:'<path d="M17 4H7l5.500 8L7 20h10"/>',
x:'<path d="M3 4h18v16H3zM3 9.300h18M3 14.600h18M9 4v16M15 4v16"/>'};
/* repeating texture, tiled across rows and bars: [tile width, tile height, drawing]. "S" becomes the stroke colour. */
const TX={
f:[24,24,'<path d="M24 0H0v24" stroke="S" stroke-width="1"/><path d="M12 0v24M0 12h24" stroke="S" stroke-width=".4"/>'],
ib:[9,9,'<path d="M.5 0v9" stroke="S" stroke-width="1"/>'],
pe:[60,16,'<path d="M0 8c15-7 45 7 60 0" stroke="S" stroke-width="1.200"/>'],
pm:[22,30,'<path d="M6 3v20M17 8v20" stroke="S" stroke-width="1"/><path d="M4 8h4v9H4zM15 13h4v10h-4z" fill="S"/>'],
rx:[90,64,'<path d="M0 20 22 32 34 10 60 24 90 20M34 10 40 0M60 24 52 48 66 64M22 32 14 64M52 48 14 50M40 64 40 64" stroke="S" stroke-width="1.200" stroke-linejoin="round"/>'],
mc:[18,18,'<circle cx="9" cy="9" r="1.500" fill="S"/>'],
b:[58,42,'<path d="M8 6h22a6 6 0 0 1 6 6v4a6 6 0 0 1-6 6H16l-6 6v-6H8a6 6 0 0 1-6-6v-4a6 6 0 0 1 6-6z" fill="S"/><circle cx="46" cy="30" r="2.500" fill="S"/><circle cx="53" cy="30" r="2.500" fill="S"/>'],
t:[92,40,'<g fill="S" font-family="Chalkduster,\'Segoe Print\',\'Bradley Hand\',cursive" font-size="13"><text x="2" y="15">&#931; &#247; %</text><text x="48" y="35">r &#8722; g</text></g>'],
x:[46,20,'<path d="M46 0H0v20" stroke="S" stroke-width="1"/>']};

const K={
f:{c:"#2448D8",a:"#2448D8",d:"#9DB0FF",g:"#1E40C8,#0E2277",r:"10px"},
ib:{c:"#14234F",a:"#8A6414",d:"#E3C06C",g:"#1B2E66,#0A1330",r:"50% 50% 6px 6px/42% 42% 6px 6px",h:'"Source Serif 4",Georgia,serif'},
pe:{c:"#0B6B4F",a:"#0B6B4F",d:"#62D6AC",g:"#0E7C5C,#053B2B",r:"50%"},
pm:{c:"#5B3BD6",a:"#5B3BD6",d:"#B9A8FF",g:"#2A1C66,#0D0A24",r:"5px",h:'"IBM Plex Mono",ui-monospace,monospace'},
rx:{c:"#A3283F",a:"#A3283F",d:"#F7A0AE",g:"#A3283F,#4A0D1B",r:"6px 24px 8px 20px/18px 8px 22px 6px"},
mc:{c:"#0B7A85",a:"#0B7A85",d:"#62D0DA",g:"#0D8C98,#06444C",r:"3px 3px 14px 3px"},
b:{c:"#C2410C",a:"#B53C0B",d:"#FFA87C",g:"#E2621F,#97310A",r:"50% 50% 50% 8px"},
t:{c:"#33463F",a:"#3E6156",d:"#F1D98A",g:"#33463F,#18231F",r:"50%"},
x:{c:"#1D6F42",a:"#1D6F42",d:"#74D69B",g:"#1F7A48,#0F4527",r:"9px",h:'"IBM Plex Mono",ui-monospace,monospace'}};

const uri=(w,h,body,extra)=>`url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"${extra||""}>${body}</svg>`).replace(/'/g,"%27").replace(/\(/g,"%28").replace(/\)/g,"%29")}")`;
const tex=(id,col)=>{const t=TX[id];return uri(t[0],t[1],t[2].replace(/S(?=")/g,col),' fill="none"')};
const at=(id,s)=>`body details.track[data-tr="${id}"]${s},#trackPage[data-tk="${id}"]${s},#panel[data-tk="${id}"]${s}`;
const row=id=>`body details.track[data-tr="${id}"]`,page=id=>`#trackPage[data-tk="${id}"]`,pan=id=>`#panel[data-tk="${id}"]`;
const DARK=(sel,css)=>`@media (prefers-color-scheme:dark){${sel.split(",").map(x=>`:root:not([data-theme="light"]) ${x}`).join(",")}{${css}}}${sel.split(",").map(x=>`:root[data-theme="dark"] ${x}`).join(",")}{${css}}`;

let css="";
Object.keys(K).forEach(id=>{const k=K[id];
  css+=`${at(id,"")}{--tkc:${k.c};--tka:${k.a};--tc:${k.a};--tkg:linear-gradient(120deg,${k.g});--tkr:${k.r};--tkart:${uri(560,240,ART[id]())};--tktx:${tex(id,"#ffffff")};--tktxd:${tex(id,"rgba(255,255,255,.1)")};--tkrow:${tex(id,k.c)};--tkic:${uri(24,24,IC[id],' fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"')};--tkh:${k.h||"inherit"}}`;
  css+=DARK(at(id,""),`--tka:${k.d};--tc:${k.d};--tkrow:${tex(id,k.d)}`)});

css+=`
/* ---------- rows on Learn ---------- */
#tracks.tracks{gap:14px}
body details.track{position:relative;border:1px solid var(--rule);border-radius:14px;padding:0;overflow:hidden;background:var(--sheet);isolation:isolate}
body details.track::before{content:"";position:absolute;z-index:-1;top:0;right:0;height:88px;width:min(70%,560px);background:var(--tkrow);opacity:.2;-webkit-mask-image:linear-gradient(90deg,transparent,#000 75%);mask-image:linear-gradient(90deg,transparent,#000 75%);pointer-events:none}
body details.track>summary{padding:16px 18px;min-height:88px;box-sizing:border-box;transition:background .15s}
body details.track>summary:hover{background:color-mix(in srgb,var(--tka) 6%,transparent)}
body details.track>summary:focus-visible{outline-color:var(--tka);border-radius:14px}
body details.track .tr-name{display:grid;grid-template-columns:52px minmax(0,1fr);column-gap:15px;align-items:center;font-family:var(--tkh);font-size:18px;line-height:1.2}
body details.track .tr-name::before{content:"";grid-row:1/3;width:52px;height:52px;margin:0;border-radius:var(--tkr);background:var(--tkic) center/25px no-repeat,var(--tkg);box-sizing:border-box}
body details.track .tr-name small{grid-column:2;font-family:var(--body);font-size:13px;margin-top:3px;align-self:start}
body details.track .tr-name:has(small){grid-template-rows:auto auto}
body details.track.locked .tr-name::before{filter:saturate(.35);opacity:.62}
body details.track .pill,body details.track .tr-dots{position:relative}
body details.track .pill.go,body details.track .pill.win{color:var(--tka)}
body details.track .tr-dots i{border-radius:2px}body details.track .tr-dots i.on{background:var(--tka)}
body details.track .track-body{padding:0 18px 20px}
body details.track .track-body::before{content:"";display:block;height:132px;margin:2px 0 16px;border-radius:10px;background:var(--tkart) right 14px center/auto 126px no-repeat,var(--tktxd),var(--tkg)}
body details.track.locked .track-body::before{filter:saturate(.55)}
body details.track .tr-page{display:inline-flex;align-items:center;min-height:44px;margin:12px 0 14px;padding:0 18px;border:0;border-radius:8px;background:var(--tkc);color:#fff;font:600 14px/1.2 var(--body);cursor:pointer;transition:filter .15s}
body details.track .tr-page:hover{filter:brightness(1.12)}body details.track .tr-page:focus-visible{outline:2px solid var(--tka);outline-offset:2px}
body details.track .step .node{border-radius:var(--tkr)}
body details.track .step.open .node{border-color:var(--tka);color:var(--tka)}
body details.track .step.open .node:hover,body details.track .step.cleared .node{background:var(--tkc);border-color:var(--tkc);color:#fff}
body details.track .step.cleared:not(:last-child)::after{background:var(--tka)}
body details.track .step .stars{color:var(--tka)}

/* ---------- the track's own page ---------- */
#trackPage .tp-back{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:8px 14px 8px 10px;margin:0 0 10px -10px;border-radius:8px;color:var(--ink)}
#trackPage .tp-back:hover{background:var(--paper)}#trackPage .tp-back:focus-visible{outline:2px solid var(--tka);outline-offset:0}
#trackPage[data-tk] .tp-hero{position:relative;isolation:isolate;overflow:hidden;min-height:262px;padding:30px 32px;background:var(--tkg);box-shadow:0 14px 34px color-mix(in srgb,var(--tkc) 28%,transparent)}
#trackPage[data-tk] .tp-hero::before{content:"";position:absolute;inset:0;z-index:-2;background:var(--tktx);opacity:.1}
#trackPage[data-tk] .tp-hero::after{content:"";position:absolute;inset:0;z-index:-1;background:var(--tkart) right 200px center/auto 232px no-repeat;opacity:.92;-webkit-mask-image:linear-gradient(90deg,transparent 34%,#000 62%);mask-image:linear-gradient(90deg,transparent 34%,#000 62%)}
#trackPage[data-tk] .tp-hero-t{max-width:min(430px,100%)}
#trackPage[data-tk] .tp-hero h2{font-family:var(--tkh,var(--display));letter-spacing:-.01em}
#trackPage[data-tk] .tp-hero p{max-width:400px;opacity:.94}
#trackPage[data-tk] .tp-go-big{color:var(--tkc)}
#trackPage[data-tk] .tp-go:not(.tp-go-big){background:var(--tkc)}
#trackPage[data-tk] .tp-ring>div{background:color-mix(in srgb,var(--tkc) 60%,#080c18)}
#trackPage[data-tk] .tp-stats b{color:var(--tka)}
#trackPage[data-tk] .vstep .node{border-radius:var(--tkr)}
#trackPage[data-tk] .vstep.open .node{border-color:var(--tka);color:var(--tka);box-shadow:0 0 0 6px color-mix(in srgb,var(--tka) 16%,transparent)}
#trackPage[data-tk] .vstep.cleared .node{background:var(--tkc);border-color:var(--tkc);color:#fff}
#trackPage[data-tk] .vstep.open .vcard{border-color:var(--tka)}
#trackPage[data-tk] .vline::after{background:var(--tka)}
#trackPage[data-tk] .vmile.done{color:var(--tka)}#trackPage[data-tk] .vmile.done i::before{background:var(--tkc);border-color:var(--tkc)}
#trackPage[data-tk] .vcard{position:relative;overflow:hidden;isolation:isolate}
#trackPage[data-tk] .vcard::before{content:"";position:absolute;z-index:-1;inset:0 0 0 52%;background:var(--tkrow);opacity:.13;-webkit-mask-image:linear-gradient(90deg,transparent,#000);mask-image:linear-gradient(90deg,transparent,#000)}
#trackPage[data-tk] .vstep.locked .vcard::before{opacity:.06}

/* ---------- the bar on every level and lesson ---------- */
#panel[data-tk]{--pp:26px;--cobalt:var(--tka);--cobalt-soft:color-mix(in srgb,var(--tka) 14%,var(--sheet));padding:0 var(--pp) var(--pp)}
#panel[data-tk].vl-panel{--pp:30px;padding:0 var(--pp) var(--pp)}
.lv-bar{position:sticky;top:0;z-index:4;display:flex;align-items:center;justify-content:space-between;gap:12px;height:62px;box-sizing:border-box;margin:0 calc(var(--pp)*-1) 20px;padding:0 12px 0 14px;border-radius:5px 5px 0 0;overflow:hidden;isolation:isolate;background:var(--tkg);color:#fff}
.lv-bar::before{content:"";position:absolute;inset:0;z-index:-1;background:var(--tktx);opacity:.13}
.lv-bar::after{content:"";position:absolute;inset:0;z-index:-1;background:var(--tkart) right 58px center/auto 150px no-repeat;opacity:.75;-webkit-mask-image:linear-gradient(90deg,transparent 40%,#000 74%);mask-image:linear-gradient(90deg,transparent 40%,#000 74%)}
.lv-back{display:inline-flex;align-items:center;gap:8px;min-height:44px;max-width:calc(100% - 60px);padding:0 16px 0 12px;border:1px solid rgba(255,255,255,.34);border-radius:8px;background:rgba(8,12,24,.34);color:#fff;font:600 14px/1.2 var(--body,inherit);cursor:pointer;transition:background .15s}
.lv-back span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.lv-back svg{flex:none}
.lv-back:hover{background:rgba(8,12,24,.6)}
.lv-back:focus-visible,.lv-bar .close:focus-visible{outline:2px solid #fff;outline-offset:2px}
#panel .lv-bar .close{position:static;flex:none;width:44px;height:44px;background:rgba(8,12,24,.34);color:#fff;font-size:20px}
#panel .lv-bar .close:hover{background:rgba(8,12,24,.6)}
#panel[data-tk] h2{margin-right:0}
#panel[data-tk] .q-meta{padding-right:0}
#panel[data-tk] h2,#panel[data-tk] .big-num{font-family:var(--tkh,var(--body))}
#panel[data-tk] .btn{background:var(--tkc);color:#fff}
#panel[data-tk] .opt .k{border-radius:var(--tkr)}
#panel[data-tk] .big-stars .st:not(.off){color:var(--tka)}
#panel[data-tk] .example{border-left:3px solid var(--tka)}

/* ---------- node details that make each shape read ---------- */
${["ib"].map(id=>`${row(id)} .step .node,${page(id)} .vstep .node{padding-top:3px}${page(id)} .vstep.cleared .node,${row(id)} .step.cleared .node{box-shadow:inset 0 0 0 2px #14234F,inset 0 0 0 3px #E8C36A;color:#F3D88F}${page(id)} .tp-hero small{color:#E8C36A;opacity:1}${page(id)} .tp-ring{background:conic-gradient(#E8C36A calc(var(--p)*1%),rgba(255,255,255,.2) 0)}`).join("")}
${page("pe")} .vstep .node,${row("pe")} .step .node{box-shadow:0 3px 0 -1px var(--sheet),0 4px 0 0 color-mix(in srgb,var(--tka) 55%,var(--rule)),0 7px 0 -1px var(--sheet),0 8px 0 0 color-mix(in srgb,var(--tka) 35%,var(--rule))}
${page("pm")} .vstep .node{width:40px;height:52px;margin:0 8px;font-family:var(--mono)}${page("pm")} .vstep .node::before,${row("pm")} .step .node::before{content:"";position:absolute;left:50%;top:-9px;bottom:-9px;width:3px;margin-left:-1.5px;z-index:-1;background:linear-gradient(currentColor 0 9px,transparent 9px calc(100% - 9px),currentColor calc(100% - 9px))}
${page("pm")} .vstep.cleared .node,${row("pm")} .step.cleared .node{background:#12805A;border-color:#12805A}${page("pm")} .vstep.cleared .node::before,${row("pm")} .step.cleared .node::before{background:linear-gradient(#12805A 0 9px,transparent 9px calc(100% - 9px),#12805A calc(100% - 9px))}
${row("pm")} .step .node{width:28px;position:relative}${row("pm")} .step .nm{margin-top:14px}
${page("rx")} .vstep.cleared .node,${row("rx")} .step.cleared .node{border-color:#E9B658;background:linear-gradient(118deg,#A3283F 46%,#F0BE62 47% 53%,#8A1E33 54%)}
${page("rx")} .vline::after,${row("rx")} .step.cleared:not(:last-child)::after{background:#E0A93F}
${page("mc")} .vstep .node,${row("mc")} .step .node{background-image:linear-gradient(135deg,transparent calc(100% - 9px),color-mix(in srgb,var(--tka) 34%,transparent) 0)}
${page("mc")} .vstep.open .node,${row("mc")} .step.open .node{background-color:#FFE27A;color:#17323A;border-color:#D9A800}
${page("mc")} .vstep:nth-of-type(odd) .node{transform:rotate(-3deg)}${page("mc")} .vstep:nth-of-type(even) .node{transform:rotate(2deg)}
${row("t")} .step .node{border-style:dashed}${row("t")} .step:not(:last-child)::after{background:none;border-top:2px dotted color-mix(in srgb,var(--tka) 55%,var(--rule));height:0}
${row("x")} .step .node{border-bottom-width:4px}${row("x")} .step.cleared .node{border-bottom-color:#0B3A20}
${row("b")} .step .node{border-width:2px}${row("b")}::before{opacity:.12}
${row("f")} .step:not(:last-child)::after{background:repeating-linear-gradient(90deg,color-mix(in srgb,var(--tka) 60%,var(--rule)) 0 6px,transparent 6px 10px)}
${page("rx")} .tp-hero::after{background-position:right 0 center;background-size:auto 124%}
${page("mc")} .tp-hero::after{background-size:auto 200px;-webkit-mask-image:none;mask-image:none}
${page("ib")} .vline::before{background:linear-gradient(90deg,#C99A34 1px,transparent 1px 2px,#C99A34 2px)}

/* ---------- phones ---------- */
@media(max-width:860px){#trackPage[data-tk] .tp-hero::after{background-position:right -40px center;opacity:.32;-webkit-mask-image:linear-gradient(90deg,transparent 30%,#000 70%);mask-image:linear-gradient(90deg,transparent 30%,#000 70%)}}
@media(max-width:640px){
  #panel[data-tk],#panel[data-tk].vl-panel{--pp:18px}
  .lv-bar{height:58px;margin-bottom:16px;padding:0 8px}.lv-bar::after{background-size:auto 120px;opacity:.5}
  body details.track>summary{padding:14px;gap:10px;min-height:80px}
  body details.track .tr-name{grid-template-columns:44px minmax(0,1fr);column-gap:12px;font-size:16.5px}
  body details.track .tr-name::before{width:44px;height:44px;background-size:21px,auto}
  body details.track .tr-dots{display:none}
  body details.track .track-body{padding:0 14px 16px}
  body details.track .track-body::before{height:104px;background-size:auto 100px,auto,auto;background-position:right 0 center,0 0,0 0}
  #trackPage[data-tk] .tp-hero{padding:22px 20px;min-height:0}
}
@media print{.lv-bar{display:none}}
/* Dec 25: on short screens (in-app browsers) the lesson panel scrolls and its text showed through the overlay's 24px top padding above the sticky bar; pin the bar to the overlay's top edge instead */
#overlay .lv-bar{top:calc(-24px - env(safe-area-inset-top,0px))}
`;
const st=document.createElement("style");st.id="trackstyle";st.textContent=css;document.head.appendChild(st);
window.MATrackLook={K,ART};
})();

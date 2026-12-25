/* Turns written finance text into words the voice reads correctly: "$4.80" -> "four eighty", "3.0x" -> "three x",
   "WACC" -> "whack", "Ctrl + D" -> "control D". Write {shown|spoken} in a script to override it for one spot. */
const ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(" "),TENS="  twenty thirty forty fifty sixty seventy eighty ninety".split(" ");
export function words(n){n=+n;if(n<20)return ONES[n];if(n<100)return TENS[n/10|0]+(n%10?" "+ONES[n%10]:"");if(n<1000)return ONES[n/100|0]+" hundred"+(n%100?" "+words(n%100):"");
  for(const[v,w]of[[1e9,"billion"],[1e6,"million"],[1e3,"thousand"]])if(n>=v)return words(Math.floor(n/v))+" "+w+(n%v?" "+words(n%v):"")}
const num=s=>{const[a,b]=s.replace(/,/g,"").split("."),d=(b||"").replace(/0+$/,"");return words(a)+(d?" point "+[...d].map(x=>ONES[x]).join(" "):"")};
const UNIT={M:" million",B:" billion",K:" thousand"};
const money=(m,neg,v,u)=>{let r;const c=/^([\d,]+)\.(\d\d)$/.exec(v);if(u)r=num(v)+(UNIT[u]||u)+" dollars";else if(c&&+c[2]){const d=+c[1].replace(/,/g,"");r=d?words(d)+" "+(+c[2]<10?"oh "+words(c[2]):words(c[2])):words(c[2])+" cents"}else r=num(v)+(+v===1?" dollar":" dollars");return(neg?"minus ":"")+r};
const TERMS=[[/EV\/EBITDA/g,"E V to ee-bit-dah"],[/EV\/Revenue/gi,"E V to revenue"],[/EV\/EBIT\b/g,"E V to ee-bit"],[/P\/E\b/g,"P E"],[/P\/B\b/g,"P B"],[/D&A/g,"D and A"],[/\bEBITDA\b/g,"ee-bit-dah"],[/\bEBIT\b/g,"ee-bit"],[/\bWACC\b/g,"whack"],[/\bCAGR\b/g,"kaygur"],[/\bCAPM\b/g,"cap-em"],[/\bMOIC\b/g,"mowick"],[/\bCOGS\b/g,"cogs"],[/\bCAC\b/g,"cack"],[/\bresume\b/gi,"résumé"],[/\b[Cc]apex\b/g,"cap-ex"],
  [/\bXLOOKUP\b/g,"X lookup"],[/\bVLOOKUP\b/g,"V lookup"],[/\bINDEX\b/g,"index"],[/\bMATCH\b/g,"match"],[/\bSTAR\b/g,"star"],[/\bSUM\b/g,"sum"],[/\bOK\b/g,"okay"],[/\bU\.S\./g,"U S"],[/\bPivotTable/g,"pivot table"],[/\bAutoSum\b/g,"auto sum"],[/\b(Ctrl|Shift|Alt) \+ /g,"$1 "],[/\bCtrl\b/g,"control"],[/\bvs\.?(?= )/g,"versus"]];
function norm(s){for(const[a,b]of TERMS)s=s.replace(a,b);
  return s.replace(/([−-])?\$(\d+(?:,\d{3})*(?:\.\d+)?)(M|B|K| million| billion| thousand)?(?![\d])/g,money).replace(/([−-])?(\d[\d,]*(?:\.\d+)?)%/g,(m,n,v)=>(n?"minus ":"")+num(v)+" percent").replace(/(\d+(?:\.\d+)?)x\b/g,(m,v)=>num(v)+" x").replace(/\bF(\d{1,2})\b/g,(m,v)=>"F "+words(v))
    .replace(/\b(20[0-3]\d)\b/g,(m,y)=>"twenty "+(+y.slice(2)<10?"oh ":"")+words(y.slice(2))).replace(/(\d[\d,]*(?:\.\d+)?)(M|B)\b/g,(m,v,u)=>num(v)+UNIT[u]).replace(/\d[\d,]*\d(?:\.\d+)?|\d(?:\.\d+)?/g,m=>num(m))
    .replace(/ ?÷ ?/g," divided by ").replace(/ ?× ?/g," times ").replace(/ − /g," minus ").replace(/−/g,"minus ").replace(/ \+ /g," plus ").replace(/ ?= ?/g," equals ").replace(/ & /g," and ")
    .replace(/\b([A-Z]{2,4})(s?)\b/g,(m,a,p)=>[...a].map(c=>c==="A"?"ay":c).join(" ")+(p?"'s":""))}
export const shown=t=>t.replace(/\{([^|}]*)\|([^}]*)\}/g,"$1");
export const spoken=t=>t.split(/(\{[^|}]*\|[^}]*\})/).map(p=>p[0]==="{"?p.slice(p.indexOf("|")+1,-1):norm(p)).join("");
/* symbols the voice would stumble on */
export const leftover=t=>(spoken(t).match(/[0-9$%#&×÷=<>\[\]{}|*^_\/+]+/g)||[]);

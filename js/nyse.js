/* NYSE trading hours, worked out from the exchange's own rules so nobody has to update a list each year.
   maNyse(y,m,d) -> {open:false,why:"Christmas Day"} | {open:true,close:16 or 13,why:"Early close" or ""}
   maNyseClock(y,m,d,secondsSinceMidnightET) -> {open,left,why}: seconds until the next open or close. */
(function(root){
  const dow=(y,m,d)=>new Date(Date.UTC(y,m-1,d)).getUTCDay();
  const nth=(y,m,wd,n)=>1+((wd-dow(y,m,1)+7)%7)+(n-1)*7;
  const last=(y,m,wd)=>{const e=new Date(Date.UTC(y,m,0)).getUTCDate();return e-((dow(y,m,e)-wd+7)%7)};
  function easter(y){const a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,
    i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),mo=Math.floor((h+l-7*m+114)/31);return [mo,(h+l-7*m+114)%31+1]}
  const cache={};
  function holidays(y){if(cache[y])return cache[y];const H={},put=(m,d,n)=>{const t=new Date(Date.UTC(y,m-1,d));H[(t.getUTCMonth()+1)+"-"+t.getUTCDate()]=n};
    /* fixed dates move to Friday (if Saturday) or Monday (if Sunday). New Year's Day never moves back into December. */
    const fixed=(m,d,n)=>{const w=dow(y,m,d);if(w===6){if(m!==1)put(m,d-1,n)}else put(m,w===0?d+1:d,n)};
    fixed(1,1,"New Year's Day");put(1,nth(y,1,1,3),"Martin Luther King Jr. Day");put(2,nth(y,2,1,3),"Presidents' Day");
    const [em,ed]=easter(y);put(em,ed-2,"Good Friday");put(5,last(y,5,1),"Memorial Day");fixed(6,19,"Juneteenth");fixed(7,4,"Independence Day");
    put(9,nth(y,9,1,1),"Labor Day");put(11,nth(y,11,4,4),"Thanksgiving");fixed(12,25,"Christmas Day");return cache[y]=H}
  function day(y,m,d){const w=dow(y,m,d);if(w===0||w===6)return {open:false,why:"Weekend"};
    const h=holidays(y)[m+"-"+d];if(h)return {open:false,why:h};
    const early=(m===7&&d===3)||(m===12&&d===24)||(m===11&&d===nth(y,11,4,4)+1);
    return {open:true,close:early?13:16,why:early?"Early close":""}}
  function clock(y,m,d,sec){const O=9.5*3600,t=day(y,m,d);
    if(t.open&&sec>=O&&sec<t.close*3600)return {open:true,left:t.close*3600-sec,why:t.why};
    if(t.open&&sec<O)return {open:false,left:O-sec,why:""};
    for(let i=1;i<12;i++){const n=new Date(Date.UTC(y,m-1,d+i));if(day(n.getUTCFullYear(),n.getUTCMonth()+1,n.getUTCDate()).open){
      const nx=new Date(Date.UTC(y,m-1,d+1)),nd=day(nx.getUTCFullYear(),nx.getUTCMonth()+1,nx.getUTCDate());
      const why=!t.open&&t.why!=="Weekend"?t.why:i>1&&!nd.open&&nd.why!=="Weekend"?"Closed tomorrow: "+nd.why:"";return {open:false,left:i*86400-sec+O,why}}}
    return {open:false,left:0,why:""}}
  root.maNyse=day;root.maNyseClock=clock;
})(typeof window!=="undefined"?window:globalThis);

"""Our own top 50 undergrad business schools (Bekir, Dec 28, 2026: "make it by yourself using your own algorithm", "don't quote anyone", "quote statistics and reasoning").
  python3 social/rankings/ourtop50.py <Field-of-Study.csv> <Institution.csv>   -> social/rankings/data/ourtop50.csv
Both files: https://collegescorecard.ed.gov/data/ (U.S. Dept. of Education, public domain). No magazine ranking goes in.
Score: 40% pay 1 year out, 20% pay 5 years out, 20% average SAT, 10% admit rate (lower is better), 10% graduation rate. Weights were fixed before any result was seen.
Each part is scaled 0-100 from the lowest to the highest college with a business major. A number a school doesn't publish drops out and the rest are reweighted."""
import csv,os,sys
csv.field_size_limit(10**9); D=os.path.dirname(os.path.abspath(__file__))+'/data/'
W=dict(p1=.4,p5=.2,sat=.2,adm=.1,grad=.1)
SKIP={'5204','5205','5209','5210','5219','5299'}  # office support, hospitality, HR, fashion, "other": usually taught outside the business school
ONLY={'190415':('0101','5209')}  # Cornell: Dyson + the Nolan hotel school, both in its business college
NO_SCHOOL={'202523':'Denison: a department','212577':'Franklin & Marshall: a department','195526':'Skidmore: a department','110705':'UC Santa Barbara: its code is actuarial science'}  # no business school of their own
num=lambda s:float(s) if s and s.replace('.','',1).isdigit() else None
def load(fos,inst):
    I={r['UNITID']:r for r in csv.DictReader(open(inst,encoding='utf-8-sig'))}; F={}
    for r in csv.DictReader(open(fos,encoding='utf-8-sig')):
        c,u=r['CIPCODE'].zfill(4),r['UNITID']
        if r['CREDLEV']=='3' and (c in ONLY[u] if u in ONLY else c[:2]=='52' and c not in SKIP): F.setdefault(u,[]).append(r)
    def avg(rs,y):  # average of the majors' median pay, weighted by graduates counted
        x=[(num(r[f'EARN_MDN_{y}YR']),num(r[f'EARN_COUNT_WNE_{y}YR'])) for r in rs]; x=[q for q in x if q[0] and q[1]]; n=sum(q[1] for q in x)
        return sum(a*b for a,b in x)/n if n else None
    out=[]
    for u,rs in F.items():
        i=I.get(u)
        if not i or i['PREDDEG']!='3' or i['CONTROL'] not in '12': continue
        s=dict(unitid=u,name=i['INSTNM'],p1=avg(rs,1),p5=avg(rs,5),sat=num(i['SAT_AVG']),adm=num(i['ADM_RATE']),grad=num(i['C150_4']),grads=int(sum(num(r['IPEDSCOUNT2']) or num(r['IPEDSCOUNT1']) or 0 for r in rs)))
        if s['p1'] and s['grads']>=30 and s['grad'] and (s['sat'] or s['adm']): out.append(s)
    return out
def rank(P,W=W):
    span={k:(min(v),max(v)) for k in W for v in [[s[k] for s in P if s[k] is not None]]}
    def sc(s):
        got=[(w,(s[k]-span[k][0])/(span[k][1]-span[k][0])) for k,w in W.items() if s[k] is not None]; got=[(w,1-v if k=='adm' else v) for (w,v),k in zip(got,[k for k in W if s[k] is not None])]
        return 100*sum(w*v for w,v in got)/sum(w for w,_ in got)
    return sorted([dict(s,score=sc(s)) for s in P],key=lambda s:-s['score'])
if __name__=='__main__':
    P=load(*sys.argv[1:3]); R=[s for s in rank(P) if s['unitid'] not in NO_SCHOOL]
    with open(D+'ourtop50.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow('rank unitid name score pay_1yr pay_5yr sat_avg admit_rate grad_rate business_grads'.split())
        for i,s in enumerate(R[:60],1): w.writerow([i,s['unitid'],s['name'],f"{s['score']:.2f}",round(s['p1']),round(s['p5']) if s['p5'] else '',int(s['sat']) if s['sat'] else '',s['adm'] if s['adm'] is not None else '',s['grad'],s['grads']])
    print(len(P),'colleges scored; 1 =',R[0]['name'],'| 50 =',R[49]['name'],f"{R[49]['score']:.2f}",'| 51 =',R[50]['name'],f"{R[50]['score']:.2f}")
    for t in (dict(p1=.5,p5=.1,sat=.2,adm=.1,grad=.1),dict(p1=.3,p5=.2,sat=.3,adm=.1,grad=.1),dict(p1=.2,p5=.2,sat=.2,adm=.2,grad=.2),dict(p1=.6,p5=.1,sat=.1,adm=.1,grad=.1)): assert '215062'==rank(P,t)[0]['unitid']

"""Two school lists from the same federal files as ourtop50.py (College Scorecard, https://collegescorecard.ed.gov/data/).
  python3 social/rankings/moreschools.py <Field-of-Study.csv> <Institution.csv>  -> data/bystate.csv (best paid business grads in every state + DC), data/openpay.csv (colleges that let in half or more)
Pay = business majors with federal aid, 1 and 5 years out, averaged over majors by graduates counted (ourtop50.load's math and major list).
Kept: 100+ business grads a year, under 25% of undergrads aged 25+, not online only. That drops working-adult schools, whose grads already had careers.
Out by hand: Embry-Riddle (its campuses share one pay number with its online campus). NO_SCHOOL colleges stay out (no business school)."""
import csv,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ourtop50 as o
DROP={'104586','133553','426314'}; num=o.num
NO={'183239':'Saint Anselm: a department, no business school'}
def load(fos,inst):
    I={r['UNITID']:r for r in csv.DictReader(open(inst,encoding='utf-8-sig'))}; F={}
    for r in csv.DictReader(open(fos,encoding='utf-8-sig')):
        c,u=r['CIPCODE'].zfill(4),r['UNITID']
        if r['CREDLEV']=='3' and (c in o.ONLY[u] if u in o.ONLY else c[:2]=='52' and c not in o.SKIP): F.setdefault(u,[]).append(r)
    def avg(rs,y):
        x=[(num(r[f'EARN_MDN_{y}YR']),num(r[f'EARN_COUNT_WNE_{y}YR'])) for r in rs]; x=[q for q in x if q[0] and q[1]]; n=sum(q[1] for q in x); return sum(a*b for a,b in x)/n if n else None
    out=[]
    for u,rs in F.items():
        i=I.get(u)
        if not i or i['PREDDEG']!='3' or i['CONTROL'] not in '12' or i['DISTANCEONLY']=='1' or u in DROP or u in o.NO_SCHOOL or u in NO: continue
        s=dict(unitid=u,name=i['INSTNM'],state=i['STABBR'],p1=avg(rs,1),p5=avg(rs,5),sat=num(i['SAT_AVG']),adm=num(i['ADM_RATE']),old=num(i['UG25ABV']),url=i['INSTURL'],grads=int(sum(num(r['IPEDSCOUNT2']) or num(r['IPEDSCOUNT1']) or 0 for r in rs)))
        if s['p1'] and s['grads']>=100 and s['old'] is not None: out.append(s)
    return out
if __name__=='__main__':
    P=load(*sys.argv[1:3]); Y=[s for s in P if s['old']<.25]; D=o.D; by={}
    for s in sorted(Y,key=lambda s:-s['p1']): by.setdefault(s['state'],[]).append(s)
    W=lambda f,R: (lambda w:[w.writerow('unitid state name pay_1yr pay_5yr sat_avg admit_rate share_25plus business_grads url'.split())]+[w.writerow([s['unitid'],s['state'],s['name'],round(s['p1']),round(s['p5']) if s['p5'] else '',int(s['sat']) if s['sat'] else '',s['adm'] if s['adm'] is not None else '',s['old'],s['grads'],s['url']]) for s in R])(csv.writer(open(D+f,'w',newline='',encoding='utf-8'),lineterminator='\n'))
    US='AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()
    W('bystate.csv',[by[s][0] for s in US if s in by]); W('openpay.csv',sorted([s for s in Y if s['adm'] and s['adm']>=.5],key=lambda s:-s['p1'])[:25])
    print(len(P),len(Y),'missing states:',[s for s in US if s not in by])
    for s in US: print(s,' | '.join(f"{q['unitid']} {q['name']} {q['p1']:.0f} n{q['grads']} old{q['old']:.2f}" for q in by.get(s,[])[:3]))
    print('AK all:',[(s['name'],round(s['p1']),s['old'],s['grads']) for s in P if s['state']=='AK'])

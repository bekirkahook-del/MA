"""Pay by college major, and by college conference, from the federal College Scorecard (https://collegescorecard.ed.gov/data/).
  python3 social/rankings/majorpay.py <Field-of-Study.csv> <Institution.csv>  -> data/majorpay.csv (every bachelor's major with 2,000+ graduates counted), data/confpay.csv (business grads at every school in five conferences)
Majors: all public and private nonprofit colleges, each school's median weighted by the graduates it counted. So it is an average of medians.
Conferences: moreschools.load's math (business majors with federal aid, 1 and 5 years out). Schools with no undergrad business major there are listed in NONE."""
import csv,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import moreschools as M
num=M.num
CONF={'Big Ten':'145637 151351 153658 163286 170976 171100 174066 181464 204796 209551 214777 243780 186380 123961 236948 240444','SEC':'100751 106397 100858 134130 139959 157085 159391 176017 176080 178396 207500 218663 221759 228778 228723',
 'ACC':'164924 110635 217882 134097 139755 157289 135726 199120 199193 152080 215293 228246 196413 234076 233921 199847','Big 12':'104151 104179 223232 230038 132903 201885 126614 225511 153603 155317 155399 207388 228875 229115 230764 238032',
 'Big East':'150163 129020 181002 144740 131496 239105 217402 195809 186584 216597 206622'}
NONE={'Big Ten':'Northwestern, UCLA','SEC':'Vanderbilt','ACC':'Duke, Stanford'}
if __name__=='__main__':
    P={s['unitid']:s for s in M.load(*sys.argv[1:3])}; D=os.path.dirname(os.path.abspath(__file__))+'/data/'
    w=csv.writer(open(D+'confpay.csv','w',newline='',encoding='utf-8')); w.writerow('conference rank unitid name pay_1yr pay_5yr business_grads'.split())
    for c,ids in CONF.items():
        for i,s in enumerate(sorted((P[u] for u in ids.split()),key=lambda s:-s['p1']),1): w.writerow([c,i,s['unitid'],s['name'],round(s['p1']),round(s['p5']) if s['p5'] else '',s['grads']])
    A={}
    for r in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig')):
        if r['CREDLEV']!='3' or r['CONTROL'] not in ('Public','Private, nonprofit','1','2'): continue
        a=A.setdefault(r['CIPCODE'].zfill(4),[r['CIPDESC'].rstrip('.'),0,0,0,0,0])
        for y,i in ((1,1),(5,3)):
            e,n=num(r[f'EARN_MDN_{y}YR']),num(r[f'EARN_COUNT_WNE_{y}YR'])
            if e and n: a[i]+=e*n; a[i+1]+=n
        a[5]+=1
    R=sorted(([c,a[0],round(a[1]/a[2]),int(a[2]),round(a[3]/a[4]),int(a[4])] for c,a in A.items() if a[2]>=2000 and a[4]),key=lambda r:-r[4])
    w=csv.writer(open(D+'majorpay.csv','w',newline='',encoding='utf-8')); w.writerow('cip major pay_1yr counted_1yr pay_5yr counted_5yr'.split()); w.writerows(R); print(len(R),'majors')

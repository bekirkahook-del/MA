"""Every-formula ranking (Bekir, Dec 28, 2026: "build a crazy algorithm and make a top 25", "millions of factors").
  python3 social/rankings/millions.py <Field-of-Study.csv> <Institution.csv>  -> social/rankings/data/millions25.csv
22 federal numbers per school. Every possible mix of them is one formula: 2^22 - 1 = 4,194,303 formulas. Each formula ranks every school. A school's place is its average finish.
Nobody picks weights and nothing is random, so a rerun gives the same list. First pick of the 22 had 3 broken ones, swapped once after run 1 because the data was bad, not because of who won: pay of women and pay of men (the file counts other grads there: Penn finance shows $154K overall but $120K men and $124K women) and full-time professors (164 of 1,011 schools say exactly 100%). In: pay of the bottom quarter, pay of the top quarter, savings per student.
Each number first becomes "beats X% of the schools". A formula has to work for every school, so a school must publish all 22: MIT, WashU, UC Berkeley, Virginia and Wake Forest don't.
Same business-major rules as ourtop50.py. Say "4 million formulas", never "millions of factors": there are 22 factors."""
import csv,os,sys
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
import ourtop50 as o
D,num=o.D,o.num
STATS=[('p1','Pay after 1 year',1),('p4','Pay after 4 years',1),('p5','Pay after 5 years',1),('jump','Raise from year 1 to year 5',1),('low1','Pay of low-income grads, year 1',1),('low5','Pay of low-income grads, year 5',1),('hs','Share who out-earn high school grads',1),('debt','Student debt',-1),('grads','Business grads a year',1),
 ('sat','Average SAT',1),('adm','Share let in',-1),('grad','Share who graduate',1),('stay','Freshmen who come back',1),('lowgrad','Low-income students who graduate',1),('ratio','Students per professor',-1),('prof','Professor pay',1),('spend','Teaching money per student',1),('net','Price after aid',-1),('p10','Pay of all students 10 years after starting',1),('q1','Pay of the bottom quarter, same year',1),('q3','Pay of the top quarter, same year',1),('endow','School savings per student',1)]
def load(fos,inst):
    P=o.load(fos,inst); I={r['UNITID']:r for r in csv.DictReader(open(inst,encoding='utf-8-sig'))}; F={}
    for r in csv.DictReader(open(fos,encoding='utf-8-sig')):
        c,u=r['CIPCODE'].zfill(4),r['UNITID']
        if r['CREDLEV']=='3' and (c in o.ONLY[u] if u in o.ONLY else c[:2]=='52' and c not in o.SKIP): F.setdefault(u,[]).append(r)
    def avg(rs,m,n):
        x=[(num(r[m]),num(r[n])) for r in rs]; x=[q for q in x if q[0] is not None and q[1]]; t=sum(q[1] for q in x); return sum(a*b for a,b in x)/t if t else None
    for s in P:
        i,rs=I[s['unitid']],F[s['unitid']]; hs=[(num(r['EARN_GT_THRESHOLD_1YR']),num(r['EARN_COUNT_WNE_1YR'])) for r in rs]; hs=[q for q in hs if q[0] is not None and q[1]]
        both=[r for r in rs if num(r['EARN_MDN_1YR']) and num(r['EARN_MDN_5YR']) and num(r['EARN_COUNT_WNE_1YR'])]  # same majors on both sides
        s.update(p4=avg(rs,'EARN_MDN_4YR','EARN_COUNT_WNE_4YR'),jump=avg(both,'EARN_MDN_5YR','EARN_COUNT_WNE_1YR')/avg(both,'EARN_MDN_1YR','EARN_COUNT_WNE_1YR') if both else None,low1=avg(rs,'EARN_PELL_WNE_MDN_1YR','EARN_COUNT_PELL_WNE_1YR'),low5=avg(rs,'EARN_PELL_WNE_MDN_5YR','EARN_COUNT_PELL_WNE_5YR'),
         hs=min(1,sum(a for a,_ in hs)/sum(b for _,b in hs)) if hs else None,debt=avg(rs,'DEBT_ALL_STGP_ANY_MDN','DEBT_ALL_STGP_ANY_N'),stay=num(i['RET_FT4']),lowgrad=num(i['C150_4_PELL']),ratio=num(i['STUFACR']),prof=num(i['AVGFACSAL']),spend=num(i['INEXPFTE']),net=num(i['NPT4_PUB']) or num(i['NPT4_PRIV']),p10=num(i['MD_EARN_WNE_P10']),q1=num(i['PCT25_EARN_WNE_P10']),q3=num(i['PCT75_EARN_WNE_P10']),endow=num(i['ENDOWEND'])/num(i['UGDS']) if num(i['ENDOWEND']) and num(i['UGDS']) else None)
    return [s for s in P if s['unitid'] not in o.NO_SCHOOL]
def beats(P):
    X=np.zeros((len(P),len(STATS)))
    for j,(k,_,sign) in enumerate(STATS):
        v=np.array([s[k]*sign for s in P],float); z=np.sort(v); X[:,j]=(np.searchsorted(z,v,'left')+np.searchsorted(z,v,'right')-1)/2/(len(z)-1)*100
    return X
LOW=12
def block(a):  # all formulas that share the same high bits
    X,h=a; k=X.shape[1]; bits=((np.arange(2**LOW)[:,None]>>np.arange(LOW))&1).astype('f4'); S=bits@X[:,:LOW].T.astype('f4')+(((h>>np.arange(k-LOW))&1)@X[:,LOW:].T).astype('f4')
    if h==0: S=S[1:]  # the empty formula
    n=len(X); r=np.empty(S.shape,'i4'); np.put_along_axis(r,np.argsort(-S,1),np.arange(1,n+1,dtype='i4')[None],1); return len(S),r.sum(0,dtype='i8'),(r==1).sum(0),(r<=10).sum(0),r.max(0)
def simulate(X):
    from multiprocessing import Pool
    with Pool() as p: c,t,f,x,w=zip(*p.imap_unordered(block,[(X,h) for h in range(2**(X.shape[1]-LOW))],8))
    N=sum(c); return N,sum(t)/N,sum(f)/N,sum(x)/N,np.max(w,0)
if __name__=='__main__':
    A=load(*sys.argv[1:3]); P=[s for s in A if all(s[k] is not None for k,*_ in STATS)]; X=beats(P); N,avg,one,ten,worst=simulate(X); order=np.argsort(avg); print(f'{N:,} formulas, {len(P)} of {len(A)} schools publish all 22')
    with open(D+'millions25.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(['rank','unitid','name','avg_finish','first_pct','top10_pct','worst','schools','formulas']+[k for k,*_ in STATS])
        for i,j in enumerate(order[:40],1): w.writerow([i,P[j]['unitid'],P[j]['name'],f'{avg[j]:.2f}',f'{one[j]*100:.2f}',f'{ten[j]*100:.2f}',int(worst[j]),len(P),N]+[round(P[j][k],4) for k,*_ in STATS])
    for i,j in enumerate(order[:32],1): print(i,P[j]['name'][:32],f'avg {avg[j]:.1f} first {one[j]*100:.1f}% top10 {ten[j]*100:.0f}% worst {worst[j]}',[round(x) for x in X[j]])
    print('left out, top names:',[(s['name'],[k for k,*_ in STATS if s[k] is None]) for s in A if s not in P and s['unitid'] in ('166683','110635','234076','199847','139755','201645','186867','211291','234207','110422')])

"""Where finance (or accounting) majors make the most in each state (Bekir, Dec 29, 2026), from the federal College Scorecard (https://collegescorecard.ed.gov/data/).
  python3 social/rankings/finstates.py <Field-of-Study.csv> <Institution.csv>  -> data/finstates.csv (the best paid finance program in every state + DC, with the runner-up)
  add accounting at the end  -> data/acctstates.csv, same rules
Finance = bachelor's degrees filed under code 52.08 only, accounting = 52.03 only. Pay = median 1 year after graduation, grads with federal aid who work and are not back in school.
One rule: public and nonprofit colleges whose number counts MIN or more grads, so 18 people never win a state. States with nobody left stay blank, never guessed.
Schools that file every business grad under one general code (Michigan, Virginia, Berkeley...) have no finance number, so they are not in here."""
import csv,sys,os; csv.field_size_limit(10**9); MIN=30
MAJOR={'finance':('5208','finstates.csv'),'accounting':('5203','acctstates.csv')}
US='AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()
ONE={'186371':'186380','186399':'186380','377564':'236948','436818':'129020','436827':'129020','440828':'209542'}  # branch campuses that carry the main campus's number
PICK={'OH':'204796'}  # Bekir, Dec 29: "Make Ohio b osu". Our home pick on every state map, shown with a star and the real numbers; the true top school stays in name/pay_1yr
def num(x):
    try: return float(x)
    except (TypeError,ValueError): return None
def load(fos,inst,cip='5208'):
    I={r['UNITID']:r for r in csv.DictReader(open(inst,encoding='utf-8-sig'))}; by={}
    for r in csv.DictReader(open(fos,encoding='utf-8-sig')):
        i=I.get(r['UNITID'])
        if r['CREDLEV']!='3' or r['CIPCODE'].zfill(4)!=cip or not i or i['CONTROL'] not in ('1','2') or r['UNITID'] in ONE: continue
        p,n=num(r['EARN_MDN_1YR']),num(r['EARN_COUNT_WNE_1YR'])
        if p and n and n>=MIN: by.setdefault(i['STABBR'],[]).append(dict(state=i['STABBR'],unitid=r['UNITID'],name=i['INSTNM'],pay=round(p),n=int(n),pay5=num(r['EARN_MDN_5YR']),main=i['MAIN']=='1',key=(r['OPEID6'],p,n)))
    main={}                                                  # the file repeats the main campus's number on every branch (WVU Tech = WVU, UConn Stamford = UConn): the main campus keeps it
    for s in by:
        for x in by[s]:
            if x['main']: main[x['key']]=x['unitid']
    for s in by: by[s]=sorted((x for x in by[s] if x['main'] or x['key'] not in main),key=lambda x:-x['pay'])
    return {s:L for s,L in by.items() if L}
if __name__=='__main__':
    major=sys.argv[3] if len(sys.argv)>3 else 'finance'; cip,out=MAJOR[major]; by=load(*sys.argv[1:3],cip); w=csv.writer(open(os.path.dirname(os.path.abspath(__file__))+'/data/'+out,'w',newline='',encoding='utf-8'),lineterminator='\n')
    w.writerow('state unitid name pay_1yr grads_counted pay_5yr schools_in_state second_name second_pay pick_unitid pick_name pick_pay'.split())
    for s in US:
        L=by.get(s,[]); a=L[0] if L else None; b=L[1] if len(L)>1 else None
        if a: w.writerow([s,a['unitid'],a['name'],a['pay'],a['n'],round(a['pay5']) if a['pay5'] else '',len(L),b['name'] if b else '',b['pay'] if b else '',*next(([x['unitid'],x['name'],x['pay']] for x in L if x['unitid']==PICK.get(s)),['','',''])])
    print(sum(map(len,by.values())),major+' programs,',len([s for s in US if s in by]),'states. Blank:',[s for s in US if s not in by])

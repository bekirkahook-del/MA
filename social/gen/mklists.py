"""LIST PHOTO POST specs from sourced data. Rules: social/godsquad/VIRAL.md
  python3 social/gen/mklists.py                       show every list that can be made, and if it was used
  python3 social/gen/mklists.py <key> <YYYY-MM-DD>    write social/list/<date>/<key>.json, then: node social/gen/listpost.js <spec> <same folder>
School numbers: social/rankings/data/usnews2027.csv (sourced). Names, logos, 2026-27 conferences: schools.json.
New topic = add a builder below with REAL published numbers and the link. No estimates, no "elite", no guesses."""
import csv,json,os,sys,glob
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; rows=list(csv.DictReader(open(B+'rankings/data/usnews2027.csv',encoding='utf-8'))); S=json.load(open(B+'gen/schools.json',encoding='utf-8'))
SRC='U.S. News 2027 Best Undergraduate Business Programs, table via Poets&Quants, Sept 23, 2026: https://poetsandquants.com/2026/09/23/u-s-news-2027-best-undergrad-business-schools-ranking-wharton-reclaims-the-solo-crown/3/'
from collections import Counter
C=Counter(r['rank'] for r in rows); rk=lambda r:('T' if C[r['rank']]>1 else '')+r['rank']
BADGE={'Washington':['W','#4B2E83','#E8D3A2']}
m=lambda v:'$'+format(int(v),',') if v else '–'
def row(r,cells):
    s=S[r['school']]; o={'rank':rk(r),'logo':s['logo'],'name':s['short'],'sub':s['biz'],'cells':cells}
    if s['short'] in BADGE: o['badge']=BADGE[s['short']]
    return o
known=[r for r in rows if r['school'] in S]
def conf(c): return [r for r in known if S[r['school']]['conf']==c]
T=lambda r:[r['sat'].replace('-','–') if r['sat']!='N/A' else '–', m(r['tuition_in'] or r['tuition_out']), m(r['tuition_out'])]
FT='U.S. News 2027 via Poets&Quants. T = tied. SAT = middle 50%. – = not reported.'
def table(key,hook,title,sub,rs,cap,**k): return dict(key=key,format='list',layout='table',hook=hook,title=title,subtitle=sub,cols=['School','SAT range','In-state','Out-of-state'],rows=[row(r,T(r)) for r in rs],source=SRC,sourceLine=FT,caption=cap,**k)
top=[r for r in rows if int(r['rank'])<=50]
TAGS='#businessschool #college #finance'
LISTS={}
def add(d): LISTS[d['key']]=d
add(dict(key='list-top50',format='list',layout='grid',hook='TOP 50 BUSINESS SCHOOLS',title='The <em>Top 50</em> Business Schools',subtitle='Undergrad, U.S. News 2027. Ties included, so 57 schools made it.',rows=[row(r,[]) for r in top],source=SRC,sourceLine='Source: U.S. News 2027 undergrad business, via Poets&Quants. T = tied.',caption=f"The top 50 undergrad business schools in the U.S. Did yours make it?\n\n{TAGS} #collegedecision"))
CONF=[('bigten','Big Ten','BIG TEN','#bigten',"Every Big Ten business school, ranked. Northwestern and UCLA aren't on U.S. News' undergrad business list."),
 ('sec','SEC','SEC','#sec',"The best business schools in the SEC, ranked. Vanderbilt isn't on U.S. News' undergrad business list."),
 ('acc','ACC','ACC','#acc',"The best business schools in the ACC, ranked. Duke and Stanford aren't on U.S. News' undergrad business list. Who's too low?")]
for k,c,H,t,cap in CONF: add(table('list-'+k,f'BEST {H} BUSINESS SCHOOLS',f'{c} <em>Business Schools</em>','Ranked by U.S. News 2027, with SAT and yearly tuition',conf(c),f'{cap}\n\n{t} {TAGS}'))
price=lambda r:int(r['tuition_in'] or r['tuition_out']); num=lambda rs,f:[dict(row(r,f(r)),rank=i+1) for i,r in enumerate(rs)]
pos=lambda r:'#'+r['rank']+(' (tied)' if C[r['rank']]>1 else '')
add(dict(key='list-cheapest',format='list',layout='table',hook='CHEAPEST TOP 50 BUSINESS SCHOOLS',title='<em>Cheapest</em> Top 50 Business Schools',titleSize=62,subtitle='Yearly in-state tuition, lowest first',cols=['School','In-state','Out-of-state','U.S. News rank'],bigCol=0,rows=num(sorted(top,key=price)[:15],lambda r:[m(price(r)),m(r['tuition_out']),pos(r)]),source=SRC,sourceLine='U.S. News 2027 undergrad business rank and tuition (via Poets&Quants, Sept 2026). BYU is private: same price for every state.',caption=f"The cheapest top 50 business schools if you live in the state.\n\n#tuition {TAGS}"))
add(dict(key='list-priciest',format='list',layout='table',hook='MOST EXPENSIVE BUSINESS SCHOOLS',title='<em>Most Expensive</em> Business Schools',titleSize=66,subtitle='Top 50 only. Yearly out-of-state tuition, highest first',cols=['School','Tuition','SAT range','U.S. News rank'],bigCol=0,rows=num(sorted(top,key=lambda r:-int(r['tuition_out'] or 0))[:15],lambda r:[m(r['tuition_out']),T(r)[0],pos(r)]),source=SRC,sourceLine='U.S. News 2027 undergrad business rank and tuition (via Poets&Quants, Sept 2026). Tuition only, no housing. SAT = middle 50%.',caption=f"The most expensive top 50 business schools, tuition only. Worth it?\n\n#tuition {TAGS}"))
pub=[r for r in known if r['tuition_in'] and r['tuition_out'] and r['tuition_in']!=r['tuition_out']]; priv=[r for r in known if r not in pub and 'Air Force' not in r['school']]
def cut(rs,n):  # first n rows, but never split a tie
    return [r for r in rs if int(r['rank'])<=int(rs[n-1]['rank'])]
add(table('list-public','BEST PUBLIC BUSINESS SCHOOLS','Best <em>Public</em> Business Schools','Ranked by U.S. News 2027, with SAT and yearly tuition',cut(pub,14),f"The best public business schools in the country. Is a state school the smarter move?\n\n#stateschool {TAGS}",titleSize=66))
add(dict(key='list-private',format='list',layout='table',hook='BEST PRIVATE BUSINESS SCHOOLS',title='Best <em>Private</em> Business Schools',titleSize=66,subtitle='Ranked by U.S. News 2027, with SAT and yearly tuition',cols=['School','SAT range','Tuition'],rows=[row(r,[T(r)[0],m(r['tuition_out'])]) for r in cut(priv,14)],source=SRC,sourceLine=FT,caption=f"The best private business schools in the country. Worth the price over your state school?\n\n#privateschool {TAGS}"))
sat=sorted([r for r in top if r['sat'] not in ('','N/A')],key=lambda r:(-int(r['sat'].split('-')[0]),-int(r['sat'].split('-')[1])))
add(dict(key='list-sat',format='list',layout='table',hook='BUSINESS SCHOOLS WITH THE HIGHEST SAT',title='<em>Highest SAT</em> Business Schools',titleSize=68,subtitle='Top 50 only, sorted by the low end of the SAT range',cols=['School','SAT range','Tuition','U.S. News rank'],bigCol=0,rows=num(sat[:15],lambda r:[T(r)[0],m(r['tuition_out']),pos(r)]),source=SRC,sourceLine='U.S. News 2027 undergrad business rank, SAT and out-of-state tuition (via Poets&Quants, Sept 2026). SAT = middle 50%. Schools that don\'t report it are left out.',caption=f"The business schools with the highest SAT scores. Would yours get you in?\n\n#sat {TAGS}"))
def firm(rank,logo,name,sub,applied,got,rate,**k): return dict(rank=rank,logo=logo,name=name,sub=sub,cells=[applied,got,rate],**k)
add(dict(key='list-harvard',format='list',layout='table',hook='FINANCE JOBS HARDER TO GET THAN HARVARD',hookSize=84,title='<em>Harder</em> To Get Into Than Harvard',titleSize=64,subtitle='Lowest published acceptance rates in finance',cols=['Program','Applied','Got in','Rate'],bigCol=2,cellSize=29,rows=[
 firm(1,'blackstone.com','Blackstone','2025 full-time analysts','57,000','138','0.2%'),
 firm(2,'citadel.com','Citadel','2026 interns, both Citadel firms','115,900+','350+','0.36%'),
 firm(3,'bamfunds.com','Balyasny','2025 interns','16,000','80','0.5%'),
 firm(4,'revolut.com','Revolut','2025 Rev-celerator program','–','–','0.5%'),
 firm(5,'goldmansachs.com','Goldman Sachs','2025 interns','360,000+','2,600','0.7%'),
 firm(6,'bankofamerica.com','Bank of America','2026 interns','240,000','under 2,000','0.8%'),
 firm(7,'jpmorganchase.com','JPMorgan','2024 interns','493,000','4,000','0.8%'),
 firm('vs','harvard.edu','Harvard','Class of 2030','55,104','–','3.7%',hot=True)],
 source='Blackstone: https://finance.yahoo.com/news/harder-ever-entry-level-role-180301522.html | Citadel: https://fortune.com/2026/06/11/115k-young-people-applied-citadel-internships-350-made-cut-acceptance-rate-0-36/ | Balyasny: https://www.efinancialcareers.com/news/balyasny-internship | Revolut (rate only): https://www.efinancialcareers.com/news/internship-acceptance-rates-banking-finance | Goldman: https://fortune.com/2026/06/08/exclusive-goldman-sachs-intern-acceptance-rate-falls-below-1-for-third-straight-year/ | Bank of America (Business Insider, read through a summary, original not opened): https://letsdatascience.com/news/bank-of-america-narrows-internship-acceptance-to-under-1-717c665a | JPMorgan: https://www.efinancialcareers.com/news/jpmorgan-goldman-sachs-acceptance-rate | Harvard: https://www.thecrimson.com/article/2026/10/27/harvard-admissions-data-2026/',
 sourceLine='Fortune, Business Insider, eFinancialCareers, Harvard Crimson. Years differ, see each row. Harvard rate is about 3.7%. – = not published.',
 caption="Seven finance programs that take a smaller share of applicants than Harvard. Which one are you applying to?\n\n#internship #finance #harvard #investmentbanking"))
lv=lambda n,name,sub,bb,eb,mm: dict(rank=n,name=name,sub=sub,cells=[bb,eb,mm])
add(dict(key='list-ibpay',format='list',layout='table',hook='INVESTMENT BANKING PATH, RANKED BY PAY',hookSize=88,title='The <em>Banking</em> Career Path',subtitle='Total yearly pay (salary + bonus), 2025',noLogo=True,rankHead='Step',cols=['Level','Big banks','Elite boutiques','Mid-size banks'],cellSize=30,rows=[
 lv(1,'Analyst 1','first job after college','$160K*','$160K*','$160K*'),lv(2,'Associate 1','','$280K','$400K','–'),lv(3,'Associate 2','','$339K','–','$340K'),lv(4,'Associate 3','','$450K','–','$410K'),
 lv(5,'VP 1','','$525K*','$525K*','$525K*'),lv(6,'VP 2','','$580K','$660K','$500K'),lv(7,'Exec. Director','','$878K','$788K','–'),lv(8,'MD, years 1-3','managing director','$1.2M','$1.3M','–'),lv(9,'MD, year 4+','','$1.6M','$1.6M','–')],
 source='Prospect Rock Partners 2025 IB Compensation Report, 866 bankers, as published on our own sourced page: https://mnaprep.com/tools/investment-banking-pay/',
 sourceLine='Prospect Rock Partners 2025 survey of 866 bankers. Survey medians or reported figures. * = one figure for all banks. – = not reported.',
 caption="What investment bankers make at every level, from first job to managing director. Where would you stop?\n\n#investmentbanking #finance #salary #careertok"))
def used(): return {os.path.basename(f)[:-5]:f.replace(os.sep,'/').split('/')[-2] for f in sorted(glob.glob(B+'list/*/list-*.json'))}
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)!=2 or a[0] not in LISTS:
        u=used(); [print(f"{k:16} {len(d['rows']):3} rows  {'used '+u[k] if k in u else 'READY':16} {d['hook']}") for k,d in LISTS.items()]; sys.exit(0 if not a else 2)
    p=B+f'list/{a[1]}/{a[0]}.json'; os.makedirs(os.path.dirname(p),exist_ok=True)
    json.dump(LISTS[a[0]],open(p,'w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1); print(p)

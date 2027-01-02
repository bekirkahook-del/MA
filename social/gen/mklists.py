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
BADGE={'Washington':['W','#4B2E83','#E8D3A2'],'Air Force':['AF','#003087','#FFFFFF'],'San Diego':['USD','#002D62','#FFFFFF'],'UC Riverside':['UCR','#003DA5','#FFB81C'],'Temple':['T','#9D2235','#FFFFFF'],'Washington State':['WSU','#981E32','#FFFFFF']}   # no clean public favicon (Dec 31)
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
mid=[r for r in rows if 51<=int(r['rank'])<=100]   # part 2 of the Dec 28 top 50 (22,241 TikTok views), HERMES ORDERS Dec 29
add(dict(key='list-top100',format='list',layout='grid',hook='TOP 100 BUSINESS SCHOOLS: 51 TO 100',title='Business Schools <em>#51 to #100</em>',subtitle=f'Undergrad, U.S. News 2027. Ties included, so {len(mid)} schools made it.',rows=[row(r,[]) for r in mid],source=SRC,sourceLine='Source: U.S. News 2027 undergrad business, via Poets&Quants. T = tied.',caption=f"Part 2: the business schools ranked 51 to 100 in the U.S. Did yours make it?\n\n{TAGS} #collegedecision"))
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
site=lambda rank,logo,name,sub,price,got,**k: dict(rank=rank,logo=logo,name=name,sub=sub,cells=[price,got],**k)
# Bekir asked for this one by name (Dec 28, 2026): a top 5, with M&A Prep on it. Ranked by price because it is the one number every site publishes. Bekir: no "our site" on the row, put "Holistic preparation". The list is signed @mnaprep and TikTok's own-brand label is on.
add(dict(key='list-prepsites',format='list',layout='table',askedTop5=True,ownBrand=True,handle='@mnaprep',hook='BEST HIGH FINANCE PREP SITES, BY\u00a0PRICE',title='Best <em>High Finance</em> Prep Sites',titleSize=66,subtitle='Top 5, ranked by price of interview prep, lowest first',
 cols=['Site','Price','What you get'],bigCol=0,cellSize=27,bigSize=46,rowName=36,rowSub=24,rowLogo=104,rows=[
 site('T1','mnaprep.com','M&A Prep','Holistic preparation','$0','1,500+ practice questions, short lessons, free tools',hot=True),
 site('T1','rareliquid.com','Rareliquid','free library','$0','6-hour recruiting course, 17 Excel models, 268 videos'),
 site(3,'wallstreetprep.com','Wall Street Prep','The Red Book','$99','1,000+ interview questions with answers'),
 site('T4','breakingintowallstreet.com','Breaking Into Wall Street','IB Interview Guide','$197','578+ pages, 17 case studies, 218+ quiz questions'),
 site('T4','wallstreetoasis.com','Wall Street Oasis','IB Interview Course','$197','250+ lessons, 9+ hours of video')],
 source="Each site's own page, opened Dec 28, 2026: https://rareliquid.com/ | https://www.wallstreetprep.com/self-study-programs/the-red-book/ | https://breakingintowallstreet.com/breaking-into-wall-street-courses/ | https://corporatefinanceinstitute.com/pricing/ ($497 a year list, $298.20 on sale that day) | Wall Street Oasis (page blocks bots; $197 checked Dec 18 for our guide, same price in the search index Dec 28): https://www.wallstreetoasis.com/courses/interview-prep/investment-banking | M&A Prep: our own Pro page. Mergers & Inquisitions left out: its articles are free but the prep it sells is the BIWS courses.",
 sourceLine="Prices from each site's own page, Dec 28, 2026 (WSO: Dec 18). T = tied. Lowest price that covers interview prep. M&A Prep and Rareliquid also sell paid upgrades.",
 caption="Top 5 high finance prep sites, cheapest first. Which one did you actually use?\n\n#investmentbanking #highfinance #finance #internship"))
# Bekir's own top 50 (Dec 28, 2026): our formula, called the YASR algorithm, federal numbers only, no other ranking named. Numbers: social/rankings/ourtop50.py. Last slide says what is in the score and why.
OWN={215062:'Penn',166683:'MIT',131496:'Georgetown',152080:'Notre Dame',179867:'WashU',211440:'Carnegie Mellon',170976:'Michigan',199847:'Wake Forest',190415:'Cornell',234076:'Virginia',110635:'UC Berkeley',193900:'NYU',139658:'Emory',164924:'Boston College',199120:'UNC',234207:('W&L','wlu.edu'),216597:'Villanova',167358:'Northeastern',231624:'William & Mary',123961:'USC',211291:('Bucknell','bucknell.edu'),139755:'Georgia Tech',164988:'Boston University',233374:('Richmond','richmond.edu'),164580:'Babson',213543:('Lehigh','lehigh.edu'),122931:('Santa Clara','scu.edu'),165015:('Brandeis','brandeis.edu'),186867:('Stevens','stevens.edu'),228778:'Texas',160755:'Tulane',145637:'Illinois',201645:'Case Western',131469:'GW',228246:'SMU',195030:('Rochester','rochester.edu'),135726:'Miami',163286:'Maryland',191241:('Fordham','fordham.edu'),230038:'BYU',240444:'Wisconsin',164739:('Bentley','bentley.edu'),110422:('Cal Poly SLO','calpoly.edu'),196079:('Binghamton','binghamton.edu'),139959:'Georgia',134130:'Florida',196413:'Syracuse',197708:('Yeshiva','yu.edu'),229267:('Trinity (TX)','trinity.edu'),233921:'Virginia Tech'}
top50=[r for r in csv.DictReader(open(B+'rankings/data/ourtop50.csv',encoding='utf-8')) if int(r['rank'])<=50]; LOGO={v['short']:v['logo'] for v in S.values()}
def own(r):
    o=OWN[int(r['unitid'])]; n,l=o if isinstance(o,tuple) else (o,LOGO[o]); pct=float(r['admit_rate'])*100
    return dict(rank=int(r['rank']),logo=l,name=n,sub=' · '.join([f"${int(r['pay_1yr'])/1000:.0f}K"]+([f"{r['sat_avg']} SAT"] if r['sat_avg'] else [])+[f'{pct:.0f}% in']),cells=[])
lead=lambda k,f,lo=False:(lambda r:f(float(r[k]))+' '+own(r)['name'])((min if lo else max)([r for r in top50 if r[k]],key=lambda r:float(r[k])))
why=lambda name,w,reason,best:dict(rank=w,name=name,cells=[reason,best])
add(dict(key='list-ourtop50',format='list',layout='grid',hook='TOP 50 BUSINESS SCHOOLS, RANKED BY RESULTS',title='The <em>Top 50</em> Business Schools',subtitle='Based off the YASR algorithm',rows=[own(r) for r in top50],
 source='U.S. Department of Education, College Scorecard data files (majors Oct 15, 2026; schools Nov 2, 2026): https://collegescorecard.ed.gov/data/ Method: social/rankings/ourtop50.py',
 sourceLine='Undergrad. Under each school: grad pay after 1 year, average SAT, share of applicants let in. Data: U.S. Dept. of Education.',
 why=dict(layout='table',noLogo=True,rankHead='Weight',title='Why They <em>Rank</em> Here',subtitle='What the YASR algorithm counts, and why',cols=['What counts','Why it counts','Best school'],bigCol=1,cellSize=28,bigSize=28,rowName=32,rows=[
  why('Pay after 1 year','40%','Your first job is the first proof the degree works.',lead('pay_1yr',lambda v:f'${v/1000:.0f}K')),
  why('Pay after 5 years','20%','Shows if grads keep moving up, or only start well.',lead('pay_5yr',lambda v:f'${v/1000:.0f}K')),
  why('Average SAT','20%','Strong classmates push you harder.',lead('sat_avg',lambda v:f'{v:.0f}')),
  why('Share let in','10%','Hard to get in means more people want it.',lead('admit_rate',lambda v:f'{v*100:.0f}%',True)),
  why('Share who graduate','10%','A degree only pays if you finish it.',lead('grad_rate',lambda v:f'{v*100:.0f}%'))],
  sourceLine='Schools with a business school and 30+ business grads a year. Pay: business majors with federal aid. If a school skips a number, the rest count more.'),
 caption=f"Our top 50 business schools, ranked by what grads earn, SAT, who gets in and who finishes. Last slide shows the math. Is yours too low?\n\n#wharton {TAGS}"))
# Bekir (Dec 28, 2026): "build a crazy algorithm and make a top 25", "millions of factors". 22 federal numbers, every mix of them = 4,194,303 formulas. Numbers: social/rankings/millions.py. Never print "millions of factors".
mil=[r for r in csv.DictReader(open(B+'rankings/data/millions25.csv',encoding='utf-8')) if int(r['rank'])<=25]
OWN.update({k:v for k,v in {228246:('SMU','smu.edu'),228875:('TCU','tcu.edu'),134130:('Florida','ufl.edu'),163286:('Maryland','umd.edu'),240444:('Wisconsin','wisc.edu'),131469:('George Washington','gwu.edu'),135726:('Miami (FL)','miami.edu')}.items() if k not in OWN})
def who(r): o=OWN[int(r['unitid'])]; return o if isinstance(o,tuple) else (o,LOGO[o])
K=lambda v:f'${float(v)/1000:.0f}K'; PC=lambda v:f'{float(v)*100:.0f}%'; N0=lambda v:f'{float(v):,.0f}'
F22=[('p1','Pay after 1 year',K,1),('p4','Pay after 4 years',K,1),('p5','Pay after 5 years',K,1),('jump','Raise from year 1 to year 5',lambda v:f'+{(float(v)-1)*100:.0f}%',1),('low1','Pay of low-income grads, year 1',K,1),('low5','Pay of low-income grads, year 5',K,1),('hs','Grads who beat high school pay',PC,1),('debt','Student debt',K,-1),('grads','Business grads a year',N0,1),
 ('sat','Average SAT',N0,1),('adm','Share let in',PC,-1),('grad','Share who graduate',PC,1),('stay','Freshmen who come back',PC,1),('lowgrad','Low-income students who graduate',PC,1),('ratio','Students per professor',N0,-1),('prof','Professor pay a month',K,1),('spend','Teaching money per student',K,1),('net','Price a year after aid',K,-1),('p10','Pay 10 years after starting college',K,1),('q1','Same, bottom quarter of students',K,1),('q3','Same, top quarter of students',K,1),('endow','School savings per undergrad',lambda v:f'${float(v)/1e6:.1f}M' if float(v)>=1e6 else K(v),1)]
def top(k,f,s): v=[float(r[k]) for r in mil]; b=max(v) if s>0 else min(v); w=[who(r)[0] for r in mil if f(r[k])==f(b)]; return (w[0] if len(w)==1 else ', '.join(w) if len(w)<4 else f'{len(w)} schools tied')+f'  {f(b)}'
FED='U.S. Department of Education, College Scorecard data files (majors Oct 15, 2026; schools Nov 2, 2026): https://collegescorecard.ed.gov/data/ Method: social/rankings/millions.py'
add(dict(key='list-millions25',format='list',layout='table',hook='TOP 25 BUSINESS SCHOOLS, BY 4 MILLION FORMULAS',title='4 Million Formulas, <em>One Top 25</em>',titleSize=62,headH=190,subtitle=f"Every mix of 22 numbers ranked {mil[0]['schools']} schools. This is the average.",cols=['School','Avg. finish','Ranked #1 in','Pay, yr 1','Pay, yr 5','Let in'],bigCol=0,cellSize=25,bigSize=27,rowName=27,rowLogo=34,
 rows=[dict(rank=int(r['rank']),logo=who(r)[1],name=who(r)[0],cells=[f"{float(r['avg_finish']):.1f}",(f"{float(r['first_pct']):.0f}%" if float(r['first_pct'])>=1 else '<1%' if float(r['first_pct'])>0 else '0%'),K(r['p1']),K(r['p5']),PC(r['adm'])]) for r in mil],
 source=FED,sourceLine=f"Undergrad. {int(mil[0]['formulas']):,} formulas, {mil[0]['schools']} schools. MIT, WashU, UC Berkeley, Virginia, Wake Forest and others are out: some of their 22 numbers aren't public.",
 why=dict(layout='table',noLogo=True,rankHead='No.',title='The <em>22 Numbers</em>',headH=190,subtitle='We tried every mix. Nobody picked the weights.',cols=['What counts','Best of our 25'],cellSize=27,rowName=27,rows=[dict(rank=i,name=n,cells=[top(k,f,s)]) for i,(k,n,f,s) in enumerate(F22,1)],sourceLine='Pay and debt: business majors with federal aid, only in majors big enough to publish. The rest: whole college. Price: in-state if public. Data: U.S. Dept. of Education.'),
 caption=f"4 million formulas ranked {mil[0]['schools']} business schools. This is where each one lands on average. Who got robbed?\n\n#wharton #businessschool #college #finance"))
# Bekir (Dec 28, 2026): the octagon charts, one per school in that top 25. Each point is one real number; how far out = its place among the 25.
AX=[('spend','Teaching money per student',K,1),('p5','Pay, year 5',K,1),('sat','Average SAT',N0,1),('grad','Graduate',PC,1),('ratio','Students per professor',N0,-1),('net','Price after aid',K,-1),('adm','Let in',PC,-1),('p1','Pay, year 1',K,1)]
def place(k,s,r): v=float(r[k])*s; return 1+sum(float(q[k])*s>v for q in mil)
add(dict(key='list-octagon25',format='list',layout='radar',hook='TOP 25 BUSINESS SCHOOLS, SCORED ON 8 STATS',axes=[a[1] for a in AX],
 rows=[dict(rank=int(r['rank']),logo=who(r)[1],name=who(r)[0],cells=[f(r[k]) for k,_,f,_ in AX],place=[place(k,s,r) for k,_,_,s in AX]) for r in reversed(mil)],
 source=FED,sourceLine='Closer to the edge = better place among our top 25. Undergrad. Pay: business majors with federal aid, year 1 and 5 after college. Price: in-state for public schools. Data: U.S. Dept. of Education.',
 caption="Our top 25 business schools as shapes. Emory came out #1, but who has the best shape?\n\n#wharton #businessschool #college #finance"))
# Bekir (Dec 28, 2026): "we are going to be doing 1 by 1, 25 to 1 post for each school": 25 posts, slide 1 = cover with rank + school, slide 2 = that school's octagon. key = school-25 ... school-01.
AXC=['teaching money per student','pay 5 years out','SAT scores','graduation rate','students per professor','price after aid','acceptance rate','first-year pay']; AXN={'Graduate':'Graduation rate','Let in':'Acceptance rate'}; LONG={'GW':'George Washington'}
nth=lambda n:f"{n}{'th' if 10<n%100<14 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')}"   # never "#25" in a caption: the apps turn it into a hashtag
def school(i):
    r=mil[i-1]; name,logo=who(r); name=LONG.get(name,name); pl=[place(k,s,r) for k,_,_,s in AX]; hi=min(range(8),key=lambda j:pl[j]); lo=max(range(8),key=lambda j:(pl[j],j))
    nxt=f"No. {i-1} is next." if i>1 else "That's the whole top 25."
    ask={0:'Too low, too high, or right?',1:'Who had them here?',2:'Fair or robbed?'}[i%3]
    return dict(key=f'school-{i:02d}',format='list',layout='school',hook='TOP 25 BUSINESS SCHOOLS',school=dict(rank=i,logo=logo,name=name),axes=[AXN.get(a[1],a[1]) for a in AX],of=len(mil),formulas='4 million',schools=int(r['schools']),
     rows=[dict(rank=i,logo=logo,name=name,avg=f"{float(r['avg_finish']):.1f}",cells=[f(r[k]) for k,_,f,_ in AX],place=pl)],source=FED,sourceLine=LISTS['list-octagon25']['sourceLine'],
     caption=f"No. {i}: {name}. Best stat: {AXC[hi]}, {nth(pl[hi])} of our 25. Weakest: {AXC[lo]}, {nth(pl[lo])}. {ask} {nxt}\n\n#{TAG[i]} #businessschool #college #finance")
TAG=dict(zip(range(1,26),'emory upenn umich bostoncollege unc usc nyu carnegiemellon cornell lehigh bostonuniversity notredame northeastern georgetown santaclara babson utaustin villanova uwmadison williamandmary smu umd uiuc umiami gwu'.split()))
for i in range(25,0,-1): add(school(i))
# Bekir (Dec 28, 2026): "do the which banks hire from your school post". Our own numbers: each school's own career report or tool, read Dec 28-29, 2026. Never the post he sent, never LinkedIn.
# Capital One counts as a bank (it is one). A school that prints ranges gets the range, a school that prints only an order gets no number.
GS,MS,JP,BA,UB,CI,CO,WF,KY,HU=[dict(logo=l,name=n) for l,n in (('goldmansachs.com','Goldman'),('morganstanley.com','Morgan Stanley'),('jpmorganchase.com','JPMorgan'),('bankofamerica.com','BofA'),('ubs.com','UBS'),('citi.com','Citi'),('capitalone.com','Capital One'),('wellsfargo.com','Wells Fargo'),('key.com','KeyBank'),('huntington.com','Huntington'))]
bk=lambda name,logo,sub,*c:dict(name=name,logo=logo,sub=sub,cells=[dict(b,**({'n':n} if n else {})) for b,n in c])
BANKSRC={'Wharton + Penn College 2025':'https://careerservices.upenn.edu/post-graduate-outcomes/undergrad-reports-by-school/','Yale 2025':'https://ocs.yale.edu/outcomes/','Brown 2021-25':'https://career-center.brown.edu/pathways-outcomes/student-outcomes','NYU Stern 2021-25':'https://www.stern.nyu.edu/sites/default/files/2026-04/NYU%20Stern%20Undergraduate%20Class%20of%202025%20Outcomes%20Report.pdf','Vanderbilt 2024':'https://cdn.vanderbilt.edu/vu-wpfsx/wp-content/uploads/sites/37/2025/09/LIVE-DOC-Class-of-2024-Outcomes-One-Pager.pdf','BU Questrom 2025':'https://www.bu.edu/questrom/wp-content/uploads/sites/2/2026/03/26104-UGEmploymentReport-2026-004.pdf','Maryland Smith 2025':'https://rhsmith.umd.edu/offices/career-services/employment-reports/undergraduate-report','Ohio State Fisher 2023-24':'Fisher Office of Career Management annual report 2023-24, page 19','Fordham 2025':'https://www.fordham.edu/undergraduate-admission/why-fordham/outcomes/top-hiring-employers-statistics/'}
add(dict(key='list-bankhire',format='list',layout='table',noRank=True,hook='TOP 3 BANKS HIRING FROM YOUR SCHOOL',title='Top 3 Banks <em>By School</em>',subtitle='Who hires the most grads, from each school\'s own numbers',headH=210,cols=['School','#1','#2','#3'],rowName=30,rowSub=19,rowLogo=66,rows=[
 bk('Wharton','upenn.edu','Class of 2025',(GS,'26'),(MS,'23'),(JP,'17')),
 bk('Penn (College)','upenn.edu','Class of 2025',(GS,'17'),(JP,'14'),(MS,'10')),
 bk('Yale','yale.edu','2025, order only',(GS,''),(MS,''),(JP,'')),
 bk('Brown','brown.edu','Classes 2021-25',(GS,'81'),(JP,'47'),(CO,'35')),
 bk('NYU Stern','stern.nyu.edu','Classes 2021-25',(JP,'103'),(UB,'67'),(dict(CI,name='Citi, Goldman'),'66 each')),
 bk('Vanderbilt','vanderbilt.edu','2024, order only',(CO,''),(BA,''),(JP,'')),
 bk('BU Questrom','bu.edu','2025, 3-way tie',(BA,'5+'),(JP,'5+'),(WF,'5+')),
 bk('Maryland Smith','umd.edu','2025, #2 tie',(CO,'20+'),(JP,'10-19'),(MS,'10-19')),
 bk('Ohio State','osu.edu','2023-24 + interns',(JP,'79'),(KY,'16-30'),(HU,'16-30')),
 bk('Fordham','fordham.edu','2025, #1 tie',(JP,'15'),(MS,'15'),(UB,'10'))],
 source='; '.join(f'{k}: {v}' for k,v in BANKSRC.items()),sourceLine="Each school's own career report or tool. Years differ, so compare banks inside a row, not schools. Order only = the school prints no count.",
 caption="JPMorgan is top 3 at all 10 of these schools. Which bank runs your school?\n\n#investmentbanking #jpmorgan #goldmansachs #college #finance"))
# Bekir (Dec 29, 2026): "Expand on all of these ideas" = the four city ads (superday, MD pay, LBO, non-target), two lists each. Ads lose, lists win, so each idea became lists.
# 1. MD pay. CEO pay, typical worker and the ratio are each bank's own SEC filing (2026 proxy, year 2025), read Dec 29, 2026. Capital One's filing was read through a search excerpt (ratio + worker pay); its CEO total is from two pay sites and matches the ratio.
ceo=lambda i,logo,bank,name,pay,wk,x:dict(rank=i,logo=logo,name=bank,sub=name,cells=[pay,wk,x])
add(dict(key='list-ceopay',format='list',layout='table',hook='BANK CEOS RANKED BY PAY',title='Bank CEOs vs <em>Their Workers</em>',titleSize=66,subtitle='2025 pay at 11 big U.S. banks',cols=['Bank','CEO pay','Typical worker','Times more'],bigCol=0,cellSize=31,bigSize=36,rowName=31,rowSub=21,rows=[
 ceo(1,'goldmansachs.com','Goldman Sachs','David Solomon','$118.9M*','$160,667','740x'),
 ceo(2,'citi.com','Citi','Jane Fraser','$95.8M*','$73,145','1,309x'),
 ceo(3,'wellsfargo.com','Wells Fargo','Charles Scharf','$94.5M*','$82,044','1,152x'),
 ceo(4,'capitalone.com','Capital One','Richard Fairbank','$65.0M*','$123,454','526x'),
 ceo(5,'jpmorganchase.com','JPMorgan','Jamie Dimon','$40.6M','$111,905','363x'),
 ceo(6,'morganstanley.com','Morgan Stanley','Ted Pick','$37.2M','$136,396','273x'),
 ceo(7,'bankofamerica.com','Bank of America','Brian Moynihan','$33.7M','$123,990','272x'),
 ceo(8,'pnc.com','PNC','Bill Demchak','$29.5M','$130,900','226x'),
 ceo(9,'usbank.com','U.S. Bank','Gunjan Kedia','$17.0M','$95,307','178x'),
 ceo(10,'huntington.com','Huntington','Steve Steinour','$12.1M','$89,658','135x'),
 ceo(11,'key.com','KeyBank','Chris Gorman','$11.5M','$91,077','127x')],
 source='2026 proxy statements (year 2025), CEO pay ratio pages. Goldman: https://www.goldmansachs.com/investor-relations/financials/proxy-statements/2026/proxy-statement.pdf | Citi: https://www.citigroup.com/rcs/citigpa/storage/public/Annual_Report/2025/2026-citi-proxy-statement.pdf | Wells Fargo: https://www.wellsfargo.com/assets/pdf/about/investor-relations/annual-reports/2026-proxy-statement.pdf | Capital One: https://www.sec.gov/Archives/edgar/data/927628/000119312526124131/d701179ddef14a.htm (CEO total $64,971,137 via https://www.salary.com/research/executive-compensation/capital-one-financial-corp-executive-salary) | JPMorgan: https://www.jpmorganchase.com/content/dam/jpmc/jpmorgan-chase-and-co/investor-relations/documents/proxy-statement2026.pdf | Morgan Stanley: https://www.morganstanley.com/content/dam/msdotcom/en/about-us-2026ams/2026_Proxy_Statement.pdf | Bank of America: https://www.sec.gov/Archives/edgar/data/70858/000119312526118929/d43888ddef14a1.pdf | PNC: https://investor.pnc.com/sec-filings/all-sec-filings/content/0001193125-26-102189/d62941ddef14a.htm | U.S. Bank: https://s203.q4cdn.com/711684571/files/doc_financials/2026/ar/US_Bancorp_Proxy_Statement_BookmarkPDF_ADA.pdf | Huntington: https://ir.huntington.com/regulatory-sec-filings/all-sec-filings/content/0001193125-26-103196/0001193125-26-103196.pdf | KeyBank: https://s23.q4cdn.com/646737342/files/doc_financials/2025/ar/KEY-2026-Proxy-Statement.pdf',
 sourceLine="From each bank's 2026 SEC filing. Typical worker = the middle one, all jobs. * = includes a one-time stock award. U.S. Bank CEO is scaled to a full year.",
 caption="What bank CEOs made in 2025 next to their typical worker. At Citi it's 1,309 to 1. Which one shocked you?\n\n#investmentbanking #goldmansachs #jpmorgan #finance #salary"))
sys.path.insert(0,B+'rankings'); from takehome import keep
k0=lambda v:f'${v/1e6:.2f}M'.replace('0M','M') if v>=1e6 else f'${v/1000:.0f}K'
def net(i,name,sub,pay): t=keep(pay); return dict(rank=i,name=name,sub=sub,cells=[k0(pay),k0(t['tax']),k0(t['keep']),f"{t['keep']/pay*100:.0f}%"])
add(dict(key='list-takehome',format='list',layout='table',hook='BANKER PAY AFTER NYC TAXES, RANKED',title='What Bankers <em>Really Keep</em>',titleSize=70,subtitle='Big bank pay in 2025, after every New York City tax',noLogo=True,rankHead='Step',cols=['Level','Pay','Taxes','You keep','Share'],bigCol=2,cellSize=33,bigSize=40,rowName=32,rows=[
 net(1,'Analyst 1','first job after college',160e3),net(2,'Associate 1','',280e3),net(3,'Associate 2','',339e3),net(4,'Associate 3','',450e3),net(5,'VP 1','',525e3),net(6,'VP 2','',580e3),net(7,'Exec. Director','',878e3),net(8,'MD, years 1-3','managing director',1.2e6),net(9,'MD, year 4+','',1.6e6)],
 source='Pay: Prospect Rock Partners 2025 survey of 866 bankers, big banks, as on https://mnaprep.com/tools/investment-banking-pay/ | Tax: our own math (social/rankings/takehome.py) on the official 2025 rules: https://www.irs.gov/filing/federal-income-tax-rates-and-brackets , https://www.irs.gov/instructions/i1040sca , https://www.tax.ny.gov/forms/html-instructions/2025/it/it201i-2025.htm',
 sourceLine='Pay: Prospect Rock survey of 866 bankers. Taxes: our math from 2025 IRS and New York rules. Single, lives in the city, no 401(k). Federal, state, city, Social Security, Medicare.',
 caption="A first-year analyst on $160K keeps about $105K in New York. A managing director on $1.6M keeps about half. Still worth it?\n\n#investmentbanking #salary #nyc #taxes #finance"))
# 2. LBO. Deal values with debt: Dealogic through the Reuters factbox (Sept 29, 2025) EA closed since. AES ($35.1B with debt, closed Dec 2, 2026) is out: the buyers paid 100% equity, no new debt, so it is not an LBO (8-K, Dec 2, 2026).
buy=lambda i,name,yr,price,who,then:dict(rank=i,name=name,sub=yr,cells=[price,who,then])
add(dict(key='list-biglbo',format='list',layout='table',hook='BIGGEST LEVERAGED BUYOUTS EVER',title='The <em>Biggest</em> Buyouts Ever',subtitle='Leveraged buyouts, price with debt included',noLogo=True,cols=['Company','Price','Who bought it','What happened'],bigCol=0,cellSize=25,bigSize=36,rowName=30,rows=[
 buy(1,'EA','2025 deal','$55B','PIF, Silver Lake, Affinity','Closed Aug 4, 2026'),
 buy(2,'Atlantia','2022 deal','$46.4B','Blackstone, Edizione','Now called Mundys'),
 buy(3,'TXU','2007 deal','$43.8B','KKR, TPG, Goldman Sachs','Bankrupt in 2014'),
 buy(4,'HCA','2006 deal','$32.7B','Bain, KKR, Merrill Lynch','Back on the stock market'),
 buy(5,'Medline','2021 deal','$30.0B','Blackstone, Carlyle, H&F','Public in Dec 2025'),
 buy(6,'Alltel','2007 deal','$27.9B','TPG, Goldman Sachs','Sold to Verizon'),
 buy(7,'First\u00a0Data','2007 deal','$27.7B','KKR','Bought by Fiserv in 2019'),
 buy(8,'Heinz','2013 deal','$27.5B','Berkshire Hathaway, 3G','Merged with Kraft in 2015'),
 buy(9,'Air Lease','2025 deal','$27.5B','Sumitomo, Apollo, Brookfield','Closed Apr 8, 2026'),
 buy(10,"Harrah's",'2006 deal','$27.4B','Apollo, TPG','Renamed Caesars'),
 buy(11,'Hilton','2007 deal','$25.8B','Blackstone','Public again in 2013')],
 source='Dealogic list, Reuters, Sept 29, 2025: https://ca.finance.yahoo.com/news/factbox-private-equity-sovereign-wealth-152333072.html | EA closed: https://www.ea.com/news/ea-announces-completion-of-acquisition | Why AES is not here (paid with equity only): https://app.edgar.tools/news/80e43163ee48d6c9 | Air Lease closed: https://avitrader.com/2026/04/09/sumitomo-completes-air-lease-take-over-creates-sumisho-air-lease/ | Medline IPO: https://www.cnbc.com/2025/12/17/medline-debuts-nasdaq-biggest-ipo-2025.html',
 sourceLine='Dealogic list via Reuters, Sept 2025. Other lists count debt a bit differently. Not here: real estate deals, and AES ($35.1B, 2026), bought with no new debt.',
 caption="The 11 biggest leveraged buyouts ever, debt included. One of the top 3 was bankrupt seven years later. Did you know which?\n\n#privateequity #lbo #investmentbanking #finance"))
stp=lambda i,name,plain,n,**k:dict(rank=i,name=name,cells=[plain,n],**k)
E0,E1,MULT,DEBT,DEBT1=10,13,10,60,30; P0,P1=E0*MULT,E1*MULT; EQ0,EQ1=P0-DEBT,P1-DEBT1; MOIC=EQ1/EQ0; IRR=MOIC**(1/5)-1; assert (P0,EQ0,P1,EQ1,MOIC)==(100,40,130,100,2.5) and .20<=IRR<.2025
add(dict(key='list-lbopath',format='list',layout='table',hook=f'LBO PATH: HOW ${EQ0}M BECOMES ${EQ1}M',title='An <em>LBO</em>, Step by Step',subtitle='One simple company, held for 5 years',noLogo=True,rankHead='Step',cols=['What happens','In plain words','The math'],bigCol=1,cellSize=28,bigSize=42,rowName=32,rows=[
 stp(1,'Find a company',f'It makes ${E0}M a year before interest, tax and depreciation',f'${E0}M'),
 stp(2,'Agree on a price',f'You pay {MULT} times that profit',f'${P0}M'),
 stp(3,'Borrow',"The company's own cash will pay this loan back",f'${DEBT}M'),
 stp(4,'Add your own cash','The rest of the price comes from you',f'${EQ0}M'),
 stp(5,'Grow the profit',f'Lower costs, more customers. ${E0}M a year turns into ${E1}M.',f'${E1}M'),
 stp(6,'Pay down the loan',f'Five years of spare cash cuts the ${DEBT}M loan in half',f'${DEBT1}M'),
 stp(7,'Sell it',f'Same {MULT} times price, bigger profit',f'${P1}M'),
 stp(8,'Clear the loan','The bank gets paid before you do',f'-${DEBT1}M'),
 stp(9,'Keep the rest',f'${EQ0}M in, ${EQ1}M out. {MOIC:.1f}x, or {IRR*100:.0f}% a year',f'${EQ1}M',hot=True)],
 source='Worked example, same method as our guide: https://mnaprep.com/guides/what-is-an-lbo/',
 sourceLine='Made-up company, real math. 2.5 times your money in 5 years = 20% a year. Fees and exit taxes left out to keep it simple.',
 caption="How a buyout firm turns $40M into $100M without a miracle. Save it for when they ask you to walk through an LBO.\n\n#lbo #privateequity #investmentbanking #finance"))
# 3. Superday. Answers are standard accounting and valuation; the easy-to-hard order is our own call and the slide says so.
ask=lambda i,q,a:dict(rank=i,name=q,cells=[a])
assert 10*(1-.25)==7.5 and 10-7.5==2.5 and round(1/(.08*.75),1)==16.7 and round((3**.2-1)*100)==25
add(dict(key='list-superdayq',format='list',layout='table',hook='SUPERDAY QUESTIONS, RANKED EASIEST TO HARDEST',hookSize=72,title='10 <em>Superday</em> Questions',subtitle='Easiest to hardest. How many can you do out loud?',noLogo=True,rankHead='No.',cols=['They ask','You say'],cellSize=27,rowName=27,rows=[
 ask(1,'What is EBITDA?','Earnings before interest, taxes, depreciation and amortization'),
 ask(2,'Name three ways to value a company','Similar public companies, past deals, and a DCF'),
 ask(3,'How do you go from equity value to enterprise value?','Add debt, preferred stock and minority interest. Subtract cash.'),
 ask(4,'How do the three statements connect?','Net income starts the cash flow statement. Ending cash lands on the balance sheet.'),
 ask(5,'Why borrow instead of selling stock?','Debt is usually cheaper, interest cuts your taxes, and owners keep their share'),
 ask(6,'Depreciation goes up $10. Tax is 25%. What moves?','Net income falls $7.50. Cash goes up $2.50.'),
 ask(7,'Which discount rate goes with unlevered cash flow?','WACC. For levered cash flow, use the cost of equity.'),
 ask(8,'A company at 20x earnings buys one at 10x, all stock. Good for EPS?','Yes. The buyer pays less for each dollar of profit, so EPS goes up.'),
 ask(9,'You put in $40M and get $120M in 5 years. What is the IRR?','3 times your money in 5 years is about 25% a year'),
 ask(10,'You borrow at 8%, tax is 25%. Highest P/E that still adds to EPS?','16.7x. The loan costs 6% after tax, and 1 divided by 6% is 16.7.')],
 source='Standard answers, as in our own guides: https://mnaprep.com/guides/',
 sourceLine='The order is our own call. Answers are the standard ones: no premium, fees or synergies in the deal questions.',
 caption="10 superday questions, easiest to hardest. What number did you get stuck on?\n\n#superday #investmentbanking #interview #finance #internship"))
day=lambda d,when,do,done:dict(rank=d,name=when,cells=[do,done])
add(dict(key='list-superdayplan',format='list',layout='table',hook='SUPERDAY IN 3 DAYS: THE STUDY PATH',title='Superday In <em>3 Days</em>',subtitle='What to do, and how you know you can stop',noLogo=True,rankHead='Day',cols=['When','Do this','Stop when'],cellSize=27,rowName=32,rows=[
 day(1,'Morning','Accounting. Run $10 of depreciation through all three statements.','You can do it out loud with no notes'),
 day(1,'Afternoon','Valuation. Comps, past deals, DCF, and equity to enterprise value.','You can say when each one is the wrong tool'),
 day(1,'Night','Your story. Why banking, why this bank, why you.','It fits in 90 seconds'),
 day(2,'Morning','Merger math and a simple LBO on paper.','You get the IRR without a calculator'),
 day(2,'Afternoon','One deal this bank worked on. Price, buyer, reason.','You have your own view on it'),
 day(2,'Night','Five short stories: team, conflict, failure, lead, pressure.','Each one ends with a result'),
 day(3,'Morning','Full mock interview, 30 minutes, with a real person.','You stop saying "um" before answers'),
 day(3,'Afternoon','Redo only what you missed in the mock.','You get each one right twice'),
 day(3,'Night','Two questions for each interviewer. Clothes out. Sleep.','Lights off by 11')],
 source='Our own study plan. Practice material: https://mnaprep.com/guides/',
 sourceLine='Our own plan, not a bank\'s. If you only have one day, do day 1 in the morning and the mock at night.',
 caption="Superday in 3 days? Here's what to do, block by block. Send it to the friend who just got the email.\n\n#superday #investmentbanking #interview #internship #finance"))
# 4. Non-target. Both from College Scorecard through social/rankings/moreschools.py (filters are written there).
ST={104151:('Arizona State','asu.edu'),100858:('Auburn','auburn.edu'),106397:('Arkansas','uark.edu'),110635:('UC Berkeley','berkeley.edu'),127060:('Denver','du.edu'),129242:('Fairfield','fairfield.edu'),130943:('Delaware','udel.edu'),131496:('Georgetown','georgetown.edu'),135726:('Miami','miami.edu'),139658:('Emory','emory.edu'),141574:('Hawaii','hawaii.edu'),142115:('Boise State','boisestate.edu'),145637:('Illinois','illinois.edu'),152080:('Notre Dame','nd.edu'),153269:('Drake','drake.edu'),155317:('Kansas','ku.edu'),157447:('N. Kentucky','nku.edu'),160755:('Tulane','tulane.edu'),161253:('Maine','umaine.edu'),163286:('Maryland','umd.edu'),164924:('Boston College','bc.edu'),170976:('Michigan','umich.edu'),174066:('Minnesota','umn.edu'),176017:('Ole Miss','olemiss.edu'),179867:('WashU','wustl.edu'),180461:('Montana State','montana.edu'),181002:('Creighton','creighton.edu'),182281:('UNLV','unlv.edu'),183044:('New Hampshire','unh.edu'),186867:('Stevens','stevens.edu'),187985:('New Mexico','unm.edu'),190415:('Cornell','cornell.edu'),199847:('Wake Forest','wfu.edu'),200280:('North Dakota','und.edu'),201645:('Case Western','case.edu'),207971:('Tulsa','utulsa.edu'),208822:('George Fox','georgefox.edu'),215062:('Penn','upenn.edu'),217402:('Providence','providence.edu'),218663:('South Carolina','sc.edu'),219356:('S. Dakota State','sdstate.edu'),221759:('Tennessee','utk.edu'),228246:('SMU','smu.edu'),230038:('BYU','byu.edu'),231174:('Vermont','uvm.edu'),234076:('Virginia','virginia.edu'),235316:('Gonzaga','gonzaga.edu'),238032:('West Virginia','wvu.edu'),240444:('Wisconsin','wisc.edu'),240727:('Wyoming','uwyo.edu'),
 168227:('Wentworth','wit.edu'),191241:('Fordham','fordham.edu'),151351:('Indiana','indiana.edu'),121150:('Pepperdine','pepperdine.edu'),233921:('Virginia Tech','vt.edu'),223232:('Baylor','baylor.edu'),192703:('Manhattan Univ.','manhattan.edu'),212054:('Drexel','drexel.edu'),171100:('Michigan State','msu.edu'),131283:('Catholic Univ.','catholic.edu'),186380:('Rutgers','rutgers.edu'),228723:('Texas A&M','tamu.edu')}
CSV=lambda f:list(csv.DictReader(open(B+'rankings/data/'+f,encoding='utf-8')))
FED2='U.S. Department of Education, College Scorecard data files (majors Oct 15, 2026; schools Nov 2, 2026): https://collegescorecard.ed.gov/data/ Method and filters: social/rankings/moreschools.py'
AK=dict(state='AK',pay=(53001*63+59334*48+56307*26)/137)  # University of Alaska Anchorage: business admin, accounting, marketing, weighted by graduates counted
bys=[dict(rank=r['state'],logo=ST[int(r['unitid'])][1],name=ST[int(r['unitid'])][0],sub=K(r['pay_1yr']),cells=[]) for r in CSV('bystate.csv')]+[dict(rank='AK',logo='uaa.alaska.edu',name='Anchorage*',sub=K(AK['pay']),cells=[])]
add(dict(key='list-bystate',format='list',layout='grid',hook='HIGHEST PAYING BUSINESS SCHOOL IN EVERY STATE',hookSize=88,title='<em>Best Paid</em> In Every State',subtitle='The school whose business grads earn the most, 1 year out',nameSize=26,rows=sorted(bys,key=lambda r:r['rank']),
 source=FED2,sourceLine='Only schools with 100+ business grads a year, so MIT (36) is out. * = Alaska has none that big. Pay: business majors with federal aid. Data: U.S. Dept. of Education.',
 caption=f"The business school with the best paid grads in every state, 1 year out. Did your state get it right?\n\n{TAGS} #collegedecision"))
opn=[r for r in CSV('openpay.csv') if r['name'] not in ('Rutgers University-Newark','Rutgers University-Camden')][:15]
add(dict(key='list-openpay',format='list',layout='table',hook='HIGHEST PAYING SCHOOLS THAT ACCEPT OVER HALF',hookSize=78,title='Easy To Get In, <em>Paid Well</em>',titleSize=66,subtitle='Colleges that let in over half, ranked by business grad pay',cols=['School','Let in','Pay, year 1','Pay, year 5'],bigCol=1,cellSize=31,bigSize=34,rowName=31,rows=[dict(rank=i,logo=ST[int(r['unitid'])][1],name=ST[int(r['unitid'])][0],cells=[PC(r['admit_rate']),K(r['pay_1yr']),K(r['pay_5yr'])]) for i,r in enumerate(opn,1)],
 source=FED2,sourceLine='Let in = the whole college, so the business program can be harder. Pay: business majors with federal aid, 100+ grads a year. Data: U.S. Dept. of Education.',
 caption=f"You don't need a 5% acceptance rate to get paid. 15 schools that let in over half, ranked by what business grads make.\n\n#nontarget {TAGS}"))
# ---- Career paths + more lists (Bekir, Dec 29, 2026: "career walk throughs ... private credit, banking, asset and wealth management, everything" and "make more lists like these") ----
# Every federal number below is read from rankings/data/careerpay.csv (rankings/careerpay.py). Never type one by hand.
CP={r['job']:r for r in CSV('careerpay.csv')}; CK=lambda k,star=5:'$'+str(int(float(CP[k]['median'])/1000+.5))+'K'+('*' if int(CP[k]['filings'])<star else '')
DOL='U.S. Department of Labor, LCA disclosure files FY2025 Q2-Q4 and FY2026 Q1 (full-time filings certified in 2025): https://www.dol.gov/agencies/eta/foreign-labor/performance Method: social/rankings/careerpay.py'
BASE='Median base salary firms filed with the U.S. Dept. of Labor in 2025. No bonus.'
def walk(key,hook,title,sub,cols,rows,src,line,cap,hot=(),**k):
    add(dict(dict(key='list-'+key,format='list',layout='table',hook=hook,hookSize=88,title=title,titleSize=64,subtitle=sub,noLogo=True,rankHead='Step',cols=cols,bigCol=len(cols)-2,cellSize=27,bigSize=40,rowName=31,rows=[dict(dict(rank=i,name=r[0],sub=r[1],cells=list(r[2:])),**({'hot':True} if i in hot else {})) for i,r in enumerate(rows,1)],source=src,sourceLine=line,caption=cap),**k))
W3=['Job','What you do','Pay']
HPC='https://www.heidrick.com/-/media/heidrickcom/publications-and-reports/2025-north-american-private-credit-investment-professional-compensation-survey.pdf'; HPE='https://www.heidrick.com/-/media/heidrickcom/publications-and-reports/north-america-pe-investment-professional-compensation-survey_2025.pdf'
walk('pathcredit','PRIVATE CREDIT CAREER PATH, RANKED BY PAY','The <em>Private Credit</em> Path','Salary + bonus. Steps 4 to 8 are firms over $25 billion',W3,[
 ('Banking internship','junior summer','Learn how a company pays its debt','–'),
 ('Analyst','first job','Model the loan. Can they pay it back?','<span style="white-space:nowrap">$190–285K</span>'),
 ('Associate','','Run the numbers, write the memo','<span style="white-space:nowrap">$275–425K</span>'),
 ('Vice president','4 to 7 years in','Run the deal day to day','$545K'),
 ('Principal','7 to 12 years in','Find borrowers, set the loan terms','$734K'),
 ('Managing director','10 to 20 years in','Bring in deals and close them','$1.24M'),
 ('Partner','20+ years in','Pick which loans the fund makes','$2.0M'),
 ('Managing partner','often a founder','Raise the money, run the firm','$3.7M')],
 'Steps 4-8: Heidrick & Struggles 2025 North American private credit survey (297 people, 2024 pay, averages): '+HPC+' Steps 2-3: RCQ Associates US Compensation Report 2026, asset-based private credit ranges: https://cdn.prod.website-files.com/63c0271d914c3b66dff68815/69e7dbc239ffd1dbc0d6e690_RCQ-Associates-US-Compensation-Report-2026.pdf',
 'Steps 4 to 8: Heidrick & Struggles 2025 survey, average 2024 pay. Steps 2 and 3: RCQ Associates 2026 ranges, asset-based credit.',
 'How you get from intern to running a private credit firm, and what each step pays. Which step would you stop at?\n\n#privatecredit #finance #careers #salary',hot=(8,),bigSize=34)
walk('pathasset','ASSET MANAGEMENT PATH AT BLACKROCK, RANKED BY PAY','The <em>Asset Management</em> Path','BlackRock, base salary at every title. Bonus comes on top',W3,[
 ('Summer internship','junior summer','Join one team: stocks, bonds, risk or clients','–'),
 ('Analyst','first job','Pull data, update models, prep meetings',CK('am.analyst')),
 ('CFA charter','3 exams','Study at night. Also takes 4,000 hours of work','–'),
 ('Associate','','Own a sector or a set of clients',CK('am.associate')),
 ('Vice president','','Lead projects, pitch your own ideas',CK('am.vp')),
 ('Director','','Run a team, answer for the results',CK('am.director')),
 ('Managing director','','Run a whole business line',CK('am.md')),
 ('CEO: Larry Fink','2025 total pay','Co-founded the firm in 1988','$37.7M')],
 DOL+' CEO: BlackRock 2026 proxy statement, summary compensation table: https://s24.q4cdn.com/856567660/files/doc_financials/2026/ar/BlackRock-Proxy-Statement-2026.pdf',
 BASE+' '+f"{sum(int(CP['am.'+k]['filings']) for k in 'analyst associate vp director md'.split())} BlackRock filings. * = only 2. CEO pay: 2026 proxy.",
 'Every step at the biggest asset manager in the world, and the base salary at each one. Did you expect more or less?\n\n#blackrock #assetmanagement #finance #careers #salary',hot=(8,),hookSize=80)
walk('pathwealth','WEALTH MANAGEMENT CAREER PATH, RANKED BY PAY','The <em>Wealth Management</em> Path','Typical total pay for financial planners in 2025',W3,[
 ('Internship','any summer','A bank wealth desk or a local firm','–'),
 ('SIE exam','while in school','Take it at 18. You don\'t need a job first','–'),
 ('Series 7 and 66','first months of work','Your firm signs you up. Now you can advise','–'),
 ('New planner','under 5 years in','Build plans, sit in on client meetings','$115K'),
 ('CFP license','exam + 6,000 hours','The one clients look for','–'),
 ('Planner','5 to 10 years in','Lead your own client meetings','$160K'),
 ('Senior planner','11 to 20 years in','Your own book of families','$255K'),
 ('Veteran','over 20 years in','Clients send you their friends','$360K'),
 ('Team leader','manages 5+ people','Your team serves the clients','$452K'),
 ('CEO: Mary Erdoes','JPMorgan wealth, 2025','Runs asset and wealth management','$29.5M')],
 'CFP Board 2026 Compensation Study (1,624 planners, 2025 total pay, medians): https://www.cfp.net/news/2026/06/heres-how-much-financial-planners-earned-in-2025 JPMorgan 2026 proxy statement, summary compensation table (Mary Callahan Erdoes, CEO, Asset & Wealth Management).',
 'CFP Board 2026 Compensation Study: medians, 1,624 planners. Job names in steps 4 to 9 are ours. Step 10: JPMorgan 2026 proxy statement.',
 'The finance job where pay grows with your client list. Every step of wealth management, exams included. Would you do it?\n\n#wealthmanagement #financialadvisor #finance #careers',hot=(10,))
walk('pathpe','PRIVATE EQUITY CAREER PATH, RANKED BY PAY','The <em>Private Equity</em> Path','Average salary + bonus. Small = under $500M, giant = $40B+',['Job','Small firm','Giant firm'],[
 ('Banking internship','junior summer','–','–'),
 ('Banking analyst','about 2 years','$160K*','$160K*'),
 ('PE interviews','while you still work in banking','–','–'),
 ('Associate','first PE job','$193K','$328K'),
 ('Vice president','runs the deal team','$296K','$604K'),
 ('Principal','finds and leads deals','$484K','$791K'),
 ('Partner','decides what the fund buys','$710K','$1.75M'),
 ('Partner\'s carry','their cut of the profits, on paper','$5.4M','$54.5M')],
 'Heidrick & Struggles 2025 North America private equity survey (2024 pay, averages; firms under $500M n = 21, $40B or more n = 48): '+HPE+' Banking analyst: Prospect Rock Partners 2025 IB Compensation Report.',
 'Heidrick & Struggles 2025 survey, 2024 pay: 21 people at small firms, 48 at giant ones. * = first year in banking, Prospect Rock 2025.',
 'Private equity pay from the banking years to partner. The last row is why people do it. Small firm or giant?\n\n#privateequity #finance #careers #salary',hot=(8,),bigCol=1,cellSize=38,rowName=33)
walk('pathconsult','CONSULTING CAREER PATH, RANKED BY PAY','The <em>Consulting</em> Path','Base salary at the big three. Bonus comes on top',['Job','McKinsey','BCG','Bain'],[
 ('Learn case interviews','you solve a business problem live','–','–','–'),
 ('Summer internship','junior summer','–','–','–'),
 ('Analyst','first job after college',CK('mck.1'),CK('bcg.1'),CK('bain.1')),
 ('Senior analyst','before business school',CK('mck.2'),CK('bcg.2'),CK('bain.2')),
 ('MBA','2 years, optional','–','–','–'),
 ('Consultant','first job after an MBA',CK('mck.3'),CK('bcg.3'),CK('bain.3')),
 ('Manager','runs the team',CK('mck.4'),CK('bcg.4'),CK('bain.4')),
 ('Associate partner','runs many teams, starts to sell',CK('mck.5'),CK('bcg.5'),CK('bain.5')),
 ('Partner','brings in the clients',CK('mck.6'),CK('bcg.6'),CK('bain.6'))],
 DOL,BASE+' Partners also share profits, so they make far more. * = under 5 filings.',
 'McKinsey, BCG and Bain base pay at every level, side by side. Which one would you pick?\n\n#consulting #mckinsey #bcg #bain #salary',hot=(9,),bigCol=9,cellSize=38,rowName=32)
walk('pathbig4','BIG 4 CAREER PATH, RANKED BY PAY','The <em>Big 4</em> Path','Base salary in audit and tax, first job to partner',['Job','Deloitte','KPMG','PwC'],[
 ('Accounting degree','','–','–','–'),
 ('Internship','busy season or summer','–','–','–'),
 ('Staff','first job',CK('dt.1'),CK('kpmg.1'),CK('pwc.1')),
 ('CPA license','4 exams, best done early','–','–','–'),
 ('Senior','runs the job day to day',CK('dt.2'),CK('kpmg.2'),CK('pwc.2')),
 ('Manager','runs a few clients',CK('dt.3'),CK('kpmg.3'),CK('pwc.3')),
 ('Senior manager','next in line for partner',CK('dt.4'),CK('kpmg.4'),CK('pwc.4')),
 ('Director','','–',CK('kpmg.5'),CK('pwc.5')),
 ('Principal','partner level, all services','–',CK('kpmg.6'),CK('pwc.6'))],
 DOL,'Median base salary filed with the U.S. Dept. of Labor in 2025. No bonus. EY leaves job titles out of its filings, so it\'s not here.',
 'Big 4 audit and tax pay at every level. EY hides its job titles, so it had to sit this one out. Worth the busy seasons?\n\n#big4 #accounting #cpa #salary',hot=(9,),bigCol=9,cellSize=38,rowName=32)
walk('pathtrading','SALES AND TRADING PATH, RANKED BY PAY','The <em>Sales & Trading</em> Path','Base salary on Wall Street trading floors. Bonus comes on top',W3,[
 ('Sophomore program','spring or summer','A short bank program that feeds the internship','–'),
 ('Summer analyst','junior summer','Try a few desks. Get one to want you back','–'),
 ('Analyst','first job','Send prices, fix trades, learn the desk',CK('st.analyst')),
 ('SIE, Series 7 and 63','first months','You need them to deal with clients','–'),
 ('Associate','','Your own small clients or trades',CK('st.associate')),
 ('Vice president','','Real risk or real accounts',CK('st.vp')),
 ('Director','','Your book, your profit number',CK('st.director')),
 ('Managing director','Morgan Stanley, all jobs','Run the desk',CK('ms.md')),
 ('Co-CEO: Troy Rohrbaugh','JPMorgan, 2025 total','Ran Global Markets first','$25.4M')],
 DOL+' Step 9: JPMorgan 2026 proxy statement, summary compensation table (Troy Rohrbaugh, Co-CEO, Commercial & Investment Bank).',
 BASE+f" {sum(int(CP['st.'+k]['filings']) for k in 'analyst associate vp director'.split())} trading and sales filings. Step 9: JPMorgan 2026 proxy.",
 'From sophomore program to running the trading floor. Base pay only, and the bonus can be bigger. Would you last on a desk?\n\n#trading #wallstreet #finance #careers #salary',hot=(9,))
walk('pathcorpfin','CORPORATE FINANCE PATH TO CFO, RANKED BY PAY','The Path To <em>CFO</em>','Base salary inside regular companies, not banks',W3,[
 ('Finance internship','junior summer','Budgets, reports and a lot of Excel','–'),
 ('Financial analyst','first job','Plan vs. actual, every month',CK('cf.fa')),
 ('Senior analyst','','Build the forecast yourself',CK('cf.sfa')),
 ('Finance manager','','Own one team\'s budget',CK('cf.fm')),
 ('Director of finance','','Own the whole plan',CK('cf.dir')),
 ('VP of finance','','Talk to lenders, prep the board',CK('cf.vp')),
 ('CFO','mostly small companies','Every dollar is your job',CK('cf.cfo')),
 ('CFO: Jeremy Barnum','JPMorgan, 2025 total','CFO of the biggest U.S. bank','$18.2M')],
 DOL+' Step 8: JPMorgan 2026 proxy statement, summary compensation table (Jeremy Barnum, CFO).',
 BASE+f" {sum(int(CP['cf.'+k]['filings']) for k in 'fa sfa fm dir vp cfo'.split()):,} filings from all kinds of companies. Step 8: JPMorgan 2026 proxy.",
 'You don\'t need Wall Street to end up a CFO. Every step inside a regular company and the base pay. Better deal than banking?\n\n#corporatefinance #cfo #finance #careers #salary',hot=(8,),hookSize=78)
walk('pathcommercial','COMMERCIAL BANKING PATH, RANKED BY PAY','The <em>Commercial Banking</em> Path','The bankers who lend to companies. Base salary, steps 4 to 6',W3,[
 ('Accounting classes','','Loans get paid from cash flow, so learn it','–'),
 ('Summer internship','junior summer','Sit with a loan team at a bank','–'),
 ('Credit training','first months of work','The bank teaches you to write up a loan','–'),
 ('Credit analyst','first job','Can this company pay us back?',CK('cb.analyst')),
 ('Relationship manager','or associate','Look after company clients',CK('cb.associate')),
 ('VP or director','','Bigger clients, bigger loans',CK('cb.senior')),
 ('Head: Scott Kleinman','Huntington, 2025 total','Runs commercial banking','$3.7M'),
 ('Co-CEO: Doug Petno','JPMorgan, 2025 total','Ran commercial banking for 12 years','$23.1M')],
 DOL+' Step 7: Huntington Bancshares 2026 proxy statement. Step 8: JPMorgan 2026 proxy statement (Douglas Petno, Co-CEO, Commercial & Investment Bank).',
 f"Median base salary filed with the U.S. Dept. of Labor in 2025, {sum(int(CP['cb.'+k]['filings']) for k in 'analyst associate senior'.split())} filings. No bonus. Steps 7 and 8: 2026 proxy statements.",
 'The bank job nobody posts about: lending to real companies. Every step and what it pays. Would you take it over IB?\n\n#commercialbanking #banking #finance #careers',hot=(8,))
_fc=[('Quant trading','big trading firms','q.trader',None),('Private equity','after 2 years in banking','pe.associate','pe.principal'),('Sales & trading','','st.analyst','st.vp'),('Consulting','McKinsey','mck.1','mck.4'),('Investment banking','','ib.analyst','ib.vp'),('Asset management','BlackRock','am.analyst','am.vp'),('Corporate finance','regular companies','cf.fa','cf.dir'),('Commercial banking','','cb.analyst','cb.senior'),('Big 4 audit and tax','','b4.1','b4.4'),('Financial advisor','','fa.advisor',None)]
_fc.sort(key=lambda r:-float(CP[r[2]]['median'])); assert [r[0] for r in _fc][:2]==['Quant trading','Private equity']
add(dict(key='list-startpay',format='list',layout='table',hook='FINANCE CAREERS RANKED BY STARTING SALARY',hookSize=88,title='First Job Pay, <em>Every Path</em>',titleSize=66,subtitle='Typical base salary in 2025, first job and a few promotions later',noLogo=True,cols=['Career','First job','VP or manager'],bigCol=0,cellSize=38,bigSize=46,rowName=34,rows=[dict(rank=i,name=n,sub=s,cells=[CK(a),CK(b) if b else '–']) for i,(n,s,a,b) in enumerate(_fc,1)],source=DOL,
 sourceLine='Median base salary firms filed with the U.S. Dept. of Labor in 2025. No bonus. PE = Apollo, KKR, Blackstone, Carlyle. – = too few filings.',
 caption='Ten finance careers, ranked by what the first job pays before bonus. Your major can lead to more than one. Which one are you going for?\n\n#finance #careers #salary #investmentbanking #consulting'))
_fd=sorted([(k[5:],float(r['median']),r) for k,r in CP.items() if k.startswith('fund.') and int(r['filings'])>=10 and float(r['median'])>=200000],key=lambda r:(-r[1],r[0]))
_rk=lambda v:(lambda n,c:('T' if c>1 else '')+str(n))(1+sum(x[1]>v for x in _fd),sum(x[1]==v for x in _fd))
FM=lambda v:'$'+(f'{float(v)/1000:.1f}'.rstrip('0').rstrip('.'))+'K'
_h=lambda v:int(float(v)/1000+.5); MH=lambda r:f"${_h(r['p25'])}K" if _h(r['p25'])==_h(r['p75']) else f"${_h(r['p25'])}–{_h(r['p75'])}K"
add(dict(key='list-quantpay',format='list',layout='table',hook='HIGHEST PAYING HEDGE FUNDS AND TRADING FIRMS',hookSize=82,title='Where The <em>Big Salaries</em> Are',titleSize=64,subtitle='Typical base salary, all jobs filed in 2025. Bonus comes on top',noLogo=True,cols=['Firm','Base salary','Middle half','Filings'],bigCol=0,cellSize=28,bigSize=38,rowName=32,rows=[dict(rank=_rk(v),name=n,cells=[FM(v),MH(r),r['filings']]) for n,v,r in _fd],source=DOL,
 sourceLine='Median base salary firms filed with the U.S. Dept. of Labor in 2025. Firms with 10+ filings and a median of $200K or more. T = tied.',
 caption='The hedge funds and trading firms with a typical base salary of $200K or more. That\'s before the bonus. Which one surprised you?\n\n#quant #hedgefund #trading #finance #salary'))
ST.update({151351:('Indiana','indiana.edu'),153658:('Iowa','uiowa.edu'),181464:('Nebraska','unl.edu'),204796:('Ohio State','osu.edu'),209551:('Oregon','uoregon.edu'),214777:('Penn State','psu.edu'),243780:('Purdue','purdue.edu'),123961:('USC','usc.edu'),236948:('Washington','washington.edu'),100751:('Alabama','ua.edu'),134130:('Florida','ufl.edu'),139959:('Georgia','uga.edu'),157085:('Kentucky','uky.edu'),159391:('LSU','lsu.edu'),176080:('Mississippi State','msstate.edu'),178396:('Missouri','missouri.edu'),207500:('Oklahoma','ou.edu'),228778:('Texas','utexas.edu'),217882:('Clemson','clemson.edu'),134097:('Florida State','fsu.edu'),139755:('Georgia Tech','gatech.edu'),157289:('Louisville','louisville.edu'),199120:('North Carolina','unc.edu'),199193:('NC State','ncsu.edu'),215293:('Pitt','pitt.edu'),196413:('Syracuse','syracuse.edu'),104179:('Arizona','arizona.edu'),132903:('UCF','ucf.edu'),201885:('Cincinnati','uc.edu'),126614:('Colorado','colorado.edu'),225511:('Houston','uh.edu'),153603:('Iowa State','iastate.edu'),155399:('Kansas State','k-state.edu'),207388:('Oklahoma State','okstate.edu'),228875:('TCU','tcu.edu'),229115:('Texas Tech','ttu.edu'),230764:('Utah','utah.edu'),150163:('Butler','butler.edu'),129020:('UConn','uconn.edu'),144740:('DePaul','depaul.edu'),239105:('Marquette','marquette.edu'),195809:("St. John's",'stjohns.edu'),186584:('Seton Hall','shu.edu'),216597:('Villanova','villanova.edu'),206622:('Xavier','xavier.edu')})
FED3='U.S. Department of Education, College Scorecard data files (majors Oct 15, 2026; schools Nov 2, 2026): https://collegescorecard.ed.gov/data/ Method: social/rankings/majorpay.py'
for c,k,tag,no,q in (('Big Ten','bigtenpay','#bigten','Northwestern and UCLA have no undergrad business school. ','Is your school too low?'),('SEC','secpay','#sec','Vanderbilt has no undergrad business school. ','Who is number one in your house?'),('ACC','accpay','#acc','Duke and Stanford have no undergrad business school. ','Who got robbed?'),('Big 12','big12pay','#big12','','Did your school beat its rival?'),('Big East','bigeastpay','#bigeast','','Is number one a surprise?')):
    rs=[r for r in CSV('confpay.csv') if r['conference']==c]
    add(dict(key='list-'+k,format='list',layout='table',hook=f'{c.upper()} BUSINESS SCHOOLS RANKED BY PAY',hookSize=88,title=f'{c}, <em>Ranked By Pay</em>',titleSize=66,subtitle='What business grads make 1 year and 5 years after college',cols=['School','Pay, year 1','Pay, year 5'],bigCol=0,cellSize=32,bigSize=40,rowName=32,rows=[dict(rank=int(r['rank']),logo=ST[int(r['unitid'])][1],name=ST[int(r['unitid'])][0],cells=[K(r['pay_1yr']),K(r['pay_5yr']) if r['pay_5yr'] else '–'],**({'badge':BADGE['Washington']} if r['unitid']=='236948' else {})) for r in rs],source=FED3,
     sourceLine=no+'Median pay of business majors who had federal aid. '+('– = not reported. ' if any(not r['pay_5yr'] for r in rs) else '')+'Data: U.S. Dept. of Education, 2026.',
     caption=f"{'The ' if c!='Big 12' else ''}{c} ranked by what business grads actually get paid, not by reputation. {q}\n\n{tag} {TAGS}"))
MJ={r['cip']:r for r in CSV('majorpay.csv')}; MN={'1107':'Computer science','1409':'Computer engineering','1101':'Computer & info sciences','1410':'Electrical engineering','1435':'Industrial engineering','2705':'Statistics','1407':'Chemical engineering','1402':'Aerospace engineering','1510':'Construction engineering tech','1405':'Biomedical engineering','5220':'Construction management','1104':'Information science','1419':'Mechanical engineering','1401':'General engineering','1110':'IT administration','5208':'Finance','4901':'Aviation','4506':'Economics',
 '5212':'Information systems (MIS)','5213':'Management & actuarial science','5206':'Business economics','5203':'Accounting','5211':'International business','5214':'Marketing','5210':'Human resources','5201':'General business','5202':'Business administration','5207':'Entrepreneurship','5209':'Hospitality'}
def majors(ids,hot): return [dict(dict(rank=i,name=MN[c],cells=[K(MJ[c]['pay_5yr']),K(MJ[c]['pay_1yr'])]),**({'hot':True} if c in hot else {})) for i,c in enumerate(ids,1)]
_all=[r['cip'] for r in CSV('majorpay.csv')][:18]
MLINE='Average of every college\'s median, weighted by grads counted. Majors with 2,000+ counted. Grads who had federal aid. Data: U.S. Dept. of Education.'
add(dict(key='list-majors',format='list',layout='table',hook='HIGHEST PAYING COLLEGE MAJORS, RANKED',hookSize=92,title='<em>Best Paid</em> College Majors',titleSize=66,subtitle='What grads make 5 years after a bachelor\'s degree',noLogo=True,cols=['Major','Pay, year 5','Pay, year 1'],bigCol=0,cellSize=30,bigSize=38,rowName=31,rows=majors(_all,('5208','4506')),source=FED3,sourceLine=MLINE,
 caption='The 18 best paid college majors 5 years out. Finance and economics both made it, just not where you think. Is yours here?\n\n#collegemajors #college #salary #finance'))
_bz=sorted('5208 4506 5212 5213 5206 5203 5211 5214 5210 5201 5202 5207 5209 5220'.split(),key=lambda c:-int(MJ[c]['pay_5yr']))
add(dict(key='list-bizmajors',format='list',layout='table',hook='BUSINESS MAJORS RANKED BY PAY',hookSize=100,title='<em>Business Majors</em>, By Pay',titleSize=66,subtitle='What grads make 5 years after a bachelor\'s degree',noLogo=True,cols=['Major','Pay, year 5','Pay, year 1'],bigCol=0,cellSize=33,bigSize=42,rowName=33,rows=majors(_bz,('5208',)),source=FED3,sourceLine='Grads who had federal aid, every college averaged. The government counts construction management as business. Data: U.S. Dept. of Education.',
 caption='Same business school, very different paychecks. 14 business majors ranked by pay 5 years out. Would you switch?\n\n#businessmajor #finance #accounting #marketing #college'))
# ---- 3D pay map (Bekir, Dec 29, 2026: "Where finance majors make the most in each state" + "I value the graphics"). Numbers: rankings/finstates.py. Order: this file, gen/usmap/place.py <spec>, gen/usmap/paymap.py <spec> <map.img>, listpost.js. ----
ST.update({122931:('Santa Clara','scu.edu'),171100:('Michigan State','msu.edu'),183239:('Saint Anselm','saintanselmhawks.com'),186380:('Rutgers','rutgers.edu'),188030:('New Mexico St.','nmstatesports.com'),191241:('Fordham','fordham.edu'),204024:('Miami (Ohio)','miamioh.edu'),209807:('Portland State','goviks.com'),219471:('South Dakota','usd.edu'),233921:('Virginia Tech','vt.edu')})
TEAM={'GA':'georgiadogs.com','LA':'tulanegreenwave.com','SC':'gamecocksonline.com','HI':'hawaiiathletics.com'}  # sharper marks than the 48 px ones
SN=dict(zip('AL AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VA WA WV WI WY'.split(),'Alabama|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Washington, D.C.|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Virginia|Washington|West Virginia|Wisconsin|Wyoming'.split('|')))
ST.update({102553:('UA Anchorage','goseawolves.com'),127565:('MSU Denver','msudenver.edu'),129020:('UConn','uconn.edu'),134097:('Florida State','fsu.edu'),142522:('BYU-Idaho','byui.edu'),159391:('LSU','lsu.edu'),178396:('Missouri','missouri.edu'),182290:('Nevada','nevadawolfpack.com'),183026:('Southern NH','snhupenmen.com'),187134:('TCNJ','tcnjathletics.com'),
 196079:('Binghamton','binghamton.edu'),199193:('NC State','ncsu.edu'),209542:('Oregon State','osubeavers.com'),211291:('Bucknell','bucknell.edu'),219383:('Sioux Falls','usfcougars.com'),220978:('Middle Tenn.','mtsu.edu'),223232:('Baylor','baylor.edu'),230852:('Champlain','champlain.edu'),238032:('West Virginia','wvu.edu'),239105:('Marquette','marquette.edu')}); SN.update(AK='Alaska',MT='Montana',VT='Vermont')
def staterows(f):                                            # one row per state, best paid first. A home pick (Ohio State) gets a star, and the note names the real top school
    rs=sorted((dict(r,unitid=r['pick_unitid'],pay_1yr=r['pick_pay'],true=r) if r['pick_unitid'] else r for r in CSV(f)),key=lambda r:-int(r['pay_1yr'])); oh=next(r['true'] for r in rs if 'true' in r)
    logo=lambda r:TEAM[r['state']] if r['state'] in TEAM and int(r['unitid']) in (139959,160755,218663,141574) else ST[int(r['unitid'])][1]
    return [dict(dict(state=r['state'],place=SN[r['state']],logo=logo(r),name=ST[int(r['unitid'])][0]+('*' if 'true' in r else ''),pay=K(r['pay_1yr'])+('*' if 'true' in r else ''),v=int(r['pay_1yr'])/1000,cells=[K(r['pay_1yr'])]),**({'badge':BADGE['Washington']} if r['state']=='WA' else {})) for r in rs],'* Ohio State is our home pick; '+ST[int(oh['unitid'])][0]+' tops Ohio at '+K(oh['pay_1yr'])+'.'
def statemap(ident,major,f,hot,caption,missing,sub,hs=78,**m):       # major = 'Finance' | 'Accounting'; m = what changes on the picture (colors, breaks, key, side, notes)
    rows,oh=staterows(f); M=dict(img=f'social/gen/usmap/{ident[5:]}.jpg',labels=f'social/gen/usmap/{ident[5:]}.labels.json',big={'TX':64,'CA':54},sidePx=[38,23],w=1080,h=1350,tilt=27,scale=1.06,cx=487,cy=305,sx=505,sy=606,full=155,max=155,values={r['state']:r['v'] for r in rows}); M.update(m)
    add(dict(key=ident,format='list',layout='map',askedHook=True,hook=f'THE COLLEGE WHERE {major.upper()} MAJORS MAKE THE MOST IN EACH STATE',hookSize=hs,title=f'Where {major} Majors<br>Make The <em>Most</em> In Each State',titleSize=70,subtitle='Median pay 1 year after graduation. Taller state = bigger pay',rows=rows,map=M,
     why=dict(layout='grid',dark=M.get('theme',True),title='<em>Every State</em>, Ranked',subtitle=sub,nameSize=22,rows=[dict(rank=1+sum(x['v']>r['v'] for x in rows),logo=r['logo'],name=r['name'],sub=r['place'],right=r['pay'],hot=r['v']>=hot,**({'badge':r['badge']} if 'badge' in r else {})) for r in rows],sourceLine=oh+' '+missing+' Data: U.S. Dept. of Education.'),
     source=FED3.replace('majorpay.py','finstates.py'),sourceLine=oh+f' {major} degrees, grads with federal aid, 30+ counted. Data: U.S. Dept. of Education.',caption=caption))
statemap('list-finmap','Finance','finstates.csv',100,'The best paying finance program in every state, 1 year out (Ohio is our home pick). Only 5 break $100K. Did your state surprise you?\n\n#financemajor #businessschool #college #finance #salary','Not here: schools with no separate finance number, like Michigan, UVA and Berkeley.','The best paid finance program in each state, 1 year after graduation',
 breaks=[60,70,80,100],colors=['#173668','#2A5FAE','#4F92E0','#BBD9F8','#F2A516'],blank='#39435A',ink=['#fff','#fff','#071A3C','#071A3C','#071A3C'],key=[['#24497F','Under $60K'],['#3B72C4','$60–70K'],['#6BA5E6','$70–80K'],['#D3E3F4','$80–100K'],['#F7A92B','$100K+']],
 side={'NH':[846,300],'MA':[1032,436,'v'],'RI':[966,530,8],'CT':[966,580,15],'NJ':[966,630,21],'DE':[966,680,21],'MD':[966,730,21],'DC':[966,780,21],'HI':[250,884]},notes=[[108,806,'no number'],[318,395,'no number']])
_ab={r['state']:int(r['pay_1yr']) for r in CSV('acctstates.csv')}; _fb={r['state']:int(r['pay_1yr']) for r in CSV('finstates.csv')}; ACCWINS=sum(_ab[s]>_fb[s] for s in _ab if s in _fb)  # states where the top accounting program out-earns the top finance one (real top schools, not home picks)
statemap('list-acctmap','Accounting','acctstates.csv',79.5,f'The best paying accounting program in every state, 1 year out (Ohio is our home pick). In {ACCWINS} states it beats the best finance program. Is yours one of them?\n\n#accounting #accountingmajor #cpa #college #salary','Not here: schools with no separate accounting number, like Michigan, UVA and Indiana.',f'In {ACCWINS} states, the top accounting school out-earns the top finance school',
 breaks=[59.5,64.5,69.5,79.5],colors=['#06402C','#0B7A50','#1FB878','#93EFC0','#F2A516'],blank='#39434A',ink=['#fff','#fff','#04251A','#04251A','#04251A'],floor='#05150F',theme=dict(tag='#05251A',card='16,66,46',card2='5,28,20',ft='3,17,12',bg='#05150F',dim='#A9CDBB'),key=[['#0E5239','Under $60K'],['#1A8C5E','$60–64K'],['#4CC68D','$65–69K'],['#BFDFCE','$70–79K'],['#F7A92B','$80K+']],
 full=200,sy=622,side={'VT':[770,318],'NH':[888,290],'MA':[1032,441,'v'],'RI':[966,530,8],'CT':[966,580,15],'NJ':[966,630,21],'DE':[966,680,21],'MD':[966,730,21],'HI':[250,884]},notes=[[318,395,'no number']])
# ---- Schools with the most finance majors (backlog, Dec 31, 2026). Counts: guides/_src/degrees.json, never typed. It holds only our 210 schools, but fin_rk is the place among ALL 697 U.S. colleges in the federal file,
# so the assert below is what lets the slide say "in the country": every national place from 1 to 20 must be one of ours. ----
DG=json.load(open(os.path.dirname(B.rstrip('/'))+'/guides/_src/degrees.json',encoding='utf-8')); _sid=json.load(open(os.path.dirname(B.rstrip('/'))+'/guides/_src/scorecard.json',encoding='utf-8'))['schools']
ST.update({190512:('Baruch','athletics.baruch.cuny.edu'),133951:('FIU','fiusports.com'),137351:('South Florida','gousfbulls.com'),240444:('Wisconsin','wisc.edu')})
_fm=sorted(((v['fin_rk'],k,v) for k,v in DG['schools'].items() if v.get('fin_rk',999)<=20),key=lambda x:x[0]); assert [x[0] for x in _fm]==list(range(1,21)),'a school we do not track is in the national top 20'
add(dict(key='list-finmajors',format='list',layout='table',hook='SCHOOLS WITH THE MOST FINANCE MAJORS',hookSize=96,title='Most <em>Finance Majors</em>',titleSize=74,headH=212,subtitle=f"Finance bachelor's degrees in one year, {DG['year']}. Top 20 in the U.S.",cols=['School','Finance degrees','Share of grads','All grads'],bigCol=0,cellSize=28,bigSize=34,rowName=29,rowLogo=40,
 rows=[dict(rank=n,logo=ST[int(_sid[k]['id'])][1],name=ST[int(_sid[k]['id'])][0],cells=[N0(v['fin']),PC(v['fin']/v['all']),N0(v['all'])],**({'hot':True} if n==1 else {})) for n,k,v in _fm],
 source='U.S. Department of Education, IPEDS Completions 2023-24 (C2024_A), bachelor\'s degrees, CIP 52.08, first and second majors: https://nces.ed.gov/ipeds/datacenter/data/C2024_A.zip',
 sourceLine=f"Bachelor's degrees filed as finance, double majors included, {_fm[0][2]['fin_of']} colleges. Schools that file finance under general business aren't counted. Data: U.S. Dept. of Education.",
 caption="Ohio State gives out the most finance degrees in the country. At Baruch it's almost 1 in 4 grads. Where's your school?\n\n#financemajor #businessschool #college #finance"))
def used(): return {os.path.basename(f)[:-5]:f.replace(os.sep,'/').split('/')[-2] for f in sorted(glob.glob(B+'list/*/list-*.json'))}
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)!=2 or a[0] not in LISTS:
        u=used(); [print(f"{k:16} {len(d['rows']):3} rows  {'used '+u[k] if k in u else 'READY':16} {d['hook']}") for k,d in LISTS.items()]; sys.exit(0 if not a else 2)
    sys.path.insert(0,B+'studio'); from copygate import list_gate,slide1_score  # slide 1 must be 5/5 and the list gate clean, or no spec is written
    pts,miss=slide1_score(LISTS[a[0]]['hook'],LISTS[a[0]]); ok,why=list_gate(LISTS[a[0]]); print(f'SLIDE 1 HOOK: {pts}/5',file=sys.stderr)
    if not ok: print('LIST GATE: FAIL -> '+'; '.join(why),file=sys.stderr); sys.exit(3)
    p=B+f'list/{a[1]}/{a[0]}.json'; os.makedirs(os.path.dirname(p),exist_ok=True)
    json.dump(LISTS[a[0]],open(p,'w',encoding='utf-8',newline='\n'),ensure_ascii=False,indent=1); print(p)

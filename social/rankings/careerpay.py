"""Base salary by job title, from every full-time work-visa wage filing certified in calendar 2025 (U.S. Department of Labor, LCA disclosure files FY2025 Q2-Q4 + FY2026 Q1).
  python3 social/rankings/careerpay.py <folder with the four files saved as .csv>  -> data/careerpay.csv (one row per job: how many filings, the median, the middle half)
Files: https://www.dol.gov/agencies/eta/foreign-labor/performance (LCA_Disclosure_Data_FY2025_Q2/Q3/Q4 and FY2026_Q1).
What it is: the yearly BASE salary the employer swore to pay. No bonus, no carry. What it is not: a survey. Fewer than 5 filings = shown with a star on the slide.
Titles match whole, so "Senior Director" never lands in "Director". (...) after a title is ignored."""
import sys,os,glob,csv,re
B=os.path.dirname(os.path.abspath(__file__))+'/data/careerpay.csv'
MS='MORGAN STANLEY'; BK=r'\bBANK|JPMORGAN|JP MORGAN|CITIGROUP|WELLS FARGO|TRUIST|CAPITAL ONE|BANCORP|MUFG|RABO|BOFA'; NB='FOOD|BLOOD|DATA|BANKRATE|BANKERS LIFE|WORLD BANK|BANKERS HEALTH'
DL='GOLDMAN|MORGAN STANLEY|JPMORGAN|J\\.?P\\.? MORGAN|BOFA|BANK OF AMERICA|MERRILL|CITIGROUP|CITIBANK|BARCLAYS|UBS|DEUTSCHE|JEFFERIES|EVERCORE|\\bRBC|ROYAL BANK|WELLS|PIPER|STIFEL|COWEN|TD SEC|TORONTO|BERNSTEIN|BLAIR|RAYMOND JAMES|NOMURA|MIZUHO|\\bBNP|HSBC|CANTOR|OPPENHEIMER|BAIRD|TRUIST SEC|KEYBANC|GUGGENHEIM|MUFG|SOCIETE|NATIXIS|SUMITOMO|BMO|SCOTIA|MACQUARIE'
AM='BLACKROCK|VANGUARD GROUP|^FMR|FIDELITY MAN|T\\.? ?ROWE|PACIFIC INVESTMENT MAN|WELLINGTON MAN|CAPITAL GROUP|CAPITAL RESEARCH|INVESCO|FRANKLIN TEMP|ALLIANCEBERN|MASSACHUSETTS FINANCIAL SER|DIMENSIONAL FUND|NEUBERGER|NUVEEN|PGIM|LOOMIS'
PE='KOHLBERG KRAVIS|^KKR|APOLLO (GLOBAL|MANAGEMENT|CAPITAL)|BLACKSTONE|CARLYLE'; HFT='^JANE STREET|^IMC (AMER|FINAN|TRAD|CHIC)|^OPTIVER|^AKUNA|^JUMP TRAD|CITADEL SECUR|FIVE RINGS|TOWER RESEARCH|HUDSON RIVER TRAD|SUSQUEHANNA|^DRW'
CB='credit analyst|corporate bank|commercial bank|relationship manager|commercial credit|corporate lending|commercial lend'; TR=r'\btrader|trading|sales & trading|sales and trading'
TX='software|engineer|developer|tech|data|quant|model|product|digital|risk|compliance|crypto|marketing|system|applic|cyber|design|program|retail'
SX='software|engineer|developer|tech|support|product|user|experience|applied|cyber|quant|operations|services|application|lead|model|risk|\\brev\\b|strats?$'
x=lambda *t:'^('+'|'.join(t)+')$'
# key: employer pattern, title pattern, title must not contain, SOC code, employer must not contain
J={'am.analyst':('BLACKROCK',x('analyst')),'am.associate':('BLACKROCK',x('associate')),'am.vp':('BLACKROCK',x('vice president')),'am.director':('BLACKROCK',x('director')),'am.md':('BLACKROCK',x('managing director')),
 'mck.1':('MCKINSEY',x('business analyst')),'mck.2':('MCKINSEY',x('senior business analyst')),'mck.3':('MCKINSEY',x('associate')),'mck.4':('MCKINSEY',x('engagement manager')),'mck.5':('MCKINSEY',x('associate partner')),'mck.6':('MCKINSEY',x('partner')),
 'bcg.1':('BOSTON CONSULTING',x('associate')),'bcg.2':('BOSTON CONSULTING',x('senior associate')),'bcg.3':('BOSTON CONSULTING',x('consultant')),'bcg.4':('BOSTON CONSULTING',x('project leader')),'bcg.5':('BOSTON CONSULTING',x('principal')),'bcg.6':('BOSTON CONSULTING',x('partner')),
 'bain.1':('^BAIN & COMP',x('associate consultant')),'bain.2':('^BAIN & COMP',x('senior associate consultant')),'bain.3':('^BAIN & COMP',x('consultant')),'bain.4':('^BAIN & COMP',x('manager')),'bain.5':('^BAIN & COMP',x('associate partner')),'bain.6':('^BAIN & COMP',x('partner')),
 'kpmg.1':('^KPMG',x('associate','associate, tax'),'','13-2011'),'kpmg.2':('^KPMG',x('senior associate'),'','13-2011'),'kpmg.3':('^KPMG',x('manager'),'','13-2011'),'kpmg.4':('^KPMG',x('senior manager'),'','13-2011'),'kpmg.5':('^KPMG',x('director'),'','13-2011'),'kpmg.6':('^KPMG',x('principal')),
 'pwc.1':('PRICEWATER|^PWC',x('associate'),'','13-2011'),'pwc.2':('PRICEWATER|^PWC',x('senior associate'),'','13-2011'),'pwc.3':('PRICEWATER|^PWC',x('manager'),'','13-2011'),'pwc.4':('PRICEWATER|^PWC',x('senior manager'),'','13-2011'),'pwc.5':('PRICEWATER|^PWC',x('director'),'','13-2011'),'pwc.6':('PRICEWATER|^PWC',x('principal')),
 'dt.1':('^DELOITTE',x('audit & assurance assistant','tax consultant'),'','13-2011'),'dt.2':('^DELOITTE',x('audit & assurance senior','tax senior'),'','13-2011'),'dt.3':('^DELOITTE',x('audit & assurance manager','tax manager'),'','13-2011'),'dt.4':('^DELOITTE',x('audit & assurance senior manager','tax senior manager'),'','13-2011'),
 'b4.1':('^KPMG|PRICEWATER|^PWC|^DELOITTE',x('associate','associate, tax','audit & assurance assistant','tax consultant'),'','13-2011'),'b4.4':('^KPMG|PRICEWATER|^PWC|^DELOITTE',x('senior manager','audit & assurance senior manager','tax senior manager'),'','13-2011'),
 'cf.fa':('',x('financial analyst','financial analyst i','finance analyst')),'cf.sfa':('','^(senior|sr\\.?) (financial|finance) analyst$'),'cf.fm':('',x('finance manager','financial manager')),'cf.dir':('',x('director of finance','finance director','director,? finance','financial director')),'cf.vp':('','^(vp|vice president),? (of )?finance$'),'cf.cfo':('',x('chief financial officer','cfo')),
 'st.analyst':(DL,'analyst','associate|vice|director|'+SX,'',0,TR),'st.associate':(DL,'associate','vice|director|assistant|'+SX,'',0,TR),'st.vp':(DL,'vice president|^vp','assistant|director|'+SX,'',0,TR),'st.director':(DL,'director','managing|'+SX,'',0,TR),'ms.md':(MS,x('managing director')),
 'cb.analyst':(BK,'analyst','associate|vice|director|senior|sr\\b|'+TX,'',NB,CB),'cb.associate':(BK,'associate|^(commercial |corporate )?(banking )?relationship manager','vice|director|'+TX,'',NB,CB),'cb.senior':(BK,'vice president|^vp|director','assistant|managing|'+TX,'',NB,CB),
 'ib.analyst':(DL,'analyst','senior|associate|vice|director|'+SX,'',0,'investment bank|\\bgib\\b|global investment'),'ib.associate':(DL,'associate','senior|vice|director|'+SX,'',0,'investment bank|\\bgib\\b|global investment'),'ib.vp':(DL,'vice president','assistant|director|'+SX,'',0,'investment bank'),
 'amx.analyst':(AM,x('analyst')),'amx.vp':(AM,x('vice president')),'pe.associate':(PE,x('associate')),'pe.principal':(PE,x('principal')),'q.trader':(HFT,'trader','senior|sr\\.? |head|director|vice|'+SX),
 'er.associate':(DL,x('research associate','equity research associate','associate - research','associate, research','associate, equity research','associate, research analyst')),'er.vp':(DL,'vice president.*research','assistant|director|'+SX),
 'fa.advisor':('',x('financial advisor','personal financial advisor','associate financial advisor'))}
FUND={'Jane Street':'^JANE STREET','Five Rings':'^FIVE RINGS','Citadel Securities':'^CITADEL SECUR','Citadel':'^CITADEL (AMERICAS|ENTERPRISE|INVEST)','D. E. Shaw':'^D\\.? ?E\\.? SHAW & CO','Two Sigma':'^TWO SIGMA','Jump Trading':'^JUMP (TRAD|OP)','IMC Trading':'^IMC (AMER|FINAN|TRAD|CHIC)','Point72':'^POINT72|^CUBIST','Balyasny':'^BALYASNY|^ATLAS TECHNOLOGY GROUP','Schonfeld':'^SCHONFELD','Hudson River Trading':'^HUDSON RIVER TRAD|^HRT (RESEARCH|CR|TECH)','Squarepoint':'^SQUAREPOINT','Tower Research':'^TOWER RESEARCH','Verition':'^VERITION','Bridgewater':'^BRIDGEWATER ASSOC','Optiver':'^OPTIVER','DRW':'^DRW','Laurion':'^LAURION CAP','Brevan Howard':'^BREVAN HOWARD','Hudson Bay':'^HUDSON BAY CAP','CTC Trading':'^CTC TRADING','Walleye':'^WALLEYE CAP','Belvedere':'^TEAM BELVEDERE','AQR':'^AQR CAP','ExodusPoint':'^EXODUSPOINT','Akuna Capital':'^AKUNA','Susquehanna':'^SUSQUEHANNA INTERNATIONAL','WorldQuant':'^WORLDQUANT','Marshall Wace':'^MARSHALL WACE','Tudor':'^TUDOR INV','Radix Trading':'^RADIX TRAD','Arrowstreet':'^ARROWSTREET','Acadian':'^ACADIAN ASSET','Virtu':'^VIRTU (FINANCIAL|AMER)'}
def load(folder):
    import pandas as pd
    d=pd.concat([pd.read_csv(f,dtype=str) for f in sorted(glob.glob(folder+'/FY*.csv'))])
    d=d[d.CASE_STATUS.str.startswith('Certified',na=False)&(d.FULL_TIME_POSITION=='Y')].drop_duplicates('CASE_NUMBER')
    d['w']=pd.to_numeric(d.WAGE_RATE_OF_PAY_FROM.str.replace(r'[$,]','',regex=True),errors='coerce')*d.WAGE_UNIT_OF_PAY.map({'Year':1,'Hour':2080,'Week':52,'Month':12,'Bi-Weekly':26}); d=d[d.w.between(30000,3e6)].copy()
    d['e']=d.EMPLOYER_NAME.str.upper().str.strip(); d['t']=d.JOB_TITLE.str.lower().str.replace(r'\s*\([^)]*\)\s*$','',regex=True).str.replace(r'\s+',' ',regex=True).str.strip(); d['s']=d.SOC_CODE.str[:7]; return d
def pick(d,emp,title,bad='',soc='',nemp=0,must=''):
    m=d.t.str.contains(title,na=False)
    for col,p,want in ((d.e,emp,1),(d.t,must,1),(d.t,bad,0),(d.e,nemp,0)):
        if p: m&=col.str.contains(p,na=False)==bool(want)
    return d[m&(d.s==soc)] if soc else d[m]
if __name__=='__main__':
    import warnings; warnings.filterwarnings('ignore'); d=load(sys.argv[1]); out=[]
    for k,a in list(J.items())+[('fund.'+n,(p,'')) for n,p in FUND.items()]:
        q=pick(d,*a); w=q.w; out.append([k,len(q),round(w.median()) if len(q) else '',round(w.quantile(.25)) if len(q) else '',round(w.quantile(.75)) if len(q) else '',q.e.nunique()])
        if '-v' in sys.argv: print(out[-1],'|',' ; '.join(q.t.value_counts().index[:7])[:230],'|',' ; '.join(q.e.value_counts().index[:3])[:100])
    W=csv.writer(open(B,'w',newline='',encoding='utf-8')); W.writerow('job filings median p25 p75 employers'.split()); W.writerows(out); print(len(d),'filings ->',B)

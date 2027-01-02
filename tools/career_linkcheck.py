#!/usr/bin/env python3
"""Are the outside links on the internship and search fund guides still alive?

python3 tools/career_linkcheck.py [--fresh] [--retry] module module ...   (no module = all of them)
  live     the firm's own job site says the job is open (Workday, Greenhouse, Lever)
  closed   that job site says it is gone, or the page says so
  dead     404 or 410
  blocked  the site refuses robots or limits us: says nothing about the job
  ok       the page loads
Verdicts are kept in guides/_src/career_links_status.json; pages that came down go to
guides/_src/career_gone.json, which careerkit.py reads at build time. Stops itself after
85 seconds: run it again until it says 0 unchecked. --fresh forgets old verdicts."""
import re,sys,html,json,subprocess,importlib,time,os
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=R+'/guides/_src/'; C=D+'career_links_status.json'
st=json.load(open(C)) if os.path.exists(C) and '--fresh' not in sys.argv else {}
mods=[m for m in sys.argv[1:] if m[0]!='-']; retry='--retry' in sys.argv
sys.argv=['x','--date',time.strftime('%Y-%m-%d')]; sys.path.insert(0,D); U={}
if not mods:
    import career_build as cb
    mods=[m for m in cb.MODULES+cb.MORE if os.path.exists(D+m+'.py')]
for m in mods:
    for g in importlib.import_module(m).GUIDES:
        for _,b in g['sections']:
            for u in re.findall(r'href="(https?://[^"]+)"',b):
                u=html.unescape(u)
                if 'mnaprep.com' not in u: U.setdefault(u,set()).add(g['slug'])
def curl(u,*a):
    r=subprocess.run(['curl','-sL','-m','15','-A','Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36','-w','\n%{http_code}',*a,u],capture_output=True,text=True,errors='ignore').stdout.rsplit('\n',1)
    return r[0],r[-1]
GH={'optiver.com':'optiverus','janestreet.com':'janestreet','hudsonrivertrading.com':'wehrtyou'}
def api(u):
    m=re.match(r'https://([\w-]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([^/]+)/job/(.+?)(?:\?.*)?$',u)
    if m: return f'https://{m[1]}.{m[2]}.myworkdayjobs.com/wday/cxs/{m[1]}/{m[3]}/job/{m[4]}'
    m=re.match(r'https://(?:job-boards|boards)\.(?:eu\.)?greenhouse\.io/([\w-]+)/jobs/(\d+)',u)
    if m: return f'https://boards-api.greenhouse.io/v1/boards/{m[1]}/jobs/{m[2]}'
    for h,b in GH.items():   # firms that show Greenhouse jobs on their own site
        m=re.search(r'gh_jid=(\d+)|/(?:position|apply|jobs)/(\d{7,})',u) if h in u else None
        if m: return f'https://boards-api.greenhouse.io/v1/boards/{b}/jobs/{m[1] or m[2]}'
    m=re.match(r'https://([\w.-]+oraclecloud\.com)/hcmUI/.*?/sites/([\w-]+)/(?:job|requisitions/preview)/(\d+)',u)
    if m: return f'https://{m[1]}/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails?onlyData=true&finder=ById;Id=%22{m[3]}%22,siteNumber={m[2]}'
    m=re.match(r'https://jobs\.lever\.co/([\w-]+)/([\w-]+)',u)
    if m: return f'https://api.lever.co/v0/postings/{m[1]}/{m[2]}'
def one(u):
    a=api(u)
    for i in range(3):
        b,c=curl(a or u,*(['-H','Accept: application/json'] if a else []))
        if c not in('429','000','503'): break
        time.sleep(4*(i+1))
    if a:
        if c=='200':
            try: j=json.loads(b); q=j.get('jobPostingInfo',j)
            except Exception: return 'blocked',c,''
            if 'oraclecloud' in u:
                if not j.get('items'): return 'closed',c,''
                q={'title':j['items'][0].get('Title'),'endDate':(j['items'][0].get('ExternalPostedEndDate') or '')[:10]}
            return ('closed' if q.get('canApply') is False else 'live'),c,(q.get('title') or q.get('text') or '')[:80]+(f" | ends {q['endDate']}" if q.get('endDate') else '')
        return ('closed' if c in('403','404','410') else 'blocked'),c,''
    if c in('404','410'): return 'dead',c,''
    if c=='200':
        m=re.search(r'(?i)(job|position|posting|role|listing|opportunity|vacancy)[^.<>]{0,40}(is closed|is now closed|is no longer|has been filled|has expired|has closed|no longer available|no longer accepting)',re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>','',b))
        return ('closed' if m else 'ok'),c,m[0][:80] if m else ''
    return 'blocked',c,''
todo=[u for u in U if u not in st or (retry and st[u][0]=='blocked')]; H={}
for u in todo: H.setdefault(urlparse(u).netloc,[]).append(u)
T=time.time()
def host(us):
    o=[]
    for u in us:
        if time.time()-T>85: break
        o.append((u,one(u))); time.sleep(.3)
    return o
with ThreadPoolExecutor(20) as ex:
    for o in ex.map(host,sorted(H.values(),key=len,reverse=True)):
        for u,v in o: st[u]=list(v)+[sorted(U[u])]
json.dump(st,open(C,'w'),indent=0,sort_keys=True)
json.dump(sorted(u for u,v in st.items() if v[0]=='dead' or (v[0]=='closed' and api(u))),open(D+'career_gone.json','w'),indent=0)
from collections import Counter
print(len(U),'links',dict(Counter(st[u][0] if u in st else 'unchecked' for u in U)))

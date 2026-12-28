import sys,re,json,subprocess,concurrent.futures as c
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'
def get(u):
    return subprocess.run(['curl','-sL','-m','20','-A',UA,'-H','Accept-Language: en-US',u],capture_output=True).stdout.decode('utf8','ignore')
def prof(h):
    t=get('https://www.tiktok.com/@'+h)
    m=re.search(r'id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',t,re.S)
    try:
        u=json.loads(m[1])['__DEFAULT_SCOPE__']['webapp.user-detail']['userInfo']
        return h,u['stats']['followerCount'],u['user']['nickname'],u['user']['signature'].replace('\n',' | '),(u['user'].get('bioLink') or {}).get('link','')
    except Exception as e: return h,None,'ERR',len(t),''
if __name__=='__main__':
    with c.ThreadPoolExecutor(5) as p:
        for r in p.map(prof,sys.argv[1:]): print(*r,sep=' ~ ')

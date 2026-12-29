"""What a banker keeps after tax in New York City. python3 social/rankings/takehome.py -> prints the table; mklists.py imports keep().
Tax year 2025 (the pay survey's year). Single, no kids, lives in the city, no 401(k), whole amount taxed as pay in one year.
Federal rates: https://www.irs.gov/filing/federal-income-tax-rates-and-brackets  Standard deduction, Social Security cap: https://www.irs.gov/instructions/i1040gi
State and local tax deduction ($40,000, cut by 30% of income over $500,000, never under $10,000): https://www.irs.gov/instructions/i1040sca
New York State schedule + worksheets 7, 8, 9 and New York City schedule: https://www.tax.ny.gov/forms/html-instructions/2025/it/it201i-2025.htm"""
FED=[(0,.10),(11925,.12),(48475,.22),(103350,.24),(197300,.32),(250525,.35),(626350,.37)]
NYS=[(0,.04),(8500,.045),(11700,.0525),(13900,.055),(80650,.06),(215400,.0685),(1077550,.0965),(5000000,.103)]
NYC=[(0,.03078),(12000,.03762),(25000,.03819),(50000,.03876)]
def sched(t,x): return sum((min(x,(t[i+1][0] if i+1<len(t) else 1e18))-lo)*r for i,(lo,r) in enumerate(t) if x>lo)
def state(agi,x):  # New York takes back the lower brackets from high earners
    phase=lambda lim:min(1,max(0,agi-lim)/50000)
    if agi<=107650: return sched(NYS,x)
    if x<=215400: return sched(NYS,x)+(x*.06-sched(NYS,x))*phase(107650)
    if x<=1077550: return sched(NYS,x)+568+1831*phase(215400)
    return sched(NYS,x)+2399+30172*phase(1077550)
def keep(pay):
    x=pay-8000; ny=state(pay,x); city=sched(NYC,x)
    salt=min(ny+city,max(10000,40000-.30*max(0,pay-500000))); fed=sched(FED,max(0,pay-max(15750,salt)))
    fica=.062*min(pay,176100)+.0145*pay+.009*max(0,pay-200000)
    return dict(pay=pay,fed=fed,state=ny,city=city,fica=fica,tax=fed+ny+city+fica,keep=pay-fed-ny-city-fica)
if __name__=='__main__':
    for p in (160e3,280e3,339e3,450e3,525e3,580e3,878e3,1.2e6,1.6e6):
        k=keep(p); print(f"{p:>10,.0f} fed {k['fed']:>9,.0f} state {k['state']:>8,.0f} city {k['city']:>7,.0f} ss+med {k['fica']:>7,.0f} | keep {k['keep']:>9,.0f} = {k['keep']/p*100:.1f}%  a month {k['keep']/12:,.0f}")

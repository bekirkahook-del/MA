"""Ranking boards for the Jan 2 Pennsylvania video. Every number is read from usnews2027.csv."""
import csv, os, sys
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
sys.path.insert(0,R+'/social/studio/vstudio')
import rankboard
rows={r['school']:r for r in csv.DictReader(open(R+'/social/rankings/data/usnews2027.csv'))}
def get(k):
    m=[r for s,r in rows.items() if k in s]
    assert len(m)==1,(k,[x['school'] for x in m]); return m[0]
def ties(rank): return sum(r['rank']==rank for r in rows.values())>1
def lab(k):
    r=get(k)['rank']; return ('T-' if ties(r) else '#')+r
D=os.path.dirname(os.path.abspath(__file__))
os.makedirs(D+'/v2/boards',exist_ok=True)
from PIL import Image, ImageDraw
from tilemap import W, H, GREY, GREY_TXT, YEL, DARK, font
def board(title, sub, rows, out, rh, gap, size, nx, top=470):
    """rows = [rank, name, right-hand value, gold?]; None = still hidden"""
    img=Image.new('RGB',(W,H)); d=ImageDraw.Draw(img); rankboard._bg(d)
    d.text((W/2,top),title,font=rankboard._fit(d,title,80,840),fill='white',anchor='mt')
    d.text((W/2,top+92),sub,font=rankboard._fit(d,sub,40,840,'Inter-Bold.otf'),fill=GREY_TXT,anchor='mt')
    y=top+156; x0,x1=110,W-110
    for rank,name,val,gold in rows:
        on=name is not None; g=gold and on; ink=DARK if g else 'white'
        d.rounded_rectangle((x0,y,x1,y+rh),24,fill=YEL if g else GREY if on else (30,40,78))
        cy=y+rh/2
        d.text((x0+30,cy),rank or '?',font=font(size),fill=ink if on else GREY_TXT,anchor='lm')
        vw=0
        if val: 
            f=font(size); vw=d.textlength(val,font=f)+20; d.text((x1-28,cy),val,font=f,fill=ink,anchor='rm')
        t=name if on else '?'
        lines=t.split('|'); f=min((rankboard._fit(d,l,size,x1-x0-nx-vw-34) for l in lines),key=lambda q:q.size)
        for j,l in enumerate(lines): d.text((x0+nx,cy+(j-(len(lines)-1)/2)*f.size*1.05),l,font=f,fill=ink if on else GREY_TXT,anchor='lm')
        y+=rh+gap
    assert y-gap<=1205,y
    img.save(out,quality=93)
PA=[('Pennsylvania (Wharton)','Wharton (Penn)'),('Carnegie Mellon','Carnegie Mellon'),('Pennsylvania State','Penn State'),('of Pittsburgh','Pitt'),('Villanova','Villanova'),('Drexel','Drexel'),('Temple','Temple'),('Lehigh','Lehigh'),('Bucknell','Bucknell')]
# reveal order bottom-up as voiced: Bucknell, Lehigh, Drexel+Temple, Villanova, Pitt, Penn State, CMU, Wharton
steps=[set(),{8},{7,8},{5,6,7,8},{4,5,6,7,8},{3,4,5,6,7,8},{2,3,4,5,6,7,8},{1,2,3,4,5,6,7,8},set(range(9))]
for n,show in enumerate(steps):
    board("Pennsylvania's top business schools",'U.S. News 2027 UNDERGRAD rank · top 129',
      [(lab(k),name,None,i==0) if i in show else (None,None,None,0) for i,(k,name) in enumerate(PA)],f'{D}/v2/boards/c{n}.jpg',60,6,40,260,top=440)
print([(lab(k),n) for k,n in PA])

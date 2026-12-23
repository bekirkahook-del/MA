import sys; sys.path.insert(0,'/home/user/MA/social/studio/vstudio')
from PIL import Image, ImageDraw
import gfx
W,H=1080,1920
OUT=sys.argv[1]
BG=(14,22,52)
TIERS=[('S',(255,90,90)),('A',(255,170,70)),('B',(255,222,90)),('C',(150,220,110)),('D',(110,170,255))]
ITEMS={'D':['Venture capital'],'C':['Private equity'],'B':['Consulting','Equity research'],
       'A':['Sales & trading','Corporate finance'],'S':['Investment banking']}
def grad():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    for y in range(H): d.line([(0,y),(W,y)],fill=(14,22+int(14*y/H),52+int(30*y/H)))
    return im
def board(filled,hot=None):
    im=grad(); d=ImageDraw.Draw(im)
    t='FINANCE CAREERS · 1ST JOB'
    d.text((W/2,270),t,font=gfx.fit(d,t,gfx.FONT,64,960),fill=(255,255,255),anchor='mm')
    t='tie-breaker: can you land it out of college?'
    d.text((W/2,335),t,font=gfx.fit(d,t,gfx.FONT_XB,40,960),fill=(255,212,0),anchor='mm')
    y0,rh,gap=390,150,14
    for i,(k,c) in enumerate(TIERS):
        y=y0+i*(rh+gap)
        d.rounded_rectangle((60,y,220,y+rh),22,fill=c)
        d.text((140,y+rh/2),k,font=gfx.fit(d,k,gfx.FONT,110,140),fill=(20,20,30),anchor='mm')
        on = k==hot
        d.rounded_rectangle((232,y,1020,y+rh),22,fill=(40,52,96) if not on else (60,74,140),outline=(255,212,0) if on else None,width=6 if on else 0)
        if k in filled:
            its=ITEMS[k]
            for j,it in enumerate(its):
                yy=y+rh/2 if len(its)==1 else y+rh*(0.29+0.42*j)
                sz=60 if len(its)==1 else 46
                d.text((626,yy),it,font=gfx.fit(d,it,gfx.FONT,sz,740),fill=(255,255,255),anchor='mm')
    return im
def crit(n):
    im=grad(); d=ImageDraw.Draw(im)
    t='RANKED BY'; d.text((W/2,300),t,font=gfx.fit(d,t,gfx.FONT,110,900),fill=(255,212,0),anchor='mm')
    t='in order of importance'; d.text((W/2,400),t,font=gfx.fit(d,t,gfx.FONT_XB,56,900),fill=(210,216,232),anchor='mm')
    for i,c in enumerate(['PAY','HOURS','PRESTIGE','EXIT OPPORTUNITIES']):
        y=500+i*165
        on=i<n
        d.rounded_rectangle((90,y,990,y+140),30,fill=(40,52,96) if on else (24,32,66),outline=(255,212,0) if i==n-1 else None,width=6)
        d.text((180,y+70),str(i+1),font=gfx.fit(d,'1',gfx.FONT,90,90),fill=(255,212,0) if on else (70,80,120),anchor='mm')
        d.text((600,y+70),c,font=gfx.fit(d,c,gfx.FONT,72,700),fill=(255,255,255) if on else (120,130,170),anchor='mm')
    return im
for n in range(0,5): crit(n).save(f'{OUT}/crit{n}.jpg',quality=92)
order='DCBAS'
board('').save(f'{OUT}/b0.jpg',quality=92)
for i,k in enumerate(order): board(order[:i+1],hot=k).save(f'{OUT}/b{k}.jpg',quality=92)

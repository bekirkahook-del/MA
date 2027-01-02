"""Finds where each state's logo and pay fit on the 3D map, so nothing spills over a border or hides behind a taller neighbor.
  python place.py spec.json        -> writes the file named in map.labels: {"TX":[x, y, "v"|"h", logo px, pay px, 1 if the pay sits in a tag], ...} (screen spots, v = logo over pay, h = side by side)
States in map.side get a chip off the map instead; their entry is the point the line starts from. Needs shapely."""
import json,sys,math,os,numpy as np,shapely
from shapely.geometry import Polygon,box; from shapely.affinity import translate; from shapely.ops import unary_union,polylabel
D=json.load(open(sys.argv[1],encoding='utf-8')); M=D['map']; R={r['state']:r for r in D['rows']}
G=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'states.json'))); t=math.radians(M['tilt']); s=M['scale']
flat={k:unary_union([Polygon([(M['sx']+s*(x-M['cx']),M['sy']+s*(y-M['cy'])*math.cos(t)) for x,y in r]).buffer(0) for r in rs]) for k,rs in G.items()}
up={k:s*math.sin(t)*(M['full']*M['values'][k]/M['max'] if k in M['values'] else 9) for k in G}
def sweep(k,a,b): n=10; return unary_union([translate(flat[k],0,-(a+(b-a)*i/n)) for i in range(n+1)])
def seen(k):                                                 # the part of the top you can really see
    T=translate(flat[k],0,-up[k]); hide=[sweep(j,up[k],up[j]) for j in G if j!=k and up[j]>up[k] and flat[j].distance(flat[k])<90]
    V=T.difference(unary_union(hide)) if hide else T; return max(getattr(V,'geoms',[V]),key=lambda g:g.area)
TW=lambda txt,f:.655*f*len(txt)
def fit(V,txt,cap):                                          # biggest logo + pay that stays inside V, closest to its middle. Pixel mask + running sums, so it is quick.
    V=V.buffer(-3); x0,y0,x1,y1=(int(v) for v in V.bounds); X,Y=np.meshgrid(np.arange(x0,x1+2),np.arange(y0,y1+2)); I=np.pad(shapely.contains_xy(V,X,Y).astype(int).cumsum(0).cumsum(1),((1,0),(1,0))); H,W=X.shape; c=V.centroid
    def ok(dx,dy,w,h):                                       # True where a w x h box whose corner sits dx,dy from the label's corner is fully inside
        r=np.zeros((H,W),bool); w,h=math.ceil(w),math.ceil(h); dx,dy=round(dx),round(dy); hh,ww=H-dy-h,W-dx-w
        if hh>0 and ww>0: A=I[dy:,dx:]; r[:hh,:ww]=(A[h:h+hh,w:w+ww]-A[:hh,w:w+ww]-A[h:h+hh,:ww]+A[:hh,:ww])==w*h
        return r
    for px in range(cap,17,-1):
        f=max(min(px*.62,34),17 if px<30 else 19); w=TW(txt,f); best=None
        for m,BW,BH,bx in (('v',max(px,w),px+3+f*.76,((max(px,w)-px)/2,0,(max(px,w)-w)/2,px+3)),('h',px+6+w,px,(0,0,px+6,px/2-f*.38))):
            r=ok(bx[0],bx[1],px,px)&ok(bx[2],bx[3],w,f*.76)
            if r.any(): yy,xx=np.nonzero(r); q=np.hypot(xx+x0+BW/2-c.x,(yy+y0+BH/2-c.y)*1.2); i=q.argmin(); best=min(best or (1e9,),(q[i],[round(float(xx[i]+x0+BW/2),1),round(float(yy[i]+y0+BH/2),1),m,px,round(f,1)]))
        if best: return best[1]
def tag(V,txt,busy,big=36):                                 # small state: the logo stays on it, the pay sits in a dark tag that may hang over a border, never over another label
    x0,y0,x1,y1=(int(v)-60 for v in V.bounds); x1+=120; y1+=120; X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); sm=lambda A:np.pad(A.astype(int).cumsum(0).cumsum(1),((1,0),(1,0)))
    I=sm(shapely.contains_xy(V.buffer(-.5),X,Y)); B=np.zeros(X.shape,bool)
    for q in busy: B|=(X>q[0]-3)&(X<q[2]+3)&(Y>q[1]-3)&(Y<q[3]+3)
    B=sm(B); H,W=X.shape; c=V.centroid
    def frac(I,dx,dy,w,h):
        r=np.full((H,W),np.nan); w,h=math.ceil(w),math.ceil(h); dx,dy=round(dx),round(dy); A=I[dy:,dx:]; hh,ww=H-dy-h,W-dx-w; r[:hh,:ww]=(A[h:h+hh,w:w+ww]-A[:hh,w:w+ww]-A[h:h+hh,:ww]+A[:hh,:ww])/(w*h); return r
    for need in (.97,.86,.74):
        for px in range(big,23,-1):
            f=19 if px>=30 else 18; tw=TW(txt,f)+10; th=f*.76+9; best=None
            for m,BW,BH,b in (('v',max(px,tw),px+1+th,((max(px,tw)-px)/2,0,(max(px,tw)-tw)/2,px+1)),('h',px+2+tw,px,(0,0,px+2,(px-th)/2))):
                g=frac(I,b[0],b[1],px,px); o=frac(I,b[2],b[3],tw,th); free=(frac(B,b[0],b[1],px,px)==0)&(frac(B,b[2],b[3],tw,th)==0); r=(g>=need)&free
                if r.any(): yy,xx=np.nonzero(r); q=np.hypot(xx+x0+BW/2-c.x,yy+y0+BH/2-c.y)-22*o[yy,xx]; i=q.argmin(); best=min(best or (1e9,),(q[i],[round(float(xx[i]+x0+BW/2),1),round(float(yy[i]+y0+BH/2),1),m,px,f,1]))
            if best: return best[1]
def rects(k,l):                                              # the two boxes a placed label covers
    x,y,m,px,f=l[:5]; p=len(l)>5; w=TW(R[k]['pay'],f)+(10 if p else 0); h=f*.76+(9 if p else 0); g=(1 if p else 3) if m=='v' else (2 if p else 6)
    if m=='v': H=px+g+h; return [(x-px/2,y-H/2,x+px/2,y-H/2+px),(x-w/2,y+H/2-h,x+w/2,y+H/2)]
    W=px+g+w; return [(x-W/2,y-px/2,x-W/2+px,y+px/2),(x+W/2-w,y-h/2,x+W/2,y+h/2)]
out={}; weak=[]
for k,r in R.items():
    V=seen(k)
    if k in M['side']: c=V.representative_point(); out[k]=[round(c.x,1),round(c.y,1),'c',*M.get('sidePx',[38,23])]; continue
    b=fit(V,r['pay'],M.get('big',{}).get(k,46))
    if b and b[3]>=27: out[k]=b
    else: weak.append((V.area,k,V))
busy=[q for k,l in out.items() if l[2]!='c' for q in rects(k,l)]
for _,k,V in sorted(weak,key=lambda w:w[0]):
    l=tag(V,R[k]['pay'],busy)
    if l: out[k]=l; busy+=rects(k,l)
    else: print('NO ROOM:',k)
for k,l in out.items():                                       # a side state's dot must not hide under a neighbor's tag: move it to the open part of the state
    if l[2]=='c' and any(q[0]-5<l[0]<q[2]+5 and q[1]-5<l[1]<q[3]+5 for q in busy):
        F=seen(k).difference(unary_union([box(q[0]-5,q[1]-5,q[2]+5,q[3]+5) for q in busy])); F=max(getattr(F,'geoms',[F]),key=lambda g:g.area)
        if not F.is_empty: c=polylabel(F,1); l[0],l[1]=round(c.x,1),round(c.y,1); print('dot moved:',k,l[:2])
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..',M['labels']),'w'),separators=(',',':')); print(len(out),'of',len(R),'placed. Tags:',[(k,l[2:5]) for k,l in out.items() if len(l)>5])
if len(out)<len(R): sys.exit(2)

import cv2,numpy as np,subprocess
import sys
P=sys.argv[1]   # the leap take as the model drew it (navy trousers); writes leap_khaki.mp4 with khaki + belt, colors from the next shot
c=cv2.VideoCapture(P); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(f)
s=cv2.imread('/home/user/MA/social/vid/lib/shots/jake-tyler-party-closeup/still.png'); s=cv2.resize(s,(1080,1920)); hs=cv2.cvtColor(s,cv2.COLOR_BGR2HSV)
r=s[1620:1740,400:600].reshape(-1,3); h=hs[1620:1740,400:600].reshape(-1,3); k=(h[:,0]>5)&(h[:,0]<25)&(h[:,2]>70); base=np.median(r[k],0); print('khaki',base,k.mean())
T=1255; H,W=F[0].shape[:2]; out=[]; S=[]
for i,f in enumerate(F):
    g=f[...,1].astype(int); E=[]
    for y in range(1060,T-4,4):                      # shirt edges, row by row (green: shirt high, navy and chair ~0-30)
        for x0,st in ((500,-1),(664,1)):
            if g[y,x0]<100: continue
            x=x0
            while 380<x<800 and g[y,x]>=70: x+=st
            E.append((y,st,x))
    xs=[];ys=[]
    for x in range(450,712):
        b=np.where(g[1060:T-2,x]>95)[0]
        if len(b)<6: continue
        y=1060+b[-1]
        if T-2-y>=3 and g[min(y+7,T-3),x]<60: xs.append(x);ys.append(y)
    L=[x for y,st,x in E if st<0 and x>455][-14:]; R=[x for y,st,x in E if st>0 and x<705][-14:]
    if 11<=i<=32 and len(xs)>40 and L and R:
        xl,xr=map(float,{11:(459,678),12:(462,680),13:(463,682),14:(465,686)}.get(i,(468,690))); w=xr-xl
        xs=np.array(xs);ys=np.array(ys); q=(xs>xl+4)&(xs<xr-4); xs,ys=xs[q],ys[q]
        for _ in range(4):
            p=np.polyfit(xs,ys,2); e=abs(np.polyval(p,xs)-ys); q=e<max(3,2.5*np.median(e)); xs,ys=xs[q],ys[q]
        print(i,round(xl),round(xr),len(xs),np.round(np.polyval(p,[xl,(xl+xr)/2,xr])))
        if 150<w<290:
            X,Y=np.meshgrid(np.arange(W),np.arange(H)); hem=np.polyval(p,X)+1; d=Y-hem; u=(X-xl)/w
            m=((X>=xl-2)&(X<=xr+3)&(d>0)&(Y<T)).astype(np.float32)
            shade=.62+.46*np.sin(np.pi*np.clip(u,0,1))**.7; col=base[None,None]*shade[...,None]*1.0
            rim=np.clip(1-np.minimum(abs(u-.0),abs(u-1))/.07,0,1)[...,None]*.45; col=col*(1-rim)+np.array([215,165,140.])*rim
            fly=np.exp(-((u-.5)/.008)**2)[...,None]*.35*(d>34)[...,None]; col*=1-fly
            sh=np.clip(1-(d-30)/22,0,1)[...,None]*.25*(d>30)[...,None]; col*=1-sh
            belt=((d>0)&(d<=30))[...,None]; bc=np.array([38,48,78.])*(.6+.7*np.exp(-((d-11)/7)**2)[...,None])*shade[...,None]
            buckle=((abs(u-.5)<.05)&(d>3)&(d<28)); 
            col=np.where(belt,bc,col); col[buckle]=np.array([150,175,185.])
            inner=((abs(u-.5)<.032)&(d>9)&(d<22)); col[inner]=np.array([38,46,70.])
            m=cv2.GaussianBlur(m,(0,0),1.0)[...,None]; m[:1040]=0; m[T:]=0
            col=cv2.GaussianBlur(col.astype(np.float32),(0,0),.9)
            f=np.clip(f*(1-m)+col*m,0,255).astype(np.uint8)
        else: print('skip',i,w)
    else: print('none',i,len(xs),L,R)
    out.append(f)
for k in (9,11,12,13,14,16,18,20,24,28,30,31,32,33,34,36): S.append(cv2.putText(out[k][1020:1320,360:780].copy(),str(k),(8,34),0,1.1,(0,255,255),3))
cv2.imwrite('tr2.jpg',np.vstack([np.hstack(S[i:i+4]) for i in range(0,16,4)]))
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart','leap_khaki.mp4'],stdin=subprocess.PIPE)
for f in out: e.stdin.write(f.tobytes())
e.stdin.close(); e.wait()

"""The VP lecture, by hand: her lips hold one pose (frame REF), so she glares while the narrator speaks. python3 hold-lips.py in.mp4 out.mp4"""
import cv2,numpy as np,subprocess,sys
REF=24
c=cv2.VideoCapture(sys.argv[1]); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(f)
H,W=F[0].shape[:2]; g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F]
m=np.zeros((H,W),np.uint8); m[560:900,150:330]=255; cv2.ellipse(m,(340,820),(70,55),0,0,360,255,-1); m[660:760,240:]=0
p0=cv2.goodFeaturesToTrack(g[REF],200,.006,6,mask=m); T={REF:np.eye(2,3)}
for step in (1,-1):
    p=p0.copy(); good=np.ones(len(p),bool); k=REF
    while 0<=k+step<len(F):
        p,st,_=cv2.calcOpticalFlowPyrLK(g[k],g[k+step],p,None,winSize=(31,31),maxLevel=4); good&=st[:,0]==1; k+=step
        T[k]=cv2.estimateAffine2D(p0[good],p[good],ransacReprojThreshold=4)[0]
    print('points left',good.sum())
a=np.zeros((H,W),np.float32); cv2.ellipse(a,(402,876),(88,70),-8,0,360,1,-1); a=cv2.GaussianBlur(a,(0,0),9)
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE); S=[]
for k,f in enumerate(F):
    if k!=REF:
        w=cv2.warpAffine(F[REF],T[k],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); b=cv2.warpAffine(a,T[k],(W,H))
        r=(b>.05)&(b<.35); gain=np.array([np.median(f[...,i][r].astype(float)+2)/np.median(w[...,i][r]+2) for i in range(3)]); w=np.clip(w*np.clip(gain,.9,1.1),0,255)
        f=np.clip(f*(1-b[...,None])+w*b[...,None],0,255).astype(np.uint8)
    e.stdin.write(f.tobytes())
    if k%2==0 and k<32: S.append(cv2.putText(cv2.resize(f[600:1000,180:560],(290,305)),str(k),(6,28),0,.9,(0,255,255),2))
e.stdin.close(); e.wait(); cv2.imwrite(sys.argv[2]+'.jpg',np.vstack([np.hstack(S[:8]),np.hstack(S[8:])]))

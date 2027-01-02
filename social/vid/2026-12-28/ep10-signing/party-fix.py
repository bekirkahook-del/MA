# The party close-up, by hand: paints out the third hand on Tyler's shoulder and pins his clean laughing eyes.
# python3 party-fix.py <raw take.mp4>  -> party_nohand.mp4
import cv2,numpy as np,subprocess,sys
c=cv2.VideoCapture(sys.argv[1]); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(f)
H,W=F[0].shape[:2]; g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F]
m=np.zeros((H,W),np.uint8); m[290:700,360:455]=255; m[560:760,455:500]=255
p0=cv2.goodFeaturesToTrack(g[0],200,.01,5,mask=m); p=p0.copy(); ok=np.ones(len(p),bool); T=[np.eye(2,3)]
for a,b in zip(g,g[1:]):
    q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(31,31),maxLevel=4); ok&=st[:,0]==1; p=q
    M,_=cv2.estimateAffinePartial2D(p0[ok],p[ok],ransacReprojThreshold=3); T.append(M)
print('points',ok.sum(),'last',np.round(T[-1],2).tolist())
mask=np.zeros((H,W),np.float32); cv2.ellipse(mask,(507,520),(76,84),0,0,360,1,-1); mask=cv2.GaussianBlur(mask,(0,0),5)
ring=((mask>.02)&(mask<.5)).astype(np.uint8)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','8','-pix_fmt','yuv420p','party_nohand.mp4'],stdin=subprocess.PIPE)
S=[]
eye=np.zeros((H,W),np.float32); cv2.ellipse(eye,(401,389),(25,17),20,0,360,1,-1); cv2.ellipse(eye,(449,411),(28,18),22,0,360,1,-1); eye=cv2.GaussianBlur(eye,(0,0),3.5)
inv8=cv2.invertAffineTransform(T[8]); R8=F[8].copy()
for k,f in enumerate(F):
    if k>0:
        w=cv2.warpAffine(F[0],T[k],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); a=cv2.warpAffine(mask,T[k],(W,H)); r=cv2.warpAffine(ring,T[k],(W,H),flags=cv2.INTER_NEAREST)>0
        gain=np.array([np.median(f[...,i][r].astype(float)+2)/np.median(w[...,i][r]+2) for i in range(3)]); w=np.clip(w*np.clip(gain,.96,1.04),0,255)
        f=np.clip(f*(1-a[...,None])+w*a[...,None],0,255).astype(np.uint8)
    if k>=5:                                   # his clean laughing eyes (frame 8) ride on his head; the drawn ones broke
        M=(np.vstack([T[k],[0,0,1]])@np.vstack([inv8,[0,0,1]]))[:2]
        w=cv2.warpAffine(R8,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); a=cv2.warpAffine(eye,M,(W,H))
        r=(a>.03)&(a<.4); gain=np.array([np.median(f[...,i][r].astype(float)+2)/np.median(w[...,i][r]+2) for i in range(3)]); w=np.clip(w*np.clip(gain,.92,1.08),0,255)
        f=np.clip(f*(1-a[...,None])+w*a[...,None],0,255).astype(np.uint8)
    enc.stdin.write(f.tobytes())
    if k in (5,7,10,11,12,14,18,22,26,30,34,40): S.append(cv2.putText(cv2.resize(f[300:520,330:510],(393,480),interpolation=cv2.INTER_CUBIC),str(k),(6,28),0,.9,(0,255,255),2))
enc.stdin.close(); enc.wait(); cv2.imwrite('nh.jpg',np.vstack([np.hstack(S[:6]),np.hstack(S[6:])]))

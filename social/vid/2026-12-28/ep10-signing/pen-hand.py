"""The pen close-up, by hand: takes the sweat drop and the purple patches off the wrist. python3 pen-hand.py in.mp4 out.mp4"""
import cv2,numpy as np,subprocess,sys
c=cv2.VideoCapture(sys.argv[1]); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(f)
H,W=F[0].shape[:2]; g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F]
q=lambda pts:np.array([[560+x/1.364,420+y/1.364] for x,y in pts],np.float32)
drop=q([(338,325),(352,330),(392,372),(390,398),(372,402),(352,380)]); purple=[q([(385,392),(432,322),(462,362),(468,425),(452,520),(392,520)]),q([(285,520),(330,470),(378,440),(392,520)])]
m=np.zeros((H,W),np.uint8); m[560:860,640:900]=255
p0=cv2.goodFeaturesToTrack(g[0],150,.01,6,mask=m); p=p0.copy(); good=np.ones(len(p),bool); T=[np.eye(2,3)]
for a,b in zip(g,g[1:]):
    p,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(31,31),maxLevel=4); good&=st[:,0]==1; T.append(cv2.estimateAffinePartial2D(p0[good],p[good],ransacReprojThreshold=3)[0])
skin=np.array([66.,98.,168.]); lum=lambda x:x@np.array([.114,.587,.299])
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE); S=[]
for k,f in enumerate(F):
    mv=lambda P:cv2.transform(P[None],T[k])[0].astype(np.int32)
    a=np.zeros((H,W),np.float32)
    for P in purple: cv2.fillPoly(a,[mv(P)],1)
    a=cv2.GaussianBlur(a,(0,0),5)
    x=f.astype(np.float32); blue=np.clip((x[...,0]-x[...,2]*.55)/30,0,1); w=cv2.GaussianBlur((a*blue).astype(np.float32),(0,0),2)[...,None]
    l=np.clip(lum(x)/lum(skin)*.95+.1,.42,.74)[...,None]; x=x*(1-w)+skin*l*w; f=np.clip(x,0,255).astype(np.uint8)
    d=np.zeros((H,W),np.uint8); cv2.fillPoly(d,[mv(drop)],255); d=cv2.dilate(d,np.ones((5,5),np.uint8)); y0,y1,x0,x1=560,860,720,960
    f[y0:y1,x0:x1]=cv2.inpaint(f[y0:y1,x0:x1],d[y0:y1,x0:x1],6,cv2.INPAINT_TELEA)
    e.stdin.write(f.tobytes())
    if k%10==0: S.append(cv2.resize(f[420:800,560:1000],(600,518)))
e.stdin.close(); e.wait(); cv2.imwrite(sys.argv[2]+'.jpg',np.hstack(S[:4]))

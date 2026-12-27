"""Keep Jake's acting, hold sleeping Dev in his first pose with a slow breath. python hold-dev.py take.mp4 out.mp4"""
import cv2,sys,numpy as np,subprocess
a,b=sys.argv[1:3]; c=cv2.VideoCapture(a); F=[]
while 1:
    ok,x=c.read()
    if not ok: break
    F.append(x)
H,W=F[0].shape[:2]; n=len(F); f32=lambda x:x.astype(np.float32)
low=f32(F[7]); hi=f32(F[66])                       # Dev as drawn; the empty bookcase corner without his hand
Y,X=np.mgrid[0:H,0:W].astype(np.float32); u,v=X/W,Y/H
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
edge=np.full_like(u,.5605)                          # top of the couch
curls=(u>.115)&(u<.42); edge[curls]=.5605-.0*np.sin(np.pi*(u[curls]-.115)/.305)
mlow=sm((v-edge)/.006+.5)
fist=f32(F[17])                                     # his fist holds this pose from 17 to 36, corner still empty
def patch(k):                                       # (clean picture, mask) for the corner Dev's hand flies through
    if 19<=k<=21: return fist,sm((u-.70)/.02)*sm((v-.36)/.02)
    if 18<=k<=36: return fist,sm((u-(.745 if k<34 else .80))/.02)*sm((v-(.36 if k<34 else .40))/.02)
    if k==37: return hi,sm((u-.885)/.015)*sm((v-.42)/.01)
    if k==38: return hi,sm((u-.925)/.012)*sm((v-.42)/.01)
    if 39<=k<=56: return hi,sm((u-.95)/.012)*sm((v-.44)/.012)
    return hi,None
P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',b],stdin=subprocess.PIPE)
for k,x in enumerate(F):
    o=f32(x); clean,m=patch(k)
    if m is not None: m=m[...,None]; o=o*(1-m)+clean*m
    br=np.sin(2*np.pi*k/24/2.6)                      # one breath each 2.6 s
    w=np.exp(-(((u-.72)/.30)**2+((v-.70)/.12)**2))+.45*np.exp(-(((u-.36)/.2)**2+((v-.68)/.09)**2))
    d=cv2.remap(low,X,(Y+br*w*H*.0055).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    m=mlow[...,None]; o=o*(1-m)+d*m
    P.stdin.write(np.clip(o,0,255).astype(np.uint8).tobytes())
P.stdin.close(); P.wait()

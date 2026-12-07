# Builds layers/bird_patch.mp4 (1216x884 @ x=250,y=984 on the 4K frame): a 10-minute seamless loop where the oriole
# does 6 different Kling moves in shuffled order with random 10-40 s rests; between moves it eases back to its
# resting pose with an optical-flow morph. Rest frames = the still itself, so the patch is invisible when resting.
# Needs: numpy, opencv-python-headless, Pillow, ffmpeg, clips prepared as c1/c2/c3.npz (prep.py).
import numpy as np, cv2, subprocess, random, math, os, sys
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); CL=sys.argv[1] if len(sys.argv)>1 else "/tmp/anim"
W4,H4=3840,2160; FPS=30; LOOP=600.0; FADE=0.8
bx0,by0,bx1,by1=250,984,1466,1868; PW,PH=bx1-bx0,by1-by0
still=np.asarray(Image.open(os.path.join(HERE,"still_4k.png")).convert("RGB")).astype(np.float32)
base=still[by0:by1,bx0:bx1]
mk=np.zeros((PH,PW),np.float32); cv2.ellipse(mk,(600,418),(517,367),0,0,360,1,-1); mk=cv2.GaussianBlur(mk,(0,0),42)
Image.fromarray((mk*255).astype(np.uint8)).save(os.path.join(HERE,"assets","bird_mask.png"))
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
CLIPS=[]
for fn in ["c1","c2","c3"]:
    z=np.load(os.path.join(CL,f"{fn}.npz")); cr=z["crops"]; X0,Y0,X1,Y1=z["box"]; ch,cw=cr.shape[1:3]
    sx=(X1-X0)*W4/cw; sy=(Y1-Y0)*H4/ch; M=np.float32([[sx,0,X0*W4-bx0],[0,sy,Y0*H4-by0]])
    p0=cv2.warpAffine(cr[0].astype(np.float32),M,(PW,PH),flags=cv2.INTER_CUBIC)
    m3=mk[...,None]>0.5; gain=(base*m3).sum((0,1))/(p0*m3).sum((0,1))
    gy,gx=np.mgrid[0:ch,0:cw].astype(np.float32)
    CLIPS.append(dict(cr=cr,M=M,gain=gain,gx=gx,gy=gy,fc={}))
def up(C,img): return np.clip(cv2.warpAffine(img.astype(np.float32),C["M"],(PW,PH),flags=cv2.INTER_CUBIC)*C["gain"],0,255)
def frame(c,i,al):
    C=CLIPS[c]; i=min(i,len(C["cr"])-1)
    if al>=0.999: return up(C,C["cr"][i])
    if i not in C["fc"]:
        A=cv2.cvtColor(C["cr"][0],cv2.COLOR_RGB2GRAY); B=cv2.cvtColor(C["cr"][i],cv2.COLOR_RGB2GRAY)
        C["fc"][i]=(dis.calc(A,B,None),dis.calc(B,A,None))
    F01,F10=C["fc"][i]; I0=C["cr"][0].astype(np.float32); I1=C["cr"][i].astype(np.float32); gx,gy=C["gx"],C["gy"]
    w0=cv2.remap(I0,gx+al*F10[...,0],gy+al*F10[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    w1=cv2.remap(I1,gx+(1-al)*F01[...,0],gy+(1-al)*F01[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return up(C,(1-al)*w0+al*w1)
SEGS=[(0,0.0,2.4),(0,4.6,8.6),(1,0.0,10.0),(2,0.0,10.0),(0,2.2,4.6),(0,8.0,10.0)]
random.seed(7); SCHED=[]; tt=6.0; bag=[]; last=-1
while True:
    if not bag:
        bag=list(range(len(SEGS))); random.shuffle(bag)
        if bag[0]==last: bag.append(bag.pop(0))
    k=bag[0]; L=SEGS[k][2]-SEGS[k][1]
    if tt+L>LOOP-8: break
    bag.pop(0); last=k; SCHED.append((tt,SEGS[k])); tt+=L+random.uniform(10,40)
print(len(SCHED),"moves in",LOOP,"s:",[(round(a),s[0]) for a,s in SCHED])
basebytes=np.clip(base,0,255).astype(np.uint8).tobytes()
TEST=int(os.environ.get("TEST","0")); NF=int((TEST or LOOP)*FPS)
e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{PW}x{PH}","-r",str(FPS),"-i","-",
   "-c:v","libx264","-crf","14","-preset","medium","-pix_fmt","yuv444p",os.path.join(HERE,"layers","bird_patch.mp4")],stdin=subprocess.PIPE)
for n in range(NF):
    t=n/FPS; out=None
    for st,(c,a,b) in SCHED:
        if st<=t<st+(b-a):
            lt=t-st; idx=int((a+lt)*24)
            al=min(1.0,lt/FADE,(b-a-lt)/FADE) if a>0.05 else min(1.0,(b-a-lt)/FADE)
            al=0.5-0.5*math.cos(math.pi*max(0.0,al))
            out=frame(c,idx,al).astype(np.uint8).tobytes(); break
    e.stdin.write(out if out else basebytes)
e.stdin.close(); e.wait(); print("bird OK")

# Desert lone-tree loop v2: clouds DRIFT one way behind the tree (clean sky plate, tree matte from the
# difference between original and plate), parallax (top faster), loop of SEG seconds with a slow
# dissolve back to the start. Sun breathing, horizon heat shimmer, blowing sand haze, gentle canopy sway.
# usage: python3 desert_drift.py orig.png plate.png out.mp4 [W=1920] [SECONDS=SEG] [FPS=24]
# env: SEG=180 (loop length s), XF=12 (dissolve s), VTOP=0.6 VHOR=0.25 (px/s at 1080p width 1920), START=0
import sys, os, subprocess, numpy as np
from PIL import Image, ImageFilter
orig_p,plate_p,out=sys.argv[1],sys.argv[2],sys.argv[3]
W=int(sys.argv[4]) if len(sys.argv)>4 else 1920; FPS=int(sys.argv[6]) if len(sys.argv)>6 else 24
SEG=float(os.environ.get("SEG","120")); XF=float(os.environ.get("XF","12"))
T=float(sys.argv[5]) if len(sys.argv)>5 else SEG; START=float(os.environ.get("START","0"))
H=W*9//16; s=W/1920; N=int(round(T*FPS))
VTOP=float(os.environ.get("VTOP","1.0"))*s; VHOR=float(os.environ.get("VHOR","0.4"))*s
def load(p): return np.asarray(Image.open(p).convert("RGB").resize((W,H),Image.LANCZOS)).astype(np.float32)
base=load(orig_p); plate=load(plate_p)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def blurm(m,r):
    q=Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR).filter(ImageFilter.GaussianBlur(max(0.5,r*s/4)))
    return np.asarray(q.resize((W,H),Image.BILINEAR)).astype(np.float32)/255
def tile_noise(h,w,cut,aniso=1.0,seed=0):
    r=np.random.default_rng(seed); f=np.fft.fft2(r.standard_normal((h,w)))
    ky=np.fft.fftfreq(h)[:,None]; kx=np.fft.fftfreq(w)[None,:]*aniso
    n=np.real(np.fft.ifft2(f*np.exp(-((np.sqrt(kx**2+ky**2)+1e-4)/cut)**2))); return (n-n.mean())/n.std()
def up(a): return np.asarray(Image.fromarray(a.astype(np.float32),mode="F").resize((W,H),Image.BILINEAR))
def bil(img,sx_,sy_):
    sx_=np.clip(sx_,0,img.shape[1]-1.001); sy_=np.clip(sy_,0,img.shape[0]-1.001)
    x0=sx_.astype(int); y0=sy_.astype(int); fx=(sx_-x0)[...,None]; fy=(sy_-y0)[...,None]
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
L=base.mean(2)/255
HOR=0.785; SUN=(0.752*W,0.745*H); SKYB=float(os.environ.get("SKYB","0.66"))
# tree matte: where original differs from the clean plate inside the tree box
cb=((X>0.16*W)&(X<0.83*W)&(Y>0.25*H)&(Y<0.82*H)).astype(np.float32)
diff=np.abs(base-plate).mean(2)
tree=cb*np.clip((diff-10)/22,0,1)
tree=np.maximum(tree,((X>0.445*W)&(X<0.55*W)&(Y>0.60*H)&(Y<0.80*H)).astype(np.float32))
tree=np.asarray(Image.fromarray((tree*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8*s))).astype(np.float32)/255
sky=blurm((Y<SKYB*H).astype(np.float32),30)          # moving sky zone (mountains/dunes stay still)
skyA=(sky*(1-tree))[...,None]
R1=int(SKYB*H+60*s)                                  # rows that can contain moving sky
# enlarged plate gives margin to drift; scale about (centre, horizon)
SC=1.15; cx,cy=W/2,HOR*H
vy=VHOR+(VTOP-VHOR)*np.clip(1-Y[:R1]/(SKYB*H),0,1)   # parallax speed per row
canopy=blurm(cb*(Y<0.64*H)*np.clip((L-0.0)*0+tree,0,1),4)*(Y<0.64*H)
dunes=blurm((Y>(HOR-0.01)*H).astype(np.float32),8)
sh_,sw_=H//4,W//4
sa=tile_noise(sh_,sw_,0.05,9.0,3); sb=tile_noise(sh_,sw_,0.09,7.0,4)
sandcol=np.array([255,214,160],np.float32)
glow=np.exp(-(((X-SUN[0])/(0.10*W))**2+((Y-SUN[1])/(0.07*W))**2))*(Y<HOR*H+6*s)
haze=np.exp(-((Y-(HOR-0.01)*H)/(0.025*H))**2)*np.exp(-((X-SUN[0])/(0.30*W))**2)
warm=np.array([255,205,140],np.float32)
def skyshift(off):
    sx=cx+(X[:R1]+off-cx)/SC; sy=cy+(Y[:R1]-cy)/SC
    return bil(plate,sx,sy)
ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-preset","medium","-crf",os.environ.get("CRF","16"),"-pix_fmt","yuv420p","-g",str(FPS*10),out],stdin=subprocess.PIPE)
P=20.0   # period of sand/sun/sway (divides SEG)
for i in range(N):
    ts=START+i/FPS; tau=ts%SEG; tp=2*np.pi*(ts%P)/P
    # clouds drift right->left (sample further right as time goes on)
    A=skyshift(vy*tau)
    if tau>SEG-XF:
        w=(tau-(SEG-XF))/XF; w=w*w*(3-2*w)
        A=A*(1-w)+skyshift(vy*(tau-SEG))*w
    # canopy sway + heat shimmer on the still layers
    dx=np.zeros((H,W),np.float32); dy=np.zeros((H,W),np.float32)
    edge=np.abs(X-0.495*W)/(0.31*W)
    dx+=canopy*1.4*s*edge*np.sin(tp*2+Y/(60*s)+X/(200*s)); dy+=canopy*0.5*s*edge*np.sin(tp*2+X/(90*s))
    dy+=haze*1.1*s*np.sin(tp*12+X/(9*s))
    fr=bil(base,X-dx,Y-dy)
    fr[:R1]=fr[:R1]*(1-skyA[:R1])+A*skyA[:R1]
    fr+=(glow*(0.10+0.06*np.sin(tp*2)+0.03*np.sin(tp*5+1)))[...,None]*warm*0.6
    a1=np.roll(sa,int(round((ts%P)/P*sw_)),axis=1); a2=np.roll(sb,int(round(2*(ts%P)/P*sw_)),axis=1)
    m=np.clip(up(np.clip(a1-0.4,0,None)*0.6+np.clip(a2-0.6,0,None)*0.5),0,1)*dunes*(0.35+0.65*np.clip((Y/H-HOR)/0.2,0,1))
    a=np.clip(m*float(os.environ.get("SANDAMP","0.45")),0,0.4)[...,None]
    fr=fr*(1-a)+a*sandcol
    ff.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()

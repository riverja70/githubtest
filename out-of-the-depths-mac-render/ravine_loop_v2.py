# Out of the Depths: seamless motion loop on Background 2 (beam breathing, dust in beam, drifting mist, water shimmer, fern sway)
# usage: python3 ravine_loop.py out.mp4 [W=1920] [SECONDS=12] [FPS=24]
import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
import os
D=os.environ.get("ODDIR","/mnt/project-files/Out of the Depths 1 Hour/")
out=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 1920
T=float(sys.argv[3]) if len(sys.argv)>3 else 12; FPS=int(sys.argv[4]) if len(sys.argv)>4 else 24
H=W*9//16; s=W/3840; N=int(T*FPS)
base=np.asarray(Image.open(D+"Background 2 - 4K.jpg").convert("RGB").resize((W,H),Image.LANCZOS)).astype(np.float32)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def blurm(m,r):   # wide blur at quarter size
    q=Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR).filter(ImageFilter.GaussianBlur(r*W/7680))
    return np.asarray(q.resize((W,H),Image.BILINEAR)).astype(np.float32)/255
L=base.mean(2)/255
# beam mask: bright warm pixels in the light shaft corridor (upper right), excludes figure
corr=np.clip(1-np.abs((X/W-(0.64+0.32*Y/H)))/0.11,0,1)*(Y<H*0.78)
beam=blurm(np.clip((L-0.38)/0.30,0,1)*corr,60)
fig=(X>0.735*W)&(X<0.91*W)&(Y>0.51*H)&(Y<0.86*H)
beam*=1-blurm(fig.astype(np.float32),25)
# water mask: stream band, bottom centre
water=((X>0.49*W)&(X<0.75*W)&(Y>0.68*H)).astype(np.float32)*np.clip((L-0.20)/0.25,0,1)
water=blurm(water,6)*(1-fig)
# fern zone (upper left)
fern=blurm(((X<0.27*W)&(Y>0.08*H)&(Y<0.55*H)).astype(np.float32),40)
import os
if os.environ.get('MASKS'): np.save('/tmp/masks.npy',np.stack([beam,water,fern]))
# periodic noise (FFT) for mist, tileable so a full shift over T loops cleanly
rng=np.random.default_rng(7); nh,nw=H//8,W//8
f=np.fft.fft2(rng.standard_normal((nh,nw))); ky=np.fft.fftfreq(nh)[:,None]; kx=np.fft.fftfreq(nw)[None,:]
k=np.sqrt(kx**2+(ky*1.8)**2)+1e-3; nz=np.real(np.fft.ifft2(f*np.exp(-(k/0.025)**2)))
nz=(nz-nz.min())/(nz.max()-nz.min())
mistzone=blurm(((Y>H*0.38)&(Y<H*0.80)).astype(np.float32),80)*(0.6+0.4*beam)*(1-0.85*blurm(fig.astype(np.float32),20))
# dust particles inside the beam corridor
P=int(420*(W/1920)); px=rng.uniform(0.55,0.93,P)*W; py=rng.uniform(0.05,0.75,P)*H
ph=rng.uniform(0,1,P); amp=rng.uniform(12,34,P)*s*2; rad=rng.uniform(1.2,3.2,P)*s*2; per=np.ones(P)
bw=beam[np.clip(py.astype(int),0,H-1),np.clip(px.astype(int),0,W-1)]
def bil(img,sx,sy):
    x0=np.clip(np.floor(sx).astype(int),0,img.shape[1]-2); y0=np.clip(np.floor(sy).astype(int),0,img.shape[0]-2)
    fx=(sx-x0)[...,None]; fy=(sy-y0)[...,None]
    return (img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy)
wy0,wy1,wx0,wx1=int(0.64*H),H,int(0.46*W),int(0.78*W)
fy0,fy1,fx0,fx1=0,int(0.60*H),0,int(0.31*W)
warm=np.array([255,214,150],np.float32)
ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-preset","medium","-crf",os.environ.get("CRF","16"),"-pix_fmt","yuv420p","-g",str(N),out],stdin=subprocess.PIPE)
for i in range(N):
    t=i/N; tp=2*np.pi*t
    fr=base.copy()
    # water shimmer: small vertical ripple displacement + glint flicker
    sub=base[wy0:wy1,wx0:wx1]; yy,xx=Y[wy0:wy1,wx0:wx1],X[wy0:wy1,wx0:wx1]; m=water[wy0:wy1,wx0:wx1]
    dy=(1.6*s*2)*m*np.sin(yy/(9*s*2)-tp*6+xx/(40*s*2)); dx=(0.8*s*2)*m*np.sin(yy/(15*s*2)+tp*4)
    rip=bil(base,xx+dx,yy+dy)
    gl=1+0.10*m*np.sin(xx/(7*s*2)+yy/(5*s*2)-tp*8)
    fr[wy0:wy1,wx0:wx1]=rip*gl[...,None]
    # fern sway: horizontal displacement growing with distance from the cliff edge
    yy,xx=Y[fy0:fy1,fx0:fx1],X[fy0:fy1,fx0:fx1]; m=fern[fy0:fy1,fx0:fx1]
    dx=(3.0*s*2)*m*np.sin(tp*2+yy/(180*s*2))*(0.4+0.6*np.sin(tp+xx/(300*s*2))**2)
    fr[fy0:fy1,fx0:fx1]=bil(base,xx+dx,yy+0.3*dx)
    # beam breathing (2 slow breaths per loop)
    br=0.10*np.sin(tp*2)+0.04*np.sin(tp*3+1)
    fr+=(beam*br)[...,None]*warm*0.55
    u=(X/W-(0.64+0.32*Y/H))*W/(60*s*2)
    st=0.5*np.sin(u*1.0+tp)+0.35*np.sin(u*2.3-tp*2+1.7)+0.25*np.sin(u*0.55+tp+0.6)
    fr+=(beam*st*0.16)[...,None]*warm*0.8
    # drifting mist (one full tile shift per loop = seamless)
    sh=np.roll(nz,int(round(t*nw)),axis=1); sh2=np.roll(nz[::-1],-int(round(t*nw)),axis=1)
    mi=np.asarray(Image.fromarray(((0.6*sh+0.4*sh2)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.float32)/255
    a=np.clip(mi-0.35,0,1)*mistzone*0.22
    fr=fr*(1-a[...,None])+a[...,None]*np.array([205,180,140],np.float32)
    # dust motes
    qx=px+amp*np.sin(tp*per+ph*6.28); qy=py+amp*0.6*np.cos(tp*per+ph*6.28)-0.0
    tw=np.clip(0.55+0.45*np.sin(tp*per+ph*20),0,1)*bw
    for x,y,r,a2 in zip(qx,qy,rad,tw):
        if a2<0.03: continue
        x0,x1,y0,y1=int(max(0,x-3*r)),int(min(W,x+3*r+1)),int(max(0,y-3*r)),int(min(H,y+3*r+1))
        if x1<=x0 or y1<=y0: continue
        g=np.exp(-((X[y0:y1,x0:x1]-x)**2+(Y[y0:y1,x0:x1]-y)**2)/(2*r*r))*a2*0.95
        fr[y0:y1,x0:x1]+=g[...,None]*warm*0.9
    ff.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()

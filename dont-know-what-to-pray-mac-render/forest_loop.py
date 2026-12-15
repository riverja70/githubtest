# Golden forest seamless motion loop on a 4K still: breathing sun rays with sliding streaks,
# slow dust in the light, drifting ground mist, a few falling leaves, gentle fern sway.
# usage: python3 forest_loop.py path|kneel out.mp4 [W=1920] [SECONDS=20] [FPS=24]
import sys, os, subprocess, numpy as np
from PIL import Image, ImageFilter, ImageDraw
D=os.environ.get("WDIR","/mnt/project-files/When You Dont Know What to Pray 1 Hour/")
which=sys.argv[1]; out=sys.argv[2]; W=int(sys.argv[3]) if len(sys.argv)>3 else 1920
T=float(sys.argv[4]) if len(sys.argv)>4 else 20; FPS=int(sys.argv[5]) if len(sys.argv)>5 else 24
H=W*9//16; s=W/1920; N=int(T*FPS)
CFG={'path':dict(img="Background 1 path - 4K.jpg",sun=(0.035,0.03),fig=None,
        ferns=[(0.0,0.30,0.62,0.98),(0.44,0.62,0.66,0.80)]),
     'kneel':dict(img="Background 2 kneeling - 4K.jpg",sun=(0.045,0.01),fig=(0.145,0.255,0.55,0.76),
        ferns=[(0.38,0.50,0.62,0.76),(0.62,0.76,0.74,0.90)])}[which]
base=np.asarray(Image.open(D+CFG['img']).convert("RGB").resize((W,H),Image.LANCZOS)).astype(np.float32)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
def blurm(m,r):
    q=Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((W//4,H//4),Image.BILINEAR).filter(ImageFilter.GaussianBlur(r*s/4))
    return np.asarray(q.resize((W,H),Image.BILINEAR)).astype(np.float32)/255
L=base.mean(2)/255
warmness=np.clip((base[...,0]-base[...,2])/120,0,1)
beam=blurm(np.clip((L-0.40)/0.30,0,1)*warmness*(Y<H*0.80),30)
figm=np.zeros((H,W),np.float32)
if CFG['fig']:
    x0,x1,y0,y1=CFG['fig']; figm=blurm(((X>x0*W)&(X<x1*W)&(Y>y0*H)&(Y<y1*H)).astype(np.float32),20)
beam*=1-figm
sx,sy=CFG['sun'][0]*W,CFG['sun'][1]*H
ang=np.arctan2(Y-sy,X-sx); dist=np.hypot(X-sx,Y-sy)/W
rng=np.random.default_rng(11)
# tileable FFT noise for mist
nh,nw=H//8,W//8
f=np.fft.fft2(rng.standard_normal((nh,nw))); ky=np.fft.fftfreq(nh)[:,None]; kx=np.fft.fftfreq(nw)[None,:]
k=np.sqrt(kx**2+(ky*2.2)**2)+1e-3; nz=np.real(np.fft.ifft2(f*np.exp(-(k/0.03)**2))); nz=(nz-nz.min())/(nz.max()-nz.min())
mistzone=blurm(((Y>H*0.42)&(Y<H*0.86)).astype(np.float32),120)*(1-0.9*figm)
fernm=np.zeros((H,W),np.float32)
for a,b,c,d in CFG['ferns']: fernm=np.maximum(fernm,((X>a*W)&(X<b*W)&(Y>c*H)&(Y<d*H)).astype(np.float32))
fernm=blurm(fernm,40)*(1-figm)
# dust motes (only drawn where the light is)
P=int(380*s); px=rng.uniform(0,0.75,P)*W; py=rng.uniform(0.02,0.85,P)*H
ph=rng.uniform(0,1,P); amp=rng.uniform(14,40,P)*s; rad=rng.uniform(1.0,2.6,P)*s
bw=beam[np.clip(py.astype(int),0,H-1),np.clip(px.astype(int),0,W-1)]*(1-figm[np.clip(py.astype(int),0,H-1),np.clip(px.astype(int),0,W-1)])
# leaves: each falls once per loop (seamless), staggered
NL=5; lx=rng.uniform(0.05,0.95,NL)*W; lph=np.arange(NL)/NL+rng.uniform(0,0.08,NL); lsw=rng.uniform(25,70,NL)*s
lsz=rng.uniform(6,10,NL)*s; lrot=rng.uniform(0,360,NL); lspin=rng.choice([-1,1],NL)*rng.uniform(180,420,NL)
cols=[(150,78,22),(176,104,30),(120,62,20),(190,120,40)]
sprites=[]
for i in range(NL):
    z=int(lsz[i]*3); im=Image.new("RGBA",(z*2,z*2),(0,0,0,0)); dr=ImageDraw.Draw(im)
    pts=[(z*0.45,z),(z*0.8,z*0.86),(z*1.25,z*0.84),(z*1.6,z),(z*1.25,z*1.16),(z*0.8,z*1.14)]
    dr.polygon(pts,fill=cols[i%4]+(225,)); dr.line([(z*0.4,z),(z*1.6,z)],fill=(90,50,20,200),width=max(1,int(s)))
    im=im.filter(ImageFilter.GaussianBlur(0.9*s))
    sprites.append(im)
def bil(img,sx_,sy_):
    x0=np.clip(np.floor(sx_).astype(int),0,img.shape[1]-2); y0=np.clip(np.floor(sy_).astype(int),0,img.shape[0]-2)
    fx=(sx_-x0)[...,None]; fy=(sy_-y0)[...,None]
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
warm=np.array([255,212,150],np.float32)
ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-preset","medium","-crf",os.environ.get("CRF","16"),"-pix_fmt","yuv420p","-g",str(N),out],stdin=subprocess.PIPE)
fy=np.where(fernm.max(1)>0.01)[0]; fr0,fr1=(fy.min(),fy.max()+1) if len(fy) else (0,0)
for i in range(N):
    t=i/N; tp=2*np.pi*t
    fr=base.copy()
    if fr1>fr0:
        yy,xx=Y[fr0:fr1],X[fr0:fr1]; m=fernm[fr0:fr1]
        dx=2.6*s*m*np.sin(tp*3+xx/(140*s)+yy/(90*s)); dy=0.8*s*m*np.sin(tp*3+xx/(110*s)+1)
        fr[fr0:fr1]=base[fr0:fr1]*(1-m[...,None])+bil(base,xx+dx,yy+dy)*m[...,None]
    br=0.09*np.sin(tp*2)+0.04*np.sin(tp*3+1)
    st=0.5*np.sin(ang*55+tp)+0.35*np.sin(ang*120-tp*2+1.7)+0.25*np.sin(ang*30+tp+0.6)
    fr+=(beam*(br+st*0.14))[...,None]*warm*0.55
    sh=np.roll(nz,int(round(t*nw)),axis=1); sh2=np.roll(nz[::-1],-int(round(2*t*nw)),axis=1)
    mi=np.asarray(Image.fromarray(((0.6*sh+0.4*sh2)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.float32)/255
    a=np.clip(mi-0.33,0,1)*mistzone*(0.20+0.12*beam)
    fr=fr*(1-a[...,None])+a[...,None]*np.array([215,185,140],np.float32)
    qx=px+amp*np.sin(tp+ph*6.28); qy=py+amp*0.6*np.cos(tp+ph*6.28)
    tw=np.clip(0.5+0.5*np.sin(tp*2+ph*20),0,1)*bw
    for x,y,r,a2 in zip(qx,qy,rad,tw):
        if a2<0.04: continue
        x0,x1,y0,y1=int(max(0,x-3*r)),int(min(W,x+3*r+1)),int(max(0,y-3*r)),int(min(H,y+3*r+1))
        if x1<=x0 or y1<=y0: continue
        g=np.exp(-((X[y0:y1,x0:x1]-x)**2+(Y[y0:y1,x0:x1]-y)**2)/(2*r*r))*a2
        fr[y0:y1,x0:x1]+=g[...,None]*warm*0.9
    img=Image.fromarray(np.clip(fr,0,255).astype(np.uint8))
    for j in range(NL):
        u=(t+lph[j])%1.0
        y=-60*s+u*(H+120*s); x=lx[j]+lsw[j]*np.sin(u*2*np.pi*2.2+j)
        sp=sprites[j]; tw_=0.25+0.75*abs(np.cos(u*2*np.pi*4+j)); sp=sp.resize((max(2,int(sp.width*tw_)),sp.height),Image.BICUBIC)
        sp=sp.rotate(lrot[j]+lspin[j]*u*3,resample=Image.BICUBIC,expand=True)
        lit=1.0+0.25*beam[int(np.clip(y,0,H-1)),int(np.clip(x,0,W-1))]
        if lit!=1.0:
            r_,g_,b_,a_=sp.split(); sp=Image.merge("RGBA",[c.point(lambda v:min(255,int(v*lit))) for c in (r_,g_,b_)]+[a_])
        img.alpha_composite(sp,(int(x-sp.width/2),int(y-sp.height/2))) if False else img.paste(sp,(int(x-sp.width/2),int(y-sp.height/2)),sp)
    ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()

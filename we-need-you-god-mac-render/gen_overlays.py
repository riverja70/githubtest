# Builds two seamless 120 s overlay loops at 1920x1080, 30 fps (scaled to 4K at render time):
#   mist_screen_120s.mp4 : warm mist colour, blended with "screen" (soft mist drifting left->right through the trees)
#   rays_add_120s.mp4    : additive light that makes the sun rays breathe very gently (periods 12 s / 20 s)
import numpy as np, subprocess, sys
from PIL import Image, ImageFilter
STILL=sys.argv[1]; W,H,FPS,PERIOD=1920,1080,30,120.0; OP=0.26; RAYAMP=0.12
base=np.asarray(Image.open(STILL).convert("RGB").resize((W,H),Image.LANCZOS)).astype(np.float32)/255
rng=np.random.default_rng(7)
def fftnoise(h,w,scale,aniso=2.5):
    F=np.fft.fft2(rng.standard_normal((h,w))); fy=np.fft.fftfreq(h)[:,None]; fx=np.fft.fftfreq(w)[None,:]
    r=np.sqrt((fx*aniso)**2+fy**2)+1e-6; F*=np.exp(-(r*scale)**2)/r**0.6
    a=np.real(np.fft.ifft2(F)); return (a-a.mean())/a.std()
h,w=270,960; L1=fftnoise(h,w,24); L2=fftnoise(h,w,12)
ys=np.linspace(0,1,H)[:,None]; xs=np.linspace(0,1,W)[None,:]
band=(np.exp(-((ys-0.62)/0.22)**2)*0.9+0.25*np.exp(-((ys-0.35)/0.25)**2))*(0.75+0.25*xs)
col=np.array([1.0,0.80,0.52],np.float32)
lum=base@np.array([0.299,0.587,0.114],np.float32)
RAY=np.clip((lum-0.50)/0.35,0,1)*np.clip((xs-0.40)/0.25,0,1)*np.clip(1.05-ys,0,1)
RAY=np.asarray(Image.fromarray((RAY*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(20))).astype(np.float32)/255
yy,xx=np.mgrid[0:H,0:W]; RAYPH=((xx+yy*0.9)/W)*2*np.pi*1.5
RB=base*RAY[...,None]*RAYAMP
def enc(name): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-crf","14","-preset","medium","-pix_fmt","yuv444p",name],stdin=subprocess.PIPE)
em,er=enc("mist_screen_120s.mp4"),enc("rays_add_120s.mp4")
def sh(L,pos):
    s=int(np.floor(pos))%w; f=pos-np.floor(pos)
    return (np.roll(L,s,axis=1)*(1-f)+np.roll(L,s+1,axis=1)*f)[:, :w//2]
for i in range(int(PERIOD*FPS)):
    t=i/FPS
    a=sh(L1,(t/PERIOD)*w); b=sh(L2,(t/(PERIOD/2))*w)
    m=1/(1+np.exp(-(0.65*a+0.35*b-0.1)*1.6))
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255
    em.stdin.write((np.clip(m*band*OP,0,1)[...,None]*col*255).astype(np.uint8).tobytes())
    s=0.5+0.5*(0.6*np.sin(2*np.pi*t/12+RAYPH)+0.4*np.sin(2*np.pi*t/20+RAYPH*0.6))
    er.stdin.write((np.clip(RB*s[...,None],0,1)*255).astype(np.uint8).tobytes())
    if i%300==0: print(i,flush=True)
for e in (em,er): e.stdin.close(); e.wait()

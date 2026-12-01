# Builds two seamless 120 s overlay loops at 1920x1080, 30 fps (scaled to 4K at render time):
#   fog_screen_120s.mp4 : warm fog colour, blended with "screen" (fog drifting over the lake and through the trees)
#   light_add_120s.mp4  : additive light: lantern flicker, sun breathing (15 s), shimmer on the sun's reflection
import numpy as np, subprocess, sys
from PIL import Image
STILL=sys.argv[1]; W,H,FPS,PERIOD=1920,1080,30,120.0; OP=0.40
base=np.asarray(Image.open(STILL).convert("RGB").resize((W,H),Image.LANCZOS)).astype(np.float32)/255
rng=np.random.default_rng(11)
def fftnoise(h,w,scale,aniso=3.0):
    F=np.fft.fft2(rng.standard_normal((h,w))); fy=np.fft.fftfreq(h)[:,None]; fx=np.fft.fftfreq(w)[None,:]
    r=np.sqrt((fx*aniso)**2+fy**2)+1e-6; F*=np.exp(-(r*scale)**2)/r**0.6
    a=np.real(np.fft.ifft2(F)); return (a-a.mean())/a.std()
h,w=270,960; L1=fftnoise(h,w,22); L2=fftnoise(h,w,10,4.0); ST=fftnoise(h,w,3,0.15)
ys=np.linspace(0,1,H)[:,None]; xs=np.linspace(0,1,W)[None,:]
band=(0.95*np.exp(-((ys-0.42)/0.10)**2)+0.55*np.exp(-((ys-0.70)/0.20)**2)+0.35*np.exp(-((ys-0.28)/0.08)**2))*np.ones_like(xs)
col=np.array([1.0,0.83,0.62],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
d=np.sqrt((xx-0.816*W)**2+(yy-0.586*H)**2)/W
GLOW=(np.exp(-(d/0.035)**2)*0.9+np.exp(-(d/0.10)**2)*0.35)[...,None]*np.array([1.0,0.62,0.25],np.float32)
SUN=(np.exp(-(np.sqrt((xx-0.40*W)**2+(yy-0.24*H)**2)/W/0.12)**2))[...,None]*base
REFL=(np.exp(-((xx-0.40*W)/(0.05*W))**2)*np.exp(-((yy-0.46*H)/(0.08*H))**2))[...,None]*base
def flick(t):
    k=[37,53,89,131,197]; a=[0.5,0.35,0.25,0.18,0.12]; ph=[0.3,1.7,2.9,4.1,5.3]
    return sum(ai*np.sin(2*np.pi*ki*t/PERIOD+pi) for ki,ai,pi in zip(k,a,ph))/1.4
def enc(name): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-crf","14","-preset","medium","-pix_fmt","yuv444p",name],stdin=subprocess.PIPE)
ef,el=enc("fog_screen_120s.mp4"),enc("light_add_120s.mp4")
def sh(L,pos):
    s=int(np.floor(pos))%w; f=pos-np.floor(pos)
    return (np.roll(L,s,axis=1)*(1-f)+np.roll(L,s+1,axis=1)*f)[:, :w//2]
def up(a): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255
for i in range(int(PERIOD*FPS)):
    t=i/FPS
    m=1/(1+np.exp(-(0.65*sh(L1,(t/PERIOD)*w)+0.35*sh(L2,(t/(PERIOD/2))*w)-0.05)*1.5))
    ef.stdin.write((np.clip(up(m)*band*OP,0,1)[...,None]*col*255).astype(np.uint8).tobytes())
    s=up(sh(ST,(t/(PERIOD/3))*w)*0.5+0.5)[...,None]
    L=0.05*SUN*(0.5+0.5*np.sin(2*np.pi*t/15))+0.10*REFL*s+0.10*(0.5+0.5*flick(t))*GLOW
    el.stdin.write((np.clip(L,0,1)*255).astype(np.uint8).tobytes())
    if i%300==0: print(i,flush=True)
for e in (ef,el): e.stdin.close(); e.wait()

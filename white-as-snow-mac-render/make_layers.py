# Builds the seamless 120 s animation layers (run in cloud or Mac; needs numpy, Pillow, ffmpeg):
#  layers/snow_a.mp4   4K gray = alpha of white snowflakes at 3 depths (periodic, loops seamlessly)
#  layers/soft_rgb.mp4 + soft_a.mp4  960x540 valley mist + lantern/window glow flicker (periodic)
import numpy as np, subprocess, math, os, sys
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); L=os.path.join(HERE,"layers"); os.makedirs(L,exist_ok=True)
P=120; FPS=30; N=P*FPS
TEST=int(os.environ.get("TEST","0")); N=min(N,TEST*FPS) if TEST else N
rng=np.random.default_rng(11)
def enc(path,w,h,fmt):
    return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt",fmt,"-s",f"{w}x{h}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p" if fmt=="rgb24" else "gray",path],stdin=subprocess.PIPE)
def snow():
    W,H=3840,2160; HH=H+120
    def sprite(r,blur,a):
        s=int(r*2+blur*4+6); im=Image.new("L",(s,s),0); d=ImageDraw.Draw(im); c=s/2
        d.ellipse((c-r,c-r,c+r,c+r),fill=int(255*a))
        return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
    layers=[dict(n=1300,r=(1.4,2.6),blur=0.8,a=.55,k=(3,5),sway=16),
            dict(n=420,r=(3.2,5.2),blur=1.6,a=.8,k=(6,9),sway=36),
            dict(n=46,r=(10,16),blur=6,a=.7,k=(14,20),sway=70)]
    for Ld in layers:
        n=Ld["n"]; Ld["x"]=rng.uniform(0,W,n); Ld["y0"]=rng.uniform(0,HH,n)
        Ld["v"]=rng.integers(Ld["k"][0],Ld["k"][1]+1,n)*HH/P      # px/s, whole laps per period -> seamless
        Ld["f"]=rng.integers(1,4,n)/P*rng.choice([4,6,8],n)          # sway cycles per period (integer)
        Ld["ph"]=rng.uniform(0,6.283,n)
        Ld["sp"]=[sprite(r,Ld["blur"],Ld["a"]) for r in np.linspace(*Ld["r"],4)]; Ld["si"]=rng.integers(0,4,n)
    e=enc(os.path.join(L,"snow_a.mp4"),W,H,"gray")
    for i in range(N):
        t=i/FPS; im=Image.new("L",(W,H),0)
        for Ld in layers:
            ys=(Ld["y0"]+Ld["v"]*t)%HH-60; xs=(Ld["x"]+Ld["sway"]*np.sin(6.283*Ld["f"]*t+Ld["ph"]))%W
            for x,y,s in zip(xs.astype(int),ys.astype(int),Ld["si"]):
                sp=Ld["sp"][s]
                if -sp.height<y<H: im.paste(255,(int(x),int(y)),sp)
        e.stdin.write(im.tobytes())
        if i%300==0: print("snow",i,"/",N,flush=True)
    e.stdin.close(); e.wait()
def soft():
    W,H=960,540; S=W/1280.0
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    pts=[(715,572,1.0),(903,622,1.0),(978,450,.6),(1126,503,.6),(1041,402,.8),(1098,388,.5)]
    g=[np.exp(-(((xx-x*S)**2+(yy-y*S)**2)/(2*(38*S*s)**2))) for x,y,s in pts]
    fr=[(rng.integers(5,9),rng.integers(10,15),rng.uniform(0,6.28)) for _ in pts]
    TW=W*2; mt=rng.random((24,96)).astype(np.float32)
    mist=np.asarray(Image.fromarray((mt*255).astype(np.uint8)).resize((TW,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(17))).astype(np.float32)/255
    band=np.exp(-((yy[:, :1]-0.54*H)/(0.07*H))**2)
    mistcol=np.array([240,222,236],np.float32); glowcol=np.array([255,175,85],np.float32)
    er=enc(os.path.join(L,"soft_rgb.mp4"),W,H,"rgb24"); ea=enc(os.path.join(L,"soft_a.mp4"),W,H,"gray")
    for i in range(N):
        t=i/FPS
        gl=sum(gk*(0.10+0.06*math.sin(6.283*a/P*7*t+p)+0.04*math.sin(6.283*b/P*9*t+2*p)) for gk,(a,b,p) in zip(g,fr))
        off=(t/P)*TW; o=int(off)%TW; m=np.roll(mist,-o,axis=1)[:, :W]
        am=m*0.32*band; ag=np.clip(gl*1.6,0,1)
        a=1-(1-am)*(1-ag); a=np.maximum(a,1e-4)
        col=(mistcol*am[...,None]+glowcol*ag[...,None]*(1-am[...,None]))/a[...,None]
        er.stdin.write(np.clip(col,0,255).astype(np.uint8).tobytes()); ea.stdin.write((np.clip(a,0,1)*255).astype(np.uint8).tobytes())
    er.stdin.close(); ea.stdin.close(); er.wait(); ea.wait()
if __name__=="__main__":
    which=sys.argv[1] if len(sys.argv)>1 else "all"
    if which in("all","soft"): soft()
    if which in("all","snow"): snow()
    print("layers OK")

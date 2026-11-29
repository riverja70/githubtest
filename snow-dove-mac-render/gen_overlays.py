# Builds two seamless 120 s overlay loops at 1920x1080, 30 fps (scaled to 4K at render time):
#   snow_matte_120s.mp4  : white = snow alpha (3 depth layers, lighter over the dove)
#   twinkle_add_120s.mp4 : additive glow that makes the bokeh lights shimmer gently
import subprocess, numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
W,H,FPS,PERIOD=1920,1080,30,120.0
STILL=sys.argv[1]
rng=np.random.default_rng(7)
LAYERS=[(260,1.6,0.6,0.55,40,10),(120,3.0,1.2,0.70,75,18),(28,7.0,4.0,0.55,130,30)]
fl=[]
for n,r,b,op,v,sw in LAYERS:
    for i in range(n):
        fl.append(dict(x=rng.uniform(0,W),y0=rng.uniform(0,1),loops=int(max(1,round(v*PERIOD/H*(0.8+0.4*rng.random())))),
                       r=r*(0.7+0.6*rng.random()),b=b,op=op*(0.6+0.4*rng.random()),sw=sw,ph=rng.uniform(0,6.283),sk=int(rng.integers(1,4))))
DOVE=(0.58,0.38,0.82,0.78)
st=np.array(Image.open(STILL).convert("RGB").resize((W,H),Image.LANCZOS),np.float32)/255
lum=st.mean(axis=2,keepdims=True); hi=np.clip((lum-0.62)/0.3,0,1)*st
yy,xx=np.mgrid[0:H,0:W]; tw=(np.sin(xx*0.013+yy*0.021)*0.5+np.sin(xx*0.007-yy*0.011+1.3)*0.5)[...,None]
def enc(name): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p",name],stdin=subprocess.PIPE)
es,et=enc("snow_matte_120s.mp4"),enc("twinkle_add_120s.mp4")
for f in range(int(PERIOD*FPS)):
    ph=(f/FPS)/PERIOD
    layers={}
    for k in fl:
        if k['b'] not in layers: layers[k['b']]=Image.new("L",(W,H),0)
        y=((k['y0']+ph*k['loops'])%1.0)*(H+40)-20
        x=(k['x']+k['sw']*np.sin(2*np.pi*ph*k['sk']*6+k['ph']))%W
        op=k['op']*(0.35 if DOVE[0]*W<x<DOVE[2]*W and DOVE[1]*H<y<DOVE[3]*H else 1)
        ImageDraw.Draw(layers[k['b']]).ellipse((x-k['r'],y-k['r'],x+k['r'],y+k['r']),fill=int(255*op))
    a=np.zeros((H,W),np.float32)
    for b,im in layers.items(): a=np.maximum(a,np.array(im.filter(ImageFilter.GaussianBlur(b)),np.float32)/255)
    es.stdin.write(np.repeat((a*255).astype(np.uint8)[...,None],3,axis=2).tobytes())
    add=np.clip(hi*0.12*(0.5+0.5*np.sin(2*np.pi*ph*24+tw*3)),0,1)
    et.stdin.write((add*255).astype(np.uint8).tobytes())
    if f%300==0: print(f,flush=True)
for e in (es,et): e.stdin.close(); e.wait()

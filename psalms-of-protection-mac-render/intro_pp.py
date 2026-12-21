# Psalms of Protection title intro (house standard: random-order blur letters, gold line + KJV ref), centred over the sky.
# usage: FONTS=<kit>/ python intro_pp.py loop.mp4 intro.mp4 random 0 [W]
# overlay animated title on a video: mode 'type' or 'random'
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC,OUT,MODE=sys.argv[1],sys.argv[2],sys.argv[3]
W=int(sys.argv[5]) if len(sys.argv)>5 else 1920; H=W*9//16; FPS=24; T=12.0; S=W/1920
import os
F=os.environ.get('FONTS','/mnt/project-files/scripts/fonts/')
def font(sz,var):
    f=ImageFont.truetype(F+'CormorantGaramond.ttf',sz); f.set_variation_by_name(var); return f
FT=font(int(92*S),'Bold'); FS=font(int(48*S),'SemiBold'); FI=font(int(40*S),'SemiBold')
COL=(255,238,200); GOLD=(240,214,150)
X0=int((int(sys.argv[4]) if len(sys.argv)>4 else 110)*S)
FT=font(int(70*S),'Bold')
TL=['HE THAT DWELLETH IN THE SECRET PLACE','OF THE MOST HIGH SHALL ABIDE','UNDER THE SHADOW OF THE ALMIGHTY.']
lines=[(t,int(W/2-FT.getlength(t)/2),int((70+i*84)*S)) for i,t in enumerate(TL)]
chars=[]  # (ch,x,y)
for txt,x,y in lines:
    for i,ch in enumerate(txt):
        if ch==' ': continue
        cx=x+FT.getlength(txt[:i]); chars.append((ch,cx,y))
n=len(chars); rng=np.random.default_rng(5)
if MODE=='type':
    starts=[0.8+i*0.16 for i in range(n)]; dur=0.06
else:
    order=rng.permutation(n); starts=[0]*n
    for k,i in enumerate(order): starts[i]=0.6+k*(4.6/n)+rng.uniform(0,0.04)
    dur=0.9
tend=max(starts)+dur
ref_t=tend+0.4; sub_t=ref_t+0.8
fade_out=(10.0,11.5)
def a_at(t,s,d):
    return float(np.clip((t-s)/d,0,1))
probe=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC],capture_output=True,text=True)
dec=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-t',str(T),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','14','-preset','slow','-g','288','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
for f in range(int(T*FPS)):
    raw=dec.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    t=f/FPS
    im=Image.frombytes('RGB',(W,H),raw).convert('RGBA')
    gfade=1.0-float(np.clip((t-fade_out[0])/(fade_out[1]-fade_out[0]),0,1))
    tx=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh2=Image.new('RGBA',(W,H),(0,0,0,0)); ds2=ImageDraw.Draw(sh2)
    dt=ImageDraw.Draw(tx); ds=ImageDraw.Draw(sh)
    for (ch,x,y),s in zip(chars,starts):
        a=a_at(t,s,dur)
        if a<=0: continue
        if MODE=='random':
            a=a*a*(3-2*a)
            # each letter: blur-to-sharp, small drop-in
            L=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(L)
            yo=(1-a)*-25*S
            dl.text((x,y+yo),ch,font=FT,fill=COL+(int(255*a*gfade),))
            bl=(1-a)*8*S
            if bl>0.3:
                bb=FT.getbbox(ch); box=(int(x-45*S),int(y+yo-45*S),int(x+bb[2]+45*S),int(y+yo+bb[3]+55*S))
                crop=L.crop(box).filter(ImageFilter.GaussianBlur(bl)); L=Image.new('RGBA',(W,H),(0,0,0,0)); L.paste(crop,box[:2])
            tx=Image.alpha_composite(tx,L)
        else:
            dt.text((x,y),ch,font=FT,fill=COL+(int(255*gfade),))
        ds.text((x+5*S,y+7*S),ch,font=FT,fill=(0,0,0,int(235*a*gfade)))
        ds2.text((x+2*S,y+3*S),ch,font=FT,fill=(25,15,5,int(150*a*gfade)))
    dt=ImageDraw.Draw(tx)
    # typing cursor
    if MODE=='type' and t<tend+1.2:
        k=sum(1 for s in starts if t>=s)
        if k<n: ch,x,y=chars[k]; 
        else: ch,x,y=chars[-1]; x+=FT.getlength(ch)+8
        if k<n: x=x
        if int(t*2.5)%2==0 or k<n:
            dt.rectangle([x+4,y+30,x+12,y+125],fill=COL+(int(220*gfade),))
    # gold line grows + reference
    la=a_at(t,ref_t,0.8); 
    if la>0:
        y=710+165+70-44+44  # gap like cover B
        yl=int((70+3*84+28)*S); hw=150*S*la; cx=W/2
        dt.line([(cx-hw,yl),(cx+hw,yl)],fill=(232,200,130,int(255*gfade)),width=max(3,int(3*S)))
        ra=a_at(t,ref_t+0.4,0.8); R='Psalm 91:1'; rw=FS.getlength(R,features=['lnum']); rx=cx-rw/2; ry=yl+14*S
        ds.text((rx+3*S,ry+4*S),R,features=['lnum'],font=FS,fill=(0,0,0,int(220*ra*gfade)))
        ds2.text((rx+1*S,ry+2*S),R,features=['lnum'],font=FS,fill=(25,15,5,int(150*ra*gfade)))
        dt.text((rx,ry),R,features=['lnum'],font=FS,fill=GOLD+(int(255*ra*gfade),))
    sh=sh.filter(ImageFilter.GaussianBlur(9*S))
    sh2=sh2.filter(ImageFilter.GaussianBlur(2.5*S))
    im=Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(im,sh),sh2),tx).convert('RGB')
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait(); dec.terminate()

# KJV cover: THE SPIRIT / itself maketh intercession for us / ROMANS 8:26 / SOAKING WORSHIP on kneeling still
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D="/mnt/project-files/When You Dont Know What to Pray 1 Hour/"; FD="/mnt/project-files/scripts/fonts/CormorantGaramond.ttf"
W,H=3840,2160
bg=Image.open(D+"Background 2 kneeling - 4K.jpg").convert("RGB")
a=np.asarray(bg).astype(np.float32)
X=np.linspace(0,1,W)[None,:]; dark=np.clip((X-0.45)/0.25,0,1)*0.42
a=a*(1-dark[...,None]); bg=Image.fromarray(a.astype(np.uint8)).convert("RGBA")
def font(sz,w):
    f=ImageFont.truetype(FD,sz); f.set_variation_by_axes([w]); return f
GOLD=(232,196,120); CREAM=(250,240,222)
cx=2840
txt=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(txt)
def ctext(y,s,f,fill,sp=0):
    ws=[d.textlength(c,font=f) for c in s]; tot=sum(ws)+sp*(len(s)-1); x=cx-tot/2
    for c,w in zip(s,ws): d.text((x,y),c,font=f,fill=fill,anchor="ls"); x+=w+sp
    return tot
f1=font(270,560)
# THE (cream) + SPIRIT (gold)
w_the=d.textlength("THE ",font=f1); w_sp=d.textlength("SPIRIT",font=f1); x=cx-(w_the+w_sp)/2
d.text((x,760),"THE ",font=f1,fill=CREAM,anchor="ls"); d.text((x+w_the,760),"SPIRIT",font=f1,fill=GOLD,anchor="ls")
# line with diamond
def dline(y,half,gap=34):
    d.line([(cx-half,y),(cx-gap,y)],fill=GOLD,width=5); d.line([(cx+gap,y),(cx+half,y)],fill=GOLD,width=5)
    d.polygon([(cx,y-15),(cx+15,y),(cx,y+15),(cx-15,y)],fill=GOLD)
dline(900,600)
ctext(1130,"itself maketh",font(150,500),CREAM)
ctext(1290,"intercession for us",font(150,500),CREAM)
f3=font(118,600); tw=ctext(1500,"ROMANS 8:26",f3,GOLD,sp=22)
for sgn in (-1,1):
    x0=cx+sgn*(tw/2+50); x1=cx+sgn*(tw/2+330); y=1460
    d.line([(x0,y),(x1,y)],fill=GOLD,width=6); d.polygon([(x1,y-14),(x1+sgn*14,y),(x1,y+14),(x1-sgn*14,y)],fill=GOLD)
ctext(1700,"SOAKING WORSHIP",font(84,650),CREAM,sp=26)
al=np.asarray(txt)[...,3]
sh=Image.fromarray(al).filter(ImageFilter.GaussianBlur(14)); sh2=Image.fromarray(al).filter(ImageFilter.GaussianBlur(4))
shl=Image.new("RGBA",(W,H),(10,6,2,0)); shl.putalpha(sh.point(lambda v:int(v*0.85)))
shl2=Image.new("RGBA",(W,H),(20,10,4,0)); shl2.putalpha(sh2.point(lambda v:int(v*0.6)))
im=bg; im=Image.alpha_composite(im,shl.transform((W,H),Image.AFFINE,(1,0,-8,0,1,-10)))
im=Image.alpha_composite(im,shl2.transform((W,H),Image.AFFINE,(1,0,-3,0,1,-4))); im=Image.alpha_composite(im,txt).convert("RGB")
im.save(D+"cover/Cover THE SPIRIT (4K, first frame).jpg",quality=93)
im.resize((1920,1080),Image.LANCZOS).save(D+"cover/Cover THE SPIRIT (1920).jpg",quality=92)
im.resize((1280,720),Image.LANCZOS).save(D+"cover/Cover THE SPIRIT (YouTube 1280x720).jpg",quality=92)
im.resize((360,203),Image.LANCZOS).save("/tmp/w/phone.jpg",quality=92)

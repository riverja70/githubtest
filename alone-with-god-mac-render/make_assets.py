# Builds the 4K overlay assets: scrolling KJV verse strip, scroll window mask, CTA banners, verses .srt
import json, textwrap, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,"assets"); os.makedirs(A,exist_ok=True)
F=os.path.join(HERE,"fonts")+"/"
V=json.load(open(os.path.join(HERE,"verses.json")))
SW,D=1500,1150           # strip width, block height (one verse per block)
WH=1300                  # scroll window height
GOLD=(246,208,128,255)
def font(n,s,var=None):
    f=ImageFont.truetype(F+n,s)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f
body=font("CormorantGaramond.ttf",112,"SemiBold"); rf=font("PlayfairDisplay.ttf",60,"Bold")
def block(ref,text):
    im=Image.new("RGBA",(SW,D),(0,0,0,0)); d=ImageDraw.Draw(im)
    lines=textwrap.wrap(text,25); lh=126; th=84+lh*len(lines); y=(D-th)//2
    # spaced gold reference
    r=ref.upper(); sp=8; ws=[d.textlength(c,font=rf) for c in r]; x=(SW-(sum(ws)+sp*(len(r)-1)))/2
    for c,w in zip(r,ws): d.text((x,y),c,font=rf,fill=GOLD); x+=w+sp
    y+=92
    for ln in lines:
        tw=d.textlength(ln,font=body); d.text(((SW-tw)/2,y),ln,font=body,fill=(255,255,255,250)); y+=lh
    a=im.split()[3]
    halo=Image.new("RGBA",im.size,(20,10,4,0)); halo.putalpha(a.filter(ImageFilter.GaussianBlur(28)).point(lambda v:min(255,int(v*1.6))))
    sh=Image.new("RGBA",im.size,(0,0,0,0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(6)).point(lambda v:min(255,int(v*1.1))))
    return Image.alpha_composite(Image.alpha_composite(halo,sh),im)
strip=Image.new("RGBA",(SW,D*(len(V)+1)),(0,0,0,0))
for i,(r,t) in enumerate(V+[V[0]]): strip.alpha_composite(block(r,t),(0,i*D))
strip.save(os.path.join(A,"verse_strip.png"))
# window mask: soft fade top/bottom
m=Image.new("L",(SW,WH),255); dm=ImageDraw.Draw(m); FZ=260
for y in range(FZ):
    v=int(255*(y/FZ)**1.5); dm.line((0,y,SW,y),fill=v); dm.line((0,WH-1-y,SW,WH-1-y),fill=v)
m.save(os.path.join(A,"window_mask.png"))
# CTA banners (long-video exception: small, top-right, never mistaken for Scripture)
W,H=3840,2160
def pill(d,cx,cy,text,fill,outline,f):
    tw=d.textlength(text,font=f); w=tw+90; h=124
    d.rounded_rectangle((cx-w/2,cy-h/2,cx+w/2,cy+h/2),radius=h//2,fill=fill,outline=outline,width=6)
    d.text((cx,cy+2),text,font=f,fill=(255,255,255,255),anchor="mm")
def banner(title,buttons,out):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    tf=font("PlayfairDisplay.ttf",80,"Bold"); bf=font("Anton.ttf",72)
    tw=d.textlength(title,font=tf); bw=max(tw+140, 1100); x1=W-120; x0=x1-bw; y0=120; y1=y0+(330 if buttons else 190)
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((x0+10,y0+16,x1+10,y1+16),radius=50,fill=(0,0,0,150))
    im=Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)),im); d=ImageDraw.Draw(im)
    d.rounded_rectangle((x0,y0,x1,y1),radius=50,fill=(28,16,8,215),outline=(240,200,110,170),width=4)
    cx=(x0+x1)/2; d.text((cx,y0+95),title,font=tf,fill=(255,246,230,255),anchor="mm")
    if buttons:
        ws=[d.textlength(b[0],font=bf)+90 for b in buttons]; gap=40; x=cx-(sum(ws)+gap*(len(ws)-1))/2
        for (t,fill,ol),w in zip(buttons,ws): pill(d,x+w/2,y0+235,t,fill,ol,bf); x+=w+gap
    im.save(out)
grey=((255,255,255,60),(255,255,255,200)); red=((204,0,0,255),(255,255,255,0))
banner("Did this bring you peace today?",[("LIKE",)+grey,("SUBSCRIBE",)+red,("SHARE",)+grey],os.path.join(A,"cta_sub.png"))
banner("Type Amen below if you believe",[],os.path.join(A,"cta_amen.png"))
banner("Share this with someone who needs prayer",[],os.path.join(A,"cta_share.png"))
print("assets OK")

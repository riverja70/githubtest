#!/usr/bin/env python3
"""Cover / thumbnail for Psalm 91 3h: big bold phone-readable text over the lake still.
python3 cover.py <lake still png>  -> cover_4k.jpg (frame 1) + cover_youtube_1280.jpg"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "fonts")
W, H = 3840, 2160
src = Image.open(sys.argv[1]).convert("RGB")
sw0, sh = src.size
if sw0/sh > W/H: sw, ch = sh*W/H, sh
else: sw, ch = sw0, sw0*H/W
ox, oy = (sw0-sw)/2, (sh-ch)/2
ZOOM, ZCX, ZCY = float(os.environ.get("ZOOM", "1.35")), 0.50, 0.27   # cover is zoomed in on the mountains
cw0, ch0 = sw/ZOOM, ch/ZOOM
x0 = ox + min(max(ZCX*sw - cw0/2, 0), sw-cw0); y0 = oy + min(max(ZCY*ch - ch0/2, 0), ch-ch0)
BOX = (x0, y0, x0+cw0, y0+ch0)
bg = src.crop(BOX).resize((W, H), Image.LANCZOS)
bg = ImageEnhance.Contrast(bg).enhance(1.12)
import numpy as np
a = np.asarray(bg).astype(np.float32)/255
lum = a.mean(axis=2, keepdims=True)
warm = np.array([1.10, 0.86, 0.68], np.float32)            # amber / gold grade like the reference
a = np.clip(a*warm*(0.55+0.55*lum), 0, 1)
a = a**np.array([1.05, 1.12, 1.20], np.float32)             # lift reds, deepen blues into teal shadows
yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx-0.5*W)/W)**2 + ((yy-0.45*H)/H)**2)
glow = np.exp(-(d/0.22)**2)[..., None]*np.array([0.30, 0.17, 0.06], np.float32)   # warm sun glow
vign = (1 - 0.45*np.clip((d-0.35)/0.45, 0, 1))[..., None]
a = np.clip((a + glow)*vign, 0, 1)
STR = float(os.environ.get("WARM", "0.3"))   # grade strength (1 = full amber)
orig = np.asarray(ImageEnhance.Contrast(src.crop(BOX).resize((W, H), Image.LANCZOS)).enhance(1.12)).astype(np.float32)/255
a = a*STR + orig*vign*(1-STR)
gr = a.mean(axis=2, keepdims=True); a = np.clip(gr + (a-gr)*0.85, 0, 1)   # slightly less saturated
bg = Image.fromarray((a*255+0.5).astype(np.uint8))
# gentle dark vignette at top so white text pops
_t = np.clip(1-np.arange(H)/1300, 0, 1)**1.6*0.22
a2 = np.asarray(bg).astype(np.float32)/255*(1-_t[:, None, None])
a2 = np.clip(0.5+(a2-0.5)*1.10, 0, 1)                                   # a touch more contrast
a2 += (np.random.default_rng(1).random(a2.shape, dtype=np.float32)-0.5)/255*1.5   # dither: no banding
bg = Image.fromarray((np.clip(a2, 0, 1)*255+0.5).astype(np.uint8))
bg = bg.filter(ImageFilter.UnsharpMask(radius=3, percent=60, threshold=2))       # crisper detail
txt = Image.new("RGBA", (W, H), (0,0,0,0)); dt = ImageDraw.Draw(txt)
big = ImageFont.truetype(os.path.join(F, "PlayfairDisplay.ttf"), 360)
try: big.set_variation_by_name(os.environ.get("TITLE_WEIGHT", "SemiBold"))
except Exception: pass
mid = ImageFont.truetype(os.path.join(F, "PlayfairDisplay.ttf"), 210)
try: mid.set_variation_by_name("Bold")
except Exception: pass
small = ImageFont.truetype(os.path.join(F, "Anton.ttf"), 150)
cx = W // 2
dt.text((cx, 470), "UNDER HIS WINGS", font=big, fill=(255,247,228,255), anchor="mm", stroke_width=2, stroke_fill=(40,24,10,255))
dt.text((cx, 790), "PSALM 91", font=mid, fill=(250,196,70,255), anchor="mm")
# shadow
a = txt.split()[3]
shad = Image.new("RGBA", (W, H), (0,0,0,0)); shad.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, int(v*1.25))))
out = Image.alpha_composite(bg.convert("RGBA"), shad); out = Image.alpha_composite(out, txt)
# red 3 HOURS badge, bottom right (clear of YouTube's time stamp bottom-right corner on thumbs: placed bottom-left)
bd = ImageDraw.Draw(out)
label = "3 HOURS"; tw = bd.textlength(label, font=small)
x0, y0 = 170, H - 400; x1 = x0 + tw + 150
bd.rounded_rectangle((x0, y0, x1, y0+230), radius=70, fill=(10,8,6,235), outline=(240,190,80,255), width=10)
bd.text(((x0+x1)/2, y0+115), label, font=small, fill=(250,205,95,255), anchor="mm")
out = out.convert("RGB")
out.save(os.path.join(HERE, "cover_4k.jpg"), quality=97, subsampling=0)
out.save(os.path.join(HERE, "cover_4k.png"))
out.resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1, percent=40, threshold=1)).save(os.path.join(HERE, "cover_youtube_1280.jpg"), quality=97, subsampling=0)
print("cover OK")

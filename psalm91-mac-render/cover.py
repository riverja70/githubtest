#!/usr/bin/env python3
"""Cover / thumbnail for Psalm 91 3h: big bold phone-readable text over the lake still.
python3 cover.py <lake still png>  -> cover_4k.jpg (frame 1) + cover_youtube_1280.jpg"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "fonts")
W, H = 3840, 2160
src = Image.open(sys.argv[1]).convert("RGB")
sw, sh = src.size; ch = sw * H / W
bg = src.crop((0, (sh-ch)/2, sw, (sh+ch)/2)).resize((W, H), Image.LANCZOS)
bg = ImageEnhance.Contrast(bg).enhance(1.08)
# gentle dark vignette at top so white text pops
vg = Image.new("L", (W, H), 0); d = ImageDraw.Draw(vg)
for y in range(1300): d.line((0, y, W, y), fill=int(110*(1-y/1300)**1.6))
bg = Image.composite(Image.new("RGB", (W, H), (8, 14, 24)), bg, vg)
txt = Image.new("RGBA", (W, H), (0,0,0,0)); dt = ImageDraw.Draw(txt)
big = ImageFont.truetype(os.path.join(F, "Anton.ttf"), 470)
mid = ImageFont.truetype(os.path.join(F, "PlayfairDisplay.ttf"), 190)
try: mid.set_variation_by_name("Bold")
except Exception: pass
small = ImageFont.truetype(os.path.join(F, "Anton.ttf"), 150)
cx = W // 2
dt.text((cx, 560), "UNDER HIS WINGS", font=big, fill=(255,255,255,255), anchor="mm")
dt.text((cx, 900), "PSALM 91", font=mid, fill=(255,214,130,255), anchor="mm")
# shadow
a = txt.split()[3]
shad = Image.new("RGBA", (W, H), (0,0,0,0)); shad.putalpha(a.filter(ImageFilter.GaussianBlur(26)).point(lambda v: min(255, int(v*1.5))))
out = Image.alpha_composite(bg.convert("RGBA"), shad); out = Image.alpha_composite(out, txt)
# red 3 HOURS badge, bottom right (clear of YouTube's time stamp bottom-right corner on thumbs: placed bottom-left)
bd = ImageDraw.Draw(out)
label = "3 HOURS"; tw = bd.textlength(label, font=small)
x0, y0 = 170, H - 420; bd.rounded_rectangle((x0, y0, x0+tw+150, y0+250), radius=60, fill=(205,20,20,255))
bd.text((x0+75+tw/2, y0+125), label, font=small, fill=(255,255,255,255), anchor="mm")
out = out.convert("RGB")
out.save(os.path.join(HERE, "cover_4k.jpg"), quality=94)
out.resize((1280, 720), Image.LANCZOS).save(os.path.join(HERE, "cover_youtube_1280.jpg"), quality=92)
print("cover OK")

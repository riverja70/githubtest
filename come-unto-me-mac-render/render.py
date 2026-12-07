#!/usr/bin/env python3
"""COME UNTO ME | 1-hour wisteria garden soaking video - 4K render (Mac).
Run from this folder:  python3 render.py            full ~64 min 4K (HEVC videotoolbox 22 Mb/s)
                       TEST=40 python3 render.py    first 40 s at 1080p (quick check)
                       CTA_TEST=1 TEST=40 ...       also shows the subscribe card at 0:30
Needs ffmpeg + Pillow. Files: clips/r1.mp4 r2.mp4 r3.mp4 (joinable return-to-pose roller clips,
all start/end on the same pose), cover_4k.jpg, verses.json, stamps.tsv, fonts/, and the music
"Come Unto Me - Music Mix 1H.m4a" (downloaded automatically if missing)."""
import os, subprocess, json, random, hashlib, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TEST = int(os.environ.get("TEST", "0"))
W, H = (1920, 1080) if TEST else (3840, 2160); k = W/1920      # design units = 1080p
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
def P(*a): return os.path.join(HERE, *a)
MIX = P("Come Unto Me - Music Mix 1H.m4a")
MIX_URL = "https://d2ol7oe51mr4n9.cloudfront.net/user_3JcW77wf9pF7M24fYOO8Hrhzs4i/3a106400-ead2-4853-8fc4-b8906a758bfc.zip"
MIX_MD5 = "fe655d5e28ec5bc20c9f3842322194a3"
if not os.path.exists(MIX):
    import zipfile
    print("downloading music mix (122 MB) ..."); urllib.request.urlretrieve(MIX_URL, P("mix.zip"))
    zipfile.ZipFile(P("mix.zip")).extractall(HERE); os.remove(P("mix.zip"))
    if hashlib.md5(open(MIX, "rb").read()).hexdigest() != MIX_MD5: raise SystemExit("music md5 mismatch, delete the m4a and retry")
OUT = P(f"TEST {TEST}s 1080p.mp4") if TEST else P("Come Unto Me - 1 Hour 4K.mp4")
HOLD, XF = 1.5, 2.0
VENC = ["-c:v","libx264","-crf","20","-preset","veryfast"] if TEST else ["-c:v","hevc_videotoolbox","-b:v","22M","-tag:v","hvc1"]
if os.environ.get("ENC") == "x264": VENC = ["-c:v","libx264","-crf","18","-preset","medium"]
os.makedirs(P("build"), exist_ok=True)
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
FULL = dur(MIX); TOTAL = min(FULL, TEST) if TEST else FULL
print(f"music {FULL/60:.1f} min, rendering {TOTAL:.0f}s at {W}x{H}")
TRACKS = [l.rstrip("\n").split("\t") for l in open(P("stamps.tsv")) if l.strip()]   # start_sec, title, ref
def S(x): return int(round(x*k))
FD = P("fonts") + "/"
def font(name, size, axes=None):
    f = ImageFont.truetype(FD+name, S(size))
    if axes:
        try: f.set_variation_by_axes(axes)
        except Exception: pass
    return f
def T(d, xy, txt, f, fill, **kw):       # Cormorant needs lining figures (lnum) or "11:28" looks old-style
    try: d.text(xy, txt, font=f, fill=fill, features=["lnum","pnum"], **kw)
    except Exception: d.text(xy, txt, font=f, fill=fill, **kw)
WHITE = (255,255,255); GOLD = (255,219,115)

# ---- background: random chain of 10 s return-to-pose clips (moves r1/r2 shuffled, 1-3 calm r3 between) ----
random.seed(int(os.environ.get("SEED", "7")))
plan, moves = [], []
while len(plan)*10 < TOTAL + 30:
    plan += ["r3"]*random.randint(1, 3)
    if not moves: moves = ["r1","r2"]; random.shuffle(moves)
    plan.append(moves.pop(0))
with open(P("build","bg_list.txt"), "w") as fh:
    for c in plan: fh.write(f"file '{P('clips', c + '.mp4')}'\n")

# ---- scrolling KJV verses: one tall strip, centre-left column, continuous 24 px/s (1 px/frame at 1080p) ----
COLW = 820; CW = COLW+80; CX = int(1920*0.36); TOP, BOT = 150, 930; WIN = BOT-TOP; SPEED = 24
x0 = CX - CW//2
fv = font("PlayfairDisplay.ttf", 46, [500]); fr = font("CormorantGaramond.ttf", 40, [600])
def wrap(t, f, w):
    out, line = [], ""
    for wd in t.split():
        s = (line+" "+wd).strip()
        if f.getlength(s) <= w: line = s
        else: out.append(line); line = wd
    out.append(line); return out
V = json.load(open(P("verses.json")))
LH, GAP = 66, 150
blocks = [(wrap(t, fv, S(COLW)), r) for t, r in V]
hgt = sum(S(len(l)*LH + 56 + GAP) for l, _ in blocks)
strip_png = P("build", f"verse_strip_{W}.png")
PER = S(WIN) + hgt                                       # one cycle = blank window + all verses (soft pause between cycles)
if not os.path.exists(strip_png):
    tx = Image.new("RGBA", (S(CW), PER + S(WIN)), (0,0,0,0)); d = ImageDraw.Draw(tx)
    y = S(WIN)
    for lines, r in blocks:
        for ln in lines: d.text((S(CW)/2, y), ln, font=fv, fill=WHITE+(255,), anchor="ma"); y += S(LH)
        T(d, (S(CW)/2, y+S(10)), "— "+r, fr, GOLD+(255,), anchor="ma"); y += S(56+GAP)
    import numpy as np
    a = tx.split()[3]
    sa = np.maximum(np.asarray(a.filter(ImageFilter.GaussianBlur(3*k))), np.asarray(a.filter(ImageFilter.GaussianBlur(8*k))))
    sh = Image.new("RGBA", tx.size, (0,0,0,0)); sh.putalpha(Image.fromarray(sa).point(lambda v: min(255, int(v*0.72))))
    Image.alpha_composite(sh, tx).save(strip_png)
mask_png = P("build", f"window_mask_{W}.png")
if not os.path.exists(mask_png):
    m = Image.new("L", (S(CW), S(WIN)), 255); dm = ImageDraw.Draw(m); FZ = S(140)
    for y in range(FZ):
        v = int(255*y/FZ); dm.line((0,y,S(CW),y), fill=v); dm.line((0,S(WIN)-1-y,S(CW),S(WIN)-1-y), fill=v)
    m.save(mask_png)
panel_png = P("build", f"panel_{W}.png")
if not os.path.exists(panel_png):
    pm = Image.new("L", (W, H), 0); ImageDraw.Draw(pm).rounded_rectangle([S(x0-10), S(TOP-10), S(x0+CW+10), S(BOT+10)], radius=S(60), fill=255)
    pm = pm.filter(ImageFilter.GaussianBlur(45*k)).point(lambda v: int(v*0.42))
    pi = Image.new("RGBA", (W, H), (0,0,0,0)); pi.putalpha(pm); pi.save(panel_png)
T0 = HOLD + XF + 4.0; TEND = FULL - 24.0                # last ~20 s text-free

# ---- track stamps lower-left (Playfair white + gold ref on soft dark glow), 8 s each ----
fs = font("PlayfairDisplay.ttf", 54); fs2 = font("CormorantGaramond.ttf", 34, [600])
stamps = []
for i, (st, name, ref) in enumerate(TRACKS):
    t0 = HOLD + XF + 1.0 if i == 0 else float(st) + 1.0
    if t0 + 8 > FULL - 20 or t0 > TOTAL: continue
    png = P("build", f"stamp_{i+1:02d}_{W}.png")
    if not os.path.exists(png):
        bw = max(fs.getlength(name), fs2.getlength(ref)) + S(90)
        pm = Image.new("L", (W, H), 0); ImageDraw.Draw(pm).rounded_rectangle([S(30), H-S(200), S(30)+bw, H-S(50)], radius=S(50), fill=255)
        pm = pm.filter(ImageFilter.GaussianBlur(40*k)).point(lambda v: int(v*0.45))
        im = Image.new("RGBA", (W, H), (0,0,0,0)); im.putalpha(pm)
        tx = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(tx)
        d.text((S(70), H-S(170)), name, font=fs, fill=WHITE+(255,)); T(d, (S(74), H-S(100)), ref, fs2, GOLD+(255,))
        sh = Image.new("RGBA", (W, H), (0,0,0,0)); sh.putalpha(tx.split()[3].filter(ImageFilter.GaussianBlur(5*k)).point(lambda v: int(v*0.6)))
        Image.alpha_composite(Image.alpha_composite(im, sh), tx).save(png)
    stamps.append((png, t0))

# ---- CTA cards top-right (long-video exception, ~20 and ~40 min) ----
def cta(title, buttons, out):
    if os.path.exists(out): return
    tf = font("PlayfairDisplay.ttf", 40, [700]); bf = font("PlayfairDisplay.ttf", 34, [700])
    im = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(im)
    bw = max(d.textlength(title, font=tf)+S(70), S(560)); x1 = W-S(60); xa = x1-bw; y0 = S(60); y1 = y0+S(165 if buttons else 95)
    sh = Image.new("RGBA", (W, H), (0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((xa+S(5), y0+S(8), x1+S(5), y1+S(8)), radius=S(25), fill=(0,0,0,150))
    im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12*k)), im); d = ImageDraw.Draw(im)
    d.rounded_rectangle((xa, y0, x1, y1), radius=S(25), fill=(28,22,14,215), outline=(240,205,115,170), width=max(2, S(2)))
    cx = (xa+x1)/2; d.text((cx, y0+S(48)), title, font=tf, fill=(255,248,232,255), anchor="mm")
    if buttons:
        ws = [d.textlength(b, font=bf)+S(46) for b, _ in buttons]; gap = S(20); x = cx-(sum(ws)+gap*(len(ws)-1))/2
        for (b, fill), w in zip(buttons, ws):
            pl = Image.new("RGBA", (W, H), (0,0,0,0)); ImageDraw.Draw(pl).rounded_rectangle((x, y0+S(88), x+w, y0+S(148)), radius=S(30), fill=fill, outline=(255,255,255,190), width=max(2, S(2)))
            im = Image.alpha_composite(im, pl); d = ImageDraw.Draw(im)
            if False: d.rounded_rectangle((x, y0+S(88), x+w, y0+S(148)), radius=S(30), fill=fill, outline=(255,255,255,190), width=max(2, S(2)))
            d.text((x+w/2, y0+S(118)), b, font=bf, fill=(255,255,255,255) if fill[3] < 200 else (40,28,10,255), anchor="mm"); x += w+gap
    im.save(out)
cta("Did this bring you peace today?", [("LIKE",(255,255,255,60)),("SUBSCRIBE",(240,200,100,255)),("SHARE",(255,255,255,60))], P("build", f"cta_sub_{W}.png"))
cta("Type Amen below if you believe", [], P("build", f"cta_amen_{W}.png"))
CTAS = [(P("build", f"cta_sub_{W}.png"), 20*60), (P("build", f"cta_amen_{W}.png"), 40*60)]
if os.environ.get("CTA_TEST"): CTAS = [(P("build", f"cta_sub_{W}.png"), 30)]
CTAS = [(f, s) for f, s in CTAS if s+9 < min(TOTAL, FULL-20)]

# ---- ffmpeg composite ----
TT = f"trim=0:{TOTAL},setpts=PTS-STARTPTS"
inputs = ["-f","concat","-safe","0","-i",P("build","bg_list.txt"),                 # 0
          "-loop","1","-framerate",str(FPS),"-i",P("cover_4k.jpg"),               # 1
          "-i",MIX,                                                               # 2
          "-loop","1","-framerate",str(FPS),"-i",strip_png,                       # 3
          "-loop","1","-framerate",str(FPS),"-i",mask_png,                        # 4
          "-loop","1","-framerate",str(FPS),"-i",panel_png]                       # 5
fc = [f"[0:v]fps={FPS},scale={W}:{H}:flags=lanczos,format=yuv444p,{TT},settb=AVTB,setsar=1[main]",
      f"[1:v]scale={W}:{H},format=yuv444p,trim=0:{HOLD+XF+0.5},setpts=PTS-STARTPTS,settb=AVTB,setsar=1[op]",
      f"[op][main]xfade=transition=fadewhite:duration={XF}:offset={HOLD},trim=0:{TOTAL}[v00]",
      f"[3:v]format=rgba,{TT}[strip]",
      f"color=c=black@0.0:s={S(CW)}x{S(WIN)}:r={FPS}:d={TOTAL},format=rgba[can]",
      f"[can][strip]overlay=x=0:y='-mod(floor(t*{FPS}+0.5)*{S(SPEED)/FPS:.4f},{PER})':eval=frame:format=rgb,format=rgba,split[w0][w0b]",
      f"[4:v]format=gray,{TT}[wm]",
      "[w0]alphaextract[wa]", "[wa][wm]blend=all_mode=multiply[wa2]", "[w0b][wa2]alphamerge[w1]",
      f"[5:v]format=rgba,{TT}[pan0]",
      f"[pan0]fade=t=in:st={T0}:d=2:alpha=1,fade=t=out:st={TEND}:d=3:alpha=1[pan]",
      f"[w1]fade=t=in:st={T0}:d=2:alpha=1,fade=t=out:st={TEND}:d=3:alpha=1[win]",
      f"[v00][pan]overlay=format=yuv444:enable='between(t,{T0},{TEND+3})'[v01]",
      f"[v01][win]overlay=x={S(x0)}:y={S(TOP)}:format=yuv444:enable='between(t,{T0},{TEND+3})'[v0]"]
nxt, last = 6, "v0"
for j, (f, s0) in enumerate(CTAS):
    inputs += ["-loop","1","-framerate",str(FPS),"-i",f]
    fc += [f"[{nxt}:v]format=rgba,trim=0:9,setpts=PTS-STARTPTS,fade=t=in:st=0:d=1:alpha=1,fade=t=out:st=8:d=1:alpha=1,setpts=PTS+{s0}/TB[c{j}]",
           f"[{last}][c{j}]overlay=eof_action=pass:format=yuv444:enable='between(t,{s0},{s0+9})'[vc{j}]"]
    last = f"vc{j}"; nxt += 1
for j, (png, t0) in enumerate(stamps):
    inputs += ["-loop","1","-framerate",str(FPS),"-i",png]
    fc += [f"[{nxt}:v]format=rgba,trim=0:8,setpts=PTS-STARTPTS,fade=t=in:st=0:d=1:alpha=1,fade=t=out:st=7:d=1:alpha=1,setpts=PTS+{t0}/TB[s{j}]",
           f"[{last}][s{j}]overlay=eof_action=pass:format=yuv444:enable='between(t,{t0},{t0+8})'[vs{j}]"]
    last = f"vs{j}"; nxt += 1
fc.append(f"[{last}]format=yuv420p[vout]")
subprocess.run(["ffmpeg","-y","-v","warning","-stats",*inputs,"-filter_complex",";".join(fc),"-map","[vout]","-map","2:a",
                "-t",str(TOTAL),*VENC,"-pix_fmt","yuv420p","-r",str(FPS),"-c:a","copy","-movflags","+faststart",OUT], check=True)
with open(P("Chapters (copy into description).txt"), "w") as fh:
    for st, name, ref in TRACKS:
        s = int(round(float(st))); fh.write(f"{s//60:02d}:{s%60:02d} {name} ({ref})\n")
print("DONE", OUT, dur(OUT))

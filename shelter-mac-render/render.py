#!/usr/bin/env python3
"""A Shelter for Me | 1-hour soaking worship (Psalm 61:3) - 4K render on the Mac.
Run from this folder:  python3 make_assets.py   (once)
                       TEST=60 python3 render.py (first 60 s at 1080p, quick check)
                       python3 render.py         (full 4K)
Needs in this folder: mix.m4a (final 1h music), clip.mp4 (Seedance 4K, start image only), cover_4k.jpg.
Needs ffmpeg + Pillow."""
import os, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEST = int(os.environ.get("TEST", "0"))
W, H = (1920, 1080) if TEST else (3840, 2160)
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
def P(*a): return os.path.join(HERE, *a)
MIX, CLIP, COVER = P("mix.m4a"), P("clip.mp4"), P("cover_4k.jpg")
OPEN, XF, LXF = 4.0, 2.0, 2.0     # cover held, cover->scene crossfade, loop seam crossfade
VENC = ["-c:v", "hevc_videotoolbox", "-b:v", "22M", "-tag:v", "hvc1"] if not TEST else ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast"]
if os.environ.get("ENC") == "x264": VENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium"] + (["-tag:v","avc1"])
os.makedirs(P("build"), exist_ok=True)
def run(cmd): print(" ".join(cmd[:6]), "..."); subprocess.run(cmd, check=True)
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)

TRACKS = [(float(a), b, c) for a, b, c in (l.rstrip("\n").split("\t") for l in open(P("stamps.tsv")) if l.strip())]
FULL = dur(MIX); TOTAL = min(FULL, TEST) if TEST else FULL
print(f"total {FULL/60:.1f} min, rendering {TOTAL:.0f}s at {W}x{H}")

# 1. seamless loop: clip crossfaded into itself (start frame != end frame)
loop = P("build", f"loop_{W}.mp4")
if not os.path.exists(loop):
    L = dur(CLIP)
    run(["ffmpeg","-v","error","-y","-i",CLIP,"-i",CLIP,"-filter_complex",
         f"[0:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv444p[a];[1:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv444p[b];"
         f"[a][b]xfade=transition=fade:duration={LXF}:offset={L-LXF:.3f},trim=start={LXF}:end={L:.3f},setpts=PTS-STARTPTS[v]",
         "-map","[v]","-an","-c:v","libx264","-crf","12","-preset","medium","-pix_fmt","yuv444p",loop])

# 2. opening: frame 1 = exact cover (sparrow), held, then crossfades into the moving mountain scene
opening = P("build", f"opening_{W}.mp4")
if not os.path.exists(opening):
    cv = P("build", f"cover_{W}.png"); Image.open(COVER).convert("RGB").resize((W, H), Image.LANCZOS).save(cv)
    run(["ffmpeg","-v","error","-y","-loop","1","-framerate",str(FPS),"-i",cv,"-t",str(OPEN),"-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv444p",opening])

# 3. track stamps (exact KJV titles): white Playfair Bold + warm italic reference, lower left over the grass, 7 s
F = P("fonts", "PlayfairDisplay.ttf"); k = W / 3840; stamps = []
for i, (st, name, ref) in enumerate(TRACKS):
    t0 = OPEN + XF + 1.0 if i == 0 else st + 2
    if t0 + 7 > FULL - 20 or t0 > TOTAL: continue          # last 20 s text-free
    png = P("build", f"stamp_{i+1:02d}_{W}.png")
    if not os.path.exists(png):
        im = Image.new("RGBA", (W, H), (0,0,0,0)); sh = Image.new("RGBA", (W, H), (0,0,0,0))
        d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
        f1 = ImageFont.truetype(F, int(140*k)); f1.set_variation_by_axes([700])
        f2 = ImageFont.truetype(F, int(76*k)); f2.set_variation_by_axes([500])
        x, y = int(200*k), int(1880*k)
        for dx in (5*k, 9*k):
            ds.text((x+dx, y+dx), name, font=f1, fill=(0,0,0,235), anchor="ls")
            ds.text((x+dx, y+115*k+dx), ref, font=f2, fill=(0,0,0,235), anchor="ls")
        d.text((x, y), name, font=f1, fill=(255,255,255,255), anchor="ls")
        d.text((x, y+115*k), ref, font=f2, fill=(255,226,160,255), anchor="ls")
        Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12*k)), im).save(png)
    stamps.append((png, t0))

# 4. scrolling KJV shelter verses, upper left in the open sky (left of the sun)
VERSES = json.load(open(P("verses.json")))
SW, D, WH, WX, WY = 2100, 1300, 1400, 80, -100
HOLD, MOVE = 40.0, 6.0; T = HOLD + MOVE; CYC = T*len(VERSES)
T0 = OPEN + 14.0; TEND = FULL - 24.0
U = f"mod(t-{T0},{CYC})"; KK = f"floor({U}/{T})"; FF = f"clip(({U}-{KK}*{T}-{HOLD})/{MOVE},0,1)"
E = f"({FF})*({FF})*(3-2*({FF}))"
YEXPR = f"{WH*k/2:.2f}-(({KK}+{E})*{D*k:.2f}+{D*k/2:.2f})"
def _ts(s): return "%02d:%02d:%02d,000" % (s//3600, s%3600//60, s%60)
with open(P("Shelter verses (English subtitles).srt"), "w") as fh:
    n, t = 1, T0
    while t + HOLD < TEND:
        r, txt = VERSES[int(((t-T0)//T) % len(VERSES))]
        fh.write(f"{n}\n{_ts(int(t))} --> {_ts(int(t+HOLD))}\n{txt}\n{r} (KJV)\n\n"); n += 1; t += T

CTAS = [("cta_sub.png", 20*60), ("cta_amen.png", 40*60)]
if os.environ.get("CTA_TEST"): CTAS = [("cta_sub.png", 30)]
CTAS = [(f, s) for f, s in CTAS if s + 9 < min(TOTAL, FULL - 20)]

# 5. composite
inputs = ["-i", opening, "-stream_loop", "-1", "-i", loop, "-i", MIX]
fc = [f"[0:v]fps={FPS},format=yuv444p,setsar=1,settb=AVTB[op]",
      f"[1:v]fps={FPS},trim=0:{TOTAL},setpts=PTS-STARTPTS,format=yuv444p,setsar=1,settb=AVTB[main]",
      f"[op][main]xfade=transition=fade:duration={XF}:offset={OPEN-XF},trim=0:{TOTAL},format=rgba[v00]"]
strip_png = P("assets", "verse_strip.png")
if k != 1:
    strip_png = P("build", f"verse_strip_{W}.png")
    if not os.path.exists(strip_png):
        _s = Image.open(P("assets", "verse_strip.png")); _s.resize((int(_s.width*k), int(_s.height*k)), Image.LANCZOS).save(strip_png)
inputs += ["-i", strip_png, "-i", P("assets", "window_mask.png")]
SI = 3
fc += [f"[{SI}:v]loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),trim=0:{TOTAL},format=rgba[strip]",
       f"color=c=black@0.0:s={int(SW*k)}x{int(WH*k)}:r={FPS}:d={TOTAL},format=rgba[can]",
       f"[can][strip]overlay=x=0:y='{YEXPR}':eval=frame:shortest=1,format=rgba,split[win0][win0b]",
       f"[{SI+1}:v]loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),scale={int(SW*k)}:{int(WH*k)},format=gray,trim=0:{TOTAL},setpts=PTS-STARTPTS[wm]",
       "[win0]alphaextract[wa]", "[wa][wm]blend=all_mode=multiply[wa2]", "[win0b][wa2]alphamerge[win1]",
       f"[win1]fade=t=in:st={T0}:d=2:alpha=1,fade=t=out:st={TEND}:d=3:alpha=1[win]",
       f"[v00][win]overlay=x={int(WX*k)}:y={int(WY*k)}:enable='between(t,{T0},{TEND+3})'[v0]"]
nxt = SI + 2; last = "v0"
for j, (f, s0) in enumerate(CTAS):
    inputs += ["-i", P("assets", f)]
    fc += [f"[{nxt}:v]scale={W}:{H},loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),trim=0:9,format=rgba,fade=t=in:st=0:d=1:alpha=1,fade=t=out:st=8:d=1:alpha=1,setpts=PTS+{s0}/TB[c{j}]",
           f"[{last}][c{j}]overlay=eof_action=pass:enable='between(t,{s0},{s0+9})'[vc{j}]"]
    last = f"vc{j}"; nxt += 1
for j, (png, t0) in enumerate(stamps):
    inputs += ["-i", png]
    fc.append(f"[{nxt}:v]loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),trim=0:7,format=rgba,fade=t=in:st=0:d=1:alpha=1,fade=t=out:st=6:d=1:alpha=1,setpts=PTS+{t0}/TB[s{j}]")
    fc.append(f"[{last}][s{j}]overlay=eof_action=pass:enable='between(t,{t0},{t0+7})'[v{j+1}]"); last = f"v{j+1}"; nxt += 1
fc.append(f"[{last}]format=yuv420p[vout]")
out = P(f"TEST {TEST}s 1080p.mp4") if TEST else P("A Shelter for Me - 1 Hour 4K.mp4")
run(["ffmpeg", "-y", "-v", "warning", "-stats", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "2:a",
     "-t", str(TOTAL), *VENC, "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "copy", "-movflags", "+faststart", out])
with open(P("Chapters (copy into description).txt"), "w") as fh:
    for st, name, ref in TRACKS:
        s = int(st); fh.write(f"{s//60}:{s%60:02d} {name} ({ref})\n")
print("DONE", out)

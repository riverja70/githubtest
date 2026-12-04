#!/usr/bin/env python3
"""Psalm 91 | 3-hour sleep / soaking video (clean-music remake) - 4K render (Mac).
Run from this folder:  python3 render.py           (full 3h 4K)
                       TEST=90 python3 render.py   (first 90 s at 1080p, quick check)
Env: MIX=<3h music mix>  (default ./Psalm91_v4_Music_Mix_3H.m4a)
     CLIP=<lake clip>    (default ./lake_clip.mp4, Seedance 10 s, start image only)
     COVER=<cover jpg>   (default ./cover_4k.jpg, frame 1 = thumbnail)
     STILL=<4K still> (default ./lake_still_4k.png, used for the opening zoom-out)
Needs ffmpeg + Pillow. Run make_assets.py once first (verse strip + CTA banners)."""
import os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEST = int(os.environ.get("TEST", "0"))
W, H = (1920, 1080) if TEST else (3840, 2160)
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
def P(*a): return os.path.join(HERE, *a)
MIX = os.environ.get("MIX", P("Psalm91_v4_Music_Mix_3H.m4a"))
CLIP = os.environ.get("CLIP", P("lake_clip.mp4"))
COVER = os.environ.get("COVER", P("cover_4k.jpg"))
OPEN, XF, LXF = 7.0, 1.5, 2.0   # opening (cover zoomed on mountains -> pull back), opening->loop crossfade, loop seam crossfade
STILL = os.environ.get("STILL", P("lake_still_4k.png"))   # the 4K still the Seedance clip starts from
ZOOM, ZCX, ZCY = 1.35, 0.50, 0.27                          # must match cover.py
VENC = ["-c:v", "hevc_videotoolbox", "-b:v", "22M", "-tag:v", "hvc1"] if not TEST else ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast"]
if os.environ.get("ENC") == "x264": VENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium"]
os.makedirs(P("build"), exist_ok=True)
def run(cmd): print(" ".join(cmd[:6]), "..."); subprocess.run(cmd, check=True)
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)

# Track list from Jose's mix (start time, on-screen name in exact KJV words, reference)
TRACKS = [
 ("0:00:00","Be Still, and Know","Psalm 46:10"), ("0:05:49","Beside the Still Waters","Psalm 23:2"),
 ("0:11:39","Under His Wings","Psalm 91:4"), ("0:17:28","Dwell in Safety","Deuteronomy 33:12"),
 ("0:23:18","Abide in Him","1 John 2:28"), ("0:29:07","Green Pastures","Psalm 23:2"),
 ("0:34:57","Peace like a River","Isaiah 66:12"), ("0:40:46","The Secret of Thy Presence","Psalm 31:20"),
 ("0:46:36","The Secret Place of the Most High","Psalm 91:1"), ("0:52:25","Under His Wings","Psalm 91:4"),
 ("0:58:15","Dwell in Safety","Deuteronomy 33:12"), ("1:04:04","Green Pastures","Psalm 23:2"),
 ("1:09:54","A Lamp unto My Feet","Psalm 119:105"), ("1:15:43","New Every Morning","Lamentations 3:23"),
 ("1:21:33","Great Is Thy Faithfulness","Lamentations 3:23"), ("1:27:22","Be Still, and Know","Psalm 46:10"),
 ("1:33:12","New Every Morning","Lamentations 3:23"), ("1:39:01","Great Is Thy Faithfulness","Lamentations 3:23"),
 ("1:44:51","Abide in Him","1 John 2:28"), ("1:50:40","Dwell in Safety","Deuteronomy 33:12"),
 ("1:56:30","Green Pastures","Psalm 23:2"), ("2:02:19","The Secret Place of the Most High","Psalm 91:1"),
 ("2:08:09","The Secret of Thy Presence","Psalm 31:20"), ("2:13:58","Peace like a River","Isaiah 66:12"),
 ("2:19:48","A Lamp unto My Feet","Psalm 119:105"), ("2:25:37","Beside the Still Waters","Psalm 23:2"),
 ("2:31:27","Abide in Him","1 John 2:28"), ("2:37:16","Under His Wings","Psalm 91:4"),
 ("2:43:06","The Secret of Thy Presence","Psalm 31:20"), ("2:48:55","Beside the Still Waters","Psalm 23:2"),
 ("2:54:45","Be Still, and Know","Psalm 46:10"),
]
def secs(s): h, m, x = map(int, s.split(":")); return h*3600 + m*60 + x
FULL = dur(MIX)
TOTAL = min(FULL, TEST) if TEST else FULL
print(f"total {FULL/3600:.3f} h, rendering {TOTAL:.0f}s at {W}x{H}")

# 1. seamless background loop: clip crossfaded into itself (last LXF s over first LXF s); start frame != end frame
loop = P("build", f"lake_loop_{W}.mp4")
if not os.path.exists(loop):
    L = dur(CLIP)
    run(["ffmpeg","-v","error","-y","-i",CLIP,"-i",CLIP,"-filter_complex",
         f"[0:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv444p[a];[1:v]fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv444p[b];"
         f"[a][b]xfade=transition=fade:duration={LXF}:offset={L-LXF:.3f},trim=start={LXF}:end={L:.3f},setpts=PTS-STARTPTS[v]",
         "-map","[v]","-an","-c:v","libx264","-crf","12","-preset","medium","-pix_fmt","yuv444p",loop])
print("loop", dur(loop), "s")

# 2. opening: frame 1 = exact cover (zoomed in on the mountains), hold 1 s, title fades while the view eases back
#    to the full scene (still), then crossfades into the moving lake at OPEN-XF
opening = P("build", f"opening_{W}.mp4")
if not os.path.exists(opening):
    still = Image.open(STILL).convert("RGB"); sw0, sh = still.size
    if sw0/sh > W/H: bw, chh = sh*W/H, sh
    else: bw, chh = sw0, sw0*H/W
    ox, oy = (sw0-bw)/2, (sh-chh)/2; sw = bw
    cv = Image.open(COVER).convert("RGB").resize((W, H), Image.LANCZOS)
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
                            "-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv444p",opening], stdin=subprocess.PIPE)
    for i in range(int(OPEN*FPS)):
        tt = i/FPS; e = 0.5-0.5*math.cos(math.pi*min(1, max(0, (tt-1.0)/(OPEN-1.5))))   # hold 1 s, ease out
        z = ZOOM + (1.0-ZOOM)*e; cw, ch2 = sw/z, chh/z
        x0 = ox + min(max(ZCX*sw-cw/2, 0), sw-cw); y0 = oy + min(max(ZCY*chh-ch2/2, 0), chh-ch2)
        fr = still.resize((W, H), Image.BICUBIC, box=(x0, y0, x0+cw, y0+ch2))
        a_ = 1.0 if tt < 1.0 else max(0.0, 1-(tt-1.0)/2.0)
        if a_ > 0: fr = Image.blend(fr, cv, a_)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()

# 3. track name stamps: white bold Playfair + gold italic reference, soft shadow, lower left over the water; 7 s each
F = P("fonts", "PlayfairDisplay.ttf"); k = W / 3840
stamps = []
for i, (ts, name, ref) in enumerate(TRACKS):
    st = secs(ts); t0 = OPEN + 1.0 if i == 0 else st + 2
    if t0 + 7 > FULL - 20 or t0 > TOTAL: continue          # last 20 s stay text-free
    png = P("build", f"stamp_{i+1:02d}_{W}.png")
    if not os.path.exists(png):
        im = Image.new("RGBA", (W, H), (0,0,0,0)); sh = Image.new("RGBA", (W, H), (0,0,0,0))
        d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
        f1 = ImageFont.truetype(F, int(150*k))
        try: f1.set_variation_by_name("Bold")
        except Exception: pass
        f2 = ImageFont.truetype(F, int(80*k))
        try: f2.set_variation_by_name("Italic")
        except Exception: pass
        x, y = int(200*k), int(1880*k)
        for dx in (5*k, 9*k):
            ds.text((x+dx, y+dx), name, font=f1, fill=(0,0,0,235), anchor="ls")
            ds.text((x+dx, y+120*k+dx), ref, font=f2, fill=(0,0,0,235), anchor="ls")
        d.text((x, y), name, font=f1, fill=(255,255,255,255), anchor="ls")
        d.text((x, y+120*k), ref, font=f2, fill=(255,236,200,255), anchor="ls")
        Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12*k)), im).save(png)
    stamps.append((png, t0))

# 4. scrolling Psalm 91 (exact KJV), upper left in the open sky: each verse holds HOLD s, glides up MOVE s
import json
VERSES = json.load(open(P("verses.json")))
SW, D, WH, WX, WY = 2700, 1150, 1300, 570, -60         # 4K units
HOLD, MOVE = 40.0, 6.0; T = HOLD + MOVE; CYC = T*len(VERSES)
T0 = OPEN + 12.0
TEND = FULL - 24.0
U = f"mod(t-{T0},{CYC})"; KK = f"floor({U}/{T})"; FF = f"clip(({U}-{KK}*{T}-{HOLD})/{MOVE},0,1)"
E = f"({FF})*({FF})*(3-2*({FF}))"
YEXPR = f"{WH*k/2:.2f}-(({KK}+{E})*{D*k:.2f}+{D*k/2:.2f})"
def _ts(s): return "%02d:%02d:%02d,000" % (s//3600, s%3600//60, s%60)
with open(P("Psalm 91 verses (English subtitles).srt"), "w") as fh:
    n, t = 1, T0
    while t + HOLD < TEND:
        r, txt = VERSES[int(((t-T0)//T) % len(VERSES))]
        fh.write(f"{n}\n{_ts(int(t))} --> {_ts(int(t+HOLD))}\n{txt}\n{r} (KJV)\n\n"); n += 1; t += T

# CTA banners (long-video exception): 9 s each, top right
CTAS = [("cta_sub.png", 20*60), ("cta_amen.png", 40*60), ("cta_sub.png", 70*60), ("cta_share.png", 100*60)]
if os.environ.get("CTA_TEST"): CTAS = [("cta_sub.png", 30), ("cta_amen.png", 60)]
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
out = P(f"TEST {TEST}s 1080p.mp4") if TEST else P("Psalm 91 - 3 Hours 4K.mp4")
run(["ffmpeg", "-y", "-v", "warning", "-stats", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "2:a",
     "-t", str(TOTAL), *VENC, "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "copy", "-movflags", "+faststart", out])
with open(P("Chapters (copy into description).txt"), "w") as fh:
    for ts, name, ref in TRACKS:
        s = secs(ts); fh.write(f"{s//3600}:{s%3600//60:02d}:{s%60:02d} {name} ({ref})\n")
print("DONE", out)

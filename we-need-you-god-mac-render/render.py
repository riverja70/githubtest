#!/usr/bin/env python3
"""We Need You, God | 1-hour instrumental worship for prayer - 4K render (Mac).
Run from this folder:  python3 render.py          (full 4K)
                       TEST=60 python3 render.py  (first 60 s at 1080p, quick check)
Env: COVER=A|B (opening cover, default A), MUSIC=<folder with the 10 WAVs> (default ./music)
Needs ffmpeg + Pillow + numpy."""
import os, subprocess, json, glob, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEST = int(os.environ.get("TEST", "0"))
W, H = (1920, 1080) if TEST else (3840, 2160)
FPS = 30
XA = 3                       # audio crossfade between tracks
HERE = os.path.dirname(os.path.abspath(__file__))
def P(*a): return os.path.join(HERE, *a)
MUSIC = os.environ.get("MUSIC", P("music"))
COVER = os.environ.get("COVER", "FINAL cover (4K, first frame).jpg")
OPEN, XF = 10.0, 1.5        # opening: zoomed cover on the light rays -> slow pull-back to the full scene
VENC = ["-c:v", "hevc_videotoolbox", "-b:v", "22M", "-tag:v", "hvc1"] if not TEST else ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast"]
if os.environ.get("ENC") == "x264": VENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium"]

TRACKS = [  # Suno title (file name contains it), on-screen name (exact KJV words), reference
 ("Hear My Prayer", "Hear My Prayer, O LORD", "Psalm 102:1"),
 ("Early Will I Seek Thee", "Early Will I Seek Thee", "Psalm 63:1"),
 ("My Soul Thirsteth", "My Soul Thirsteth for God", "Psalm 42:2"),
 ("Draw Nigh", "Draw Nigh to God", "James 4:8"),
 ("Lord, Help Me", "Lord, Help Me", "Matthew 15:25"),
 ("Be Not Far", "Be Not Far from Me", "Psalm 22:11"),
 ("Come unto Me", "Come unto Me", "Matthew 11:28"),
 ("Give Us This Day", "Give Us This Day", "Matthew 6:11"),
 ("Fulness of Joy", "Fulness of Joy", "Psalm 16:11"),
 ("Abide with Us", "Abide with Us", "Luke 24:29"),
]
def find(key):
    norm = lambda s: re.sub(r"[^a-z]", "", s.lower())
    hits = [f for f in glob.glob(os.path.join(MUSIC, "*")) if f.lower().endswith((".wav", ".mp3", ".m4a", ".flac")) and norm(key) in norm(os.path.basename(f))]
    if not hits: raise SystemExit(f"Missing track for '{key}' in {MUSIC}")
    return sorted(hits, key=lambda f: (not f.lower().endswith(".wav"), f))[0]
FILES = [find(k) for k, _, _ in TRACKS]
os.makedirs(P("build"), exist_ok=True)
def run(cmd): print(" ".join(cmd[:6]), "..."); subprocess.run(cmd, check=True)
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)

# 1. audio master: each track leveled to -18 LUFS (linear gain), 3 s crossfades, gentle limiter, 48 kHz
audio = P("build", "music_master.wav")
if not os.path.exists(audio):
    ins, fc = [], []
    for i, f in enumerate(FILES):
        r = subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","loudnorm=I=-18:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
        I = float(json.loads(r[r.rfind("{"):r.rfind("}")+1])["input_i"])
        ins += ["-i", f]; fc.append(f"[{i}:a]aresample=48000,volume={-18-I:.2f}dB[a{i}]")
    prev = "a0"
    for i in range(1, len(FILES)):
        fc.append(f"[{prev}][a{i}]acrossfade=d={XA}:c1=tri:c2=tri[x{i}]"); prev = f"x{i}"
    fc.append(f"[{prev}]afade=t=in:d=1.5,alimiter=limit=0.89,aresample=48000[out]")
    run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[out]","-c:a","pcm_s16le","-ar","48000",audio])
starts, t = [], 0.0
for f in FILES: starts.append(t); t += dur(f) - XA
TOTAL = dur(audio)
FULL = TOTAL
if TEST: TOTAL = min(TOTAL, TEST)
print(f"total {FULL/60:.2f} min")

# 2. track name stamps: white bold Playfair + reference, soft dark shadow, lower left in the open mist; 7 s each
F = P("fonts", "PlayfairDisplay.ttf"); k = W / 3840
stamps = []
for i, ((_, name, ref), st) in enumerate(zip(TRACKS, starts)):
    t0 = 5.0 if i == 0 else st + 2
    if t0 + 7 > FULL - 20: continue                       # last 20 s stay text-free
    if t0 > TOTAL: continue
    png = P("build", f"stamp_{i+1:02d}_{W}.png")
    im = Image.new("RGBA", (W, H), (0,0,0,0)); sh = Image.new("RGBA", (W, H), (0,0,0,0))
    d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    f1 = ImageFont.truetype(F, int(170*k))
    try: f1.set_variation_by_name("Bold")
    except Exception: pass
    f2 = ImageFont.truetype(F, int(88*k))
    try: f2.set_variation_by_name("Italic")
    except Exception: pass
    x, y = int(200*k), int(1760*k)
    for dx in (5*k, 9*k):
        ds.text((x+dx, y+dx), name, font=f1, fill=(0,0,0,235), anchor="ls")
        ds.text((x+dx, y+140*k+dx), ref, font=f2, fill=(0,0,0,235), anchor="ls")
    d.text((x, y), name, font=f1, fill=(255,255,255,255), anchor="ls")
    d.text((x, y+140*k), ref, font=f2, fill=(255,236,200,255), anchor="ls")
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12*k)), im).save(png)
    stamps.append((png, t0))

# 3. scrolling KJV verses (left, in the open mist): each verse holds HOLD s centred, then glides up MOVE s
import json as _j
VERSES = _j.load(open(P("verses.json")))
SW, D, WH, WX, WY = 1500, 1150, 1300, 200, 400          # 4K units (strip width, block, window h, window x/y)
HOLD, MOVE = 40.0, 6.0; T = HOLD + MOVE; CYC = T*len(VERSES)
T0 = 8.0                                                 # scroll fades in after the cover opening
TEND = FULL - 24.0                                       # fades out so the last 20 s stay text-free
U = f"mod(t-{T0},{CYC})"; KK = f"floor({U}/{T})"; FF = f"clip(({U}-{KK}*{T}-{HOLD})/{MOVE},0,1)"
E = f"({FF})*({FF})*(3-2*({FF}))"
YEXPR = f"{WH*k/2:.2f}-(({KK}+{E})*{D*k:.2f}+{D*k/2:.2f})"
# subtitles file with the verse times (optional upload as English captions)
def _ts(s): return "%02d:%02d:%02d,000" % (s//3600, s%3600//60, s%60)
with open(P("We Need You God verses (English subtitles).srt"), "w") as fh:
    n, t = 1, T0
    while t + HOLD < TEND:
        r, txt = VERSES[int(((t-T0)//T) % len(VERSES))]
        fh.write(f"{n}\n{_ts(int(t))} --> {_ts(int(t+HOLD))}\n{txt}\n{r} (KJV)\n\n"); n += 1; t += T

# CTA banners (long-video exception): 9 s each, top right
CTAS = [("cta_sub.png", 20*60), ("cta_amen.png", 30*60), ("cta_sub.png", 40*60), ("cta_share.png", 50*60)]
if os.environ.get("CTA_TEST"): CTAS = [("cta_sub.png", 15), ("cta_amen.png", 40)]
CTAS = [(f, s) for f, s in CTAS if s + 9 < min(TOTAL, FULL - 20)]

# 4. composite: 4K still + drifting mist (screen) + breathing rays (add); opening = exact cover, text fades 1.0-3.5 s
cover = P(COVER)
import math
opening = P("build", f"opening_{W}.mp4")
if not os.path.exists(opening):
    still = Image.open(P("We Need You God 4K still (3840).png")).convert("RGB")
    cv = Image.open(cover).convert("RGB").resize((W, H), Image.LANCZOS)
    SW0, SH0 = still.size; cx, cy, Z = 0.80*SW0, 0.36*SH0, 1.8
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
                            "-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv444p",opening], stdin=subprocess.PIPE)
    for i in range(int(OPEN*FPS)):
        tt = i/FPS; e = 0.5-0.5*math.cos(math.pi*min(1, max(0, (tt-1.0)/(OPEN-1.0))))   # hold 1 s, then ease out
        z = Z + (1.0-Z)*e; cw, ch = SW0/z, SH0/z
        x0 = min(max(cx-0.72*cw, 0), SW0-cw); y0 = min(max(cy-0.42*ch, 0), SH0-ch)
        fr = still.resize((W, H), Image.BICUBIC, box=(x0, y0, x0+cw, y0+ch))
        a = 1.0 if tt < 1.0 else max(0.0, 1-(tt-1.0)/2.5)
        if a > 0: fr = Image.blend(fr, cv, a)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
inputs = ["-i", P("We Need You God 4K still (3840).png"),
          "-stream_loop", "-1", "-i", P("mist_screen_120s.mp4"),
          "-stream_loop", "-1", "-i", P("rays_add_120s.mp4"),
          "-i", opening,
          "-i", audio]
fc = [f"[0:v]scale={W}:{H}:flags=lanczos,format=gbrp,loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),trim=0:{TOTAL},setpts=PTS-STARTPTS,format=gbrp[base]",
      f"[1:v]fps={FPS},scale={W}:{H}:flags=bicubic,trim=0:{TOTAL},setpts=PTS-STARTPTS,format=gbrp[mist]",
      f"[2:v]fps={FPS},scale={W}:{H}:flags=bicubic,trim=0:{TOTAL},setpts=PTS-STARTPTS,format=gbrp[rays]",
      "[base][rays]blend=all_mode=addition[b1]", f"[b1][mist]blend=all_mode=screen,format=rgb24,fps={FPS},settb=AVTB,setsar=1[main]",
      f"[3:v]fps={FPS},format=rgb24,setpts=PTS-STARTPTS,settb=AVTB,setsar=1[op]",
      f"[op][main]xfade=transition=fade:duration={XF}:offset={OPEN-XF}[v00]"]
strip_png = P("assets", "verse_strip.png")
if k != 1:
    strip_png = P("build", f"verse_strip_{W}.png")
    if not os.path.exists(strip_png):
        _s = Image.open(P("assets", "verse_strip.png")); _s.resize((int(_s.width*k), int(_s.height*k)), Image.LANCZOS).save(strip_png)
inputs += ["-i", strip_png,
           "-i", P("assets", "window_mask.png")]
SI = 5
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
out = P(f"TEST {TEST}s 1080p.mp4") if TEST else P("We Need You God - 1 Hour 4K.mp4")
run(["ffmpeg", "-y", "-v", "warning", "-stats", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "4:a",
     "-t", str(TOTAL), *VENC, "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out])
with open(P("Chapters (copy into description).txt"), "w") as fh:
    for (_, name, ref), st in zip(TRACKS, starts):
        s = int(st); fh.write(f"{s//3600}:{s%3600//60:02d}:{s%60:02d} {name} ({ref})\n" if s >= 3600 else f"{s//60:02d}:{s%60:02d} {name} ({ref})\n")
print("DONE", out)

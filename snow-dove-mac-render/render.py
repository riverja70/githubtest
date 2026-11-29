#!/usr/bin/env python3
"""BE AT REST | Snow Dove 1-hour soaking video - 4K render (Mac).
Run from this folder:  python3 render.py          (full 4K)
                       TEST=60 python3 render.py  (first 60 s at 1080p, quick check)
Needs ffmpeg + Pillow + numpy. Output: 'BE AT REST - Snow Dove 4K.mp4' (or TEST file)."""
import os, subprocess, json, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEST = int(os.environ.get("TEST", "0"))
W, H = (1920, 1080) if TEST else (3840, 2160)
FPS = 30
OPEN = 12.0          # opening: cover -> slow pull-back to the wide scene
XF = 1.5             # crossfade from opening into the moving dove loop
XA = 3               # audio crossfade between tracks
HERE = os.path.dirname(os.path.abspath(__file__))
def P(*a): return os.path.join(HERE, *a)
FFMPEG = "ffmpeg"
VENC = ["-c:v", "hevc_videotoolbox", "-b:v", "22M", "-tag:v", "hvc1"] if not TEST else ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast"]
if os.environ.get("ENC") == "x264": VENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium"]

TRACKS = [  # file, on-screen name (exact KJV words), reference
 ("01 Be At Rest.mp3", "Be at Rest", "Psalm 55:6"),
 ("02 Wings Like a Dove.mp3", "Wings Like a Dove", "Psalm 55:6"),
 ("03 Under His Wings.mp3", "Under His Wings", "Psalm 91:4"),
 ("04 Like a Dove Descending.mp3", "Descending Like a Dove", "Matthew 3:16"),
 ("05 Peace I Leave With You.mp3", "Peace I Leave with You", "John 14:27"),
 ("06 White as Snow.mp3", "White as Snow", "Isaiah 1:18"),
 ("07 He Giveth Snow Like Wool.mp3", "He Giveth Snow Like Wool", "Psalm 147:16"),
 ("08 Rest Unto Your Souls.mp3", "Rest unto Your Souls", "Matthew 11:29"),
 ("09 The Voice of the Turtle.mp3", "The Voice of the Turtle", "Song of Solomon 2:12"),
 ("10 Quietness and Assurance.mp3", "Quietness and Assurance", "Isaiah 32:17"),
 ("11 In the Shadow of Thy Wings.mp3", "In the Shadow of Thy Wings", "Psalm 63:7"),
]
os.makedirs(P("build"), exist_ok=True)
def run(cmd): print(" ".join(cmd[:6]), "..."); subprocess.run(cmd, check=True)
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)

# ---------- 1. audio master (each track leveled to -18 LUFS, 3 s crossfades, gentle limiter, 48 kHz)
audio = P("build", "music_master.wav")
starts = []
if not os.path.exists(audio):
    ins, fc = [], []
    for i, (f, _, _) in enumerate(TRACKS):
        r = subprocess.run([FFMPEG,"-hide_banner","-i",P("music",f),"-af","loudnorm=I=-18:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
        I = float(json.loads(r[r.rfind("{"):r.rfind("}")+1])["input_i"])
        ins += ["-i", P("music", f)]; fc.append(f"[{i}:a]volume={-18-I:.2f}dB,aresample=48000[a{i}]")
    prev = "a0"
    for i in range(1, len(TRACKS)):
        fc.append(f"[{prev}][a{i}]acrossfade=d={XA}:c1=tri:c2=tri[x{i}]"); prev = f"x{i}"
    fc.append(f"[{prev}]afade=t=in:d=2,alimiter=limit=0.89,aresample=48000[out]")
    run([FFMPEG,"-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[out]","-c:a","pcm_s16le",audio])
t = 0.0
for f, _, _ in TRACKS: starts.append(t); t += dur(P("music", f)) - XA
TOTAL = dur(audio)
if TEST: TOTAL = min(TOTAL, TEST)
print(f"total {TOTAL/60:.2f} min")

# ---------- 2. track name stamps (white, bold shadow, upper left, clear of the dove; 7 s each, fades)
F = P("fonts", "PlayfairDisplay.ttf"); k = W / 3840
stamps = []
for i, ((f, name, ref), st) in enumerate(zip(TRACKS, starts)):
    t0 = max(st + 2, OPEN + 2) if i == 0 else st + 2
    if t0 + 7 > TOTAL - 20 and not TEST: continue            # last 20 s stay text-free
    png = P("build", f"stamp_{i+1:02d}_{W}.png")
    im = Image.new("RGBA", (W, H), (0,0,0,0)); sh = Image.new("RGBA", (W, H), (0,0,0,0))
    d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    f1 = ImageFont.truetype(F, int(180*k)); 
    try: f1.set_variation_by_name("Bold")
    except Exception: pass
    f2 = ImageFont.truetype(F, int(92*k))
    try: f2.set_variation_by_name("Italic")
    except Exception: pass
    x, y = int(210*k), int(380*k)
    for dx in (5*k, 9*k):
        ds.text((x+dx, y+dx), name, font=f1, fill=(0,0,0,235), anchor="ls")
        ds.text((x+dx, y+150*k+dx), ref, font=f2, fill=(0,0,0,235), anchor="ls")
    d.text((x, y), name, font=f1, fill=(255,255,255,255), anchor="ls")
    d.text((x, y+150*k), ref, font=f2, fill=(255,240,210,255), anchor="ls")
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10*k)), im).save(png)
    stamps.append((png, t0))

# ---------- 3. opening: cover frame (text) fades while the camera slowly pulls back from 1.7x to the full scene
opening = P("build", f"opening_{W}.mp4")
if not os.path.exists(opening):
    still = Image.open(P("Snow dove 4K FINAL still (3840).png")).convert("RGB")
    cover = Image.open(P("FINAL cover BE AT REST (4K, first frame).jpg")).convert("RGB").resize((W, H), Image.LANCZOS)
    SW, SH = still.size; cx, cy = 0.68*SW, 0.58*SH
    enc = subprocess.Popen([FFMPEG,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
                            "-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p",opening], stdin=subprocess.PIPE)
    n = int(OPEN*FPS)
    for i in range(n):
        tt = i / FPS; p = min(1, tt / OPEN); e = 0.5 - 0.5*math.cos(math.pi*p)   # ease in-out
        z = 1.7 + (1.0 - 1.7)*e
        cw, ch = SW/z, SH/z
        x0 = min(max(cx - 0.70*cw, 0), SW - cw)*(1-e) + 0*e; y0 = min(max(cy - 0.56*ch, 0), SH - ch)*(1-e) + 0*e
        fr = still.resize((W, H), Image.BICUBIC, box=(x0, y0, x0+cw, y0+ch))
        a = 1.0 if tt < 1.0 else max(0.0, 1 - (tt-1.0)/2.5)          # cover text visible 0-1 s, gone by 3.5 s
        if a > 0: fr = Image.blend(fr, cover, a) if a < 1 else cover
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()

# ---------- 4. final composite: dove loop (upscaled) + snow + twinkle + stamps, opening crossfades in
L = TOTAL - OPEN + XF
inputs = ["-i", opening,
          "-stream_loop", "-1", "-i", P("Dove loop master (10s, 240 frames).mp4"),
          "-stream_loop", "-1", "-i", P("snow_matte_120s.mp4"),
          "-stream_loop", "-1", "-i", P("twinkle_add_120s.mp4"),
          "-i", audio]
fc = [f"[1:v]fps={FPS},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,trim=0:{L},setpts=PTS-STARTPTS,format=gbrp[base]",
      f"[3:v]fps={FPS},scale={W}:{H},trim=0:{L},setpts=PTS-STARTPTS,format=gbrp[tw]",
      "[base][tw]blend=all_mode=addition,format=rgb24[b2]",
      f"[2:v]fps={FPS},scale={W}:{H},trim=0:{L},setpts=PTS-STARTPTS,format=gray[m]",
      f"color=c=0xF4F6FF:s={W}x{H}:r={FPS}:d={L},format=rgb24[white]",
      "[white][m]alphamerge[snow]", "[b2][snow]overlay=format=auto[main]",
      f"[0:v]fps={FPS},format=rgb24,setpts=PTS-STARTPTS[op]",
      f"[op][main]xfade=transition=fade:duration={XF}:offset={OPEN-XF}[v0]"]
last = "v0"
for j, (png, t0) in enumerate(stamps):
    idx = 5 + j; inputs += ["-loop", "1", "-t", "7", "-i", png]
    fc.append(f"[{idx}:v]format=rgba,fade=t=in:st=0:d=1:alpha=1,fade=t=out:st=6:d=1:alpha=1,setpts=PTS+{t0}/TB[s{j}]")
    fc.append(f"[{last}][s{j}]overlay=eof_action=pass:enable='between(t,{t0},{t0+7})'[v{j+1}]"); last = f"v{j+1}"
fc.append(f"[{last}]format=yuv420p[vout]")
out = P(f"TEST {TEST}s 1080p.mp4") if TEST else P("BE AT REST - Snow Dove 4K.mp4")
run([FFMPEG, "-y", "-v", "warning", "-stats", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "4:a",
     "-t", str(TOTAL), *VENC, "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out])
# chapters for the description (video time)
with open(P("Chapters (copy into description).txt"), "w") as fh:
    for (f, name, ref), st in zip(TRACKS, starts):
        s = int(st); fh.write(f"{s//3600}:{s%3600//60:02d}:{s%60:02d} {name} ({ref})\n" if s >= 3600 else f"{s//60:02d}:{s%60:02d} {name} ({ref})\n")
print("DONE", out)

#!/usr/bin/env python3
"""WHITE AS SNOW | 1-hour winter soaking video - 4K render (Mac).
Run from this folder:  python3 render.py          (full ~63 min 4K, HEVC videotoolbox)
                       TEST=60 python3 render.py  (first 60 s at 1080p, quick check)
Needs ffmpeg + Pillow, and these files in this folder:
  still_4k.png, cover_4k.jpg, "White as Snow - Music Mix 1H.m4a",
  layers/snow_a.mp4 soft_rgb.mp4 soft_a.mp4 (make_layers.py), layers/bird_patch.mp4 (make_bird.py),
  assets/ (make_assets.py: verse strip, window mask, CTA banners, bird_mask.png)."""
import os, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TEST = int(os.environ.get("TEST", "0"))
W, H = (1920, 1080) if TEST else (3840, 2160); k = W/3840
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
def P(*a): return os.path.join(HERE, *a)
MIX = os.environ.get("MIX", P("White as Snow - Music Mix 1H.m4a"))
OUT = P(f"TEST {TEST}s 1080p.mp4") if TEST else P("White as Snow - 1 Hour 4K.mp4")
HOLD, XF = 1.5, 2.0          # cover frame held, then crossfade into the living scene
VENC = ["-c:v","hevc_videotoolbox","-b:v","22M","-tag:v","hvc1"] if not TEST else ["-c:v","libx264","-crf","20","-preset","veryfast"]
if os.environ.get("ENC") == "x264": VENC = ["-c:v","libx264","-crf","18","-preset","medium"]
os.makedirs(P("build"), exist_ok=True)
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
FULL = dur(MIX); TOTAL = min(FULL, TEST) if TEST else FULL
print(f"music {FULL/60:.1f} min, rendering {TOTAL:.0f}s at {W}x{H}")
TRACKS = [l.rstrip("\n").split("\t") for l in open(P("stamps.tsv")).readlines()[1:]]   # start_sec, title, ref, source

# track stamps: white Playfair Bold + gold italic ref on a soft dark plate, lower RIGHT over the snow (oriole is lower left); 7 s each
F = P("fonts","PlayfairDisplay.ttf"); stamps = []
for i,(st,name,ref,_) in enumerate(TRACKS):
    t0 = HOLD+XF+2.0 if i == 0 else float(st)+2
    if t0+7 > FULL-20 or t0 > TOTAL: continue
    png = P("build", f"stamp_{i+1:02d}_{W}.png")
    if not os.path.exists(png):
        im = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(im)
        f1 = ImageFont.truetype(F,int(130*k))
        try: f1.set_variation_by_name("Bold")
        except Exception: pass
        f2 = ImageFont.truetype(F,int(72*k))
        try: f2.set_variation_by_name("Italic")
        except Exception: pass
        xr, y = W-int(190*k), int(1905*k)
        w1 = d.textlength(name,font=f1); w2 = d.textlength(ref,font=f2); bw = max(w1,w2)
        pl = Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(pl).rounded_rectangle((xr-bw-80*k, y-150*k, xr+70*k, y+150*k), radius=int(60*k), fill=(22,14,30,150))
        pl = pl.filter(ImageFilter.GaussianBlur(40*k))
        sh = Image.new("RGBA",(W,H),(0,0,0,0)); ds = ImageDraw.Draw(sh)
        ds.text((xr+5*k,y+5*k),name,font=f1,fill=(0,0,0,230),anchor="rs"); ds.text((xr+5*k,y+110*k),ref,font=f2,fill=(0,0,0,230),anchor="rs")
        d.text((xr,y),name,font=f1,fill=(255,255,255,255),anchor="rs"); d.text((xr,y+105*k),ref,font=f2,fill=(255,230,170,255),anchor="rs")
        Image.alpha_composite(Image.alpha_composite(pl,sh.filter(ImageFilter.GaussianBlur(8*k))),im).save(png)
    stamps.append((png,t0))

# scrolling KJV verses in the open dusk sky (upper left/centre): each holds 40 s, glides up 6 s
VERSES = json.load(open(P("verses.json")))
SW, D, WH, WX, WY = 2000, 1100, 1300, 480, -40
VH, MOVE = 40.0, 6.0; T = VH+MOVE; CYC = T*len(VERSES)
T0 = HOLD+XF+10.0; TEND = FULL-24.0
U = f"mod(t-{T0},{CYC})"; KK = f"floor({U}/{T})"; FF = f"clip(({U}-{KK}*{T}-{VH})/{MOVE},0,1)"
E = f"({FF})*({FF})*(3-2*({FF}))"
YEXPR = f"{WH*k/2:.2f}-(({KK}+{E})*{D*k:.2f}+{D*k/2:.2f})"
def _ts(s): return "%02d:%02d:%02d,000" % (s//3600, s%3600//60, s%60)
with open(P("White as Snow verses (English subtitles).srt"),"w") as fh:
    n, t = 1, T0
    while t+VH < TEND:
        r, txt = VERSES[int(((t-T0)//T) % len(VERSES))]
        fh.write(f"{n}\n{_ts(int(t))} --> {_ts(int(t+VH))}\n{txt}\n{r} (KJV)\n\n"); n += 1; t += T
CTAS = [("cta_sub.png",20*60),("cta_amen.png",40*60)]
if os.environ.get("CTA_TEST"): CTAS = [("cta_sub.png",30)]
CTAS = [(f,s) for f,s in CTAS if s+9 < min(TOTAL, FULL-20)]

def sc(x): return int(round(x*k))
BX, BY = sc(250), sc(984); BW, BH = sc(1216)//2*2, sc(884)//2*2
inputs = ["-loop","1","-framerate",str(FPS),"-i",P("still_4k.png"),           # 0
          "-stream_loop","-1","-i",P("layers","bird_patch.mp4"),              # 1
          "-loop","1","-framerate",str(FPS),"-i",P("assets","bird_mask.png"),  # 2
          "-stream_loop","-1","-i",P("layers","soft_rgb.mp4"),                # 3
          "-stream_loop","-1","-i",P("layers","soft_a.mp4"),                  # 4
          "-stream_loop","-1","-i",P("layers","snow_a.mp4"),                  # 5
          "-loop","1","-framerate",str(FPS),"-i",P("cover_4k.jpg"),           # 6
          "-i",MIX]                                                           # 7
TT = f"trim=0:{TOTAL},setpts=PTS-STARTPTS"
fc = [f"[0:v]scale={W}:{H},format=yuv444p,{TT}[base]",
      f"[1:v]fps={FPS},scale={BW}:{BH},format=yuv444p,{TT}[bp]",
      f"[2:v]scale={BW}:{BH},format=gray,{TT}[bm]",
      "[bp][bm]alphamerge[bird]",
      f"[base][bird]overlay={BX}:{BY}:format=yuv444[b1]",
      f"[3:v]fps={FPS},scale={W}:{H}:flags=bicubic,format=yuv444p,{TT}[sr]",
      f"[4:v]fps={FPS},scale={W}:{H}:flags=bicubic,format=gray,{TT}[sa]",
      "[sr][sa]alphamerge[soft]", "[b1][soft]overlay=format=yuv444[b2]",
      f"color=c=white:s={W}x{H}:r={FPS}:d={TOTAL},format=yuv444p[wc]",
      f"[5:v]fps={FPS},scale={W}:{H},format=gray,{TT}[sn]",
      "[wc][sn]alphamerge[snow]", "[b2][snow]overlay=format=yuv444,settb=AVTB,setsar=1[main]",
      f"[6:v]scale={W}:{H},format=yuv444p,trim=0:{HOLD+XF+0.5},setpts=PTS-STARTPTS,settb=AVTB,setsar=1[op]",
      f"[op][main]xfade=transition=fadewhite:duration={XF}:offset={HOLD},trim=0:{TOTAL},format=rgba[v00]"]
strip_png = P("assets","verse_strip.png")
if k != 1:
    strip_png = P("build", f"verse_strip_{W}.png")
    if not os.path.exists(strip_png):
        _s = Image.open(P("assets","verse_strip.png")); _s.resize((int(_s.width*k), int(_s.height*k)), Image.LANCZOS).save(strip_png)
inputs += ["-i", strip_png, "-i", P("assets","window_mask.png")]; SI = 8
fc += [f"[{SI}:v]loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),trim=0:{TOTAL},format=rgba[strip]",
       f"color=c=black@0.0:s={int(SW*k)}x{int(WH*k)}:r={FPS}:d={TOTAL},format=rgba[can]",
       f"[can][strip]overlay=x=0:y='{YEXPR}':eval=frame:shortest=1,format=rgba,split[win0][win0b]",
       f"[{SI+1}:v]loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),scale={int(SW*k)}:{int(WH*k)},format=gray,trim=0:{TOTAL},setpts=PTS-STARTPTS[wm]",
       "[win0]alphaextract[wa]", "[wa][wm]blend=all_mode=multiply[wa2]", "[win0b][wa2]alphamerge[win1]",
       f"[win1]fade=t=in:st={T0}:d=2:alpha=1,fade=t=out:st={TEND}:d=3:alpha=1[win]",
       f"[v00][win]overlay=x={int(WX*k)}:y={int(WY*k)}:enable='between(t,{T0},{TEND+3})'[v0]"]
nxt = SI+2; last = "v0"
for j,(f,s0) in enumerate(CTAS):
    inputs += ["-i", P("assets",f)]
    fc += [f"[{nxt}:v]scale={W}:{H},loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),trim=0:9,format=rgba,fade=t=in:st=0:d=1:alpha=1,fade=t=out:st=8:d=1:alpha=1,setpts=PTS+{s0}/TB[c{j}]",
           f"[{last}][c{j}]overlay=eof_action=pass:enable='between(t,{s0},{s0+9})'[vc{j}]"]
    last = f"vc{j}"; nxt += 1
for j,(png,t0) in enumerate(stamps):
    inputs += ["-i", png]
    fc.append(f"[{nxt}:v]loop=loop=-1:size=1:start=0,setpts=N/({FPS}*TB),trim=0:7,format=rgba,fade=t=in:st=0:d=1:alpha=1,fade=t=out:st=6:d=1:alpha=1,setpts=PTS+{t0}/TB[s{j}]")
    fc.append(f"[{last}][s{j}]overlay=eof_action=pass:enable='between(t,{t0},{t0+7})'[v{j+1}]"); last = f"v{j+1}"; nxt += 1
fc.append(f"[{last}]format=yuv420p[vout]")
subprocess.run(["ffmpeg","-y","-v","warning","-stats",*inputs,"-filter_complex",";".join(fc),"-map","[vout]","-map","7:a",
                "-t",str(TOTAL),*VENC,"-pix_fmt","yuv420p","-r",str(FPS),"-c:a","copy","-movflags","+faststart",OUT], check=True)
with open(P("Chapters (copy into description).txt"),"w") as fh:
    for st,name,ref,_ in TRACKS:
        s=int(round(float(st))); fh.write(f"{s//60:02d}:{s%60:02d} {name} ({ref})\n")
print("DONE", OUT, dur(OUT))

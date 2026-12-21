# Gold KJV verse cards for the Psalms of Protection 3h video (libass, 3840x2160).
# One verse every ~13 min, 22 s on screen, centred over the sky, fade in/out; skips 25 s around song starts.
# usage: python make_verses_ass.py Chapters.txt verses.ass [TOTAL_SECONDS]
# burn: ffmpeg ... -vf "ass=verses.ass:fontsdir=<kit>"   (font: CormorantGaramond-Bold-static.ttf in this folder; libass ignores the variable font)
import sys, re, json, os
chap=open(sys.argv[1]).read().splitlines(); out=sys.argv[2]
def secs(t):
    p=[int(x) for x in t.split(":")]; return sum(v*60**i for i,v in enumerate(reversed(p)))
starts=[secs(m.group(1)) for l in chap for m in [re.match(r"\s*(\d+(?::\d+){1,2})\s",l)] if m]
TOTAL=float(sys.argv[3]) if len(sys.argv)>3 else (max(starts)+300)
V=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"verses.json")))
def ts(x):
    h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h}:{m:02d}:{s:05.2f}"
def wrap(t,n=50):
    w=t.split(); lines=[]; cur=""
    for x in w:
        if len(cur)+len(x)+1>n and cur: lines.append(cur); cur=x
        else: cur=(cur+" "+x).strip()
    lines.append(cur); return lines
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 3840
PlayResY: 2160
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Verse,Cormorant Garamond,112,&H0096D6F0,&H0096D6F0,&H00051019,&H78000000,-1,0,0,0,100,100,2,0,1,1.5,7,8,200,200,150,1
Style: Ref,Montserrat SemiBold,60,&H00FFFFFF,&H00FFFFFF,&H00051019,&H78000000,0,0,0,0,100,100,16,0,1,1.2,5,8,200,200,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]; t=390.0; k=0
while k<len(V) and t+22<TOTAL-30:
    # avoid song-start stamps (25 s window)
    while any(s-5<=t<=s+25 or s-5<=t+22<=s+25 for s in starts): t+=10
    v=V[k]; lines=wrap(v["text"]); n=len(lines)
    body=r"\N".join(lines)
    ev.append(f"Dialogue: 0,{ts(t)},{ts(t+22)},Verse,,0,0,0,,{{\\fad(1800,1800)}}{body}")
    ev.append(f"Dialogue: 0,{ts(t+0.6)},{ts(t+22)},Ref,,0,0,{150+int(n*128)+30},,{{\\fad(1800,1800)}}{v['ref'].upper()}")
    k+=1; t+=780
open(out,"w").write(hdr+"\n".join(ev)+"\n")
print(f"{k} verses written, last at {ts(t-780)}")

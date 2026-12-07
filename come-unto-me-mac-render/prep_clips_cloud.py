# Make "joinable" clips: each clip's first/last X frames blend from/to one shared pose frame P,
# so any order of clips plays seamlessly with a plain concat (last frame P dropped).
import cv2,numpy as np,subprocess
X=10
def load(fn):
    cap=cv2.VideoCapture(fn);fr=[]
    while True:
        ok,f=cap.read()
        if not ok:break
        fr.append(cv2.resize(f,(1920,1080),interpolation=cv2.INTER_AREA))
    return fr
C={k:load(f'/tmp/bird/{k}.mp4') for k in ['r1','r2','r3']}
P=C['r3'][0].astype(np.float32)
F=lambda x:x.astype(np.float32)
for k,fr in C.items():
    print(k,len(fr),'head diff %.2f tail diff %.2f'%(np.abs(F(fr[0])-P).mean(),np.abs(F(fr[-1])-P).mean()),'step %.2f'%np.abs(F(fr[5])-F(fr[4])).mean())
for k,fr in C.items():
    n=len(fr)
    enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-g','48',f'/home/user/kit/clips/{k}.mp4'],stdin=subprocess.PIPE)
    for i,f in enumerate(fr[:-1]):          # drop last frame (=P at end)
        a=1.0
        if i<X: a=i/X                       # frame 0 == P exactly
        if i>n-1-X: a=min(a,(n-1-i)/X)      # last kept frame -> close to P
        o=P*(1-a)+F(f)*a; enc.stdin.write(np.clip(o,0,255).astype(np.uint8).tobytes()); last=o
    enc.stdin.close();enc.wait()
    print(k,'joint step: last kept vs P %.2f'%np.abs(last-P).mean())

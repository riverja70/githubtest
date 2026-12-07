import cv2, numpy as np, sys
src,out=sys.argv[1],sys.argv[2]
cap=cv2.VideoCapture(src); fr=[]
while True:
    ok,f=cap.read()
    if not ok: break
    fr.append(f)
h,w=fr[0].shape[:2]
ref=np.ones((h,w),bool); ref[int(h*.43):,:int(w*.42)]=False
f0=fr[0].astype(np.float32); m0=f0[ref].mean(0)
X0,X1,Y0,Y1=int(w*.04),int(w*.40),int(h*.43),int(h*.89)
crops=[];means=[]
for f in fr:
    f=f.astype(np.float32); mu=f[ref].mean(0); means.append(mu)
    c=np.clip(f[Y0:Y1,X0:X1]*(m0/mu),0,255).astype(np.uint8)[...,::-1]
    crops.append(c)
crops=np.array(crops)
d=np.abs(crops.astype(np.float32)-crops[0].astype(np.float32)).mean((1,2,3))
print(src,w,h,len(fr),'colour drift',np.round(means[-1]-means[0],1))
for i in range(0,len(fr),12): print(f'{i/24:5.2f}s dist {d[i]:6.2f}')
np.savez(out,crops=crops,box=np.array([X0/w,Y0/h,X1/w,Y1/h]))

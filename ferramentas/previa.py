import cv2,numpy as np
from boneco import S,NF
W=1920; a=cv2.imread('/tmp/p1.png'); a=cv2.resize(a,(W,round(a.shape[0]*W/a.shape[1])),interpolation=cv2.INTER_AREA)
def lin(L,k,cor,h=300):
    v=np.full((h,W,3),cor,np.uint8); n=len(L); 
    for i,f in enumerate(L): f=np.repeat(np.repeat(f[:98],k,0),k,1); hh,ww=f.shape[:2]; x=int((i+.5)*W/n-60*k); y=h-24-96*k; f=f[max(0,-y):]; y=max(0,y); g=v[y:y+f.shape[0]]; x0=max(0,x); x1=min(W,x+ww); m=f[:g.shape[0],x0-x:x1-x]; al=m[...,3:]>0; g[:,x0:x1]=np.where(al,m[...,:3],g[:,x0:x1])
    return v
t=[cv2.resize(cv2.imread(f'/tmp/t{i}.png'),(W//4,216),interpolation=cv2.INTER_AREA) for i in range(1,9)]
cv2.imwrite('/home/claude/out/ricky-world-previa.png',np.vstack([a,lin(S['ricky_corre'],3,(150,110,60)),lin([S[n+'_parado'][0] for n in NF],3,(110,70,60)),np.hstack(t[:4]),np.hstack(t[4:])]))
# corrida em movimento
from PIL import Image
q=[]
for i in range(8):
    c=[lin([S[n+'_corre'][i] for n in ('ricky','cabeludo','capa','gelo','ninja','mineiro')],3,(190,150,90))]; q.append(Image.fromarray(cv2.resize(c[0],None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST)[:,:,::-1]))
q[0].save('/home/claude/out/ricky-world-corrida.gif',save_all=True,append_images=q[1:],duration=60,loop=0)

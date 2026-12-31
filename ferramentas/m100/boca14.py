"""bocas da fala "Riky World!" no título: base = pose 2 (punho no alto) + 4 bocas -> 3a fileira de arte/ui/ricky_titulo.png"""
import cv2,numpy as np
P='/home/claude/rw/jogo/arte/ui/ricky_titulo.png'; I=cv2.imread(P,-1)[:960]; f=lambda i:I[i//4*480:i//4*480+480,i%4*480:i%4*480+480].copy()
B=f(2); ref=B[135:215,130:335,:3]
def alinha(i): # onde os óculos da pose i estão em relação à pose 2
    r=cv2.matchTemplate(f(i)[115:235,110:355,:3],ref,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(r); return p[0]+110-130,p[1]+115-135,v
M=np.zeros((480,480),np.float32); cv2.ellipse(M,(243,253),(56,40),0,0,360,1,-1); M=cv2.GaussianBlur(M,(0,0),3)[...,None]
def troca(i):
    dx,dy,v=alinha(i); s=f(i); T=cv2.warpAffine(s,np.float32([[1,0,-dx],[0,1,-dy]]),(480,480),flags=cv2.INTER_NEAREST); o=B.copy(); o[...,:3]=(B[...,:3]*(1-M)+T[...,:3]*M).astype(np.uint8); print(i,dx,dy,round(v,3)); return o
dente,meia,fech=troca(3),troca(1),troca(0)
# rosto sem boca, para as bocas redondas
lim=fech[...,:3].copy(); reg=lim[222:275,190:300]; cor=np.median(reg.reshape(-1,3),0); dif=(np.abs(reg.astype(int)-cor).sum(2)>60).astype(np.uint8); m=np.zeros((480,480),np.uint8); m[222:275,190:300]=cv2.dilate(dif,np.ones((5,5),np.uint8)); nu=cv2.inpaint(lim,m,5,cv2.INPAINT_TELEA)
def redonda(rx,ry,cx=243,cy=252,dentes=True):
    o=B.copy(); o[...,:3]=nu; E=4; g=np.zeros((120,120,4),np.uint8)
    q=cv2.resize(o[...,:3],None,fx=E,fy=E,interpolation=cv2.INTER_NEAREST); c=(cx*E,cy*E)
    cv2.ellipse(q,c,((rx+3)*E,(ry+3)*E),0,0,360,(38,28,60),-1); cv2.ellipse(q,c,(rx*E,ry*E),0,0,360,(44,30,92),-1)
    k=np.zeros(q.shape[:2],np.uint8); cv2.ellipse(k,c,(rx*E,ry*E),0,0,360,1,-1); t=np.zeros_like(k)
    if dentes: cv2.rectangle(t,((cx-rx)*E,(cy-ry)*E),((cx+rx)*E,int((cy-ry*.55)*E)),1,-1); q[(k&t)>0]=(245,245,248)
    t[:]=0; cv2.ellipse(t,(cx*E,int((cy+ry*.85)*E)),(int(rx*.8*E),int(ry*.6*E)),0,0,360,1,-1); q[(k&t)>0]=(88,84,205)
    p=cv2.resize(q,(160,160),interpolation=cv2.INTER_AREA); o[...,:3]=np.where(M>.02,cv2.resize(p,(480,480),interpolation=cv2.INTER_NEAREST),o[...,:3]); return o
uu=redonda(13,11,dentes=False); oo=redonda(21,19)
L=[dente,meia,uu,oo]; W=np.concatenate([I,np.concatenate(L,1)],0); cv2.imwrite(P,W); print(W.shape)
v=np.concatenate([x[90:330,60:400] for x in L],1); a=v[...,3:]/255.; cv2.imwrite('/tmp/bo.png',(v[...,:3]*a+np.array([170,150,120])*(1-a)).astype(np.uint8))

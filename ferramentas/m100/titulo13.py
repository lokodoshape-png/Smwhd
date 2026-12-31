"""Riky da tela de título (arte/ui/ricky_titulo.png, 4x2 de 480x312) e logo novo (arte/ui/logo.png, 1404x576)"""
import sys,cv2,os,shutil,numpy as np; sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']
import gente13 as G0
D='/home/claude/rw/tools/hf13/'; U='/home/claude/rw/jogo/arte/ui/'; B='/home/claude/rw/tools/ui_0132/'; os.makedirs(B,exist_ok=True)
for f in('logo.png','ricky_titulo.png'):
    if not os.path.exists(B+f): shutil.copy(U+f,B)
Z=G0.chave(cv2.imread(D+'titulo.jpeg'),True); Z[826:838,:,3]=0; Z[:,622:626,3]*=0; Z[:,1246:1250,3]*=0; Z[:,1870:1874,3]*=0; Z=G0.limpa(Z,900); W=np.zeros((960,1920,4),np.uint8); n,l,s,ct=cv2.connectedComponentsWithStats((Z[...,3]>0).astype(np.uint8)); T=None
for i in range(8):
    r,c=divmod(i,4); m=np.isin(l,[k for k in range(1,n) if int(ct[k][0]//624)==c and int(ct[k][1]//832)==r]); F=np.zeros((1032,1024,4),np.uint8); y0,x0=r*832-100,c*624-200; a0,a1=max(0,y0),min(1664,y0+1032); b0,b1=max(0,x0),min(2496,x0+1024); P=Z[a0:a1,b0:b1].copy(); P[...,3]*=m[a0:a1,b0:b1]; F[a0-y0:a1-y0,b0-x0:b1-x0]=P; F[...,:3]*=(F[...,3:]>0)
    g=cv2.cvtColor(F[...,:3],cv2.COLOR_BGR2GRAY)
    if T is None: T=g[130:250,320:640]
    _,v,_,p=cv2.minMaxLoc(cv2.matchTemplate(g[60:380,220:760],T,cv2.TM_CCOEFF_NORMED)); dx,dy=p[0]+220-320,p[1]+60-130; e=.77; x1=205+dx; y1=122+dy; K=G0.reduz(F[y1:y1+623,x1:x1+623],e)[:480,:480]; K[...,:3]*=(K[...,3:]>0); W[r*480:r*480+K.shape[0],c*480:c*480+K.shape[1]]=K; print(i,round(v,2),dx,dy)
# a base se desfaz em quadradinhos por cima das nuvens
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.; g=6; ry=np.arange(480)//g; rx=np.arange(1920)//g; f=np.clip((480-ry*g-6)/84.,0,1)[:,None]; m=(f>BAY[ry[:,None]%4,rx[None]%4]).astype(np.uint8)
for r in range(2): W[r*480:r*480+480,:,3]*=m; W[r*480:r*480+480,:,:3]*=m[...,None]
cv2.imwrite(U+'ricky_titulo.png',W)
V=cv2.imread(B+'logo.png',-1); ys,xs=np.nonzero(V[...,3]); print('antigo',xs.min(),xs.max(),ys.min(),ys.max(),V.shape)
Z=G0.limpa(G0.chave(cv2.imread(D+'logo.jpeg'),True),2000); a,b=np.nonzero(Z[...,3]); Z=Z[a.min():a.max()+1,b.min():b.max()+1]; e=min((xs.max()-xs.min()+1)/Z.shape[1],(ys.max()-ys.min()+1)/Z.shape[0]); K=G0.reduz(Z,e); K[...,:3]*=(K[...,3:]>0); N=np.zeros_like(V); x=(xs.min()+xs.max()-K.shape[1])//2; y=ys.max()+1-K.shape[0] if False else (ys.min()+ys.max()-K.shape[0])//2; N[max(y,0):max(y,0)+K.shape[0],max(x,0):max(x,0)+K.shape[1]]=K; cv2.imwrite(U+'logo.png',N); print(K.shape,e)

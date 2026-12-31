"""bocas do título a partir da folha do Labs (tools/hf13/bocas.jpeg): encaixa cada busto no do jogo e troca só a parte de baixo do rosto"""
import cv2,numpy as np
P='/home/claude/rw/jogo/arte/ui/ricky_titulo.png'; I=cv2.imread(P,-1)[:960]; f=lambda i:I[i//4*480:i//4*480+480,i%4*480:i%4*480+480].copy(); B=f(2)
S=cv2.imread('/home/claude/rw/tools/hf13/bocas.jpeg').astype(np.float32); H,W=S.shape[:2]
olho=cv2.cvtColor(B[95:200,95:345,:3],cv2.COLOR_BGR2GRAY)
best=None; c0=S[:H//2,:W//4].astype(np.uint8)
for e in np.arange(.40,.86,.005):
    z=cv2.cvtColor(cv2.resize(c0,None,fx=e,fy=e,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    if z.shape[0]<olho.shape[0] or z.shape[1]<olho.shape[1]: continue
    _,v,_,p=cv2.minMaxLoc(cv2.matchTemplate(z,olho,cv2.TM_CCOEFF_NORMED))
    if best is None or v>best[0]: best=(v,e)
print(best); e=best[1]; C=[]
M=np.zeros((480,480),np.float32); cv2.ellipse(M,(238,258),(72,52),0,0,360,1,-1); M=cv2.GaussianBlur(M,(0,0),3)[...,None]
for i in range(8):
    c=S[i//4*H//2:(i//4+1)*H//2,i%4*W//4:(i%4+1)*W//4].astype(np.uint8); z=cv2.resize(c,None,fx=e,fy=e,interpolation=cv2.INTER_AREA); g=cv2.cvtColor(z,cv2.COLOR_BGR2GRAY); _,v,_,p=cv2.minMaxLoc(cv2.matchTemplate(g,olho,cv2.TM_CCOEFF_NORMED)); dx,dy=95-p[0],95-p[1]
    T=cv2.warpAffine(z,np.float32([[1,0,dx],[0,1,dy]]),(480,480)); 
    k=(B[215:235,150:180,:3].reshape(-1,3).astype(float).mean(0))/(T[215:235,150:180].reshape(-1,3).astype(float).mean(0)); T=np.clip(T*k,0,255)
    o=B.copy(); o[...,:3]=(B[...,:3]*(1-M)+T*M).astype(np.uint8); C.append(o); print(i,round(v,3),dx,dy,k.round(2))
# ordem do jogo: 8 i, 9 entreaberta, 10 u, 11 ô, 12 or, 13 l, 14 d, 15 grito
O=[C[1],C[2],C[3],C[4],C[4],C[5],C[6],C[7]]
W_=np.concatenate([I,np.concatenate(O[:4],1),np.concatenate(O[4:],1)],0); cv2.imwrite(P,W_)
v=np.concatenate([x[60:360,60:400] for x in [O[0],O[1],O[2],O[3],O[5],O[6],O[7]]],1); a=v[...,3:]/255.; cv2.imwrite('/tmp/bo.png',(v[...,:3]*a+np.array([170,150,120])*(1-a)).astype(np.uint8))

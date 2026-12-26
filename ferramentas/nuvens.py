"""Nuvens recortadas da referência da tela inicial do usuário, em pixels originais."""
import cv2,numpy as np
R=cv2.imread('/home/claude/pack6/Ricky_World_Tela_Inicial_Kit/01_REFERENCIA_VISUAL/Ricky_World_Tela_Inicial_Referencia.png')
def n(x0,y0,x1,y1):
    f=R[y0:y1,x0:x1].copy(); h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); m=((h[...,1]<118)&(h[...,2]>165)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5))); k,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
    inv,l,s,_=cv2.connectedComponentsWithStats(1-m,connectivity=4); m=np.where((m==1)|((s[l,4]<400)),1,0).astype(np.uint8); y,x=np.where(m>0); return np.dstack([f,m*255])[y.min():y.max()+1,x.min():x.max()+1]
N=[n(120,25,300,100),n(640,0,836,70)]
if __name__=='__main__':
    v=np.full((90,420,3),(230,140,40),np.uint8); x=4
    for q in N: h,w=q.shape[:2]; a=q[...,3:]/255; v[4:4+h,x:x+w]=v[4:4+h,x:x+w]*(1-a)+q[...,:3]*a; x+=w+8; print(q.shape)
    cv2.imwrite('v21.png',cv2.resize(v,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST))

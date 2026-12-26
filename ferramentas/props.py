"""Árvores, flores e cerca recortadas do atlas do usuário (painel escuro)."""
import cv2,numpy as np
im=cv2.imread('p5a4.png'); f=im.astype(int); H=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
bg=((H[...,0]>98)&(H[...,0]<135)&(H[...,2]<92)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(bg,connectivity=4); bg=np.isin(l,[i for i in range(1,n) if s[i,4]>260]).astype(np.uint8)
bg[:34,:1040]=1; bg[:34,1250:]=1; bg=np.maximum(bg,(cv2.blur(bg.astype(np.float32),(3,3))>.7).astype(np.uint8)); a=cv2.GaussianBlur(cv2.erode((1-bg)*255,np.ones((3,3))),(0,0),1.1); T=np.dstack([im,a])
def p(x0,x1,y0=20,y1=252,k=.75):
    q=T[y0:y1,x0:x1].copy(); n,l,s,_=cv2.connectedComponentsWithStats((q[...,3]>50).astype(np.uint8)); M=max(s[1:,4]); ok=[i for i in range(1,n) if s[i,4]==M or s[i,4]>400 and s[i,0]>1 and s[i,0]+s[i,2]<q.shape[1]-1 and not(s[i,3]<16 and s[i,2]>60)]; q[...,3]*=np.isin(l,ok).astype(np.uint8); y,x=np.where(q[...,3]>8); q=q[y.min():y.max()+1,x.min():x.max()+1]
    # contorno escuro igual ao do jogo
    q=cv2.copyMakeBorder(q,6,6,6,6,cv2.BORDER_CONSTANT,value=(0,0,0,0)); d=cv2.GaussianBlur(cv2.dilate(q[...,3],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))),(0,0),.9); al=q[...,3:]/255.; q[...,:3]=q[...,:3]*al+np.array([24,20,14])*(1-al); q[...,3]=np.maximum(d,q[...,3]); return cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
P=dict(flor1=[p(818,958)],flor2=[p(958,1072)],arvore1=[p(1030,1260,k=1)],arvore2=[p(1240,1440,k=1)],cerca=[p(1404,1690)])
if __name__=='__main__':
    v=np.full((260,1100,3),(230,190,120),np.uint8); x=5
    for q in P.values(): q=q[0]; h,w=q.shape[:2]; al=q[...,3:]/255.; v[250-h:250,x:x+w]=v[250-h:250,x:x+w]*(1-al)+q[...,:3]*al; x+=w+10
    cv2.imwrite('v12.png',v)

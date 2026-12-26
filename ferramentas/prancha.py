"""Recorta quadro a quadro a prancha de transformações do usuário (3x)."""
import cv2,numpy as np
from formas import LIN
K=3
def limpa3():
    im=cv2.imread('up3x.png'); g=cv2.GaussianBlur(im,(0,0),1.3); k=np.ones((3,3)); gr=(cv2.dilate(g,k)-cv2.erode(g,k)).max(2); l=cv2.erode((gr<11).astype(np.uint8),np.ones((2,2)))
    n,lab,st,_=cv2.connectedComponentsWithStats(l,connectivity=4); bg=np.isin(lab,[i for i in range(1,n) if st[i,4]>9000]).astype(np.uint8); bg=cv2.dilate(bg,np.ones((4,4))); return im,1-bg
def quadros():
    im,fg=limpa3(); a=cv2.GaussianBlur(cv2.erode(fg*255,np.ones((3,3))),(0,0),1.0); m=(a>60).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(m); o={}
    for nm,(y0,y1) in LIN.items():
        if nm=='efeitos': continue
        r=[]
        for i in range(1,n):
            x,y,w,h,ar=s[i]
            if (y0-4)*K<=y+h/2<=(y1+4)*K and x>270*K and ar>1500 and h>50 and w>45 and w<420 and h<300: r.append((x,y,w,h,i))
        r.sort(); o[nm]=[((x,y,w,h),np.dstack([im[y:y+h,x:x+w],a[y:y+h,x:x+w]*(l[y:y+h,x:x+w]==i)])) for x,y,w,h,i in r]
    return o
if __name__=='__main__':
    o=quadros(); L=[]
    for nm,v in o.items():
        c=np.full((200,3000,3),(150,200,120),np.uint8); x=60; cv2.putText(c,nm,(2,18),0,.6,(0,0,0),2)
        for i,((X,Y,w,h),f) in enumerate(v):
            f=f[:190]; h=f.shape[0]
            if x+w>3000: break
            al=f[...,3:]/255.; c[198-h:198,x:x+w]=c[198-h:198,x:x+w]*(1-al)+f[...,:3]*al; cv2.putText(c,str(i),(x,14),0,.55,(0,0,200),2); x+=w+6
        L.append(c)
    cv2.imwrite('v10.png',cv2.resize(np.vstack(L),None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA)); print({k:len(v) for k,v in o.items()})

"""Recorta quadro a quadro a prancha de transformações do usuário (4,5x, ampliada em duas passadas)."""
import cv2,numpy as np
from formas import LIN
K=4.5; OX,OY=268,108
def limpa3():
    im=cv2.imread('up45.png'); g=cv2.GaussianBlur(im,(0,0),1.6); k=np.ones((3,3)); gr=(cv2.dilate(g,k)-cv2.erode(g,k)).max(2); l=cv2.erode((gr<9).astype(np.uint8),np.ones((3,3)))
    n,lab,st,_=cv2.connectedComponentsWithStats(l,connectivity=4); bg=np.isin(lab,[i for i in range(1,n) if st[i,4]>20000]).astype(np.uint8); bg=cv2.dilate(bg,np.ones((6,6))); fg=1-bg
    # borda firme: só fica o que é contorno escuro ou cor de verdade
    a=cv2.GaussianBlur(cv2.erode(fg*255,np.ones((3,3))),(0,0),.9); return im,fg,a
def quadros():
    im,fg,a=limpa3(); m=(a>60).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(m); o={}
    for nm,(y0,y1) in LIN.items():
        if nm=='efeitos': continue
        r=[]
        for i in range(1,n):
            x,y,w,h,ar=s[i]
            if (y0-4-OY)*K<=y+h/2<=(y1+4-OY)*K and x>2*K and ar>3300 and h>75 and w>67 and w<680 and h<620: r.append((x,y,w,h,i))
        r.sort(); o[nm]=[((x,y,w,h),np.dstack([im[y:y+h,x:x+w],a[y:y+h,x:x+w]*(l[y:y+h,x:x+w]==i)])) for x,y,w,h,i in r]
    return o
if __name__=='__main__': print({k:len(v) for k,v in quadros().items()})

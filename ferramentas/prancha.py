"""Quadros da prancha do usuário nos PIXELS ORIGINAIS: nenhuma ampliação nem redesenho; só o fundo é removido."""
import cv2,numpy as np
import prancha_hd as H
SRC=cv2.imread('up_rgb.png')
def recorte(x,y,w,h,mask):
    """caixa em coordenadas 4,5x -> pixels originais com transparência dura"""
    X0,Y0=int(np.floor(x/H.K)),int(np.floor(y/H.K)); X1,Y1=int(np.ceil((x+w)/H.K)),int(np.ceil((y+h)/H.K)); W,Hh=X1-X0,Y1-Y0
    c=np.zeros((int(round(Hh*H.K)),int(round(W*H.K))),np.uint8); ox,oy=int(round(x-X0*H.K)),int(round(y-Y0*H.K)); m=mask[:c.shape[0]-oy,:c.shape[1]-ox]; c[oy:oy+m.shape[0],ox:ox+m.shape[1]]=m
    a=cv2.resize(c,(W,Hh),interpolation=cv2.INTER_AREA); f=SRC[Y0+H.OY:Y1+H.OY,X0+H.OX:X1+H.OX].copy(); d=(a>118).astype(np.uint8)
    # pixel de borda misturado com o fundo volta a ser contorno escuro
    borda=(d==1)&(cv2.erode(cv2.copyMakeBorder(d,1,1,1,1,cv2.BORDER_CONSTANT),np.ones((3,3)))[1:-1,1:-1]==0); hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); suja=borda&(hsv[...,1]<120)&(hsv[...,2]<150)&(hsv[...,2]>45); f[suja]=(f[suja]*.38).astype(np.uint8)
    return np.dstack([f,d*255])
def quadros():
    im,fg,a=H.limpa3(); m=(a>60).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(m); o={}
    for nm,v in H.quadros().items():
        o[nm]=[((x,y,w,h),recorte(x,y,w,h,f[...,3])) for (x,y,w,h),f in v]
    return o
def nitido(f,k=4): return np.repeat(np.repeat(f,k,0),k,1)

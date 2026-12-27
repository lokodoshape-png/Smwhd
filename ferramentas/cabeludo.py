"""Ricky Cabeludo: o Ricky da prancha com cabelo loiro comprido e roupa branca. Devolve (corpo, cabelo de tras) na mesma grade; o de tras balanca na corrida."""
import cv2,numpy as np
OURO=[(30,92,164),(44,140,222),(64,188,250),(130,226,255),(204,248,255)]; BR=[(150,118,108),(198,176,168),(232,220,214),(255,252,250)]; ESC=(22,14,24); PAD=8
def mech(m,flui,luz):
    """preenche a mascara com mechas que seguem o fluxo e fecha com contorno"""
    h,w=m.shape; o=np.zeros((h,w,4),np.uint8); yy,xx=np.mgrid[:h,:w].astype(np.float32); s=np.sin(flui*2.15)*.9+np.sin(flui*.9+1.3)*.5; i=np.clip(np.round(2.1+s*.95+luz),0,4).astype(int)
    for k in range(5): o[m&(i==k)]=OURO[k]+(255,)
    g=cv2.erode(cv2.copyMakeBorder(m.astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))[1:-1,1:-1]>0; o[m&~g]=ESC+(255,); return o
def poli(sh,P): m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[np.round(np.array(P,float)*16).astype(np.int32)],255,8,4); return m>127
def faz(f):
    f=cv2.copyMakeBorder(f,0,0,PAD,0,cv2.BORDER_CONSTANT); h,w=f.shape[:2]; yy,xx=np.mgrid[:h,:w].astype(np.float32); q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(int); op=f[...,3]>0; X=xx-PAD
    lum=f[...,:3].max(2).astype(float); dentro=cv2.erode(cv2.copyMakeBorder(op.astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT),np.ones((3,3),np.uint8))[1:-1,1:-1]>0
    # calca e camiseta brancas
    cal=op&(q[...,0]>92)&(q[...,0]<128)&(q[...,1]>95)&(yy>37); i=np.clip((lum-70)/48,0,3).astype(int)
    for k in range(4): f[cal&(i==k)]=BR[k]+(255,)
    cam=op&dentro&(yy>=28)&(yy<40.5)&(X>9)&(X<34)&(q[...,2]<105)&~((yy<30)&((X<13)|(X>30))); pele=op&(q[...,0]<24)&(q[...,1]>60)&(q[...,2]>140); viz=cv2.dilate((pele&(yy>30)).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))>0; cam&=~viz
    L=3.1-np.abs(X-20)*.075-(yy-29)*.07+((X+yy)%7<1)*-.5; 
    for k in range(4): f[cam&(np.clip(np.round(L),0,3).astype(int)==k)]=BR[k]+(255,)
    f[cam&(yy>=39)]=BR[0]+(255,); f[cam&(yy<29)&(q[...,2]<60)]=BR[1]+(255,)
    # cabelo da cabeca: mesma forma, em mechas loiras
    cab=op&(yy<13)&(q[...,2]<150)&((q[...,1]<150)|(q[...,2]<70))&~((yy>=11)&(X>12)); cab|=op&(X<7)&(yy>=11)&(yy<23)&(q[...,2]<110); cab=cv2.morphologyEx(cab.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0; cab&=op&(yy<23)&~((yy>=11)&(X>12))
    r=np.hypot(X-21,(yy-16)*1.25); fl=r*.75+X*.10; o=mech(cab,fl,.55-np.abs(X-24)*.035-(yy>9)*.3); m=o[...,3]>0; f[m]=o[m]
    # mecha da frente: cobre a orelha e cai no ombro
    fr=poli((h,w),[(PAD+a,b) for a,b in((5,9),(12.5,9),(12,14),(12.8,19),(12,25),(13,31),(10.5,35.5),(9,32),(7,36),(5.5,31),(4,33),(3.2,25),(3.5,16))]); o=mech(fr,(X+np.sin(yy/5.)*1.4)*1.15,.45-(yy-9)*.02-(X>10.5)*.5); m=o[...,3]>0; f[m]=o[m]; topo=fr&(yy<11)&(X>4)&(X<12); f[topo]=np.dstack([np.array(OURO,np.uint8)[np.clip(np.round(2.6+np.sin((X+np.sin(yy/5.)*1.4)*2.4)),1,4).astype(int)],np.full((h,w),255,np.uint8)])[topo]
    # cabelo de tras, comprido ate a cintura, e a ponta do outro lado do rosto
    tr=poli((h,w),[(PAD+a,b) for a,b in((6,5),(2,10),(0,18),(-2,26),(-5,33),(-7,39),(-3.5,38),(-4,44),(0,40.5),(1.5,46),(5,41),(8,45),(11,40),(16,38),(16,8))]); lad=poli((h,w),[(PAD+a,b) for a,b in((33,8),(38.5,12),(38.6,20),(39.5,27),(37.5,33),(35.5,29),(33,32),(31,20))]); T=mech(tr|lad,(X+np.sin(yy/6.)*2.2+yy*.10)*.95,.0-(yy-8)*.012-lad*.7); return f,T

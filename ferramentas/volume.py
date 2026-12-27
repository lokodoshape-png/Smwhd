"""Pinta volume, luz de cima-esquerda, contraluz e textura nos inimigos desenhados por código, para casarem com os do pacote."""
import cv2,numpy as np
_r=np.random.default_rng(7); _n=cv2.resize(_r.random((64,64)).astype(np.float32),(512,512),interpolation=cv2.INTER_CUBIC); _n2=cv2.resize(_r.random((150,150)).astype(np.float32),(512,512),interpolation=cv2.INTER_NEAREST)
def _alt(m,cap):
    d=cv2.distanceTransform(m,cv2.DIST_L2,5); R=min(cap,max(2.,float(d.max()))); t=np.clip(d/R,0,1); return np.sqrt(1-(1-t)**2)*R
def vol(f,forca=1.):
    h,w=f.shape[:2]; a=f[...,3]; b=f[...,:3].astype(np.float32); lum=b.max(2); cp=(a>120).astype(np.uint8)
    if cp.sum()<50: return f
    e=max(h,w)/150.; tinta=(lum<62)&(cp>0); corpo=cp.copy(); H=_alt(cv2.copyMakeBorder(corpo,1,1,1,1,cv2.BORDER_CONSTANT),30*e)[1:-1,1:-1]*.8
    q=(f[...,:3]//40).astype(np.int32); cod=q[...,0]*64+q[...,1]*8+q[...,2]; cod[(cp==0)|tinta]=-1; P=np.zeros((h,w),np.float32)
    for c in np.unique(cod):
        if c<0: continue
        m=(cod==c).astype(np.uint8)
        if m.sum()<30*e*e: continue
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); P=np.maximum(P,_alt(cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT),17*e)[1:-1,1:-1])
    Z=cv2.GaussianBlur(H+P*1.15,(0,0),1.5*e); gx=cv2.Sobel(Z,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(Z,cv2.CV_32F,0,1,ksize=3)/8; n=np.dstack([-gx,-gy,np.full((h,w),.75,np.float32)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=np.array([-.48,-.68,.55]); L/=np.linalg.norm(L); s=(n@L).astype(np.float32); s=(s-.58)*1.5; nz=(_n[:h,:w]-.5)*.30+(_n2[:h,:w]-.5)*.26; yy=np.linspace(.12,-.20,h,dtype=np.float32)[:,None]; s=np.clip(s+nz*.8+yy,-1,1)*forca
    niv=np.round(s*3.2)/3.2; S=np.maximum(-niv,0)[...,None]; C=np.maximum(niv,0)[...,None]
    esc=b*np.array([.62,.36,.42],np.float32)+np.array([26,4,12],np.float32); cla=b+(np.array([150,235,255],np.float32)-b)*.62; o=b*(1-S*.95)+esc*S*.95; o=o*(1-C*.72)+cla*C*.72
    cont=np.clip((n[...,0]*.75+n[...,1]*.5-.60)*3,0,1)[...,None]*(cp[...,None]); o=o*(1-cont*.42)+np.array([255,170,140],np.float32)*cont*.42
    viz=cv2.blur(np.where(tinta[...,None],0,b),(0,0) if False else (int(9*e)|1,)*2)/np.maximum(cv2.blur(((~tinta)&(cp>0)).astype(np.float32),(int(9*e)|1,)*2),.05)[...,None]
    o=np.where(tinta[...,None],np.minimum(viz*.24+np.array([20,6,10]),70),o)
    br=(b.min(2)>215)&(cp>0); o=np.where(br[...,None],b*(1-S*.25),o)
    return np.dstack([np.clip(o,0,255).astype(np.uint8),a])

"""troca a logo antiga pela RIKY nas imagens prontas (icone, instalador): acha onde ela esta, apaga e cola a nova no mesmo lugar"""
import cv2,numpy as np
V=cv2.imread('/tmp/logo_velha.png',-1); N=cv2.imread('/home/claude/rw/jogo/arte/ui/logo.png',-1)
def troca(p,ws,sai=None):
    I=cv2.imread(p,-1); B=I[...,:3]; best=(1e18,)
    for w in ws:
        h=round(V.shape[0]*w/V.shape[1]); t=cv2.resize(V,(w,h),interpolation=cv2.INTER_AREA); m=(t[...,3]>200).astype(np.uint8)*255
        if h>B.shape[0] or w>B.shape[1]: continue
        r=cv2.matchTemplate(B,t[...,:3],cv2.TM_SQDIFF,mask=m)/max(1,(m>0).sum()); a,_,l,_=cv2.minMaxLoc(r)
        if a<best[0]: best=(a,w,h,l)
    a,w,h,(x,y)=best; print(p[-14:],round(a),w,h,x,y); t=cv2.resize(V,(w,h),interpolation=cv2.INTER_AREA)[...,3]; n=cv2.resize(N,(w,h),interpolation=cv2.INTER_AREA); M=np.zeros(B.shape[:2],np.uint8); M[y:y+h,x:x+w]=(t>8)*255; M=cv2.dilate(M,np.ones((5,5),np.uint8))
    # nao apaga o que esta por cima da logo
    F=cv2.inpaint(B,M,5,cv2.INPAINT_TELEA); al=n[...,3:]/255.; F[y:y+h,x:x+w]=F[y:y+h,x:x+w]*(1-al)+n[...,:3]*al; O=I.copy(); O[...,:3]=F; cv2.imwrite(sai or p,O)
if __name__=='__main__':
    troca('/home/claude/rw/jogo/arte/icone.png',range(380,480,2)); troca('/home/claude/rw/instalador/lado.bmp',range(130,164)); troca('/home/claude/rw/instalador/topo.bmp',range(100,146))

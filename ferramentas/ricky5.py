"""Ricky e as 10 formas da prancha 'Pacote completo de assets', em pixels originais."""
import cv2,numpy as np
from p5 import pecas,P
import mundo5
def limpa(f,prof=3):
    """tira a borda branca de adesivo (até o contorno preto do desenho)"""
    f=cv2.copyMakeBorder(f,2,2,2,2,cv2.BORDER_CONSTANT,value=(0,0,0,0)); a=f[...,3]>120; h=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(int); cl=(h[...,2]>118)&(h[...,1]<105)
    for i in range(prof):
        fora=cv2.dilate((~a).astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0; r=a&fora&cl
        if not r.any(): break
        a=a&~r
    if a.sum()<12: return np.zeros((1,1,4),np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(a.astype(np.uint8),connectivity=4)
    if n>1: a=np.isin(l,[i for i in range(1,n) if s[i,4]>=8])
    f=f.copy(); f[...,3]=a*255; y,x=np.where(a); return f[y.min():y.max()+1,x.min():x.max()+1]
R=[r for r in pecas(14,115,714,180,'ric2') if r[0][3]>30]; R[3]=max(pecas(262,106,326,180,'pulo'),key=lambda r:r[0][2]*r[0][3]); F=[r for r in pecas(14,212,714,294,'for3') if r[0][3]>28]
NM=['parado','anda','corre','pula','cai','agacha','ataque','dano','morte']; NF=['ricky','cabeludo','capa','gelo','eletrico','blindado','ninja','submarino','mineiro','mini','gigante']
if __name__=='__main__':
    print(len(R),len(F),[tuple(map(int,r[0])) for r in F]); 
    def folha(L,k,w,cols):
        v=[];ln=None
        for i,(_,f) in enumerate(L):
            f=limpa(f); c=np.full((72,80,3),(200,160,110),np.uint8); h,ww=f.shape[:2]; h=min(h,70); f=f[-h:]; al=f[...,3:]//255; c[71-h:71,2:2+ww]=np.where(al,f[...,:3],c[71-h:71,2:2+ww]); c=np.repeat(np.repeat(c,k,0),k,1)
            for t in range(0,72,10): cv2.putText(c,str(t),(0,t*k+4),0,.3,(0,0,0),1); cv2.line(c,(0,t*k),(6,t*k),(0,0,0),1)
            for t in range(0,80,10): cv2.line(c,(t*k,0),(t*k,6),(0,0,0),1)
            v.append(c)
        while len(v)%cols: v.append(v[0]*0)
        return np.vstack([np.hstack(v[i:i+cols]) for i in range(0,len(v),cols)])
    cv2.imwrite('x1.png',folha(R,5,0,5)); cv2.imwrite('x2.png',folha(F,5,0,4))

"""Retratos grandes do menu e icone com o Ricky careca."""
import cv2,numpy as np
from scipy.interpolate import splprep,splev
def curva(P,n=160): P=np.array(P,float); t,_=splprep(P.T,s=0,k=3); return np.array(splev(np.linspace(0,1,n),t)).T
def mk(sh,P): m=np.zeros(sh[:2],np.uint8); cv2.fillPoly(m,[np.round(np.array(P)*8).astype(np.int32)],255,cv2.LINE_AA,3); return m
def pinta(f,m,c): a=(m/255.)[...,None]; f[...,:3]=(f[...,:3]*(1-a)+np.array(c)*a).astype(np.uint8); f[...,3]=np.maximum(f[...,3],m)
CL,MD,ES,FD,LUZ=(128,196,255),(92,160,252),(66,128,250),(48,100,232),(238,250,255)
def faz(e,s,D,I,arm,cost,limpa,brilho,esp,ym,sob):
    f=cv2.imread(f'ui_hd/{e}.png',-1); d=curva(D); dom=mk(f.shape,list(d)); fora=cv2.dilate(dom,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*esp+1,)*2)); yy,xx=np.mgrid[:f.shape[0],:f.shape[1]]
    f[limpa(xx,yy)&(fora==0)]=0
    cab=mk(f.shape,list(d)+I); anel=mk(f.shape,list(curva([(x,y) for x,y in D]))+I[::1]); 
    # contorno, pele e sombras acompanhando a curva
    ct=np.zeros(f.shape[:2],np.uint8); cv2.polylines(ct,[np.round(d*8).astype(np.int32)],False,255,2*esp,cv2.LINE_AA,3); g=f[...,3].copy(); pinta(f,ct,(6,4,10)); pinta(f,cab,CL)
    cx,cy=d.mean(0); w=np.ptp(d[:,0]); c=lambda dx,dy,k:cv2.bitwise_and(cab,cv2.bitwise_not(mk(f.shape,list((d-[cx,cy])*k+[cx+dx,cy+dy])+[(cx+dx+w,cy+w*1.4),(cx+dx-w*.5,cy+w*1.4)])))
    pinta(f,c(w*.17,w*.07,1.),MD); pinta(f,c(w*.10,w*.04,1.),ES); pinta(f,c(w*.045,w*.015,1.),FD)
    # resto da linha do cabelo na testa -> pele (sobrancelhas ficam)
    q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(int); cl=((np.abs(f[...,:3].astype(int)-np.array(CL)).sum(2)>42)&(cv2.erode(dom,np.ones((2*esp+1,)*2,np.uint8))>0)&(cab==0)&(yy<ym(xx))); so=np.zeros(cl.shape,bool)
    for x0,y0,x1,y1 in sob: so|=(xx>=x0)&(xx<=x1)&(yy>=y0)&(yy<=y1)
    cl&=~so; cl=cv2.dilate(cl.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~so&(yy<ym(xx)); f[cl]=CL+(255,)
    (bx,by,bw,bh,an)=brilho; b=np.zeros(f.shape[:2],np.uint8); cv2.ellipse(b,(bx,by),(bw,bh),an,0,360,255,-1,cv2.LINE_AA); cv2.ellipse(b,(bx+int(bw*1.45),by+int(bw*.42)),(bh,int(bh*.8)),an,0,360,255,-1,cv2.LINE_AA); pinta(f,b,LUZ)
    pinta(f,mk(f.shape,cost),ES); cv2.polylines(f,[np.array(arm[0],np.int32)],False,(8,6,14,255),arm[1],cv2.LINE_AA)
    cv2.imwrite(f'ui_hd/{s}.png',f); return f
a=faz('orig_bracos','ricky_bracos',[(98,192),(101,145),(120,98),(158,60),(210,37),(272,29),(332,40),(382,70),(414,112),(429,158)],[(404,146),(390,112),(348,86),(285,76),(230,90),(208,112),(200,146),(160,172),(120,182)],([(118,186),(160,170),(238,132)],13),[(150,176),(200,152),(196,215),(186,222),(158,222),(150,196)],lambda x,y:(y<150)&(x<470)|((x<130)&(y<185))|((x>404)&(y<172)),(300,58,34,10,8),7,lambda x:np.where(x<238,122-(x-200)*.1,np.where(x<330,116+(x-238)*.25,146+(x-330)*.2)),[(238,102,322,142),(366,142,424,176)])
b=faz('orig_punho','ricky_punho',[(36,158),(38,122),(54,82),(88,50),(132,31),(182,26),(230,36),(268,62),(290,98),(299,136)],[(284,120),(268,92),(232,70),(180,62),(138,74),(116,94),(108,124),(80,146),(52,156)],([(50,160),(90,146),(152,122)],11),[(80,150),(112,132),(110,182),(104,188),(84,188),(80,166)],lambda x,y:(y<118)&(x<335)|((x<62)&(y<156)),(206,50,28,8,8),6,lambda x:np.where(x<148,112,np.where(x<225,112,np.where(x<262,122,112))),[(144,92,222,118),(260,104,296,128)])
# icone: Ricky careca, estrela e raios
N=512; yy,xx=np.mgrid[:N,:N].astype(np.float32); r=np.hypot(xx-256,yy-250)/360; an=np.arctan2(yy-250,xx-256); ra=(np.sin(an*12)>0)*.13; k=np.clip(1-r*.62+ra*(1-r*.4),0,1.1)[...,None]; ic=np.clip(np.array((250,150,40))*k+np.array((60,20,40))*(1-k),0,255).astype(np.uint8)
z=b[:, :330] if False else b; e=1.18; q=cv2.resize(z,None,fx=e,fy=e,interpolation=cv2.INTER_AREA); h,w=q.shape[:2]; x0,y0=(-30,N-h+14); som=cv2.GaussianBlur(q[...,3],(0,0),9)
def cola(im,f,x,y,sombra=None):
    H_,W_=im.shape[:2]; h,w=f.shape[:2]; a0,b0=max(0,y),max(0,x); a1,b1=min(H_,y+h),min(W_,x+w); g=f[a0-y:a1-y,b0-x:b1-x]; al=(g[...,3:]/255. if sombra is None else sombra[a0-y:a1-y,b0-x:b1-x,None]/255.*.45); c=g[...,:3] if sombra is None else np.zeros_like(g[...,:3]); im[a0:a1,b0:b1]=(im[a0:a1,b0:b1]*(1-al)+c*al).astype(np.uint8)
lg=cv2.imread('ui_hd/logo.png',-1); kl=440/lg.shape[1]; lg=cv2.resize(lg,None,fx=kl,fy=kl,interpolation=cv2.INTER_AREA)
import careca as _c
if not _c.LIGADO: b=cv2.imread('ui_hd/orig_punho.png',-1)
q=cv2.resize(b,None,fx=.98,fy=.98,interpolation=cv2.INTER_AREA); cola(ic,q,-6,N-q.shape[0]+4,cv2.GaussianBlur(q[...,3],(0,0),9)); cola(ic,q,-6,N-q.shape[0]+4)
cola(ic,lg,36,10,cv2.GaussianBlur(lg[...,3],(0,0),7)); cola(ic,lg,36,10)
m=np.zeros((N,N),np.uint8); R=96; cv2.rectangle(m,(R,0),(N-R,N),255,-1); cv2.rectangle(m,(0,R),(N,N-R),255,-1); [cv2.circle(m,(x,y),R,255,-1,cv2.LINE_AA) for x in(R,N-1-R) for y in(R,N-1-R)]
cv2.imwrite('../jogo/arte/icone.png',np.dstack([ic,m]))
import careca,shutil
if not careca.LIGADO: shutil.copy('ui_hd/orig_bracos.png','ui_hd/ricky_bracos.png'); shutil.copy('ui_hd/orig_punho.png','ui_hd/ricky_punho.png')
if __name__=='__main__':
    v=np.full((760,1650,3),(150,120,90),np.uint8); x=0
    for f in(a,b,np.dstack([ic,m])): h,w=f.shape[:2]; t=f[...,3:]/255.; v[:h,x:x+w]=(f[...,:3]*t+v[:h,x:x+w]*(1-t)).astype(np.uint8); x+=w+8
    cv2.imwrite('/tmp/a.png',v)

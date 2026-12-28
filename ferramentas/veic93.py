"""Veiculos das viagens: tira o fundo, acha a grade de pixels e grava na resolucao nativa"""
import cv2,numpy as np,json,sys
from PIL import Image
S='/home/claude/rw/hf2/veic/'
def grade(I):
    g=np.abs(np.diff(I.astype(int),axis=1)).sum((0,2)).astype(float); best=(0,0)
    f=np.fft.rfft(g-g.mean(),8192); A=np.abs(f); fr=np.fft.rfftfreq(8192); k=(fr>1/16)&(fr<1/5); # pega o fundamental mais forte
    return 1/fr[k][np.argmax(A[k])]
def corta(n):
    I=np.array(Image.open(S+n+'.webp').convert('RGB'))[...,::-1]; p=grade(I); N=round(1024/p); out=np.zeros((N,N,3),np.uint8); e=1024/N
    for y in range(N):
        for x in range(N): b=I[int(y*e+e*.25):max(int(y*e+e*.25)+1,int(y*e+e*.75)),int(x*e+e*.25):max(int(x*e+e*.25)+1,int(x*e+e*.75))]; out[y,x]=np.median(b.reshape(-1,3),0)
    c=np.median(np.concatenate([out[:3].reshape(-1,3),out[:,:3].reshape(-1,3)]),0); L=cv2.cvtColor(out,cv2.COLOR_BGR2HSV).astype(int); hc=cv2.cvtColor(np.uint8([[c]]),cv2.COLOR_BGR2HSV)[0,0].astype(int); dh=np.abs(L[...,0]-hc[0]); dh=np.minimum(dh,180-dh); fundo=(dh<13)&(L[...,1]>90)&(L[...,2]>95)
    if n in('treno','trem','barco','carrinho'): fundo|=(L[...,0]>132)&(L[...,0]<172)&(L[...,1]>100)&(L[...,2]>110)
    if n in('trem','balao'): # so e fundo o que encosta na borda da imagem (o vazado do balao continua)
        _,lf=cv2.connectedComponents(fundo.astype(np.uint8),connectivity=4); bo=set(lf[0])|set(lf[-1])|set(lf[:,0])|set(lf[:,-1]); cont=np.bincount(lf.ravel()); fundo&=np.isin(lf,[z for z in range(1,len(cont)) if z in bo or cont[z]>(60 if n=='trem' else 8)]); viv=(dh<11)&(L[...,1]>120)&(L[...,2]>165); fundo|=viv
    a=(~fundo).astype(np.uint8); m,l,s,_=cv2.connectedComponentsWithStats(a,connectivity=8); z=1+np.argmax(s[1:,4]); a=(l==z)
    if n in('trem','carrinho'): # sem os trilhos
        ys=np.nonzero(a.sum(1)>N*.93)[0]; a[ys.min():]=a[ys.min():]&(np.arange(N)[None]>0)&False if n=='trem' else a[ys.min():]
    R=np.dstack([out,a.astype(np.uint8)*255]); ys,xs=np.nonzero(a); return R[ys.min():ys.max()+1,xs.min():xs.max()+1],p,N
if __name__=='__main__':
    L=[]
    for n in 'balao barco treno trem aviao dirigivel carrinho foguete'.split():
        R,p,N=corta(n); print(n,round(p,2),N,R.shape); cv2.imwrite(S+n+'.png',R); q=cv2.resize(R,None,fx=3,fy=3,interpolation=0); c=np.full((400,480,3),(150,170,90),np.uint8); h,w=min(400,q.shape[0]),min(480,q.shape[1]); k=q[:h,:w,3]>0; c[:h,:w][k]=q[:h,:w][k][:,:3]; L.append(c)
    cv2.imwrite('/tmp/ve.png',np.vstack([np.hstack(L[:4]),np.hstack(L[4:])]))
def quadros():
    """devolve {nome: [(img,ax,ay)...]}; ancora = lugar dos pes do Ricky. _f = parte que passa na frente dele"""
    V={n:corta(n)[0] for n in 'balao barco treno trem aviao dirigivel carrinho foguete'.split()}; O={}
    def ap(I): ys,xs=np.nonzero(I[...,3]); return I[ys.min():ys.max()+1,xs.min():xs.max()+1]
    t=V['trem'].copy(); t[54:]=0; t=ap(t); V['trem']=t
    c=V['carrinho'].copy(); h=c.shape[0]; y,x=np.mgrid[0:h,0:c.shape[1]]; r=np.minimum(np.hypot(x-30.5,y-35),np.hypot(x-61.5,y-35)); c[(y>=33)&(r>6.6)]=0; V['carrinho']=ap(c)
    d=V['dirigivel']; g=d[45:52]; m=np.repeat(g[2:3],16,0); V['dirigivel']=np.vstack([d[:47],m,d[47:]])
    def helice(I,x0,x1,y0,y1):
        R=[]
        for f in (1,.62,.25,.62):
            J=I.copy(); P=I[y0:y1,x0:x1].copy(); H=y1-y0; J[y0:y1,x0:x1]=0; nh=max(3,int(H*f)); Q=cv2.resize(P,(x1-x0,nh),interpolation=0); a=y0+(H-nh)//2; J[a:a+nh,x0:x1]=Q; R.append(J)
        return R
    F={k:[v] for k,v in V.items()}
    H,W=V['aviao'].shape[:2]; F['aviao']=helice(V['aviao'],W-6,W,10,H-8); H,W=V['dirigivel'].shape[:2]; F['dirigivel']=helice(V['dirigivel'],W-7,W,3,42)
    f=V['foguete']; R=[]
    for k in (1,.7,1.0,.5): J=f.copy(); P=f[:,:16].copy(); J[:,:16]=0; w=max(5,int(16*k)); J[:,16-w:16]=cv2.resize(P,(w,P.shape[0]),interpolation=0); R.append(J)
    F['foguete']=R
    # pes (x,y) e a linha da borda que fica na frente
    S={'balao':(43,130,121),'barco':(26,61,51),'treno':(43,42,36),'trem':(36,5,999),'aviao':(45,34,21),'dirigivel':(50,83,68),'carrinho':(31,17,10),'foguete':(58,20,999)}
    for n,fr in F.items():
        ax,ay,b=S[n]; O['v_'+n]=[(I,ax,ay) for I in fr]
        if b<999:
            I=fr[0].copy(); I[:b]=0
            if n=='treno': yy,xx=np.mgrid[0:I.shape[0],0:I.shape[1]]; I[(yy<40)&(xx>36)&(xx<52)]=0
            if n=='aviao': I[:,72:]=0
            O['v_'+n+'_f']=[(I,ax,ay)]
    m=json.load(open('/home/claude/rw/jogo/arte/sprites.json')); q=m['ricky_parado']['q'][0]; A=cv2.imread('/home/claude/rw/jogo/arte/heroi.png',-1); h=A[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])][::2,::2].copy(); h[h[...,3]<=100]=0; h[h[...,3]>0,3]=255
    c=np.zeros((38,38,4),np.uint8); c[4:38,0:38]=h[:34,2:40]; yy,xx=np.mgrid[0:38,0:38]; c[np.hypot(yy-18.5,xx-18.5)>18]=0; O['v_foguete_f']=[(c,19,19)]
    return O

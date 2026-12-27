"""Inimigos comuns feitos no SpriteCook (prancha 4x3), postos na escala e na grade do jogo e animados por deslocamento de pixels inteiros."""
import cv2,numpy as np,os
CR=cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)); ESC=(22,14,20)
# nome: (largura em pixels de arte, jeito de mexer, espelha)
P1=[('quartzo',50,'peso',0),('areia',44,'flutua',0),('lobo',50,'patas',0),('brasa',42,'patas',0),('morcego',40,'asas',0),('slime',34,'gelatina',0),('escaravelho',44,'patas',0),('aranha',42,'patas',0),('escorpiao',42,'patas',0),('corvo',38,'asas2',0),('raio',46,'flutua',0),('lesma',44,'gelatina',1)]
P2=[('pinguim',34,'peso',0),('esqueleto',34,'peso',0),('cavaleiro',40,'peso',0),('patrulha',38,'peso',0),('torre',42,'fixo',0),('olho',34,'flutua',0),('peixe',40,'flutua',0),('polvo',38,'flutua',0),('mimico',42,'gelatina',0),('morcristal',44,'asas',0),('planta',34,'fixo2',0),('toupeira',42,'gelatina',0)]
def reduz(f,larg):
    """diminui mantendo cara de pixel art: media por area, reforco e poucas cores"""
    k=larg/f.shape[1]
    if k>.94: return f
    w,h=larg,max(8,round(f.shape[0]*k)); a=(f[...,3]>127).astype(np.float32); p=cv2.resize(np.dstack([f[...,:3].astype(np.float32)*a[...,None],a]),(w,h),interpolation=cv2.INTER_AREA); c=p[...,:3]/np.maximum(p[...,3:],1e-3); c=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),.9))*.7,0,255); al=p[...,3]>.45; cv2.setRNGSeed(3); q=c[al].astype(np.float32); _,l,ce=cv2.kmeans(q,min(28,len(q)),None,(3,20,.5),1,cv2.KMEANS_PP_CENTERS); o=np.zeros((h,w,4),np.uint8); o[al,:3]=ce[l[:,0]].astype(np.uint8); o[al,3]=255
    o=cv2.copyMakeBorder(o,1,1,1,1,cv2.BORDER_CONSTANT); g=cv2.dilate(o[...,3],CR); n=(g>0)&(o[...,3]==0); o[n]=ESC+(255,); return o
def desl(f,dx,y0,y1,x0=0,x1=None):
    o=f.copy(); r=f[y0:y1,x0:x1]; q=np.zeros_like(r); 
    if dx>0: q[:,dx:]=r[:,:-dx]
    elif dx<0: q[:,:dx]=r[:,-dx:]
    else: q=r
    o[y0:y1,x0:x1]=q; return o
def mole(f,d):
    """estica (d>0) ou achata (d<0) repetindo ou tirando linhas inteiras"""
    h=f.shape[0]; 
    if d==0: return f
    L=list(range(h)); pos=[int(h*(.35+.12*i)) for i in range(abs(d))]
    L=[y for y in L if y not in pos] if d<0 else sorted(L+pos); return f[L]
def anima(f,jeito):
    f=cv2.copyMakeBorder(f,0,0,3,3,cv2.BORDER_CONSTANT); h,w=f.shape[:2]; y=int(h*.74); m=w//2
    def tapa(o): z=o[:,m-3:m+3]; b=f[:,m-3:m+3]; v=(z[...,3]==0)&(b[...,3]>0); z[v]=b[v]; return o
    if jeito=='patas': return [f,tapa(desl(desl(f,1,y,h,0,m),-1,y,h,m)),mole(f,-1),tapa(desl(desl(f,-1,y,h,0,m),1,y,h,m))]
    if jeito=='peso': return [f,desl(desl(f,2,y,h,0,m),-1,y,h,m),mole(f,-2),tapa(desl(desl(f,-1,y,h,0,m),2,y,h,m))]
    if jeito=='gelatina': return [f,mole(f,-2),mole(f,-3),mole(f,-1)]
    if jeito in('asas','asas2'): 
        def bate(d):
            o=np.zeros_like(f); lim=.24 if jeito=='asas' else .0
            for x in range(w): u=abs(x-m)/m; s=int(round(d*max(0,(u-lim)))) if jeito=='asas' else int(round(d*max(0,(m-x)/m))); c=f[:,x]; o[max(0,s):h+min(0,s),x]=c[max(0,-s):h-max(0,s)]
            return o
        return [f,bate(4),bate(7) if jeito=='asas' else bate(5),bate(3)]
    if jeito=='fixo2': return [f,desl(f,1,0,h//2),f,desl(f,-1,0,h//2)]
    if jeito=='fixo': return [f,mole(f,-1),f,f]
    return [f,mole(f,1),f,mole(f,-1)]
def folha(p,L):
    I=cv2.imread(p,-1); H,W=I.shape[:2]; I[I[...,3]<100]=0; n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate((I[...,3]>0).astype(np.uint8),np.ones((3,3))),connectivity=8); R={}
    for i,(nm,larg,jt,esp) in enumerate(L):
        r,c=divmod(i,4); m=np.zeros((H,W),bool)
        for j in range(1,n):
            cx,cy=s[j,0]+s[j,2]/2,s[j,1]+s[j,3]/2
            if int(cx//(W/4))==c and int(min(2,cy//(H/3)))==r: m|=l==j
        f=I.copy(); f[~m]=0; y,x=np.where(f[...,3]>0); f=f[y.min():y.max()+1,x.min():x.max()+1]; f=f[:,::-1].copy() if esp else f; f=reduz(f,larg); A=anima(f,jt); at=desl(A[0],2,0,int(f.shape[0]*.55)); h,w=A[0].shape[:2]; mo=cv2.resize(A[0],(w,max(6,int(h*.45))),interpolation=cv2.INTER_NEAREST); R[nm]=dict(anda=A,ataca=[at],morto=[mo])
    return R
def animada(p,L,q=8):
    """quadros de verdade (SpriteCook): a prancha inteira animada, 8 quadros lado a lado"""
    I=cv2.imread(p,-1); I[I[...,3]<100]=0; w=I.shape[1]//q; F=[I[:,i*w:(i+1)*w] for i in range(q)]; al=np.max([f[...,3] for f in F],0)>0; lin=al.any(1); y=0; fx=[]
    while y<len(lin):
        if lin[y]:
            e=y
            while e<len(lin) and lin[e]: e+=1
            if e-y>14: fx.append((y,e))
            y=e
        else: y+=1
    if len(fx)!=3: H=I.shape[0]; c=al.sum(1); y0=np.argmax(lin); a=y0+int(np.argmin(c[y0+int((H-y0)*.25):y0+int((H-y0)*.45)]))+int((H-y0)*.25); b=y0+int(np.argmin(c[y0+int((H-y0)*.58):y0+int((H-y0)*.78)]))+int((H-y0)*.58); fx=[(y0,a),(a,b),(b,H)]
    R={}
    for i,(nm,larg,jt,esp) in enumerate(L):
        r,c=divmod(i,4); a,b=fx[r]; C=[f[a:b,c*w//4:(c+1)*w//4].copy() for f in F]
        for f in C: # tira sobras do vizinho encostadas na borda da celula
            n,l,s,_=cv2.connectedComponentsWithStats((f[...,3]>0).astype(np.uint8),connectivity=8)
            for j in range(1,n):
                if (s[j,0]==0 or s[j,0]+s[j,2]==f.shape[1]) and s[j,4]<130: f[l==j]=0
        u=np.max([f[...,3] for f in C],0); yy,xx=np.where(u>0); x0,x1,y0,y1=xx.min(),xx.max()+1,yy.min(),yy.max()+1; C=[f[y0:y1,x0:x1] for f in C]; xx=np.where(C[0][...,3].any(0))[0]; k=larg/(xx.max()-xx.min()+1)
        if esp: C=[f[:,::-1] for f in C]
        C=[cv2.copyMakeBorder(f,0,0,2,2,cv2.BORDER_CONSTANT) for f in C]; W=C[0].shape[1]; S=np.hstack(C); T=round(W*k)*q; S=reduz(S,T) if k<.94 else S; w2=S.shape[1]//q; A=[S[:,j*w2:(j+1)*w2] for j in range(q)]; z=A[0]; yy,xx=np.where(z[...,3]>0); z=z[yy.min():yy.max()+1,xx.min():xx.max()+1]
        R[nm]=dict(anda=A,ataca=[A[2],A[4]],morto=[cv2.resize(z,(z.shape[1],max(6,int(z.shape[0]*.45))),interpolation=cv2.INTER_NEAREST)])
    return R
def tudo():
    R=folha('sc/inimigos1.png',P1)
    if os.path.exists('sc/inimigos2.png'): R.update(folha('sc/inimigos2.png',P2))
    for p,L in (('sc/i1_anim.png',P1),('sc/i2_anim.png',P2)):
        if os.path.exists(p): R.update(animada(p,L))
    return R
if __name__=='__main__':
    R=tudo(); v=np.full((130*((len(R)+2)//3),1500,3),(150,120,90),np.uint8)
    for i,(n,d) in enumerate(R.items()):
        x=5+(i%3)*500; yb=(i//3+1)*130-4
        for f in d['anda']+d['ataca']+d['morto']: f=np.repeat(np.repeat(f,2,0),2,1)[-126:]; h,w=f.shape[:2]; w=min(w,1499-x); f=f[:,:w]; v[yb-h:yb,x:x+w]=np.where(f[...,3:]>0,f[...,:3],v[yb-h:yb,x:x+w]); x+=int(w*.80)
    cv2.imwrite('/tmp/a.png',v)

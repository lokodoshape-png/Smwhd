"""Pose de pendurar com UMA mão para todas as formas: corpo de pular / chutar / assustar + o braço erguido da pose de borda, esticado acima da cabeça."""
import json,cv2,numpy as np,glob
J='/home/claude/rw/jogo/arte/'; M=json.load(open(J+'sprites.json')); C={}
def fo(f):
    if f not in C: C[f]=cv2.imread(glob.glob(J+f'**/{f}.png',recursive=True)[0],-1)
    return C[f]
W,H=250,250; OX,OY=118,240
def tela(n):
    m=M[n]; a=m['q'][0]; e=m['k']/.5292; im=fo(m['folha'])[a[1]:a[1]+a[3],a[0]:a[0]+a[2]]; im=cv2.resize(im,None,fx=e,fy=e,interpolation=cv2.INTER_NEAREST); c=np.zeros((H,W,4),np.uint8); y=OY-im.shape[0]; x=int(OX-a[4]*e); xs=max(0,-x); im=im[:,xs:]; x=max(0,x); im=im[:,:W-x]; c[y:OY,x:x+im.shape[1]]=im; return c
Y=OY-222 # os polígonos foram medidos na grade de 225
def pol(P): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32([(a,b+Y) for a,b in P])],255); return m>0
def braco(f,dx,cor=None):
    b=tela(f+'_borda'); m=pol([(151,30),(190,30),(190,108),(176,122),(160,133),(147,134),(144,126),(149,113),(156,104),(157,78),(151,66)]); b[~m]=0
    up=np.zeros_like(b); fist=b[:78+Y].copy(); fore=b[78+Y:104+Y]; low=b[104+Y:140+Y]; est=14 # antebraço esticado, punho inteiro
    fo2=cv2.resize(fore,(W,fore.shape[0]+est),interpolation=cv2.INTER_NEAREST); y1=104+Y
    up[y1:y1+low.shape[0]]=low; up[y1-fo2.shape[0]:y1]=fo2; t=y1-fo2.shape[0]; up[:t]=fist[est:est+t]
    if cor is not None:
        q=up[:y1+2]; sk=(q[...,2].astype(int)-q[...,0]>50)&(q[...,3]>0); L=q[...,:3].max(2).astype(float)/255; r=np.stack([L**2.2*60,L**2.2*52,L**1.15*225],-1); q[...,:3]=np.where(sk[...,None],r,q[...,:3]).astype(np.uint8)
    return np.roll(up,dx,1)
REM=[(170,20),(230,20),(230,122),(174,138),(158,136),(152,127),(158,113),(166,101),(169,90)]
F=['cabeludo','capa','eletrico','gelo','blindado','ninja','submarino','mineiro','gigante','rickanjo']; DX=dict(blindado=5,gelo=10,eletrico=10,submarino=8,capa=6,cabeludo=8,mineiro=8,ninja=9,rickanjo=9)
def quadro(f,p):
    c=tela(f+'_'+p)
    if f=='gigante': return c if p=='pula' else None
    b=braco(f,DX.get(f,9),1 if f=='capa' and p!='parede' else None); c[pol(REM)]=0
    o=c.copy(); m=(b[...,3]>127)&((c[...,3]<128)|(np.arange(H)[:,None]>=112+Y)); o[m]=b[m]
    n,l,s,_=cv2.connectedComponentsWithStats((o[...,3]>127).astype(np.uint8),connectivity=8) # tira farelos soltos do braço que saiu
    if f!='eletrico' and f!='gelo':
        for i in range(1,n):
            if s[i][4]<60: o[l==i]=0
    return o
def mao(o,f):
    ys,xs=np.where((o[...,3]>127)&(np.arange(W)[None]>158)&(np.arange(H)[:,None]<100)); 
    if f in('eletrico','gelo'): return (172 if f=='eletrico' else 171),float(46+Y)
    t=ys.min(); k=ys<t+22; return float((xs[k].min()+xs[k].max())/2),float(t+11)
if __name__=='__main__':
    R={}
    for f in F:
        L=[quadro(f,p) for p in ('pula','parede','cai')]; L=[L[0] if q is None else q for q in L]
        if f=='capa': L[1]=L[0]
        R[f]=[(q,*mao(q,f)) for q in L]
    x=y=2; hl=0; S=np.zeros((1100,2000,4),np.uint8)
    for f in F:
        qs=[]
        for q,mx,my in R[f]:
            a=q[...,3]>0; ys,xs=np.where(a); q=q[ys.min():ys.max()+1,xs.min():xs.max()+1]; h,w=q.shape[:2]
            if x+w+2>2000: x=2; y+=hl+3; hl=0
            S[y:y+h,x:x+w]=q; qs.append([int(x),int(y),int(w),int(h),round(float(mx-xs.min()),1),round(float(my-ys.min()),1)]); x+=w+3; hl=max(hl,h)
        M[f+'_pendura']=dict(folha='pendura',q=qs,k=.5292)
    cv2.imwrite(J+'pendura.png',S[:y+hl+2]); json.dump(M,open(J+'sprites.json','w'),ensure_ascii=False)
    def bg(o,mx,my): a=o[...,3:]/255.; r=(o[...,:3]*a+np.array([170,130,90])*(1-a)).astype(np.uint8); cv2.circle(r,(int(mx),int(my)),2,(0,0,255),-1); return r[:,20:]
    cv2.imwrite('/tmp/pq.png',np.vstack([np.hstack([bg(*R[f][i]) for f in F[z:z+5]]) for z in (0,5) for i in range(3)]))

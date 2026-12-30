"""nuvens de pixel art da neblina do mapa, desenhadas por nós: gomos redondos com luz em cima, sombra em meia-lua e contorno de 1 ponto"""
import numpy as np, json
from PIL import Image
J='/home/claude/rw/jogo/'; T=[.0,.22,.44,.64,.84,1.0] # 0 é o contorno; depois sombra funda, sombra, corpo, claro, brilho
A_=lambda D: D>=0
def nuvem(W,H,sem):
    r=np.random.default_rng(sem); yy,xx=np.mgrid[:H,:W]; Q=np.zeros((H,W),int); D=np.full((H,W),-1); base=H*.74; k=r.random()*6
    perfil=lambda u: np.sin(np.pi*u)**.7*(.74+.26*np.sin(u*6.3+k))
    P=[]
    n=max(3,int(W/22)); 
    for i in range(n): u=(i+.5+r.uniform(-.2,.2))/n; R=H*(.17+.14*perfil(u)); P.append((W*(.10+.80*u),base-H*.52*perfil(u)+R*.55,R))            # crista
    n=max(3,int(W/17))
    for i in range(n): u=(i+.5+r.uniform(-.25,.25))/n; R=H*(.13+.09*perfil(u)); P.append((W*(.08+.84*u),base-H*.22*perfil(u)+r.uniform(-1,1.5),R)) # meio
    n=max(4,int(W/14))
    for i in range(n): u=(i+.5+r.uniform(-.2,.2))/n; R=H*(.085+.055*np.sin(np.pi*u)); P.append((W*(.05+.90*u),base+H*.07*np.sin(np.pi*u)+r.uniform(-1,1),R)) # barra
    c=lambda x,y,R,e=1.0: ((xx-x)/e)**2+(yy-y)**2<=R*R
    for i,(x,y,R) in enumerate(P): # silhueta e corpo: cada gomo só deixa uma meia-lua de sombra embaixo e um fio de luz em cima
        R=max(3.4,R*r.uniform(.86,1.22)); e=r.uniform(1.0,1.35); m=c(x,y,R,e); q=np.full((H,W),4); alto=(base-y)/H
        q[~c(x-R*.12*e,y-R*.30,R*1.02,e)]=3
        if alto>-.02: q[~c(x-R*.20*e,y-R*.62,R*1.22,e)]=2
        q[~c(x+R*.16*e,y+R*.24,R*1.03,e)&(yy<y)]=5
        solto=m if i<3 or r.random()<.62 else m&~A_(D) # parte dos gomos fica só na silhueta, sem desenhar por dentro
        Q[solto]=q[solto]; D[m]=i
    A=D>=0; on=np.sin(xx*.21+k)*1.6+np.sin(xx*.47+k*2)*1.1; b1=yy>base-H*.07+on; Q[A&b1]=np.minimum(Q[A&b1],3); b2=yy>base+H*.02+on; Q[A&b2]=2; b3=yy>base+H*.11+on*.8; Q[A&b3]=1
    for _ in range(2): # tira ponto solto, fica só mancha limpa
        z=np.stack([np.roll(Q,s,a) for s,a in((1,0),(-1,0),(1,1),(-1,1))]); so=(z!=Q).sum(0)>=3; Q=np.where(A&so,np.sort(z,0)[2],Q)
    A=np.pad(A,1); Q=np.pad(Q,1); f=A.copy()
    for s,a in((1,0),(-1,0),(1,1),(-1,1)): f|=np.roll(A,s,a)
    return f,np.where(A,Q,0)
S=[nuvem(W,H,s) for W,H,s in [(148,60,3),(168,64,8),(128,58,5),(186,62,21),(116,50,14),(94,42,2),(72,34,9),(54,26,4)]]
LW=400; x=y=h=0; M=[]
for A,q in S:
    H,W=A.shape
    if x+W+2>LW: x=0; y+=h+2; h=0
    M.append([x,y,W,H]); x+=W+2; h=max(h,H)
O=np.zeros((y+h+2,LW,4),np.uint8)
for (x,y,W,H),(A,q) in zip(M,S): v=(np.array(T)[q]*255).astype(np.uint8); O[y:y+H,x:x+W]=np.dstack([v,v,v,A*255])
Image.fromarray(O).save(J+'arte/mapa/nuvens.png'); json.dump(M,open('/tmp/nm.json','w')); print(M,O.shape)
C=np.array([[40,46,92],[110,122,176],[146,162,208],[188,204,232],[222,234,248],[252,254,255]]); P=C[np.array([T.index(min(T,key=lambda t:abs(t*255-g))) for g in range(256)])[O[...,0]]]; a=O[...,3:]/255; P=P*a+(1-a)*np.array([90,140,90]); Image.fromarray(P.astype(np.uint8)).resize((LW*4,O.shape[0]*4),0).save('/tmp/nuv.png')

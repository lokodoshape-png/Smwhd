"""Bordas do terreno: pedras saltadas nas laterais e no teto, cantos quebrados e a vegetacao de cada mundo pendurada. Usa a textura do proprio terreno"""
import cv2,json,numpy as np
A='/home/claude/rw/jogo/arte/'; W=json.load(open(A+'mundos.json')); he=lambda s:(int(s[4:],16),int(s[2:4],16),int(s[:2],16))
V={1:('cipo','1f4a18 2f7a22 4fae34 86d84e'),2:('capim','5a3410 8a5a1c c48c30 f0c860'),3:('gelo','2c5c8c 5ca4d8 a8dcf8 f4ffff'),4:('raiz','1c1430 3a2858 5c4488 8a70b8'),5:('brasa','5a1408 b03010 f07018 ffc84a'),6:('cipo','20583c 34924c 62c868 aef098'),7:('gelo','4c2078 8a3cc8 c484f4 f4d8ff'),8:('cabo','14161c 2c3038 5a4a30 b08838'),9:('raiz','2c0610 5e0c1c a01c30 e04a50')}
def corpo(m): x,y,_,_=W[str(m)]['corpo']; I=cv2.imread(A+f'mundo_{m}.png')[y*3:y*3+192,x*3:x*3+288][1::3,1::3]; return I
def perfil(g,n,lo,hi):
    """altura das pedras ao longo de n pixels; comeca e termina igual para emendar com o vizinho"""
    p=np.full(n,2.0); x=0
    while x<n:
        w=int(g.integers(6,12)); w=min(w,n-x); h=g.uniform(lo,hi); u=(np.arange(w)+.5)/w*2-1; p[x:x+w]=np.maximum(1,h*np.sqrt(np.clip(1-u*u*.82,0,1))); x+=w
    p[0]=p[-1]=2; return np.round(p).astype(int)
def pinta(T,p,prof,g):
    """T: textura (linha = ao longo, coluna = para fora); devolve RGBA com contorno e luz"""
    n=len(p); O=np.zeros((n,prof,4),np.uint8)
    for i in range(n):
        for k in range(min(prof,p[i])):
            c=T[i,k%T.shape[1]].astype(float); f=.62 if k==p[i]-1 or (i and k>=p[i-1]) or (i<n-1 and k>=p[i+1]) else (1.22 if k==p[i]-2 else .96); O[i,k,:3]=np.clip(c*f,0,255) if f>.7 else c*.28; O[i,k,3]=255
    return O
def planta(O,m,g,vert):
    """vert: tira de baixo (cresce para baixo). desenha a vegetacao na propria tira"""
    t,cs=V[m]; C=[he(c) for c in cs.split()]; H,L=O.shape[:2]
    def px(x,y,c):
        if 0<=x<L and 0<=y<H: O[y,x]=(*C[c],255)
    for _ in range(3 if vert else 2):
        if vert:
            x=int(g.integers(3,L-3)); y0=max(0,int(np.nonzero(O[:,x,3])[0].max()) if O[:,x,3].any() else 0); h=int(g.integers(5,13))
            if t=='gelo': w=int(g.integers(2,4)); [[px(x+dx,y0+k,0 if abs(dx)==int(w*(1-k/h)) else (3 if dx<0 else 2)) for dx in range(-int(w*(1-k/h)),int(w*(1-k/h))+1)] for k in range(h)]
            else:
                for k in range(h):
                    dx=int(round(np.sin(k*.55+x)*(.9 if t!='cabo' else .3))); px(x+dx,y0+k,1 if k%2 else 2); px(x+dx+1,y0+k,0)
                    if t in('cipo','capim') and k%3==1: s=1 if (k//3)%2 else -1; px(x+dx+s*2,y0+k,3); px(x+dx+s,y0+k,2)
                    if t=='brasa' and k==h-1: px(x+dx,y0+k,3)
        else:
            y=int(g.integers(4,H-5)); x0=int(np.nonzero(O[y,:,3])[0].max()) if O[y,:,3].any() else 0
            if t=='gelo':
                for k in range(5): [px(x0-1+k,y+d,0 if abs(d)==2-k//2 else 3) for d in range(-(2-k//2),3-k//2)]
            else:
                for q,(dy,l) in enumerate(((-1,4),(0,5),(1,4),(2,3))):
                    for k in range(l): px(x0-1+k,y+dy*(1 if k else 0)+(k*k)//7*(1 if t!='capim' else -1),[1,2,3,2,1][k])
def tudo():
    O={}
    for m in range(1,10):
        T=corpo(m); g=np.random.default_rng(70+m); la=[]; ba=[]; ca=[]
        for v in range(4):
            t=np.hstack([T[:32,:14],T[:32,:14]]) if v%2==0 else np.hstack([T[32:64,32:46]]*2); R=pinta(t,perfil(g,32,3,6),13,g)
            if v>0: planta(R,m,g,False)
            la.append((R,0,0))
            t=(T[:14,v%3*32:v%3*32+32] if v<3 else T[30:44,:32]).transpose(1,0,2); R=np.zeros((22,32,4),np.uint8); R[:9]=pinta(t,perfil(g,32,3,8),9,g).transpose(1,0,2)
            if v>0: planta(R,m,g,True)
            ba.append((R,0,0))
        for v in range(2):
            r=np.zeros((9,9,4),np.uint8); y,x=np.mgrid[0:9,0:9]; d=np.hypot(x+.5,y+.5)+np.sin(x*2.1+v*2)*.7+np.sin(y*1.7+v)*.6; k=d<6.6; r[k,:3]=T[8:17,8+v*9:17+v*9][k]; r[k,3]=255; b=k&(d>5.4); r[b,:3]=(r[b,:3]*.3).astype(np.uint8); ca.append((r,0,0))
        O[f'tl_{m}']=la; O[f'tb_{m}']=ba; O[f'tc_{m}']=ca
    return O
if __name__=='__main__':
    O=tudo(); R=[]
    for m in range(1,10):
        T=corpo(m); C=np.zeros((92,128,3),np.uint8); C[:]=(170,150,110); C[4:68,24:120]=T
        def p(I,x,y,fl=False):
            I=I[:,::-1] if fl else I; h,w=I.shape[:2]; k=I[...,3]>0; s=C[y:y+h,x:x+w]; k=k[:s.shape[0],:s.shape[1]]; s[k]=I[:s.shape[0],:s.shape[1]][k][:,:3]
        for i in range(3): p(O[f'tb_{m}'][(i+m)%4][0],24+32*i,68)
        for i in range(2): p(O[f'tl_{m}'][(i+1+m)%4][0],11,4+32*i,True)
        p(O[f'tc_{m}'][0][0],15,68,True); R.append(C)
    cv2.imwrite('/tmp/bd.png',cv2.resize(np.vstack([np.hstack(R[i:i+3]) for i in (0,3,6)]),None,fx=4,fy=4,interpolation=0))

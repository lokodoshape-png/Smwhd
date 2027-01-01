"""Motor próprio: personagem em volume (formas 3D simples) + esqueleto -> quadros em pixel art. Só numpy.
Coordenadas do modelo: X para a frente, Y para cima, Z para o lado direito do corpo (perto da câmera). 1 unidade = 1 pixel."""
import numpy as np
V=lambda *a:np.array(a,np.float32)
un=lambda v:v/(np.linalg.norm(v)+1e-9)
def rot(eixo,a):
    x,y,z=un(np.asarray(eixo,float)); c,s=np.cos(a),np.sin(a); C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]],np.float32)
def ik(a,b,l1,l2,polo):
    """cotovelo/joelho entre a e b; devolve (meio, ponta alcançada)"""
    d=b-a; L=np.linalg.norm(d); M=(l1+l2)*.995
    if L>M: b=a+d/L*M; d=b-a; L=M
    L=max(L,abs(l1-l2)+.1,.1); e=d/L; x=(l1*l1-l2*l2+L*L)/(2*L); h=np.sqrt(max(l1*l1-x*x,0)); p=polo-e*np.dot(polo,e)
    return a+e*x+un(p)*h,b
class Cena:
    def __init__(s): s.P=[]; s.marca=[]
    def caps(s,a,b,r1,r2,mat,g=None,eixo=None,chato=1.): s.P.append(('c',V(*a),V(*b),r1,r2,mat,g,eixo,chato))
    def elip(s,c,r,R,mat,g=None): s.P.append(('e',V(*c),V(*r),np.asarray(R,np.float32),None,mat,g,None,1.))
    def caixa(s,c,r,R,mat,g=None,bico=0): s.P.append(('b',V(*c),V(*r),np.asarray(R,np.float32),bico,mat,g,None,1.))
def dist(p,P):
    t=P[0]
    if t=='c':
        _,a,b,r1,r2,_,_,ex,ch=P; d=b-a; q=p-a; h=np.clip((q@d)/(d@d+1e-9),0,1); w=q-h[:,None]*d
        if ex is not None: w=w+((w@ex)*(1/ch-1))[:,None]*ex; return (np.sqrt((w*w).sum(1))-(r1+(r2-r1)*h))*ch
        return np.sqrt((w*w).sum(1))-(r1+(r2-r1)*h)
    q=(p-P[1])@P[3]
    if t=='e': r=P[2]; k0=np.sqrt(((q/r)**2).sum(1)); k1=np.sqrt(((q/(r*r))**2).sum(1)); return k0*(k0-1)/(k1+1e-6)
    r=P[2].copy(); 
    if P[4]: f=1-np.clip((q[:,0]/r[0]+1-2*P[4])/(2-2*P[4]),0,1)**1.6*.93; q=q.copy(); q[:,1]=q[:,1]+ (1-f)*r[1]*.55; ry=r[1]*f
    else: ry=r[1]
    d=np.stack([np.abs(q[:,0])-r[0],np.abs(q[:,1])-ry,np.abs(q[:,2])-r[2]],1); return np.sqrt((np.maximum(d,0)**2).sum(1))+np.minimum(d.max(1),0)-.3
def campo(p,C,k=2.2,quem=False):
    G={}; best=np.full(len(p),1e9,np.float32); idx=np.zeros(len(p),int)
    for i,P in enumerate(C.P):
        d=dist(p,P); g=P[6] if P[6] is not None else -1-i
        if g in G: h=np.maximum(k-np.abs(G[g]-d),0)/k; G[g]=np.minimum(G[g],d)-h*h*k*.25
        else: G[g]=d
        if quem: m=d<best; best[m]=d[m]; idx[m]=i
    o=np.minimum.reduce(list(G.values())); return (o,idx) if quem else o
def chapado(C,mats,W,H,S,I,M,q,dif,som,esp,z,pe,ex,ey,ez,esc):
    """acabamento de desenho: cor chapada, uma sombra dura, traço por dentro e por fora"""
    nomes=list(mats); nm=len(nomes); gr={}; part=np.array([gr.setdefault(P[6] if P[6] is not None else 's%d'%i,len(gr)) for i,P in enumerate(C.P)])[q]; ng=len(gr)
    px=(I//(W*S)//S)*W+(I%(W*S))//S; B=lambda k,n,w=None:np.bincount(px*n+k,weights=w,minlength=W*H*n).reshape(-1,n)
    pri=np.array([mats[s].get('peso',1.) for s in nomes]); cnt=B(M,nm); tot=cnt.sum(1); mm=(cnt*pri).argmax(1).reshape(H,W); cob=(tot>=S*S*.5).reshape(H,W); pt=B(part,ng).argmax(1).reshape(H,W)
    media=lambda v:(np.bincount(px,weights=v,minlength=W*H)/np.maximum(tot,1)).reshape(H,W)
    luzm=media(np.where(som<.25,-.3,dif)); br=media(esp); prof=np.where(cob,media(z[I]),-99)
    tom=np.where(luzm<.10,0,1); met=np.array([mats[s].get('metal',0) for s in nomes])[mm]; tom=np.where((met>0)&(br>.42),2,tom); tom=np.where((met==0)&(luzm>.93),2,tom)
    chave=np.where(cob,mm*64+pt,-1)
    for _ in range(2): # junta pixels soltos em manchas limpas
        n=np.zeros((3,H,W),int)
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                r=lambda A:np.roll(A,(dy,dx),(0,1)); ig=r(chave)==chave
                for k in range(3): n[k]+=ig&(r(tom)==k)
        v=n.max(0)>=6; tom=np.where(v,n.argmax(0),tom)
    im=np.zeros((H,W,4),np.uint8); traco=np.zeros((H,W),bool)
    for s,ax in((1,0),(-1,0),(1,1),(-1,1)): traco|=cob&(np.roll(pt,s,ax)!=pt)&(np.roll(prof,s,ax)-prof>1.5)&np.roll(cob,s,ax)
    for i,s in enumerate(nomes):
        R=[[int(c[j:j+2],16) for j in(0,2,4)] for c in mats[s]['rampa'].split()]; T=mats[s].get('tons') or ((1,3,5) if len(R)>5 else (1,2,3) if len(R)==4 else (1,3,4)); m=cob&(mm==i)
        for k in range(3): im[m&(tom==k),:3]=R[T[k]]
        im[m&traco,:3]=R[0]; im[m,3]=255
    def tela(P): P=np.asarray(P,np.float32); return P@ex*esc+pe[0],pe[1]-P@ey*esc,P@ez
    for fn in C.marca: fn(im,tela,prof,ez)
    a=im[...,3]>0; p=np.pad(a,1); b=(~a)&(p[2:,1:-1]|p[:-2,1:-1]|p[1:-1,2:]|p[1:-1,:-2]); im[b]=(22,12,30,255); return im
def desenha(C,mats,W,H,pe,yaw=.42,cima=.10,S=3,luz=(.38,.78,.55),contorno=True,esc=1.,desenho=False):
    """devolve RGBA HxW. pe = (x,y) do chão na tela"""
    n=W*H*S*S; gx,gy=np.meshgrid((np.arange(W*S)+.5)/S-pe[0],pe[1]-(np.arange(H*S)+.5)/S); wx,wy=(gx.ravel()/esc).astype(np.float32),(gy.ravel()/esc).astype(np.float32)
    ca,sa,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(cima),np.sin(cima)
    ex=V(ca,0,-sa); ez0=V(sa,0,ca); ey=V(0,cp,0)-ez0*sp; ez=ez0*cp+V(0,sp,0)   # base da câmera em coordenadas do modelo
    O=wx[:,None]*ex+wy[:,None]*ey; z=np.full(n,62.,np.float32); viva=np.arange(n); bateu=np.zeros(n,bool)
    # caixa do personagem para pular céu vazio
    X=np.concatenate([np.stack([P[1]@B for B in (ex,ey)])[None] for P in C.P]+[np.stack([P[2]@B for B in (ex,ey)])[None] for P in C.P if P[0]=='c']); 
    lo=X.min(0)-34; hi=X.max(0)+34; viva=viva[(wx>lo[0])&(wx<hi[0])&(wy>lo[1])&(wy<hi[1])]
    for _ in range(46):
        if not len(viva): break
        d=campo(O[viva]+z[viva,None]*ez,C); b=d<.06; bateu[viva[b]]=True; z[viva]-=np.maximum(d,.0)*.92+(~b)*.02; viva=viva[(~b)&(z[viva]>-62)]
    I=np.nonzero(bateu)[0]; p=O[I]+z[I,None]*ez; d0,q=campo(p,C,quem=True); e=.12
    N=np.stack([campo(p+V(*(e*(np.arange(3)==a))),C)-campo(p-V(*(e*(np.arange(3)==a))),C) for a in range(3)],1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    Lw=un(V(*luz)); L=ex*Lw[0]+ey*Lw[1]+ez*Lw[2]
    ao=np.clip(.5*campo(p+N*2,C)/2+.5*campo(p+N*4.5,C)/4.5,0,1); dif=N@L
    som=np.ones(len(p),np.float32); t=np.full(len(p),1.2,np.float32)
    for _ in range(12): h=campo(p+N*.5+L*t[:,None],C); som=np.minimum(som,np.clip(5*h/t,0,1)); t+=np.clip(h,.6,4)
    v=.34+.52*np.maximum(dif,-.25)*(.45+.55*som)+.20*(ao-.6)+.07*N@ey; esp=np.maximum(N@un(L+ez),0)**22*som
    nomes=list(mats); M=np.zeros(len(p),int)
    for i in np.unique(q):
        P=C.P[i]; m=q==i; mat=P[5]
        if callable(mat):
            if P[0]=='c': w=un(P[2]-P[1]); u=un(np.cross(w,V(.3,.2,1))); loc=(p[m]-P[1])@np.stack([w,u,np.cross(w,u)],1)
            else: loc=(p[m]-P[1])@P[3]
            M[m]=[nomes.index(s) for s in mat(loc,P)]
        else: M[m]=nomes.index(mat)
    met=np.array([mats[s].get('metal',0) for s in nomes])[M]; v=v+met*(esp*.75+.10*(dif-.3)); v=np.where(np.array([mats[s].get('luz',0) for s in nomes])[M]>0,.62+.38*np.clip(dif,0,1),v)
    if desenho: return chapado(C,mats,W,H,S,I,M,q,dif,som,esp,z,pe,ex,ey,ez,esc)
    # reduz: cada pixel fica com o material da maioria e a luz média dele
    px=(I//(W*S)//S)*W+(I%(W*S))//S; nm=len(nomes); cnt=np.bincount(px*nm+M,minlength=W*H*nm).reshape(-1,nm); sl=np.bincount(px*nm+M,weights=v,minlength=W*H*nm).reshape(-1,nm); zz=np.bincount(px,weights=z[I],minlength=W*H)
    pri=np.array([mats[s].get('peso',1.) for s in nomes]); tot=cnt.sum(1); mm=(cnt*pri).argmax(1); cob=tot>=S*S*.5; val=sl[np.arange(W*H),mm]/np.maximum(cnt[np.arange(W*H),mm],1); prof=np.where(cob,zz/np.maximum(tot,1),-99).reshape(H,W)
    cob=cob.reshape(H,W); mm=mm.reshape(H,W); val=val.reshape(H,W)
    # linha interna: quem está atrás de um degrau de profundidade escurece
    viz=np.stack([np.roll(prof,s,a) for s,a in((1,0),(-1,0),(1,1),(-1,1))]); deg=(viz-prof).max(0); deg=np.where(cob&(deg<90),deg,0); val=val-np.where(deg>3.2,.26,np.where(deg>2.,.12,0))
    im=np.zeros((H,W,4),np.uint8)
    for i,s in enumerate(nomes):
        R=np.array([[int(c[j:j+2],16) for j in(0,2,4)] for c in mats[s]['rampa'].split()]); k=len(R); nivel=np.clip((val*(k+.0)/.92).astype(int),0,k-1); m=cob&(mm==i); im[m,:3]=R[nivel[m]]; im[m,3]=255
    # tira pixel solitário
    f=im[...,:3].astype(int).sum(2); 
    for y in range(1,H-1):
        for x in range(1,W-1):
            if cob[y,x] and cob[y-1,x] and cob[y+1,x] and cob[y,x-1] and cob[y,x+1]:
                a=f[y-1,x],f[y+1,x],f[y,x-1],f[y,x+1]
                if f[y,x] not in a and (a.count(a[0])>=3 or a.count(a[1])>=3): im[y,x]=im[y-1,x] if a.count(a[0])>=3 else im[y+1,x]
    def tela(P): P=np.asarray(P,np.float32); return P@ex+pe[0],pe[1]-P@ey,P@ez
    for fn in C.marca: fn(im,tela,prof,ez)
    if contorno:
        a=im[...,3]>0; o=np.zeros_like(im); mix=np.zeros((H,W,3)); n=np.zeros((H,W))
        for s,ax in((1,0),(-1,0),(1,1),(-1,1)): r=np.roll(im,s,ax); ra=np.roll(a,s,ax); ra[(0 if s>0 else -1,slice(None)) if ax==0 else (slice(None),0 if s>0 else -1)]=False; mix+=r[...,:3]*ra[...,None]; n+=ra
        b=(~a)&(n>0); im[b,:3]=(mix[b]/n[b][:,None]*.16+np.array([14,8,24])*.9).astype(np.uint8); im[b,3]=255
    return im

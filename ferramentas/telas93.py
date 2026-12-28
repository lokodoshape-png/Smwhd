"""Menu e titulo (Ricky animado sem piscar), abertura com o icone novo, festa do final com o elenco novo e pranchas da galeria"""
import cv2,numpy as np,glob,json,sys
from PIL import Image,ImageDraw,ImageFont
J='/home/claude/rw/jogo/'; S='/home/claude/rw/hf2/'; T='/tmp/claude-tool-results/*/*'; D='/home/claude/rwgit/ferramentas/guias/'
def viva(v,cw,ch,ox,oy,w,h,sai,n=24,col=6):
    A=sorted(glob.glob(S+f'f_{v}/*.png'))[:48:2][:n]; V=np.stack([cv2.resize(cv2.imread(a),(cw,ch),interpolation=cv2.INTER_AREA) for a in A]).astype(np.int16)
    m=np.median(V,0); d=np.abs(V-m).max((0,3)); d=cv2.dilate(d.astype(np.uint8),np.ones((3,3),np.uint8)); V[:,d<26]=m[d<26].astype(np.int16) # o que quase nao mexe fica parado de vez
    f=np.median(V[:,:20].reshape(-1,3),0); O=[]
    p=V[::4].reshape(-1,3).astype(np.float32); g=np.abs(p-f).max(1)>40; p=p[g]; cv2.setRNGSeed(3); _,_,c=cv2.kmeans(p[np.random.default_rng(1).permutation(len(p))[:30000]],72,None,(3,30,.5),1,cv2.KMEANS_PP_CENTERS)
    for I in V:
        q=I.astype(np.int32); verde=(q[...,1]-np.maximum(q[...,0],q[...,2])); d=np.abs(q-f).max(2); a=~((d<34)|((verde>34)&(d<90)))
        k,l,s,_=cv2.connectedComponentsWithStats(a.astype(np.uint8),connectivity=8); a=np.isin(l,[z for z in range(1,k) if s[z][4]>300]); k,l,s,_=cv2.connectedComponentsWithStats((~a).astype(np.uint8),connectivity=4); a|=np.isin(l,[z for z in range(1,k) if s[z][4]<60])
        x=q[a].astype(np.float32); y=np.zeros((len(x),),int)
        for z in range(0,len(x),20000): y[z:z+20000]=((x[z:z+20000,None]-c[None])**2).sum(2).argmin(1)
        R=np.zeros((ch,cw,4),np.uint8); R[a,:3]=c[y].astype(np.uint8); R[a,3]=255; b=a&~cv2.erode(a.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool); g=b&((R[...,1].astype(int)-np.maximum(R[...,0],R[...,2]))>12); R[g,:3]=(20,16,22); O.append(R[oy:oy+h,ox:ox+w])
    lin=[np.hstack(O[i:i+col]) for i in range(0,n,col)]; cv2.imwrite(J+'arte/ui/'+sai+'.png',np.vstack(lin)); print(sai,len(O)); cv2.imwrite(f'/tmp/{sai}.png',np.hstack([cv2.resize(o,None,fx=.5,fy=.5) for o in O[::4]]))
def abertura():
    W,H=1280,720; I=Image.new('RGB',(W,H),(26,92,184)); d=ImageDraw.Draw(I); ic=Image.open(J+'arte/icone.png').convert('RGBA').resize((300,300),Image.NEAREST if False else Image.LANCZOS); I.paste(ic,(W//2-150,120),ic)
    f=lambda n: ImageFont.truetype(J+'arte/fonte.ttf',n)
    def t(s,y,n,c):
        w=d.textlength(s,font=f(n)); d.text((W/2-w/2,y),s,font=f(n),fill=c,stroke_width=max(4,n//10),stroke_fill=(12,34,84))
    t('Feito com muito carinho',452,68,(255,232,150)); t('para os melhores streamers retrô do TikTok',532,42,(255,255,255)); I.save(J+'arte/abertura.png'); I.resize((640,360)).save('/tmp/abre.png')
def icones():
    """icones do Android com o Ricky novo: normal, em camadas (fundo e frente) e a versao de uma cor so"""
    W=432; y,x=np.mgrid[0:W,0:W].astype(np.float32); an=np.arctan2(y-250,x-216); r=np.hypot(x-216,y-250)/300; k=(np.sin(an*14)>0).astype(np.float32); k=cv2.GaussianBlur(k,(0,0),1.2); a=np.array([200,110,20]); b=np.array([150,62,14]); F=(a*k[...,None]+b*(1-k[...,None]))*(1.25-.55*np.clip(r,0,1))[...,None]; cv2.imwrite(J+'arte/icone_fundo.png',F.clip(0,255).astype(np.uint8))
    P=np.zeros((W,W,4),np.float32)
    def cola(I,w,cx,y0,borda):
        h=int(I.shape[0]*w/I.shape[1]); I=cv2.resize(I.astype(np.float32)*np.dstack([I[...,3:]/255.]*3+[np.ones(I.shape[:2]+(1,))]),(w,h),interpolation=cv2.INTER_AREA); Z=np.zeros((W,W,4),np.float32); x0=int(cx-w/2); ye=min(W,y0+h); Z[y0:ye,x0:x0+w]=I[:ye-y0]; al=Z[...,3]/255
        c=cv2.dilate(al,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(borda*2+1,)*2)); c=cv2.GaussianBlur(c,(0,0),.8)
        for A,m in ((np.dstack([np.full((W,W),34.)*c,np.full((W,W),14.)*c,np.full((W,W),12.)*c]),c),(Z[...,:3],al)): P[...,:3]=P[...,:3]*(1-m[...,None])+A; P[...,3]=P[...,3]*(1-m)+255*m
    R=cv2.imread(J+'arte/ui/ricky_vivo.png',-1)[:312,:480]; cola(R,276,216,190,4); L=cv2.imread(J+'arte/ui/logo.png',-1); cola(L,214,216,96,3)
    A=P[...,3:]/255; O=P.copy(); O[...,:3]=np.where(A>0,P[...,:3]/np.maximum(A,1e-3),0); O=O.clip(0,255).astype(np.uint8); cv2.imwrite(J+'arte/icone_frente.png',O)
    M=O.copy(); lum=cv2.cvtColor(O[...,:3],cv2.COLOR_BGR2GRAY); M[...,3]=np.where(O[...,3]>128,np.where(lum>95,255,0),0); M[...,:3]=255; cv2.imwrite(J+'arte/icone_mono.png',M)
    I=Image.open(J+'arte/icone.png').convert('RGBA').resize((192,192),Image.LANCZOS); I.save(J+'arte/icone192.png')
    C=F*(1-A)+P[...,:3]; v=np.hypot(x-216,y-216)<144; C[~v]=60; cv2.imwrite('/tmp/icn.png',np.hstack([cv2.resize(C[60:372,60:372].astype(np.uint8),(400,400)),cv2.resize(cv2.imread(J+'arte/icone192.png'),(400,400)),cv2.resize(M[...,3],(400,400))[...,None].repeat(3,2)]))
def pega(h=None,arq=None):
    I=cv2.imread(arq or glob.glob(T+h+'.png')[0])[:1024,:1024]; f=np.median(I[:16].reshape(-1,3),0); d=np.abs(I.astype(int)-f).max(2); q=(d<16).astype(np.uint8); n,l=cv2.connectedComponents(q,connectivity=4); b=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); b.discard(0); c=np.bincount(l.ravel()); A=~np.isin(l,[z for z in range(1,n) if z in b or c[z]>500]); n,l,s,_=cv2.connectedComponentsWithStats(A.astype(np.uint8),connectivity=8); A=np.isin(l,[z for z in range(1,n) if s[z][4]>2500]); ys,xs=np.nonzero(A); return I[ys.min():ys.max()+1,xs.min():xs.max()+1],A[ys.min():ys.max()+1,xs.min():xs.max()+1]
def poe(C,P,x,y,h,esp=False):
    I,A=P; k=h/I.shape[0]; w=int(round(I.shape[1]*k)); a=A.astype(np.float32); R=cv2.resize(I.astype(np.float32)*a[...,None],(w,h),interpolation=cv2.INTER_AREA); m=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); R=(R/np.maximum(m,1e-3)[...,None]).clip(0,255).astype(np.uint8); m=m>.5
    if esp: R=R[:,::-1]; m=m[:,::-1]
    e=cv2.dilate(np.pad(m,1).astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))[1:-1,1:-1]>0; x0=x-w//2; y0=y-h; ys,xs=np.nonzero(m); g=(ys+y0>=0)&(ys+y0<270)&(xs+x0>=0)&(xs+x0<480); C[ys[g]+y0,xs[g]+x0]=R[ys[g],xs[g]]
def rosto_mimi():
    """Mimizinha na festa: sem lagrima, olhos rindo e sorrisao"""
    I=np.load('/home/claude/rw/hf2/mimi_n.npy').copy(); F=I[8:44,24:64]; P=(92,152,226,255); L=(70,120,196,255); K=(16,10,20,255); f=F[...,:3].astype(int); az=(f[...,0]>f[...,2]+25)&(f[...,1]>f[...,2])&(F[...,3]>0); az[:,:12]=False; az[:20]=False
    for y,x in zip(*np.nonzero(az)): F[y,x]=P if 13<=x<=29 and y<34 else (150,70,240,255)
    F[13:35,15:29]=P; F[17:24,20:24]=(104,164,236,255); F[21:24,21:22]=L; F[22,22:24]=(50,84,140,255); F[22,25]=(50,84,140,255); F[13:16,15:16]=L; F[14:34,28:29]=L
    for x0 in (16,24):
        for x,y in ((0,20),(1,19),(2,18),(3,19),(4,20)): F[y,x0+x]=K; F[y-1,x0+x]=K if x==2 else F[y-1,x0+x]
        F[15,x0+1:x0+4]=(60,40,96,255); F[16,x0]=(60,40,96,255)
        F[23,x0:x0+3]=(120,120,240,255)
    F[26,17:28]=K; F[27:31,17]=K; F[27:31,27]=K; F[31,18]=K; F[31,26]=K; F[32,19:26]=K; F[27,18:27]=(255,255,255,255); F[28,18:27]=(250,240,240,255); F[29:31,18:27]=(40,20,110,255); F[31,19:26]=(120,90,235,255); return I
def rosto_hater():
    I=np.load('/home/claude/rw/hf2/hater_n.npy').copy(); F=I[15:50,25:65]; N=(30,0,0,255); c=(255,248,0,255); G=I[15:50]; a=G[:22,46:75].copy(); f=a[...,:3].astype(int); g=(f[...,1]>90)&(f[...,2]<200)&(f[...,1]>f[...,2]); a[g]=N; m=(f.min(2)>90); a[m]=N; G[:22,46:75]=a
    for x0 in (50,64):
        for x in range(7):
            y=11-int(round(3.2*np.sin((x+.5)/7*np.pi))); G[y:y+2,x0+x]=c
    for x in range(9): y=17+int(round(2.6*np.sin((x+.5)/9*np.pi))); G[y,56+x]=(240,240,240,255)
    return I
def nat(I): return I[...,:3],I[...,3]>0
def festa():
    B=cv2.imread(glob.glob(T+'b998ddc1.png')[0])[224:800,1024:2048]; O=cv2.imread(D+'festa.png')[224:800]
    p=np.array([(405,-420),(780,-420),(780,200),(742,255),(702,262),(702,348),(830,350),(832,430),(872,460),(867,505),(852,560),(180,560),(232,505),(232,470),(275,425),(300,350),(318,280),(325,215),(288,168),(293,108),(345,84),(405,92)],float); p=np.stack([300+p[:,0]/2.4,190+p[:,1]/2.4],1); m=np.zeros(B.shape[:2],np.uint8); cv2.fillPoly(m,[p.round().astype(np.int32)],255); m=cv2.GaussianBlur(m,(3,3),0)[...,None]/255.
    B=cv2.resize((O*m+B*(1-m)).astype(np.uint8),(480,270),interpolation=cv2.INTER_AREA)
    W=cv2.imread(D+'w_money_0.png')[:,376:1400]; A=np.abs(W.astype(int)-200).max(2)>10; k,l,s,_=cv2.connectedComponentsWithStats(A.astype(np.uint8),connectivity=8); A=np.isin(l,[z for z in range(1,k) if s[z][4]>4000]); ys,xs=np.nonzero(A); mo=(W[ys.min():ys.max()+1,xs.min():xs.max()+1],A[ys.min():ys.max()+1,xs.min():xs.max()+1])
    P={'troll':pega('34fa3323'),'rage':pega('843e399d'),'clima':pega('b70c56a3'),'teo':pega('84a69c58'),'bot':pega('c8468550'),'hater':nat(rosto_hater()),'mz':nat(rosto_mimi()),'money':mo}
    P={n:((I.astype(np.float32)*[.90,.96,1.0]).clip(0,255).astype(np.uint8),a) for n,(I,a) in P.items()}
    L=[]; r=np.random.default_rng(5); vaga=[(int(r.integers(10,470)),int(r.integers(100,250)),r.random()) for _ in range(16)]
    def som(C,x,y,w):
        M=np.zeros((270,480),np.uint8); cv2.ellipse(M,(x,y-1),(w,max(3,w//6)),0,0,360,1,-1); C[M>0]=(C[M>0]*.55).astype(np.uint8)
    E=[('teo',442,176,94,1,.7,20),('rage',368,176,98,1,.4,34),('money',136,176,92,0,.1,36),('troll',58,182,104,0,.0,40),('clima',46,256,78,0,.2,34),('mz',122,263,88,0,.5,26),('hater',362,262,62,1,.3,34),('bot',434,264,72,0,.6,38)]
    for i in range(12):
        C=B.copy()
        for n,x,y,h,e,f,w in E: som(C,x,y,w); d=int(round((2 if n!='clima' else 3)*np.sin((i/12+f)*2*np.pi))); poe(C,P[n],x,y-(2+d if n=='clima' else 0),h+(d if n!='clima' else 0),bool(e))
        for x,y,f in vaga:
            if np.sin((i/12+f)*2*np.pi)>0: C[y,x]=(120,240,255)
        L.append(C)
    A=np.vstack([np.hstack(L[k:k+4]) for k in range(0,12,4)]); ok,b=cv2.imencode('.webp',A,[cv2.IMWRITE_WEBP_QUALITY,101]); b.tofile(J+'fundos/cine_festa.fundo'); cv2.imwrite('/tmp/festa.png',cv2.resize(L[0],(1440,810),interpolation=0)); print('festa',len(b)//1024)
def galeria():
    M=json.load(open(J+'arte/sprites.json')); X={}
    def q(n,i): m=M[n]; f=m['folha']; X.setdefault(f,cv2.imread(J+'arte/'+f+'.png',-1)); a=m['q'][i%len(m['q'])]; return X[f][int(a[1]):int(a[1]+a[3]),int(a[0]):int(a[0]+a[2])],a[4],a[5],m['k']
    ID=['trollzito','moneycoach','climatico','teorico','ragegamer','guruzinha','haterzinho','botnet']; cw,chh=196,150; C=np.zeros((chh*8,cw*11,3),np.uint8)
    for r,n in enumerate(ID):
        C[r*chh:(r+1)*chh]=(78,46,30) if r%2 else (92,56,38); s=[('anda',0),('anda',5),('anda',10),('ataca',3),('ataca',7),('ataca',12),('especial',6),('esp_l',2),('esp_l',9),('especial',10),('anda',13)]
        for c,(a,i) in enumerate(s):
            I,ax,ay,_=q(n+'_'+a,i); x=int(c*cw+cw/2-ax); y=int(r*chh+chh-6-ay); ys,xs=np.nonzero(I[...,3]); g=(ys+y>=r*chh)&(xs+x>=0)&(xs+x<C.shape[1]); C[ys[g]+y,xs[g]+x]=I[ys[g],xs[g],:3]
    cv2.imwrite(J+'arte/galeria/a_chefes.webp',C,[cv2.IMWRITE_WEBP_QUALITY,95]); R=np.zeros((440,1500,3),np.uint8); R[:]=(92,56,38)
    for z,n in enumerate(ID+['rainha','rainhaf']):
        I,_,_,_=q('ret_'+n,0); h=200; k=h/I.shape[0]; Z=cv2.resize(I,(int(I.shape[1]*k),h),interpolation=0 if n in ID else cv2.INTER_AREA); x=z%5*300+150-Z.shape[1]//2; y=z//5*220+12; ys,xs=np.nonzero(Z[...,3]>120); R[ys+y,xs+x]=Z[ys,xs,:3]
    cv2.imwrite(J+'arte/galeria/a_rostos.webp',R,[cv2.IMWRITE_WEBP_QUALITY,95]); cv2.imwrite('/tmp/gal.jpg',np.vstack([cv2.resize(C,(1500,834)),R]))
H={}
if __name__=='__main__':
    F=dict(menu=lambda:viva('menu',512,672,16,32,480,640,'ricky_bracos_vivo'),titulo=lambda:viva('titulo',560,360,40,24,480,312,'ricky_vivo'),abertura=abertura,icones=icones,festa=festa,galeria=galeria)
    for n in sys.argv[1:] or F: F[n]()

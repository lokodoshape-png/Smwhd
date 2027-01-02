"""toca da toupeira: montinho que anda, trilha de terra levantada, buraco e torroes, com as cores do chao de cada mundo -> arte/toca.png + sprites.json"""
import json,numpy as np,cv2,math
from PIL import Image
J='/home/claude/rw/jogo/arte/'; M=json.load(open(J+'mundos.json')); R=np.random.default_rng(7)
def tons(w):
    T=np.asarray(Image.open(J+f'mundo_{w}.png').convert('RGBA'))[1::3,1::3]; a=M[str(w)]
    def px(r): c=T[r[1]:r[1]+r[3],r[0]:r[0]+r[2]].reshape(-1,4); return c[c[:,3]>200][:,:3].astype(np.float32)
    c=px(a['corpo']); l=c@[.3,.59,.11]; s=(c.max(1)-c.min(1))
    if w==5: k=(c[:,0]<150); c,l=c[k],l[k]
    f=[np.median(c[(l>=np.percentile(l,p))&(l<=np.percentile(l,p+12))],0) for p in(1,20,45,68,86)]
    f[0]=f[0]*.45; f[4]=f[4]*.6+np.array([255,244,220])*.4*(f[4].max()/255)+f[4]*0; f[4]=np.clip(f[4]*1.08,0,255)
    m=a['meio']; t=px([m[0],m[1]+3,m[2],9]); l=t@[.3,.59,.11]; g=[np.median(t[(l>=np.percentile(l,p))&(l<=np.percentile(l,p+15))],0) for p in(15,70)]
    e=float(f[2]@[.3,.59,.11]); gg=1+max(0,(78-e)/78)*.85 # mundo escuro: o monte precisa aparecer contra o fundo
    f=[f[0]]+[np.clip(v*gg,0,255) for v in f[1:]]; G1=np.array(g[1],np.float32); f[3]=f[3]*.72+G1*.28; f[4]=f[4]*.55+np.clip(G1*1.15,0,255)*.45
    return [tuple(int(v) for v in x) for x in f],[tuple(int(v) for v in x) for x in g]
def torrao(I,x,y,rx,ry,P,i=0):
    """um torrao redondo: luz em cima a esquerda, sombra embaixo, traco escuro em volta"""
    h,w=I.shape[:2]; f=R.uniform(0,6.28)
    for yy in range(max(0,int(y-ry-2)),min(h,int(y+ry+3))):
        for xx in range(max(0,int(x-rx-2)),min(w,int(x+rx+3))):
            dx,dy=(xx+.5-x)/rx,(yy+.5-y)/ry; d=math.hypot(dx,dy); q=1+.10*math.sin(3*math.atan2(dy,dx)+f)
            if d<=q:
                n=-.55*dx-.95*dy+.25*math.sin(xx*1.7+yy*2.3+f); t=4 if n>.72 else 3 if n>.25 else 2 if n>-.35 else 1; I[yy,xx]=(*P[t],255)
            elif d<=q+1.25/min(rx,ry) and I[yy,xx,3]==0: I[yy,xx]=(*P[0],255)
            elif d<=q+.9/min(rx,ry): I[yy,xx]=(*P[0],255)
def mato(I,x,y,G,P,d):
    for k in range(3):
        xx,yy=x+d*k//2,y-k
        if 0<=yy<I.shape[0] and 0<=xx<I.shape[1]: I[yy,xx]=(*G[1 if k else 0],255)
def nova(w,h): return np.zeros((h,w,4),np.uint8)
def trilha(P,G):
    I=nova(18,10); n=R.integers(3,5); xs=np.linspace(4,14,n)+R.uniform(-1,1,n)
    for i in np.argsort(R.random(n)): torrao(I,xs[i],7.4+R.uniform(-.8,.8),R.uniform(3,4.4),R.uniform(2.3,3.5),P)
    if R.random()<.8: mato(I,int(R.integers(3,15)),int(R.integers(3,5)),G,P,1 if R.random()<.5 else -1)
    I[9:]=0; return I
def monte(P,G,f):
    I=nova(40,18); a=f*math.pi/2
    for (x,rx,ry,y) in((8,5,3.4,15),(32,5,3.4,15),(14,6.5,5.2,13),(26,6.5,5.2,13)): torrao(I,x+math.sin(a+x)*.9,y+math.cos(a+x*.7)*.7,rx,ry,P)
    torrao(I,20+math.sin(a)*1.2,9.6+math.cos(a)*.9,7.6,7.2,P)
    for (x,y,r) in((16,7,2.3),(24,6.4,2),(20,4.2,1.9)): torrao(I,x+math.cos(a+x)*1.1,y+math.sin(a+x)*.8,r,r*.85,P)
    for k in range(6): # racha
        x=20+int(round(math.sin(k*1.9+f)*1.6)); y=8+k
        if I[y,x,3]: I[y,x]=(*P[0],255)
    mato(I,10,11,G,P,-1); mato(I,30,11,G,P,1); mato(I,13+f%2,8,G,P,-1); I[17:]=0; return I
def fundo(P,G):
    I=nova(44,10)
    for y in range(10):
        for x in range(44):
            d=math.hypot((x-21.5)/18,(y-4.5)/4.2)
            if d<=1: I[y,x]=(*[int(v*.55) for v in P[0]],255)
            elif d<=1.1: I[y,x]=(*P[1],255)
    for x in range(4,42,6): torrao(I,x+R.uniform(-1,1),3.2-2*math.sin(x/44*math.pi)+1.2,3.1,2,P)
    return I
def frente(P,G):
    I=nova(48,12)
    for x in(4,44,10,38,17,31,24): torrao(I,x+R.uniform(-1,1),8.2+R.uniform(-.5,.5)-(1.2 if x in(4,44,10,38) else 0),R.uniform(3.8,4.8),R.uniform(3,3.9),P)
    mato(I,6,4,G,P,-1); mato(I,42,4,G,P,1); I[11:]=0; return I
def solto(P,r):
    I=nova(9,9); torrao(I,4.5,4.5,r,r*.85,P); return I
pe=[]; q={}
def poe(n,I,ax,ay): pe.append((n,I,ax,ay))
for w in(1,2,3,4,5,6,7,9):
    P,G=tons(w); print(w,P,G)
    for i in range(6): poe(f'toca_t{w}',trilha(P,G),9,9)
    for f in range(4): poe(f'toca_m{w}',monte(P,G,f),20,17)
    poe(f'toca_b{w}',fundo(P,G),22,5); poe(f'toca_f{w}',frente(P,G),24,9)
    for r in(3.2,2.6,2.1,1.5): poe(f'toca_c{w}',solto(P,r),4.5,4.5)
W=512; X=Y=1; H=0; L=[]
for n,I,ax,ay in pe:
    h,w=I.shape[:2]
    if X+w+1>W: X=1; Y+=H+1; H=0
    L.append((n,I,X,Y,ax,ay)); X+=w+1; H=max(H,h)
F=np.zeros((Y+H+1,W,4),np.uint8)
for n,I,x,y,ax,ay in L: F[y:y+I.shape[0],x:x+I.shape[1]]=I; q.setdefault(n,[]).append([x,y,I.shape[1],I.shape[0],ax,ay])
Image.fromarray(F).save(J+'toca.png'); S=json.load(open(J+'sprites.json')); S.update({n:{'folha':'toca','q':v,'k':1.5} for n,v in q.items()}); open(J+'sprites.json','w').write(json.dumps(S,ensure_ascii=False,separators=(',',':')))
V=Image.new('RGBA',(W,F.shape[0]),(96,110,140,255)); V.alpha_composite(Image.fromarray(F)); V.resize((W*3,F.shape[0]*3),0).save('/tmp/toca.png'); print(F.shape)

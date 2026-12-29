"""Arte da 0.9.8: personagens do mapa, gelo dos inimigos, Senhor TIKTRETA (5 formas), robôs e o mundo 10 inteiro. Imagens-base: hf3/*.webp (IA, Z-Image)."""
import cv2,json,numpy as np
from PIL import Image
R='/home/claude/rw/'; H=R+'hf3/'; J=R+'jogo/'; A=J+'arte/'
le=lambda n:cv2.imread(H+n+'.webp',1)
def chave(I,tol=42,sombra=True):
    """tira o fundo liso: inunda a partir das bordas e apaga também as sobras da mesma cor presas entre braços e pernas"""
    bg=np.median(np.concatenate([I[:6].reshape(-1,3),I[:,:6].reshape(-1,3),I[:,-6:].reshape(-1,3)]),0); d=np.abs(I.astype(int)-bg).max(2); hs=cv2.cvtColor(I,cv2.COLOR_BGR2HSV).astype(int); hb=cv2.cvtColor(np.uint8([[bg]]),cv2.COLOR_BGR2HSV)[0,0].astype(int)
    dh=np.abs(hs[...,0]-hb[0]); dh=np.minimum(dh,180-dh); perto=(d<tol)|((dh<9)&(hs[...,1]>hb[1]*.45)&(hs[...,2]>40)&sombra&(hs[...,2]<hb[2]+25))
    n,l=cv2.connectedComponents(perto.astype(np.uint8),connectivity=4); bor=set(np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]])))-{0}; fora=np.isin(l,list(bor)); fora|=(d<22); m=(~fora).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(m); 
    for i in range(1,n):
        if s[i][4]<260: m[l==i]=0
    m=cv2.erode(m,np.ones((3,3),np.uint8)); return np.dstack([I,m*255])
def corta(I): ys,xs=np.where(I[...,3]>0); return I[ys.min():ys.max()+1,xs.min():xs.max()+1]
def pal(I,n):
    a=I[...,3]>0; p=Image.fromarray(I[...,2::-1].copy()); q=Image.fromarray(I[a][:,2::-1].reshape(-1,1,3).copy()).quantize(n,method=Image.Quantize.MEDIANCUT,dither=0); o=np.asarray(p.quantize(palette=q,dither=0).convert('RGB'))[...,::-1]; return np.dstack([o,I[...,3]])
def baixa(I,alt=None,k=None,n=36):
    """reduz para a grade de pixel do jogo; contorno preto preservado"""
    h,w=I.shape[:2]; k=k or h/alt; W,Hh=max(1,round(w/k)),max(1,round(h/k)); a=I[...,3:]/255.; P=np.dstack([I[...,:3]*a,I[...,3]]).astype(np.float32); s=cv2.resize(P,(W,Hh),interpolation=cv2.INTER_AREA); al=s[...,3:]; c=s[...,:3]/np.maximum(1,al)*255; c=np.clip(c*1.45-cv2.GaussianBlur(c,(0,0),.8)*.45,0,255).astype(np.uint8); o=np.dstack([c,((al[...,0]>120)*255).astype(np.uint8)]); o[o[...,3]==0]=0; return pal(o,n)
S={}
def poe(nome,L,k,esc=1,ax=None,ay=None):
    """L: quadros RGBA na grade; âncora: meio dos pés"""
    S[nome]=(L,k,esc,ax,ay)
def quadro(I,cw,ch,dy=0,dx=0):
    o=np.zeros((ch,cw,4),np.uint8); h,w=I.shape[:2]; x=(cw-w)//2+dx; y=ch-h+dy; x0,y0=max(0,x),max(0,y); x1,y1=min(cw,x+w),min(ch,y+h); o[y0:y1,x0:x1]=I[y0-y:y1-y,x0-x:x1-x]; return o
def campo(I,fx,fy):
    h,w=I.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); a=I[...,3:]/255.; P=np.dstack([I[...,:3]*a,I[...,3]]).astype(np.float32); s=cv2.remap(P,(X-fx).astype(np.float32),(Y-fy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); al=s[...,3:]; return np.dstack([np.clip(s[...,:3]/np.maximum(1,al)*255,0,255),al]).astype(np.uint8)
def grade(I): h,w=I.shape[:2]; return np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
def caixa(X,Y,x0,x1,y0,y1,s=30.): sg=lambda v:1/(1+np.exp(-np.clip(v,-40,40))); return sg((X-x0)/s*4)*sg((x1-X)/s*4)*sg((Y-y0)/s*4)*sg((y1-Y)/s*4)
def giraf(X,Y,m,px,py,ang): # campo de giro suave em torno de um ponto
    a=np.deg2rad(ang)*m; dx,dy=X-px,Y-py; return dx-(dx*np.cos(a)+dy*np.sin(a)),dy-(-dx*np.sin(a)+dy*np.cos(a))
def sobra(I,m=70): return cv2.copyMakeBorder(I,m,20,m,m,cv2.BORDER_CONSTANT)
# ---------------- personagens do mapa
def npcs():
    for n in 'henrique rafiux najita rafaela osni bee gabriel evelin'.split():
        I=corta(chave(le(n))); I=sobra(I,30); h,w=I.shape[:2]; X,Y=grade(I); T=8; G=[];P=[]
        for i in range(T):
            t=i*2*np.pi/T; resp=(np.sin(t)*.5+.5); fy=(h-Y)/h*-14*resp; cab=caixa(X,Y,-99,w+99,-99,h*.58,40); fx=np.sin(t)*6*cab*(1-Y/h); fy=fy+np.sin(t+1)*3*cab; F=campo(I,fx,fy); G.append(F)
        poe('npg_'+n,[baixa(F,k=h/126,n=40) for F in G],1.5); poe('np_'+n,[baixa(F,k=h/38,n=30) for F in G[::2]],.5,3)
        # piscada: olhos pretos viram traço (só o maior)
def gelo():
    I=chave(le('gelo'),30,False); I=corta(I); a=I[...,3]>0
    for z,(w,h) in enumerate(((34,34),(46,38),(40,56),(68,60))):
        s=cv2.resize(I,(w*8,h*8),interpolation=cv2.INTER_AREA); L=[]
        for tr in range(3):
            o=baixa(s,k=8,n=18); g=cv2.cvtColor(o[...,:3],cv2.COLOR_BGR2GRAY).astype(float); al=np.where(g>205,235,np.where(g>150,150,118)).astype(np.uint8); m=o[...,3]>0; mi=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8),borderValue=0)>0; al[m&~mi]=255; al[~m]=0
            if tr: # rachando: riscos brancos que crescem
                rg=np.random.RandomState(z*7+3); 
                for q in range(2+tr*2):
                    x,y=w//2+rg.randint(-3,4),h//2+rg.randint(-3,4); vx,vy=rg.choice([-1,1]),rg.choice([-1,1])
                    for _ in range(5+tr*7):
                        if 0<=x<w and 0<=y<h and m[y,x]: o[y,x,:3]=(255,255,245); al[y,x]=255
                        if rg.rand()<.55:x+=vx
                        else:y+=vy
            o[...,3]=al; L.append(o)
        poe('casca_%d'%z,L,1.5)
    # estilhaços
    b=baixa(cv2.resize(I,(320,320),interpolation=cv2.INTER_AREA),k=10,n=12); L=[]
    for q,(x,y) in enumerate(((4,4),(16,6),(8,16),(20,18),(12,22))):
        c=b[y:y+9,x:x+9].copy(); yy,xx=np.mgrid[:9,:9]; m=[(xx+yy<9),(xx>=yy),(abs(xx-4)+abs(yy-4)<5),(xx+yy>7),(yy>xx-1)][q]; c[~m]=0; c[...,3]=np.where(m,235,0); ed=m&~(cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8),borderValue=0)>0); c[ed,:3]=(150,70,20); L.append(c)
    poe('gelo_lasca',L,1.5)
def portas():
    P=corta(chave(le('porta'))); poe('mp_porta',[baixa(P,40,n=30)],.5,3)
    Q=P.copy(); h,w=Q.shape[:2]; y0,y1,x0,x1=int(h*.42),int(h*.965),int(w*.16),int(w*.84); Q[:int(h*.42),int(w*.15):int(w*.85)][Q[:int(h*.42),int(w*.15):int(w*.85),3]>0]=Q[:int(h*.42),int(w*.15):int(w*.85)][Q[:int(h*.42),int(w*.15):int(w*.85),3]>0]
    Q[y0:y1,x0:x1]=(60,24,30,255); Q[y1-int(h*.06):y1,x0:x1]=(40,170,250,255); Q[y0+int(h*.05):y1-int(h*.06),x0+int(w*.05):x1-int(w*.05)]=(90,190,255,255); poe('mp_porta_a',[baixa(Q,40,n=20)],.5,3)
    C=corta(chave(le('caverna'),40)); poe('mp_cav',[baixa(C,46,n=44)],.5,3); D=C.copy(); h,w=D.shape[:2]; yy,xx=np.mgrid[:h,:w]; m=((xx-w*.5)/(w*.265))**2+((yy-h*.58)/(h*.345))**2<1; m&=yy<h*.92
    r=np.hypot((xx-w*.5)/(w*.265),(yy-h*.58)/(h*.345)); an=np.arctan2(yy-h*.58,xx-w*.5)
    L=[]
    for i in range(4):
        E=D.copy(); v=(np.sin(an*3+r*9-i*np.pi/2)+1)/2; c=np.stack([200+55*v,90+150*(v>.6),220*(v<.45)+60],2); c=c*(1-.45*r[...,None]); E[m,:3]=np.clip(c,0,255).astype(np.uint8)[m]; E[m,3]=255; L.append(baixa(E,46,n=40))
    poe('mp_cav_a',L,.5,3)
# ---------------- Senhor TIKTRETA
def peca(I,poly,pivo,ang,fundo=None):
    m=np.zeros(I.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(poly)],255); p=I.copy(); p[m==0]=0; b=I.copy(); b[m>0]=0
    if fundo is not None: f=np.zeros_like(m); cv2.fillPoly(f,[np.int32(fundo[0])],255); s=(f>0)&(b[...,3]==0); b[s]=(*fundo[1],255)
    M=cv2.getRotationMatrix2D(pivo,ang,1.); r=cv2.warpAffine(p,M,(I.shape[1],I.shape[0]),flags=cv2.INTER_LINEAR); a=r[...,3:]/255.; o=b.astype(float); o[...,:3]=o[...,:3]*(1-a)+r[...,:3]*a; o[...,3]=np.maximum(b[...,3],r[...,3]); return o.astype(np.uint8)
def chefe():
    T=8
    def fim(n,F,alt,ref): # todos na mesma escala e âncora; olhando para a direita
        k=ref/alt; L=[baixa(f[:,::-1],k=k,n=48) for f in F]; poe(n,L,1.5)
    # 1: ciborgue de duas cabeças
    I=chave(le('tt1')); I=cv2.copyMakeBorder(I,60,0,150,60,cv2.BORDER_CONSTANT)[:1012]; ox,oy=150,60; X,Y=grade(I); ID=[];AT=[]
    br=[(230+ox,560+oy),(300+ox,440+oy),(385+ox,450+oy),(392+ox,520+oy),(345+ox,610+oy),(320+ox,715+oy),(220+ox,715+oy)]; fd=([(300+ox,450+oy),(400+ox,440+oy),(400+ox,600+oy),(330+ox,720+oy),(260+ox,720+oy)],(40,10,28))
    for i in range(T):
        t=i*2*np.pi/T; c=caixa(X,Y,300+ox,760+ox,-99,350+oy,40); ra=caixa(X,Y,740+ox,1300,260+oy,720+oy,60); gx,gy=giraf(X,Y,ra,760+ox,660+oy,7*np.sin(t)); cp=caixa(X,Y,140+ox,330+ox,740+oy,1200,60)+caixa(X,Y,770+ox,900+ox,740+oy,1200,60)
        ID.append(campo(I,gx+np.sin(t)*5*c+cp*np.sin(t+1)*14,gy-(np.sin(t)*.5+.5)*9*caixa(X,Y,-99,1300,-99,720+oy,60)+np.sin(t+1.2)*5*c))
        an=[8,18,26,-20,-62,-78,-52,-20][i]; K=peca(I,br,(362+ox,488+oy),-an if False else an*1.0,fd); inc=[.02,.05,.07,-.02,-.10,-.13,-.08,-.03][i]; AT.append(campo(K,(960+oy-Y)*inc,np.zeros_like(X)))
    fim('tt1_anda',ID,100,860); fim('tt1_ataca',AT,100,860)
    # 2: tanque-aranha
    I=chave(le('tt2')); I=cv2.copyMakeBorder(I,0,0,60,40,cv2.BORDER_CONSTANT)[200:875]; ox,oy=60,-200; X,Y=grade(I); ID=[];AT=[]
    for i in range(T):
        t=i*2*np.pi/T; fx=np.zeros_like(X); fy=np.zeros_like(X)
        for z,(a,b) in enumerate(((170,300),(300,420),(620,730),(770,920))): m=caixa(X,Y,a+ox,b+ox,690+oy,1200,26); f=np.sin(t+z*np.pi*.9); fy+=-m*np.maximum(0,f)*34; fx+=m*np.cos(t+z*np.pi*.9)*16
        co=caixa(X,Y,340+ox,900+ox,-999,680+oy,50); fy+=co*np.sin(2*t)*5; cb=caixa(X,Y,395+ox,700+ox,-999,450+oy,30); fy+=cb*np.sin(t+1)*7; at=caixa(X,Y,690+ox,820+ox,-999,430+oy,20); fx+=at*np.sin(t)*14*np.clip((430+oy-Y)/200,0,1); ID.append(campo(I,fx,fy))
        cn=caixa(X,Y,-99,450+ox,380+oy,600+oy,30); rec=[0,-10,-22,70,52,34,16,4][i]; g=[0,-4,-8,-10,-6,-3,-1,0][i]; gx,gy=giraf(X,Y,cn,440+ox,520+oy,-g); AT.append(campo(I,gx+cn*rec+co*rec*.25,gy+cb*np.abs(rec)*.12))
    fim('tt2_anda',ID,92,625); fim('tt2_ataca',AT,92,625)
    # 3: alado
    I=chave(le('tt3'),40,False); I[:,:190]=0; I=cv2.copyMakeBorder(I,60,0,0,60,cv2.BORDER_CONSTANT)[60:930]; X,Y=grade(I); ID=[];AT=[]
    for i in range(T):
        t=i*2*np.pi/T; f=np.sin(t); m1=caixa(X,Y,180,385,100,450,26); m2=caixa(X,Y,650,980,100,530,26); a1=np.clip((390-X)/200,0,1); a2=np.clip((X-640)/300,0,1); fy=m1*a1*f*92+m2*a2*f*104+np.sin(t+.6)*8; ch=caixa(X,Y,500,790,690,900,30); cp=caixa(X,Y,640,900,560,730,40); fy+=cp*np.sin(t+2)*22*np.clip((X-620)/250,0,1); fx=ch*np.sin(2*t)*10; ID.append(campo(I,fx,fy))
        gn=caixa(X,Y,180,420,440,600,30); rec=[-6,-14,-20,48,36,24,12,4][i]; ff=[.2,.7,1,-.8,-1,-.5,0,.1][i]; fy2=m1*a1*ff*92+m2*a2*ff*104; AT.append(campo(I,gn*rec+rec*.3,fy2+gn*np.abs(rec)*-.15))
    fim('tt3_anda',ID,112,700); fim('tt3_ataca',AT,112,700)
    # 4: glitch saindo do celular
    I=chave(le('tt4')); I=cv2.copyMakeBorder(I,60,0,60,60,cv2.BORDER_CONSTANT)[:1015]; X,Y=grade(I); ID=[];AT=[]; rg=np.random.RandomState(5)
    def falha(F,n,amp):
        F=F.copy(); 
        for _ in range(n): y=rg.randint(150,760); hh=rg.choice([18,28,44]); d=rg.randint(-amp,amp+1); F[y:y+hh]=np.roll(F[y:y+hh],d,1)
        return F
    for i in range(T):
        t=i*2*np.pi/T; cb=caixa(X,Y,200,960,-99,640,60); F=campo(I,cb*np.sin(t)*10,cb*(np.sin(t+1)*10-6)); ID.append(falha(F,3 if i%4==1 else (1 if i%2 else 0),34))
        b=[0,-14,-22,40,60,50,26,8][i]; bo=caixa(X,Y,440,780,585,700,30); F=campo(I,-cb*b*.9,cb*b*.35+bo*max(0,b)*.9); AT.append(falha(F,[0,1,2,4,3,2,1,0][i],50))
    fim('tt4_anda',ID,116,860); fim('tt4_ataca',AT,116,860)
    # 5: titã de três coroas
    I=chave(le('tt5')); I=cv2.copyMakeBorder(I,120,0,140,140,cv2.BORDER_CONSTANT)[:1062]; ox,oy=140,120; X,Y=grade(I); ID=[];AT=[]
    b1=[(78+ox,870+oy),(180+ox,650+oy),(190+ox,600+oy),(240+ox,455+oy),(370+ox,460+oy),(365+ox,560+oy),(330+ox,720+oy),(200+ox,790+oy),(110+ox,900+oy),(60+ox,900+oy)]
    for i in range(T):
        t=i*2*np.pi/T; fl=caixa(X,Y,100+ox,320+ox,60+oy,550+oy,30)+caixa(X,Y,730+ox,920+ox,60+oy,550+oy,30); c=caixa(X,Y,310+ox,460+ox,100+oy,320+oy,24); c2=caixa(X,Y,590+ox,735+ox,100+oy,320+oy,24); sup=caixa(X,Y,-99,1400,-99,640+oy,60); fx=fl*np.sin(t*2+Y*.03)*13+c*np.sin(t)*10+c2*np.sin(t+2)*10; fy=-(np.sin(t)*.5+.5)*10*sup+fl*np.sin(t+Y*.02)*8+c*np.cos(t)*6; ID.append(campo(I,fx,fy))
        an=[10,24,34,-30,-86,-108,-70,-26][i]; K=peca(I,b1,(318+ox,500+oy),an); inc=[.01,.03,.05,-.02,-.08,-.10,-.06,-.02][i]; AT.append(campo(K,(945+oy-Y)*inc+fl*np.sin(t*2+Y*.03)*13,np.zeros_like(X)))
    fim('tt5_anda',ID,138,830); fim('tt5_ataca',AT,138,830)
# ---------------- robôs
def robos():
    a,b=chave(le('robos')),chave(le('robos2')); 
    def r(n,I,cx,alt,fn):
        x0,x1,y0,y1=cx; p=corta(I[y0:y1,x0:x1]); p=cv2.copyMakeBorder(p,24,0,24,24,cv2.BORDER_CONSTANT); h,w=p.shape[:2]; X,Y=grade(p); L=[baixa(campo(p,*fn(X,Y,w,h,i*np.pi/2,0))[:,::-1],k=(h-24)/alt,n=24) for i in range(4)]; M=[baixa(campo(p,*fn(X,Y,w,h,i*np.pi/2,1))[:,::-1],k=(h-24)/alt,n=24) for i in range(4)]; poe(n+'_anda',L,1.5); poe(n+'_ataca',M,1.5)
    z=lambda X:np.zeros_like(X)
    def pernas(X,Y,w,h,t,at): m=caixa(X,Y,-99,w+99,h*.80,h+99,10); s=np.where(X<w*.5,1.,-1.); return m*np.sin(t)*s*10+(0 if not at else -caixa(X,Y,-99,w*.4,-99,h*.6,20)*abs(np.sin(t))*18),-m*np.maximum(0,np.cos(t)*s)*14+(1-m)*np.sin(2*t)*4
    def helice(X,Y,w,h,t,at): e=[1.,.35,.05,.5][int(round(t/(np.pi/2)))%4]; m=caixa(X,Y,-99,w+99,-99,h*.36,8); cx=np.where(X<w*.5,w*.2,w*.8); return m*(X-cx)*(1-1/(e+.25))*.45,np.sin(t)*5+z(X)+(0 if not at else 4)
    def boia(X,Y,w,h,t,at): return np.sin(t+Y*.02)*(5 if not at else 12),np.sin(t)*7+z(X)
    def quica(X,Y,w,h,t,at): return (X-w/2)*(.06 if not at else .12)*np.sin(t),(Y-h)*(.06 if not at else .12)*-np.sin(t)
    r('cbdrone',a,(40,470,140,345),26,helice); r('cbrato',a,(500,970,170,385),28,pernas); r('cbtv',a,(1080,1390,60,384),40,pernas)
    c=a.copy(); c[:, :1096]=0; r('cbcao',c,(1096,1430,530,784),38,pernas)
    r('cbninja',b,(60,450,290,702),48,pernas); r('cbcaveira',b,(480,720,300,590),34,boia); r('cbtanque',b,(800,1165,290,704),54,pernas); r('cbbomba',b,(1240,1430,465,700),34,quica)
# ---------------- mundo 10
def mundo():
    P=cv2.imread(A+'mundo_8.png',-1)[::3,::3].copy(); M=json.load(open(A+'mundos.json')); m=json.loads(json.dumps(M['8'])); H8,W8=P.shape[:2]; O=np.zeros((420,512,4),np.uint8)
    rampa=[(26,8,18),(44,14,34),(72,24,54),(104,38,80),(140,58,112),(176,92,150),(214,140,196)] # BGR
    def neon(k): # metal amarelo vira chapa roxa com fio de luz
        x,y,w,h=m[k]; q=P[y:y+h,x:x+w].copy(); hs=cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2HSV); verde=(hs[...,0]>32)&(hs[...,0]<85)&(hs[...,1]>90); q[verde&(np.arange(h)[:,None]<6)]=0; g=cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2GRAY); g=np.where(verde,60,g); i=np.clip(g/36,0,6).astype(int); c=np.array(rampa,np.uint8)[i]; q[...,:3]=c; return q
    x=1; y=1; N={}
    def guarda(k,q):
        nonlocal x,y,lin
        h,w=q.shape[:2]
        if x+w+1>512: x=1; y+=lin+1; lin=0
        O[y:y+h,x:x+w]=q; N[k]=[x,y,w,h]; x+=w+1; lin=max(lin,h)
    lin=0; pr=chave(le('props'),40); area={'p6':(80,200,60,436),'p1':(222,418,170,440),'p0':(480,745,90,436),'p2':(760,1090,170,436),'p4':(1105,1460,130,436),'p5':(490,715,530,772),'p3':(780,1085,575,782),'p7':(1130,1452,595,770)}; alt={'p6':112,'p1':84,'p0':118,'p2':78,'p4':112,'p5':66,'p3':44,'p7':44}
    for k in ('p4','p2','p0','p1','p5','p6','p3','p7'): a=area[k]; guarda(k,baixa(corta(pr[a[2]:a[3],a[0]:a[1]]),alt[k],n=26))
    t=le('tile')[4:508,4:512]; t=np.dstack([t,np.full(t.shape[:2],255,np.uint8)]); c=baixa(cv2.resize(t,(960,640),interpolation=cv2.INTER_AREA),k=10,n=16); c[...,3]=255; c[...,:3]=(c[...,:3]*.72).astype(np.uint8); g=c[...,1]>110; c[g,:3]=(150,120,30); c=np.hstack([c,c[:,:1]]); c=np.vstack([c,c[:1]]); guarda('corpo',c)
    for k in ('le','ld'): q=neon(k); q[:,(1 if k=='le' else -2)]=(230,200,40,255); guarda(k,q)
    for k in ('meio','esq','dir','pe','pm','pd','pi'):
        q=neon(k); h,w=q.shape[:2]; s=q[...,3]>0
        for xx in range(w):
            col=np.where(s[:,xx])[0]
            if len(col)==0: continue
            y0=col[0] if k not in('meio','pm') else 6
            if y0<16:
                for d,cc in enumerate(((20,8,14),(255,240,150),(235,215,40),(150,110,20))):
                    if y0-1+d>=0 and y0-1+d<h: q[y0-1+d,xx]=(*cc,255)
        yb=int(np.median([np.where(s[:,xx])[0].max() for xx in range(w) if s[:,xx].any()])); ym=15 if k in('meio','esq','dir') else 17
        for xx in range(w):
            if s[ym,xx] and (xx//7)%3: q[ym,xx,:3]=(220,60,240)
        guarda(k,q)
    for k in ('p0','p1','p2','p3','p4','p5','p6','p7','corpo','le','ld','meio','esq','dir','pe','pm','pd','pi'): assert k in N,k
    M['10']=N; json.dump(M,open(A+'mundos.json','w')); cv2.imwrite(A+'mundo_10.png',cv2.resize(O[:y+lin+2],None,fx=3,fy=3,interpolation=0))
    for z,n in enumerate(('f_cidade','f_rua','f_torre','f_telhado')):
        I=le(n); I=I[:864]; s=cv2.resize(I,(512,288),interpolation=cv2.INTER_AREA); s=cv2.addWeighted(s,1.35,cv2.GaussianBlur(s,(0,0),.9),-.35,0); s=(s*(.80 if n!='f_telhado' else .86)).astype(np.uint8); s=np.hstack([s,s[:,::-1]]); s=cv2.resize(s,(2048,576),interpolation=0); Image.fromarray(s[...,::-1].copy()).save(J+'fundos/10_%s.fundo'%'abcd'[z],'WEBP',quality=88,method=4)
    I=le('mapa'); I=cv2.copyMakeBorder(I,0,0,0,0,cv2.BORDER_REPLICATE); s=cv2.resize(I,(2048,1152),interpolation=cv2.INTER_CUBIC); Image.fromarray(s[...,::-1].copy()).save(J+'fundos/mapa_10.fundo','WEBP',quality=90,method=4)
def recor(n,c0,c1,c2,ganho=1.15,out=None,i=None):
    """tira a peça da folha do jogo e repinta em três tons de neon"""
    sp=json.load(open(A+'sprites.json')); m=sp[n]; g=cv2.imread(A+m['folha']+'.png',-1); L=[]
    for q in m['q']:
        x,y,w,h=map(int,q[:4]); f=g[y:y+h,x:x+w].copy(); l=np.clip(f[...,:3].mean(-1)/255*ganho,0,1)[...,None]; a,b,c=[np.array(z[::-1],float) for z in(c0,c1,c2)]
        f[...,:3]=np.where(l<.5,a+(b-a)*l*2,b+(c-b)*(l-.5)*2).astype(np.uint8); L.append(f)
    return L,m
AL={}
def cidade():
    for n in('tl','tb','tc'): L,m=recor(n+'_9',(18,8,44),(150,30,170),(255,120,235)); AL[n+'_10']=(L,m['k'],[q[4:] for q in m['q']])
    for n,o,c in(('plm_10','plm_9',((14,8,40),(40,60,160),(90,240,255))),('bloco_cyber','bloco_metal',((16,8,44),(110,40,190),(90,245,255))),('cyber_escada','pedra_escada',((10,10,50),(30,140,200),(190,255,255))),('portal_cyber','portal_metal',((16,6,44),(190,30,190),(120,250,255)))): L,m=recor(o,*c); AL[n]=(L,m['k'],[q[4:] for q in m['q']])
    sp=json.load(open(A+'sprites.json'))
def monta():
    sp=json.load(open(A+'sprites.json')); W=2048; O=np.zeros((4096,W,4),np.uint8); x=y=2; lin=0
    g=cv2.imread(A+'heroi.png',-1); q=[3412,578,112,154,57.0,154]; b=g[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]
    itens=[(n,[cv2.resize(f,None,fx=e,fy=e,interpolation=0) for f in L],k,e) for n,(L,k,e,_,_) in S.items()]+[('gelo_escada',[b,b[:,::-1]],.635,1)]
    for n,L,k,e in sorted(itens,key=lambda v:-v[1][0].shape[0]):
        qs=[]
        for f in L:
            h,w=f.shape[:2]
            if x+w+2>W: x=2; y+=lin+2; lin=0
            O[y:y+h,x:x+w]=f; qs.append([x,y,w,h,w/2,h]); x+=w+2; lin=max(lin,h)
        sp[n]=dict(folha='n98',q=qs,k=k)
        if n in('cbrato_anda','cbdrone_anda'): sp['npm_'+n[:-5]]=dict(folha='n98',q=qs,k=k*.42)
    for n,(L,k,an) in AL.items():
        qs=[]
        for f,a in zip(L,an):
            h,w=f.shape[:2]
            if x+w+2>W: x=2; y+=lin+2; lin=0
            O[y:y+h,x:x+w]=f; qs.append([x,y,w,h,*a]); x+=w+2; lin=max(lin,h)
        sp[n]=dict(folha='n98',q=qs,k=k)
    cv2.imwrite(A+'n98.png',O[:y+lin+2]); json.dump(sp,open(A+'sprites.json','w'),ensure_ascii=False); print('folha',y+lin+2)
if __name__=='__main__':
    npcs(); gelo(); portas(); chefe(); robos(); mundo(); cidade(); monta()
    O=cv2.imread(A+'n98.png',-1); m=O[...,3:]/255.; cv2.imwrite('/tmp/n98.jpg',(O[...,:3]*m+105*(1-m)).astype(np.uint8)); O=cv2.imread(A+'mundo_10.png',-1); m=O[...,3:]/255.; cv2.imwrite('/tmp/m10.jpg',(O[...,:3]*m+105*(1-m)).astype(np.uint8))

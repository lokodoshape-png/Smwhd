"""Pecas novas da 0.9.1 (sem creditos, fora a bola de fogo do SpriteCook): arte/novos.png (3x) e registro em arte/sprites.json"""
import sys; sys.path.insert(0,"/home/claude/rw/tools")
import cv2,json,numpy as np,math
from PIL import Image,ImageSequence
J='/home/claude/rw/jogo/'; m=json.load(open(J+'arte/sprites.json')); rng=np.random.default_rng(7); FO={}
def folha(g): FO.setdefault(g,cv2.imread(J+f'arte/{g}.png',-1)); return FO[g]
def pega(n,i): # sprite na grade original de pixels
    v=m[n]; a=v['q'][i%len(v['q'])]; g=2 if v['folha'] in ('heroi','inimigos','chefes') else 3; s=folha(v['folha'])[int(a[1]):int(a[1]+a[3]),int(a[0]):int(a[0]+a[2])][g//2::g,g//2::g].copy(); return s,(a[4]/g,a[5]/g),v['k']*g
P=[] # nome,[(img,px,py)],escala por pixel
def cor(h,a=255): return (int(h[4:6],16),int(h[2:4],16),int(h[:2],16),a)
def txt(l,pal):
    h=len(l);w=max(map(len,l)); I=np.zeros((h,w,4),np.uint8)
    for y,r in enumerate(l):
        for x,c in enumerate(r):
            if c in pal: I[y,x]=pal[c]
    return I
def reduz(I,w,h,nit=.5,corte=120):
    q=I.astype(np.float32); a=q[...,3:]/255; q=np.dstack([q[...,:3]*a,q[...,3]]); s=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA); al=s[...,3:]; c=s[...,:3]/np.maximum(1,al)*255; c=np.clip(c*(1+nit)-cv2.GaussianBlur(c,(0,0),.9)*nit,0,255); return np.dstack([c,(al>corte)*255.]).astype(np.uint8)
# ---- bola de fogo
F=[]
for f in ImageSequence.Iterator(Image.open('/home/claude/rw/tools/sc/fogo_v.webp')):
    I=np.array(f.convert('RGBA'))[...,[2,1,0,3]]; s=reduz(I,32,32,.3,110); F.append((s,19,16+9))
# bola giratoria desenhada quadro a quadro: tres linguas de chama enroladas num nucleo quente; cada quadro tem a propria forma
def _campo(D,f,nb,sem,rai=False):
    y,x=(np.mgrid[0:D*6,0:D*6]+.5)/6-D/2; r=np.hypot(x,y); a=np.arctan2(y,x); fi=f/nb*math.tau; v=np.zeros_like(r); rg=np.random.default_rng(sem+f)
    s=((a-fi-r*(.20 if not rai else .05))*3/math.tau)%1; lin=np.where(s<.78,(s/.78)**1.5,(1-s)/.22); rab=[rg.uniform(.75,1.25) for _ in range(3)]; q=(((a-fi-r*.20)*3/math.tau)%3).astype(int); amp=np.choose(q,rab)
    R=6.0+5.2*lin*amp+(.0 if not rai else 2.2*np.sign(np.sin(a*9+f*2.1))*rg.uniform(.4,1)); onda=.35*np.sin(a*5+fi*3+r)+.25*np.sin(a*7-fi*2)
    v=np.clip((R+onda-r)/6.4,0,1.2); g=v>0; v=v+np.where(g,.26*np.clip(1-np.hypot(x+1.2,y+1.4)/4.2,0,1),0); return cv2.resize(v,(D,D),interpolation=cv2.INTER_AREA)
def _pinta(v,cs,lim=(.07,.24,.46,.70,.92)):
    I=np.zeros((*v.shape,4),np.uint8)
    for c,l in zip(cs,lim): I[v>l]=cor(c)
    return I
CHA={'fogo':('9c1a12','e2400f','ff8a1c','ffd23c','fffbe0'),'bola_gelo':('1c4a9c','2f8fe0','6fd0ff','c4f2ff','ffffff'),'bola_raio':('8a5a10','e0a010','ffd83a','fff39a','ffffff')}
for n_,cs_ in CHA.items():
    P.append((n_,[(_pinta(_campo(24,f,24,31,n_=='bola_raio'),cs_),12,12) for f in range(8)],1.5)) # 8 quadros = 120 graus; as 3 linguas fecham o ciclo
    o=[]
    for f in range(7): # rastro: chama que encolhe, sobe e rasga
        D=16; y,x=(np.mgrid[0:D*6,0:D*6]+.5)/6-D/2; u=f/6; R=5.4*(1-u)**.8+.4; yy=y+2.5*u; v=(R-np.hypot(x+.9*np.sin(y*.9+f*1.7)*(.3+u),yy*(.95-.25*u)))/4.6; v-=.30*u*(np.sin(x*1.9+f*2)*np.sin(y*1.7-f)>.25); o.append((_pinta(cv2.resize(np.clip(v,0,1),(D,D),interpolation=cv2.INTER_AREA),cs_,(.07,.24,.50,.80,1.1)),8,8))
    P.append((n_+'_r',o,1.5)); o=[]
    for f in range(8): # estouro: abre rapido, vira anel e se parte em fagulhas
        D=44; y,x=(np.mgrid[0:D*6,0:D*6]+.5)/6-D/2; r=np.hypot(x,y); a=np.arctan2(y,x); u=(f+1)/8; Rx=20*(1-(1-u)**2.6); dentro=max(0,(u-.25)/.75)**.9*Rx*1.02; pet=1+.20*np.sin(a*7+f*.5)+.12*np.sin(a*11-f)
        v=np.minimum((Rx*pet-r)/5.5,(r-dentro*pet)/4.0+(1 if f<2 else 0))*(1.15-.55*u); 
        if f>4: v-=.55*(np.sin(a*7+f)>.1+.25*(7-f))
        o.append((_pinta(cv2.resize(np.clip(v,0,1.2),(D,D),interpolation=cv2.INTER_AREA),cs_),22,22))
    P.append((n_+'_x',o,1.5))
# ---- fumacinha: bolinhas que crescem, sobem e se desfazem em pedacos
PAL=[cor('ffffff'),cor('e6e9f2'),cor('bcc3d6'),cor('8d95b0')]
def puf(W,H,bolas,n=8):
    o=[]
    for k in range(n):
        u=k/(n-1); Z=np.full((H,W),-1.); Y,X=np.mgrid[0:H,0:W]+.5; I=np.zeros((H,W,4),np.uint8)
        for (x0,y0,vx,vy,r0,r1,at) in bolas:
            v=min(1,max(0,u*1.15-at)); 
            if v<=0 and at>0: continue
            e=1-(1-v)**2; x=x0+vx*e; y=y0+vy*e; r=r0+(r1-r0)*min(1,e*1.6); r*=1-max(0,v-.55)*1.7
            if r<.8: continue
            d=np.hypot(X-x,Y-y); lu=(X-x)*.45+(Y-y)*.9; g=d<r; bur=v>.45; b2=np.hypot(X-(x+r*.45),Y-(y+r*.35))<r*(v-.45)*1.7 if bur else np.zeros_like(g); g&=~b2
            c=np.where(lu>r*.55,2,np.where(lu>r*.05,1,0)); c=np.where(d>r-1.1,np.maximum(c,np.where(lu>0,3,1)),c)
            for q in range(4): I[g&(c==q)]=PAL[q]
        o.append((I,W/2,H-2))
    return o
P.append(('puf',puf(26,20,[(13,16,-7,-3,2.5,4.5,0),(13,16,7,-3,2.5,4.5,0),(13,15,-1,-7,3,5,0),(12,16,2,-1,3,4,.08)]),1.5))
P.append(('puf2',puf(54,26,[(27,17,-19,1,3.5,6,0),(27,17,19,1,3.5,6,0),(27,17,-10,3,4,6.5,0),(27,17,10,3,4,6.5,0),(27,16,0,4,5,7,0),(27,16,-15,-6,2,3.6,.1),(27,16,15,-6,2,3.6,.1)]),1.5))
# ---- videogame visto por tras: a tela fica virada para o Ricky
o=[]
for k in range(8):
    I=np.zeros((17,34,4),np.uint8); K=cor('17131f'); C1,C2,C3,C4=cor('f2f3fa'),cor('d3d6e6'),cor('a6abc6'),cor('7c81a2')
    I[1:15,3:31]=K; I[2:14,2:32]=K; I[3:13,1:33]=K; I[2:14,3:31]=C2; I[3:13,2:32]=C2; I[2:4,4:30]=C1; I[12:14,3:31]=C3; I[13,5:29]=C4
    I[0:2,5:11]=K; I[0:2,23:29]=K; I[1,6:10]=cor('e8433c'); I[1,24:28]=cor('3c7ae8')
    for x in (12,14,16,18,20): I[11,x:x+1]=C4
    e=txt(["...1...","...1...","1112111",".12221.",".11211.",".1...1."],{'1':cor('f0b32c'),'2':cor('ffe27a')}); a=e[...,3]>0; I[4:10,14:21][a]=e[a]
    br=[cor('8fe0ff'),cor('9fb4ff'),cor('e2a0ff'),cor('a4f2a0')][k%4]; I[0,12:22]=br; I[1,11:23]=br # luz da tela escapando por cima
    y=1 if k in (2,3,6) else 0
    for x0,s in ((0,1),(27,-1)): # dedos por cima da carcaca
        M=txt([".KKKK..","KaaaaK.","KaaabK.","KaaaKK.","KbaabK.","KKbbK..",".KKK..."],{'K':K,'a':cor('f3b27c'),'b':cor('d98a55')}); M=M[:,::s]; a=M[...,3]>0; yy=8+(y if s>0 else 1-y); I[yy:yy+7,x0:x0+7][a]=M[a]
    o.append((I,17,17))
P.append(('portatil',o,1.5))
# ---- Ricky Capa de costas (feito do proprio quadro parado) e o pano girando
S,(px,py),ek=pega('capa_parado',0); H,W=S.shape[:2]; B=S[:,::-1].copy(); op=B[...,3]>100
hs=cv2.cvtColor(B[...,:3],cv2.COLOR_BGR2HSV); Y,X=np.mgrid[0:H,0:W]; cab=(Y<34)
cx=np.nonzero(op[:30].any(0))[0]; xm=(cx.min()+cx.max())/2; R=[cor('5e0f16')[:3],cor('8c1a1e')[:3],cor('b9252a')[:3],cor('e2382f')[:3],cor('f5695a')[:3]]
lim=op&cab; f=((X-xm)/18.)+((Y-14)/22.); T=np.select([f<-.75,f<-.1,f<.45,f<.85],[4,3,2,1],0); dd=cv2.distanceTransform(op.astype(np.uint8),cv2.DIST_L2,3); K=np.array([24,16,26])
for q in range(5): B[lim&(T==q)&(dd>1.2),:3]=R[q]
B[lim&(dd<=1.2),:3]=K
g=lim&(np.abs(X-xm+2-np.sin(Y/9.)*3)<1.1)&(Y<30)&(dd>2); B[g,:3]=R[1]; g=lim&(((X-xm+8)/4.)**2+((Y-9)/3.)**2<1); B[g,:3]=R[4]; B[lim&(((X-xm+9)/1.6)**2+((Y-8)/1.3)**2<1),:3]=(235,235,255)
# capa cobrindo as costas
cp=np.zeros((H,W),bool)
for y in range(30,58):
    l=9+(y-30)*.42+1.3*math.sin(y*.5); cp[y,int(xm-l):int(xm+l)]=True
cp[57]=cp[57]&((X[57]//4)%2==0); dc=cv2.distanceTransform(cv2.copyMakeBorder(cp.astype(np.uint8),1,1,1,1,0),cv2.DIST_L2,3)[1:-1,1:-1]; fo=np.sin((X-xm)*(.62-(Y-30)*.007)); T=np.select([fo<-.6,fo<0,fo<.55],[1,2,3],4); T=np.where(Y>50,np.maximum(0,T-1),T)
for q in range(5): B[cp&(T==q)]=(*R[q],255)
B[cp&(dc<=1)]=(*K,255); B[31:33,int(xm-9):int(xm+9)]=(*R[4],255)
P.append(('capa_tras',[(B,W-px,py)],ek))
def cola(A,B,x,y):
    x,y=int(round(x)),int(round(y)); h,w=B.shape[:2]; y0=max(0,y); x0=max(0,x); y1=min(A.shape[0],y+h); x1=min(A.shape[1],x+w); b=B[y0-y:y1-y,x0-x:x1-x]; a=b[...,3]>100; A[y0:y1,x0:x1][a]=b[a]
def estica(S,f): w=max(8,round(S.shape[1]*f)); return cv2.resize(S,(w,S.shape[0]),interpolation=cv2.INTER_NEAREST) if f!=1 else S
# ---- voo de super-heroi: desenho do SpriteCook, pano ondulando em 8 quadros (a onda corre do pescoco para a ponta)
V=cv2.imread('/home/claude/rw/tools/sc/voo_capa.png',-1); ys,xs=np.nonzero(V[...,3]>100); V=V[ys.min():ys.max()+1,xs.min():xs.max()+1]; hV,wV=V.shape[:2]; b_,g_,r_=[V[...,i].astype(int) for i in range(3)]
y,x=np.mgrid[0:hV,0:wV]; op_=V[...,3]>100; verm=op_&(r_>g_*1.75)&(r_>b_*1.75)&(r_>60); per=np.zeros_like(op_); per[:,:57]=True
pano=cv2.dilate((verm&per&(y<34)).astype(np.uint8),np.ones((3,3),np.uint8))>0; pano&=op_&per&(y<35)&~((b_>g_+14)&(b_>60)); corpo_=V.copy(); corpo_[pano]=0
o=[]
for k in range(8):
    Z=np.zeros((hV+12,wV+4,4),np.uint8); fa=k*math.tau/8; bob=1 if k in(2,3,4,5) else 0
    for tx in range(wV+4):
        q=max(0,1-(tx-2)/57.); cx=tx-2-round(1.5*q*math.sin(fa+1)); 
        if not 0<=cx<58: continue
        dy=round(4.2*q*math.sin(cx*.15+fa)+1.3*q*math.sin(cx*.31+fa*2))
        for yy in np.nonzero(pano[:,cx])[0]: Z[6+yy+dy+bob,tx]=V[yy,cx]
    B2=np.zeros_like(Z); B2[6+bob:6+bob+hV,2:2+wV]=corpo_; a=B2[...,3]>100
    F2=(cv2.morphologyEx((Z[...,3]>0).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0)&(Z[...,3]==0); Z[F2]=(*R[1],255); Z[a]=B2[a]
    bo=(Z[...,3]>0)&(cv2.erode((Z[...,3]>0).astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))==0)&~a; Z[bo]=(*K,255)
    o.append((Z,62,hV+6+12))
P.append(('capa_voa',o,ek)); VO=[z[0] for z in o]
def dobra(A): # scale2x: aumenta sem borrar, para girar e voltar a grade com contorno inteiro
    p=np.pad(A,((1,1),(1,1),(0,0))); P_=p[1:-1,1:-1]; a,b,c,d=p[:-2,1:-1],p[1:-1,2:],p[1:-1,:-2],p[2:,1:-1]; ig=lambda x,y:(x==y).all(2)
    O=np.repeat(np.repeat(A,2,0),2,1); f=lambda c1,v,k:np.where(c1[...,None],v,k)
    O[::2,::2]=f(ig(c,a)&~ig(c,d)&~ig(a,b),a,P_); O[::2,1::2]=f(ig(a,b)&~ig(a,c)&~ig(b,d),b,P_); O[1::2,::2]=f(ig(d,c)&~ig(d,b)&~ig(c,a),c,P_); O[1::2,1::2]=f(ig(b,d)&~ig(b,a)&~ig(d,c),d,P_); return O
def gira(S,cx,cy,g,ex,ey,lado=150): # g graus para cima; ex estica no sentido do corpo
    G=dobra(dobra(S)); M=cv2.getRotationMatrix2D((0,0),g,1)[:,:2]@np.diag([ex,ey]); Mt=np.zeros((2,3)); Mt[:,:2]=M; Mt[:,2]=np.array([lado*2,lado*2])-M@np.array([cx*4,cy*4]); R_=cv2.warpAffine(G,Mt,(lado*4,lado*4),flags=cv2.INTER_NEAREST); return R_[2::4,2::4]
o=[]
for k,(g,ex,ey) in enumerate([(24,.86,1.10),(62,1.12,.92),(82,1.14,.90),(86,1.08,.95),(82,1.02,1),(66,1,1),(42,1,1),(18,1,1)]):
    Z=gira(VO[(k*3)%8],62,VO[0].shape[0]*.55,g,ex,ey); o.append((Z,75,75+30))
P.append(('capa_impulso',o,ek))
# ---- giro da capa: um pano so, preso no pescoco; ele estica para o lado e passa por tras e pela frente enquanto o Ricky vira
PN=np.zeros((40,58,4),np.uint8); PN[4:4+35][pano[:35,:58]]=V[:35,:58][pano[:35,:58]]; yn=int(np.nonzero(PN[:,50:57,3].any(1))[0].mean()) # altura da gola
fr_,(fx_,fy_),_=pega('capa_parado',0); H1,W1=fr_.shape[:2]; yy,xx=np.mgrid[0:H1,0:W1]; bb,gg,rr=[fr_[...,z].astype(int) for z in range(3)]
velha=(fr_[...,3]>0)&(yy>27)&(xx<fx_-6)&(rr>gg*1.7)&(rr>bb*1.7); velha=cv2.dilate(velha.astype(np.uint8),np.ones((3,3),np.uint8))>0; velha&=(yy>27)&(xx<fx_-8)&~((gg>95)|((bb>gg+10)&(bb>45)))&(yy<54); frente_=fr_.copy(); frente_[velha]=0
nl,la,st,_c=cv2.connectedComponentsWithStats((frente_[...,3]>0).astype(np.uint8),connectivity=4); mai=1+int(np.argmax(st[1:,4])); frente_[la!=mai]=0; e_=max(0,int(fx_-22)); frente_=frente_[:,e_:]; cxf=(fx_-e_)/frente_.shape[1]
bB,gB,rB=[B[...,z].astype(int) for z in range(3)]; yB,xB=np.mgrid[0:H,0:W]; costa=B.copy(); f_=(rB>gB*1.6)&(rB>bB*1.6)&~cp&(yB>27)&(yB<58)&(xB>xm)&(gB<95); f_=cv2.dilate(f_.astype(np.uint8),np.ones((3,3),np.uint8))>0; costa[f_&~cp&(yB>30)&(yB<58)&(xB>xm+4)]=0; nl,la,st,_c=cv2.connectedComponentsWithStats((costa[...,3]>0).astype(np.uint8),connectivity=8); costa[la!=1+int(np.argmax(st[1:,4]))]=0; cxc=(W-px)/W
def pano_(fase,comp,alto): # comp = quanto do pano se ve de lado; alto = quanto a ponta sobe
    Z=np.zeros((60,60,4),np.uint8)
    for tx in range(58):
        q=1-tx/57.; dy=round(3.2*q*math.sin(tx*.17+fase)-alto*q*q)
        for z in np.nonzero(PN[:,tx,3])[0]: Z[10+z+dy,tx]=PN[z,tx]
    w=max(10,round(58*comp)); Z=cv2.resize(Z[:,:58],(w,60),interpolation=cv2.INTER_NEAREST); m_=(Z[...,3]>0).astype(np.uint8); bo=(m_>0)&(cv2.erode(cv2.copyMakeBorder(m_,1,1,1,1,0),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))[1:-1,1:-1]==0); Z[bo]=(*K,255); return Z
o=[] # [corpo, largura, espelha, sobe, lado do pano (-1 esquerda), comprimento, ponta sobe, na frente]
for k,(q,f,esp,b,ld,comp,al,fre) in enumerate([('f',1,0,0,-1,1,3,0),('f',.86,0,1,-1,.62,6,0),('f',.86,1,2,1,.72,6,0),('f',1,1,1,1,1,4,0),('t',.84,1,0,1,.80,2,1),('t',1,1,1,1,.34,-2,1),('t',.84,0,2,-1,.80,2,1),('f',.80,0,1,-1,1,5,0)]):
    Z=np.zeros((92,140,4),np.uint8); base=90; S1=frente_ if q=='f' else costa; c=estica(S1,f); ax=cxf if q=='f' else cxc
    if esp: c=c[:,::-1]; ax=1-ax
    pn=pano_(k*math.tau/8*2,comp,al); ny=base-H1+36-b; nx=70+(-3 if ld<0 else 3); 
    if ld>0: pn=pn[:,::-1]
    pos=(nx-pn.shape[1]+3 if ld<0 else nx-3,ny-10-yn)
    if not fre: cola(Z,pn,*pos)
    cola(Z,c,70-c.shape[1]*ax,base-c.shape[0]-b)
    if fre: cola(Z,pn,*pos)
    o.append((Z,70,base))
P.append(('capa_giro',o,ek))
# ---- nado prendendo a respiracao: 4 poses do SpriteCook, com deslize longo e balanco
N=cv2.imread('/home/claude/rw/tools/sc/nado.png',-1); po_=[]
for (x0,y0,w_,h_,hx) in [(17,26,96,43,60),(142,27,88,47,180),(27,114,70,53,59),(135,115,81,52,181)]: po_.append((N[y0:y0+h_,x0:x0+w_].copy(),hx-x0,hx))
o=[]
for z,b in ((0,0),(0,1),(0,1),(1,0),(2,-1),(2,-1),(3,0),(3,1)):
    c,ax,_h=po_[z]; c[c[...,3]<=100]=0; c[c[...,3]>0,3]=255; o.append((c,ax,58-b))
P.append(('ricky_nada',o,ek))
# ---- sequencia de socos e videogame: poses inteiras do SpriteCook (so duas maos)
def poses(arq,cx,k_):
    I=cv2.imread('/home/claude/rw/tools/sc/'+arq,-1); I[I[...,3]<=100]=0; I[I[...,3]>0,3]=255; n_,lb,st,_c=cv2.connectedComponentsWithStats((I[...,3]>0).astype(np.uint8),connectivity=8); r=[]
    for z in [z for z in range(1,n_) if st[z][4]>600]:
        x0,y0,w_,h_=st[z][:4]; c=I[y0:y0+h_,x0:x0+w_].copy(); c[lb[y0:y0+h_,x0:x0+w_]!=z]=0; r.append((c,x0,y0))
    r.sort(key=lambda t:(t[2]+t[0].shape[0]>I.shape[0]*.6,t[1])); return [(c,cx[i],c.shape[0]) for i,(c,_x,_y) in enumerate(r)]
import pecas91 as PC
P+=[('ricky_socos',PC.SOCOS,PC.K_SOCO),('ricky_gancho',PC.GANCHO,PC.K_GAN),('ricky_pendura',PC.PENDURA,PC.K_PEND),('ricky_joga',PC.JOGA,PC.K_JOGA)]
miudo_t=lambda n,ls:P.append((n,[(txt(l,{'a':cor('ffffff'),'b':cor('d8d8d8'),'k':cor('5e5e5e' if n=='tufo' else 'a4a4ac')}),len(l[0])/2,len(l)) for l in ls],1.5))
miudo_t('tufo',[["....a......","..a.ab..a..","a.ab.b.ab.a",".abbabkab.b",".kbkbbkbkb.","..kkbkkkk.."],["......a...",".a...ab.a.",".ab.abb.ab","..bkbbkab.",".kbbkbkbk."],["..a....","a.ab.a.",".bab.ab",".kbkkb."]])
miudo_t('monte',[["....aaa....","..aaaabbb..",".aabbbabbbk","kbbbkbbbkkk"],["...aa.....",".aaabbb...","aabbbkbaab","kbkkbbbkkk"],["..aa...",".aabbk.","kbbkbkk"]])
# ---- particulas desenhadas: brilho, folha, confete e bolha (em cinza claro, a cor vem do jogo)
PA={'a':cor('ffffff'),'b':cor('d2d2d2'),'c':cor('9a9a9a'),'k':cor('4a4450')}; miudo=lambda n,ls:P.append((n,[(txt(l,PA),len(l[0])/2,len(l)/2) for l in ls],1.5))
miudo('brilho',[["...k...","..kak..",".kbabk.","kaaaaak",".kbabk.","..kak..","...k..."],["....k....","...kak...","...kak...",".kkbabkk.","kaaaaaaak",".kkbabkk.","...kak...","...kak...","....k...."],["...k...","..kak..",".kbabk.","kaaaaak",".kbabk.","..kak..","...k..."],["..k..",".kak.","kaaak",".kak.","..k.."],["..a..",".aba.","..a.."],["a"]])
miudo('folha',[["....kkk","..kkaak",".kaabbk","kaabbk.","kbbkk..","kkk...."],[".kkkkk.","kaaaabk","kbbbbck",".kkkkk."],["kkk....","kaakk..","kabbak.",".kbbbak","..kkbck","....kkk"],["..kk.",".kabk",".kabk","kabk.","kabk.",".kk.."],["kkkkkk","kabbck","kkkkkk"],[".kk..","kabk.","kabk.",".kabk",".kabk","..kk."]])
miudo('confete',[[".kk....","kabkk..",".kabbk.","..kkbak","....kk."],["kkk..","kabk.",".kabk",".kabk","..kkk"],["..kk.",".kabk","kabk.","kabk.",".kk.."],["....kk.","..kkabk",".kabbk.","kabkk..",".kk...."],["kkkkkkk","kabbabk","kkkkkkk"]])
miudo('bolha_m',[[".bb.","ba.b","b..b",".bb."],[".bbb.","ba..b","b...b","b...b",".bbb."],["bb","bb"],["a.b","...","b.a"]])
# ---- tatu enrolado: os gomos do casco correm e a luz fica parada (cada quadro e redesenhado, nao girado)
D=38; o=[]; C=[cor(c)[:3] for c in ('0d3f45','14706e','1fa694','3be0be','a8ffe6')]; y,x=np.mgrid[0:D,0:D]+.5; dx=x-D/2; dy=y-D/2; r=np.hypot(dx,dy); an=np.arctan2(dy,dx)
for k in range(8):
    I=np.zeros((D,D,4),np.uint8); g=r<D/2-.6; gm=((an/math.tau*7+r*.035-k/8)%1); s=1.5-np.abs(gm-.42)*3.4+(-(dx+dy*1.4)/D)*2.4; T=np.select([s<-.4,s<.4,s<1.25,s<2.],[0,1,2,3],4)
    for q in range(5): I[g&(T==q)]=(*C[q],255)
    I[g&((gm<.08)|(r>D/2-2.0))]=cor('15121c'); I[r<6.8]=cor('15121c'); I[r<5.8]=cor('7a5242'); I[(r<5.8)&(dx+dy<0)]=cor('b98468')
    a=k/8*math.tau/7*0+k*math.tau/8; ex,ey=int(D/2+math.cos(a)*2.6),int(D/2+math.sin(a)*2.6); I[ey:ey+2,ex:ex+2]=cor('15121c')
    if k%4<2: I[8:11,13]=(255,255,255,255); I[9,12:15]=(255,255,255,255)
    o.append((I,D/2,D))
P.append(('tatu_bola',o,m['tatu_anda']['k']*2))
# ---- ourico enrolado: bola de espinhos. Os espinhos giram, a luz fica parada em cima, e a pata com o focinho aparece uma vez por volta
_B=cv2.imread('/home/claude/rw/tools/sc/bola_ourico.png',-1); _B[_B[...,3]<=100]=0; _B[_B[...,3]>0,3]=255
def ourico_bola(k,N=24,D=40):
    h,w_=_B.shape[:2]; E=8; g=_B.astype(np.float32); g[...,:3]*=g[...,3:]/255; mm=cv2.moments((_B[...,3]>0).astype(np.uint8),True); cx,cy=mm['m10']/mm['m00'],mm['m01']/mm['m00']; R=max(np.hypot(x-cx,y-cy) for y,x in np.argwhere(_B[...,3]>0)[::7]); e=(D/2-.5)/R*4
    M=cv2.getRotationMatrix2D((cx,cy),-k*360/N,e); M[0,2]+=D*2-cx; M[1,2]+=D*2-cy; G=cv2.warpAffine(g,M,(D*4,D*4),flags=cv2.INTER_AREA if e<1 else cv2.INTER_LINEAR); G=cv2.resize(G,(D,D),interpolation=cv2.INTER_AREA); al=G[...,3]/255; op=al>.45; C=np.zeros((D,D,4),np.uint8); c=G[...,:3]/np.maximum(al,.01)[...,None]
    y,x=np.mgrid[0:D,0:D]+.5; luz=1.12-.62*np.clip((y-D*.34+(x-D/2)*.25)/D,0,1)**1.1; luz=np.round(luz*9)/9; c=np.clip(c*luz[...,None],0,255); C[...,:3]=c; C[...,3]=op*255
    bd=op&(cv2.erode(op.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8),borderValue=0)==0); C[bd,:3]=(C[bd,:3]*.35+np.array(cor('2a0c14')[:3])*.65).astype(np.uint8)
    q=np.asarray(Image.fromarray(C[...,2::-1]).quantize(22,dither=0).convert('RGB'))[...,::-1]; C[op,:3]=q[op]; C[~op]=0; return (C,D/2,D-1.5)
P.append(('ourico_bola',[ourico_bola(k) for k in range(24)],1.5))
# ---- mapa: estrela, plaquinha e seta
E0=["....KKK....","....KaK....","...KKaKK...","KKKKabbKKKK","KaaaabbbbcK","KKabbbbbcKK",".KKbbbbcKK.",".KabbbbccK.",".KabcKbccK.","KKbcKKKccKK","KKKK...KKKK"]
P.append(('estrela_m',[(txt(E0,{'K':cor('3a1c10'),'a':cor('fff2a0'),'b':cor('ffcb3a'),'c':cor('d9861c')}),5.5,5.5),(txt(E0,{'K':cor('2a2030',235),'a':cor('5d5468',235),'b':cor('484054',235),'c':cor('3a3346',235)}),5.5,5.5)],1.5))
P.append(('passo',[(txt(l,{'k':cor('2c170e'),'a':cor(a1),'b':cor(b1),'c':cor(c1)}),5,3.5) for a1,b1,c1 in (('fff6c4','ffcf45','d98a1c'),('ffffff','e9dfca','b3a58a')) for l in (["..kkkkkk..",".kaaaabbk.","kaabbbbbbk","kabbbbbbck",".kbbbbcck.","..kkkkkk.."],["..kkkk..",".kabbbk.","kabbbbck",".kbbcck.","..kkkk.."])],1.5))
def placa(b,c1,c2,c3):
    w,h=28,13; I=np.zeros((h,w,4),np.uint8); I[1:h-1]=cor(b); I[:,1:w-1]=cor(b); I[1:h-1,1:w-1]=cor(c2); I[1,2:w-2]=cor(c1); I[h-2,1:w-1]=cor(c3); I[2:h-2,1]=cor(c1); I[2:h-2,w-2]=cor(c3)
    for x in (3,w-4): I[3,x]=cor(b); I[h-4,x]=cor(b)
    I[5,7:12]=cor(c3); I[8,17:22]=cor(c3); return I
# ---- icones pequenos: o desenho grande reduzido para a grade do jogo, com poucas cores e contorno escuro
def miudinho(n,alt=17):
    x=m[n]; F=FO.setdefault(x['folha'],cv2.imread(J+f"arte/{x['folha']}.png",-1)); q=x['q'][0]; h=F[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])].astype(np.float32); al=h[...,3:]/255; e=alt/max(h.shape[:2]); w_,h_=max(5,round(h.shape[1]*e)),max(5,round(h.shape[0]*e))
    a=cv2.resize(al[...,0],(w_,h_),interpolation=cv2.INTER_AREA); c=cv2.resize(h[...,:3]*al,(w_,h_),interpolation=cv2.INTER_AREA)/np.maximum(a,.02)[...,None]; op=a>.42
    hsv=cv2.cvtColor(np.clip(c,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]=np.clip(hsv[...,1]*1.18,0,255); hsv[...,2]=np.clip((hsv[...,2]-90)*1.28+104,0,255); c=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
    c=np.asarray(Image.fromarray(c[...,::-1]).quantize(9,dither=0).convert('RGB'))[...,::-1]; Z=np.zeros((h_+2,w_+2,4),np.uint8); g=np.zeros((h_+2,w_+2),np.uint8); g[1:-1,1:-1]=op; b=cv2.dilate(g,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))&(1-g); Z[b>0]=cor('1c100c'); I=Z[1:-1,1:-1]; I[op]=np.concatenate([c[op],np.full((op.sum(),1),255,np.uint8)],1); return (Z,Z.shape[1]/2,Z.shape[0]/2)
IC=[k for k in m if k.startswith(('st_','ui_')) and m[k]['folha']!='novos']
for k in IC: P.append(('mi_'+k,[miudinho('ui_ajustes' if k=='st_engrenagem' else k)],1.5))
import mortes91 as MT
P+=MT.P
P=[z for z in P if z[0] not in ('mt_pow','mt_chama','mt_gelo','mt_raio','mt_vento','mt_corte','mt_bolha','mt_cogu')]
import importlib.util as iu
TM={1:('2c170e','d99a5a','a9683a','74411f'),2:('2a180c','ffe6ae','c4935a','8a5c2c'),3:('0f2036','ffffff','2f78aa','1f5480'),4:('10140f','8fae62','4d5a3c','2c3626'),5:('140908','ffa04a','4a322c','2a1815'),6:('1c3050','ffffff','3a78ac','b48a3c'),7:('0c2430','d8fff6','2fa79e','1a6f78'),8:('14151a','f0c08a','6a7280','3e4450'),9:('0c0608','ff8a7a','5a1c28','2a0c14')}
for t_,c_ in TM.items(): P.append((f'plm_{t_}',[(placa(*c_),14,6.5)],1.5))
P.append(('placa_m',[(placa('2c170e','d99a5a','a9683a','74411f'),14,6.5),(placa('1e1a28','7d7a90','5c5970','433f56'),14,6.5)],1.5))
def seta(tri,pal):
    I=np.zeros((15,15,4),np.uint8); g=np.zeros((15,15),np.uint8); cv2.fillPoly(g,[np.array(tri)],1); K=cv2.dilate(g,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8)); I[K>0]=cor('2c170e'); y,x=np.mgrid[0:15,0:15]; I[g>0]=cor(pal[1]); s=(x+y*1.6); lo=np.median(s[g>0]); I[(g>0)&(s<lo-3)]=cor(pal[0]); I[(g>0)&(s>lo+4)]=cor(pal[2]); return I
for n,pal in (('seta_o',('fff2a0','ffcb3a','d9861c')),('seta_b',('ffffff','dfe6f5','9aa6c4'))): P.append((n,[(seta([(3,2),(11,7),(3,12)],pal),7,7),(seta([(4,3),(11,3),(11,10)],pal),7,7)],1.5)) # direita e diagonal para cima
# ---- moradores e predios do mapa, com a luz, a paleta e o mato de cada mundo
MP=json.load(open(J+'fases/mapas.json')); FA=[["cogumelo","abelha"],["escorpiao","areia"],["pinguim","lobo"],["aranha","olho"],["brasa","caranguejo"],["raio","corvo"],["slime","morcristal"],["patrulha","drone"],["cavaleiro","corvo"]]
VOA={"abelha","morcego","lanterna","corvo","peixe","olho","morcristal","drone","raio","areia"}; E=.92; ESC=[1,.94,.96,.86,.88,1,.90,.92,.84]
def integra(S,w,cen,voa=False,mato=True,cresce=0):
    """S na grade 1,5; cen = pedaco do mapa (BGR) onde ele fica"""
    h,W0=S.shape[:2]; pad=7; O=np.zeros((h+6,W0+2*pad,4),np.uint8); op=S[...,3]>100; L=cv2.cvtColor(S[...,:3],cv2.COLOR_BGR2LAB).astype(np.float32); C=cv2.cvtColor(cen,cv2.COLOR_BGR2LAB).astype(np.float32).reshape(-1,3); mc=C.mean(0); mo=L[op].mean(0)
    L[...,1:]+= (mc[1:]-128)*.30; L[...,1:]=128+(L[...,1:]-128)*.90; L[...,0]=np.clip(L[...,0]*ESC[w],0,255); y,x=np.mgrid[0:h,0:W0]; L[...,0]*=1.06-.20*(y/h) # luz de cima
    esc=C[C[:,0]<=np.percentile(C[:,0],8)].mean(0); bd=op&(cv2.erode(op.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8),borderValue=0)==0); pr=bd&(L[...,0]<95); L[pr]=L[pr]*.25+np.array([max(esc[0],26),esc[1],esc[2]])*.75; L[bd&~pr,0]*=.80
    T=cv2.cvtColor(np.clip(L,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR); T=np.asarray(Image.fromarray(T[...,::-1]).quantize(28,dither=0).convert('RGB'))[...,::-1]
    sy=h-2; yy,xx=np.mgrid[0:h+6,0:W0+2*pad]; bw=np.nonzero(op[int(h*.8):].any(0))[0]; c0=(bw.min()+bw.max())/2+pad+1.5; rw=(bw.max()-bw.min())/2+3.5
    if not voa: d=((xx-c0)/rw)**2+((yy-sy)/3.2)**2; O[d<1]=(18,14,20,112); O[(d>=1)&(d<1.45)&((xx+yy)%2==0)]=(18,14,20,90)
    a=np.zeros(O.shape[:2],bool); a[:h,pad:pad+W0]=op; O[a,:3]=T[op]; O[a,3]=255
    if mato and not voa: # o mato do proprio mapa cobre a ponta dos pes
        cs=cen.reshape(-1,3); lu=cs@np.array([.1,.6,.3]); cs=cs[(lu>np.percentile(lu,35))&(lu<np.percentile(lu,85))]; r=np.random.default_rng(w*31+h)
        for x in range(int(c0-rw)-1,int(c0+rw)+1):
            if r.random()<.62:
                k=int(r.integers(1,4)); c=cs[r.integers(len(cs))]
                for q in range(k): yq=sy+1-q; O[yq,min(max(x,0),O.shape[1]-1)]=(*np.clip(c*(1.12 if q==k-1 else .86),0,255).astype(int),255)
    return O,c0-1.5
for w in range(9):
    mp=cv2.imdecode(np.fromfile(J+f'fundos/mapa_{w+1}.fundo',np.uint8),1); nos=MP[str(w)]['nos']; fx=mp.shape[1]/1672
    def cena(n,dx,dy,r=46): x,y=nos[str(n)][0]*fx+dx/E*fx,nos[str(n)][1]*fx+dy/E*fx; x0=int(np.clip(x-r,0,mp.shape[1]-2*r)); y0=int(np.clip(y-r,0,mp.shape[0]-2*r)); return mp[y0:y0+2*r,x0:x0+2*r]
    for i,k in enumerate((3,6,9)):
        fa=FA[w][i%2]; L=[]; nq=len(m[fa+'_anda']['q'])
        for j in range(8):
            S,(px,py),e=pega(fa+'_anda',j*nq//8 if nq>=8 else j); z=e*.60/1.5; S2=reduz(S,max(4,round(S.shape[1]*z)),max(4,round(S.shape[0]*z)),.45,78); O,c0=integra(S2,w,cena(k,54,16),fa in VOA); L.append((O,px*z+7,S2.shape[0]-1))
        P.append((f'mv{w}_{i}',L,1.5))
    for n,tp in ((3,'caverna'),(5,'forte'),(7,'casa'),(9,'ar')):
        S,(px,py),e=pega('mapa_'+tp,0); z=25/S.shape[0]; S2=reduz(S,round(S.shape[1]*z),25,.5); O,c0=integra(S2,w,cena(n,0,0),tp=='ar',False); P.append((f'mi{w}_{tp}',[(O,S2.shape[1]/2+7,24)],1.5))
for n in ('azul','verm','verde','roxo','cinza','chefe','chefe_c'): # discos das fases e o Ricky na mesma grade do mapa
    I=cv2.imread(J+f'arte/ui/no_{n}.png',-1); z=.72*E/1.5; S2=reduz(I,round(I.shape[1]*z),round(I.shape[0]*z),.5,110); P.append(('nm_'+n,[(S2,S2.shape[1]/2,S2.shape[0]/2)],1.5))
for f in ('ricky','cabeludo','capa','gelo','eletrico','blindado','ninja','submarino','mineiro','mini','gigante'):
    for a in ('parado','anda'):
        if f'{f}_{a}' not in m: continue
        L=[]
        for j in range(len(m[f'{f}_{a}']['q'])): S,(px,py),e=pega(f'{f}_{a}',j); z=.46*2/1.5; S2=reduz(S,max(4,round(S.shape[1]*z)),max(4,round(S.shape[0]*z)),.5,105); L.append((S2,px*z,py*z))
        P.append((f'rm_{f}_{a}',L,1.5))
# ---- desenhos entalhados nas plaquinhas (o jogador nota alguns: direcao, perigo, moeda, segredo...)
PC={'k':cor('4a2a16'),'d':cor('6d4122'),'r':cor('c23a2e'),'w':cor('fff1d8'),'y':cor('ffc93a'),'o':cor('d98a1c'),'g':cor('5a9e32'),'b':cor('3c78c8'),'p':cor('e07a98')}
P.append(('placa_ic',[(txt(l,PC),len(l[0])/2,len(l)/2) for l in (
 [".......k...",".......kk..","kkkkkkkkkk.","kkkkkkkkkkk","kkkkkkkkkk.",".......kk..",".......k..."],
 ["...rrrr...","..rwrrwr..",".rrrrwrrr.",".kkkkkkkk.","...wkwk...","...wwww...","....kk...."],
 ["..kkkk..",".kyyyyk.","kyyrryyk","kyrrrryk","kyyrryyk",".koooyk.","..kkkk.."],
 ["....k....","...kyk...","kkkkykkkk",".kyyyyyk.","..kyyyk..",".kyykyyk.",".kk...kk."],
 [".kk...kk.","kwwk.kwwk",".kwwwwwk.","..kwkwk..",".kwwwwwk.","kwwk.kwwk",".kk...kk."],
 ["kkkkkkk","...kkk.","..kkk..",".kkk...","kkkkkkk"],
 [".rr..rr.","rwrrrrrr","rrrrrrrr",".rrrrrr.","..rrrr..","...rr..."],
 ["..kkkk..",".kk..kk.",".....kk.","....kk..","...kk...","........","...kk..."])],1.5))
# ---- orbe do portal (cinza claro; a cor vem do mundo): o brilho gira por dentro e a luz de fora fica parada
o=[]
for k in range(8):
    D=19; I=np.zeros((D,D,4),np.uint8); y,x=np.mgrid[0:D,0:D]+.5; dx=x-D/2; dy=y-D/2; r=np.hypot(dx,dy); g=r<D/2-.4; an=np.arctan2(dy,dx)+r*.42-k/8*math.tau
    s=np.sin(an*2)*.9+(-(dx+dy)/D)*1.7+.25; T=np.select([s<-.9,s<-.1,s<.7],[0,1,2],3); C4=[(92,92,92),(150,150,150),(208,208,208),(246,246,246)]
    for q in range(4): I[g&(T==q)]=(*C4[q],255)
    I[g&(r>D/2-1.6)]=cor('3a3442'); I[4:7,5]=(255,255,255,255); I[4,5:8]=(255,255,255,255); I[13,13]=(230,230,230,255); o.append((I,D/2,D/2))
P.append(('orbe',o,1.5))
# ---- Ricky surpreso, das poses da abertura, no tamanho do jogo
A_=cv2.imdecode(np.fromfile('/home/claude/rw/velho/borrado/ab_susto.fundo',np.uint8),-1); o=[]; zz=67/372.
for k in (0,1,2,3,4,5,4,3):
    c=A_[k//6*422:k//6*422+422,k%6*275:k%6*275+275]; S2=reduz(c,round(275*zz),round(422*zz),.75,120); ys=np.nonzero(S2[...,3].any(1))[0]; o.append((S2,S2.shape[1]/2,ys.max()+1))
P.append(('ricky_susto',o,ek))
P.append(('exclama',[(txt(l,{'k':cor('2a1a30'),'w':cor('ffffff'),'g':cor('d6dbea'),'r':cor('e8433c')}),8,h_) for l,h_ in ((["................","................","......kkkk......",".....kwrrwk.....",".....kwrrwk.....",".....kwwwgk.....",".....kwrrgk.....","......kkkk......",".......k........"],9),(["....kkkkkkkk....","...kwwwwwwwwk...","..kwwwwrrwwwwk..","..kwwwwrrwwwwk..","..kwwwwrrwwwgk..","..kwwwwrrwwwgk..","..kwwwwwwwwwgk..","..kwwwwrrwwggk..","...kwwwwwwggk...","....kkkwkkkk....","......kwk.......",".......k........"],12))],1.5))
# ---- barra do golpe especial: moldura, gomos e raio
w_,h_=72,14; I=np.zeros((h_,w_,4),np.uint8); I[1:-1]=cor('1b0f1e'); I[:,1:-1]=cor('1b0f1e'); I[1:-1,1:-1]=cor('d99a35'); I[1,2:-2]=cor('ffe39a'); I[2:-2,1]=cor('ffe39a'); I[-2,2:-2]=cor('8a5220'); I[2:-2,-2]=cor('8a5220'); I[2:-2,2:-2]=cor('1b0f1e'); I[3:-3,3:-3]=cor('2c201a')
P.append(('esp_m',[(I,0,0)],1.5))
seg=lambda a,b,c,d:txt(["aaaaa","bbbbb","bbbbb","bbbbb","ccccc","ddddd","ddddd","ddddd"],{'a':cor(a),'b':cor(b),'c':cor(c),'d':cor(d)})
P.append(('esp_s',[(z,0,0) for z in (seg('c8ecff','6ab8e8','3f86c0','2a5f92'),seg('ffffff','fff2a0','ffcb3a','e89a22'),seg('ffffff','ffffff','fff6cf','ffe39a'),seg('ff9a7a','ff5a3c','d8342a','96201e'))],1.5))
P.append(('esp_r',[(txt(l,{'k':cor('1b0f1e'),'a':cor(c1),'b':cor(c2)}),6.5,7) for c1,c2 in (('c8ecff','4f96cf'),('fff6a8','ffc52a'),('ffffff','ffe98a')) for l in (["......kkkkk..",".....kaaabk..","....kaaabk...","....kaabk....","...kaaabkkk..","...kaaaaabk..","..kkkaabbk...","....kaabk....","....kabk.....","...kabk......","...kbk.......","...kk........"],)],1.5))
# ---- folha
W=1364; x=y=h=0; A=np.zeros((4000,W,4),np.uint8)
for n,L,e in P:
    q=[]
    for I,px,py in L:
        hh,ww=I.shape[:2]
        if x+ww+2>W: x=0; y+=h+2; h=0
        A[y+1:y+1+hh,x+1:x+1+ww]=I; q.append([(x+1)*3,(y+1)*3,ww*3,hh*3,round(float(px)*3,2),round(float(py)*3,2)]); x+=ww+2; h=max(h,hh)
    m[n]={'folha':'novos','k':round(e/3,5),'q':q}
A=A[:y+h+2]; A=cv2.resize(A,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST); cv2.imwrite(J+'arte/novos.png',A); json.dump(m,open(J+'arte/sprites.json','w'),separators=(',',':')); print(A.shape,len(P))
# prova
def pr(n,z=5,l=8): return [cv2.resize((lambda s:(s[...,:3]*(s[...,3:]/255.)+np.array([96,150,110])*(1-s[...,3:]/255.)).astype(np.uint8))(A[q[1]:q[1]+q[3],q[0]:q[0]+q[2]][1::3,1::3]),None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST) for q in m[n]['q'][:l]]
R=[]
for l in (*[['mi_'+k for k in IC[z:z+30]] for z in range(0,len(IC),30)],['mt_cristal','mt_pedra','mt_cinza','mt_engre','mt_tecla'],['fogo','fogo_r'],['fogo_x'],['bola_gelo','bola_gelo_r'],['bola_gelo_x'],['bola_raio','bola_raio_r'],['bola_raio_x'],['puf'],['puf2'],['portatil'],['capa_tras','estrela_m','placa_m','seta_o','seta_b'],['tatu_bola'],['ourico_bola'],['capa_voa'],['capa_impulso'],['capa_giro'],['ricky_nada'],['ricky_socos','ricky_gancho'],['ricky_pendura'],['ricky_joga','tufo','monte'],*[[f'mv{w}_{i}' for i in range(3)]+[f'mi{w}_{t}' for t in ('caverna','forte','casa','ar')] for w in range(9)]):
    z=5; r=[]
    for n in l: r+=pr(n,z,8 if len(l)==1 else 2)
    H=max(i.shape[0] for i in r); r=np.hstack([cv2.copyMakeBorder(i,0,H-i.shape[0],0,4,0) for i in r])[:,:1900]; R.append(cv2.copyMakeBorder(r,0,4,0,1900-r.shape[1],0))
cv2.imwrite('/tmp/n1.png',np.vstack(R[:10])); cv2.imwrite('/tmp/n2.png',np.vstack(R[10:]))

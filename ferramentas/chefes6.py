"""Chefes refeitos: rosto nitido da prancha do Rafael (tamanho natural) + corpo desenhado e articulado na mesma grade de pixels."""
import cv2,numpy as np,math
from bustos import CX,A
CR=cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)); ESC=(20,12,18)
CAB=dict(
 trollzito=[(24,4),(30,2),(45,2),(58,2),(66,5),(70,11),(71,17),(75,21),(78,27),(78,33),(76,40),(76,46),(70,51),(38,51),(34,46),(31,41),(28,40),(20,38),(15,34),(13,28),(14,22),(19,18),(20,12)],
 moneycoach=[(22,3),(30,1),(60,1),(74,1),(79,6),(82,13),(88,19),(90,25),(88,32),(84,37),(76,42),(40,42),(33,35),(28,33),(22,30),(14,27),(11,22),(12,15),(17,10)],
 climatico=[(30,3),(45,3),(60,3),(80,3),(86,10),(90,17),(93,24),(90,27),(86,29),(85,34),(80,37),(60,37),(53,33),(48,28),(38,27),(28,30),(20,34),(13,32),(10,29),(15,26),(11,21),(20,16),(17,11),(25,8)],
 teorico=[(30,3),(50,2),(68,2),(74,8),(78,16),(80,24),(80,33),(78,38),(40,38),(30,32),(23,26),(20,19),(23,10)],
 ragegamer=[(20,4),(30,2),(72,2),(75,8),(79,14),(79,21),(74,25),(70,28),(69,35),(66,37),(36,37),(32,30),(28,26),(20,26),(14,22),(13,15),(16,9),(20,7)],
 guruzinha=[(18,3),(36,2),(66,2),(73,7),(76,14),(75,22),(76,29),(73,34),(66,36),(48,36),(42,33),(36,30),(28,33),(23,33),(20,27),(12,31),(10,24),(6,23),(6,13),(14,8)],
 haterzinho=[(28,3),(44,2),(66,2),(71,7),(75,15),(75,24),(70,27),(64,28),(62,40),(36,40),(28,34),(21,29),(17,22),(18,13),(22,8)],
 botnet=[(20,4),(35,3),(75,3),(82,8),(84,14),(84,30),(80,37),(74,40),(24,40),(16,35),(9,31),(8,20),(11,14),(17,13),(17,8)])
PUNHO=dict(trollzito=[(80,36),(86,33),(93,34),(99,40),(101,46),(100,52),(83,52),(79,44)],ragegamer=[(71,28),(78,23),(86,23),(92,29),(95,36),(94,39),(71,39)])
NOTE=[(66,26),(94,26),(91,41),(62,41)]
def corta(n,P,halo=True):
    x0,y0,x1,y1,_=CX[n]; I=A[y0-3:y1+2,x0:x1]; m=np.zeros(I.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(P,np.int32)],1); m=m>0
    if halo:
        for _ in range(3): b=m&~(cv2.erode(np.pad(m,1).astype(np.uint8),CR)[1:-1,1:-1]>0); m&=~(b&(I.min(2)>(118 if n!='climatico' else 236)))
    # fundo colorido que sobrou na beira
    q=cv2.cvtColor(I,cv2.COLOR_BGR2HSV).astype(int); 
    if n in('trollzito','moneycoach','ragegamer','guruzinha'):
        for _ in range(2): b=m&~(cv2.erode(np.pad(m,1).astype(np.uint8),CR)[1:-1,1:-1]>0); m&=~(b&(q[...,0]>128)&(q[...,0]<174)&(q[...,1]>90)&(q[...,2]>95))
    n_,l,s,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4); m=l==(1+np.argmax(s[1:,4])); f=np.dstack([I,(m*255).astype(np.uint8)]); y,x=np.where(m); f=f[y.min():y.max()+1,x.min():x.max()+1]; f[f[...,3]==0]=0
    return borda(f)
def borda(f,c=ESC): f=cv2.copyMakeBorder(f,1,1,1,1,cv2.BORDER_CONSTANT); g=cv2.dilate(f[...,3],CR); k=(g>0)&(f[...,3]==0); f[k]=tuple(c)+(255,); return f
H,W=136,150; CXO=72; CHAO=132
YY,XX=np.mgrid[:H,:W].astype(np.float32)
def pol(P): m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.array(P,float)*8).astype(np.int32)],255,cv2.LINE_8,3); return m>0
def bola(x,y,a,b,g=0): m=np.zeros((H,W),np.uint8); cv2.ellipse(m,(int(round(x)),int(round(y))),(int(round(a)),int(round(b))),g,0,360,255,-1); return m>0
def barra(p,q,e): m=np.zeros((H,W),np.uint8); cv2.line(m,tuple(int(round(v)) for v in p),tuple(int(round(v)) for v in q),255,int(e)); return m>0
def tinta(o,m,P,br=0.,tr=None):
    """pinta em faixas de luz (alto-esquerda clara) e contorna"""
    if not m.any(): return
    y,x=np.where(m); u=(XX-x.min())/max(1,np.ptp(x)); v=(YY-y.min())/max(1,np.ptp(y)); L=(len(P)-.55)-(u*.9+v*1.5)*(len(P)-1)/2.25+br; b=cv2.dilate(m.astype(np.uint8),CR)>0; o[b&~m]=ESC+(255,); i=np.clip(np.round(L),0,len(P)-1).astype(int)
    for k,c in enumerate(P): o[m&(i==k)]=tuple(c)+(255,)
def pal(h,s=1.,v=1.): 
    c=np.array(h[::-1],float); r=[]
    for k in(.42,.66,.88,1.,1.22): q=c*k*v; q=q+(np.array([40,10,0])*(1-k) if k<1 else (255-q)*.28*(k-1)/.22); r.append(tuple(int(np.clip(t,0,255)) for t in q))
    return r
PELE=pal((236,164,104)); CFG=dict(
 trollzito=dict(roupa=pal((206,30,40)),calca=pal((92,30,44)),pe=pal((236,176,44)),pele=PELE,larg=17,capa=pal((176,18,36))),
 moneycoach=dict(roupa=pal((244,184,40)),calca=pal((40,34,54)),pe=pal((250,204,70)),pele=PELE,larg=21),
 climatico=dict(roupa=pal((44,116,220)),calca=pal((36,62,132)),pe=pal((116,78,52)),pele=PELE,larg=18,longa=True),
 teorico=dict(roupa=pal((94,58,168)),calca=pal((58,36,108)),pe=pal((44,36,58)),pele=PELE,larg=17,longa=True),
 ragegamer=dict(roupa=pal((222,34,38)),calca=pal((44,96,196)),pe=pal((230,230,240)),pele=PELE,larg=18),
 guruzinha=dict(roupa=pal((250,150,34)),calca=pal((120,44,132)),pe=pal((206,140,72)),pele=pal((206,118,62)),larg=16,longa=True),
 haterzinho=dict(roupa=pal((112,72,190)),calca=pal((48,84,170)),pe=pal((226,226,238)),pele=PELE,larg=16),
 botnet=dict(roupa=pal((150,152,182)),calca=pal((84,86,120)),pe=pal((198,200,220)),pele=pal((168,172,204)),larg=17,robo=True))
def cola(o,f,cx,yb,g=0):
    if g: n=int(math.hypot(*f.shape[:2]))+2; t=np.zeros((n,n,4),np.uint8); a,b=(n-f.shape[0])//2,(n-f.shape[1])//2; t[a:a+f.shape[0],b:b+f.shape[1]]=f; f=cv2.warpAffine(t,cv2.getRotationMatrix2D((n/2,n/2),g,1),(n,n),flags=cv2.INTER_NEAREST); yb+=a
    h,w=f.shape[:2]; x,y=int(round(cx-w/2)),int(round(yb-h)); a,b,c,d=max(0,y),min(H,y+h),max(0,x),min(W,x+w); q=f[a-y:b-y,c-x:d-x]; m=q[...,3]>0; o[a:b,c:d][m]=q[m]
OU=pal((250,196,50))
TOPO=dict(moneycoach=((236,150,80),7),climatico=((250,226,184),8),teorico=((106,62,176),6),ragegamer=((214,28,34),8),guruzinha=((92,52,40),8),haterzinho=((112,64,186),6),trollzito=((206,26,34),4))
_CB={}
def cabeca(n):
    """a prancha corta o alto da cabeca; aqui ela ganha o resto do volume"""
    if n in _CB: return _CB[n]
    f=corta(n,CAB[n],n!='botnet')
    if n in TOPO:
        cor,alt=TOPO[n]; P=9; f=cv2.copyMakeBorder(f,P,0,0,0,cv2.BORDER_CONSTANT); h,w=f.shape[:2]; X=np.where(f[P+3,:,3]>0)[0]; a,b=X.min()+1,X.max()-1; cx,rx=(a+b)/2,(b-a)/2; yy,xx=np.mgrid[:h,:w]; m=(((xx-cx)/rx)**2+((yy-(P+3))/(alt+.5))**2<1)&(yy<P+3)
        if n=='guruzinha': m|=np.isin((xx//5)%3,(0,1))&(((xx-cx)/rx)**2+((yy-(P+3))/(alt+2.5))**2<1)&(yy<P+3)
        if n=='climatico': m|=((xx//4)%2==0)&(((xx-cx)/rx)**2+((yy-(P+3))/(alt+1.8))**2<1)&(yy<P+3)
        p=pal(cor); u=(xx-cx)/rx; v=(yy-(P+3-alt))/alt; L=np.clip(np.round(3.7-np.abs(u+.25)*2.2-v*.8+np.sin(xx*(.9 if n in('guruzinha','climatico') else .22))*.45),0,4).astype(int); g=np.zeros_like(f)
        for k in range(5): g[m&(L==k)]=p[k]+(255,)
        bd=(cv2.dilate(m.astype(np.uint8),CR)>0)&~m&(f[...,3]==0); g[bd]=ESC+(255,); mk=g[...,3]>0; topo=f.copy(); f[mk]=g[mk]; keep=(topo[...,3]>0)&(yy>=P+3); f[keep]=topo[keep]
        if n=='ragegamer': # faixa com as pontas ao vento
            for a_,b_ in(((4,P+6),(0,P-2)),((6,P+8),(-1,P+5))): pass
        y=np.where(f[...,3].any(1))[0]; f=f[y[0]:]
    _CB[n]=f; return f
def quadro(n,pose,k=0):
    c=CFG[n]; o=np.zeros((H,W,4),np.uint8); L=c['larg']; anda=pose=='anda'; at=pose=='ataca'; mo=pose=='morto'; fz=k*math.pi/2; bal=[0,2,0,2][k%4] if anda else 0
    s=math.sin(fz) if anda else 0.; x=CXO; q=CHAO-20-bal; q=CHAO-7 if mo else q; tp=q-24; lean=5 if at else (-3 if mo else 0)
    # capa
    if 'capa' in c: b=4*math.sin(fz+1); tinta(o,pol([(x-L+3,tp+3),(x-L-10-b,q+2),(x-L-13-b*1.5,CHAO-3 if not mo else CHAO),(x-2,CHAO-4 if not mo else CHAO)]),c['capa'])
    # braço de trás
    def braco(sx,sy,ex,ey,frente):
        cx_,cy_=(sx+ex)/2+(-4 if ex<=sx+6 else 0),(sy+ey)/2+4; tinta(o,barra((sx,sy),(cx_,cy_),11)|bola(sx,sy,6,6),c['roupa'],0 if frente else -1); tinta(o,barra((cx_,cy_),(ex,ey),9),c['pele'] if not c.get('longa') else c['roupa'],0 if frente else -1); tinta(o,bola(ex,ey,7,6),c['pele'],.4 if frente else -.6)
        if frente or at: [o.__setitem__((slice(int(ey-1),int(ey+3)),int(ex+2+j*0)),ESC+(255,)) for j in(0,)]
    if at: braco(x+L-4+lean,tp+7,x+L+15,tp+(2 if k==0 else 6),False)
    elif mo: braco(x+L-3,tp+8,x+L+10,CHAO-6,False)
    else: braco(x+L-3,tp+7,x+L+4+s*5,tp+20-abs(s)*2,False)
    # pernas
    for i,d in((1,1),(0,-1)):
        px=x+d*8; pd=0 if i==0 else -.9
        if mo: tinta(o,barra((px,q-1),(px+16,CHAO-5),10),c['calca'],pd); tinta(o,bola(px+20,CHAO-6,5,7),c['pe'],pd); continue
        dx=s*d*7; up=max(0,-math.cos(fz)*d)*4 if anda else 0; dx+=(d*4 if at else 0); tinta(o,barra((px,q-3),(px+dx,CHAO-6-up),11),c['calca'],pd); tinta(o,(bola(px+dx+3,CHAO-3-up,8,4)|pol([(px+dx-5,CHAO-6-up),(px+dx+5,CHAO-7-up),(px+dx+5,CHAO-up),(px+dx-5,CHAO-up)]))&(YY<=CHAO-up),c['pe'],pd+.5)
    # tronco
    if c.get('longa'): t=pol([(x-L+3+lean,tp+2),(x+L-3+lean,tp+2),(x+L+1,q+4),(x+L+3,q+(9 if not mo else 4)),(x-L-3,q+(9 if not mo else 4)),(x-L-1,q+4)])
    else: t=bola(x+lean*.5,(tp+q)/2+2,L+1,15)|pol([(x-L+3+lean,tp+2),(x+L-3+lean,tp+2),(x+L,q),(x-L,q)])
    tinta(o,t,c['roupa'],.2)
    if n=='trollzito': tinta(o,pol([(x-L+1,q-3),(x+L-1,q-3),(x+L-1,q+1),(x-L+1,q+1)]),OU); tinta(o,bola(x,q-1,3,3),pal((60,190,230)))
    if n=='moneycoach': 
        tinta(o,pol([(x-6+lean,tp+3),(x+9+lean,tp+3),(x+7,q),(x-3,q)]),pal((236,164,104)),.2); [o.__setitem__((int(tp+8+abs(j)*-.7+4),int(x+2+j)),OU[3+(j%2)]+(255,)) for j in range(-8,9)]; tinta(o,bola(x+2,tp+15,4,4),OU,1); o[int(tp+13):int(tp+18),x+2]=OU[1]+(255,)
        for a,b in((-15,9),(-12,18),(15,10),(13,19),(-17,16)): m=bola(x+a,tp+b,2,2); m&=t; o[m]=pal((214,92,30))[2]+(255,)
    if n=='climatico': tinta(o,pol([(x+lean-1,tp+4),(x+lean+3,tp+4),(x+4,q+8),(x,q+8)]),pal((222,236,250))); 
    if n=='teorico': m=pol([(x+lean,tp+4),(x+lean+1.5,tp+4),(x+2,q+8),(x,q+8)]); o[m]=pal((94,58,168))[0]+(255,); tinta(o,bola(x+9,tp+15,3,3),pal((240,240,250))); o[int(tp+15),x+9]=(40,40,200,255)
    if n=='ragegamer': tinta(o,pol([(x-6+lean*.5,tp+8),(x+8+lean*.5,tp+8),(x+1+lean*.5,tp+19)]),pal((255,196,60))); 
    if n=='guruzinha': 
        for j in range(-9,10,3): tinta(o,bola(x+lean+j,tp+9-abs(j)*.7+4,2,2),pal([(90,220,190),(250,220,90),(240,90,160)][(j//3)%3]),.5)
    if n=='botnet': tinta(o,bola(x+2,tp+12,7,7),pal((60,56,84))); tinta(o,bola(x+2,tp+12,4+k%2,4+k%2),pal((255,80,40)),1); [o.__setitem__((slice(q-4,q-1),slice(x-12+j*7,x-9+j*7)),pal((60,56,84))[1]+(255,)) for j in range(4)]
    if n=='haterzinho': tinta(o,pol([(x-9,q-8),(x+9,q-8),(x+11,q-1),(x-11,q-1)]),c['roupa'],-1)
    # cabeça
    f=cabeca(n); hb=tp+(9 if n!='botnet' else 6)+(0 if not mo else 3); hx=x+4+lean*1.6+(1 if anda and k%2 else 0)
    if n=='guruzinha': # aro de luz
        a=bola(hx,hb-20,33,33)&~bola(hx,hb-20,28,28); tinta(o,a,pal((255,238,170)),1.4)
    if n=='trollzito': 
        cr=hb-f.shape[0]; X=hx-3; tinta(o,pol([(X-17,cr+6),(X-20,cr-9),(X-11,cr-2),(X-6,cr-12),(X,cr-3),(X+7,cr-12),(X+11,cr-2),(X+19,cr-8),(X+17,cr+6)]),OU,.4); [tinta(o,bola(X+a,cr+2,2,2),pal(p),.6) for a,p in((-9,(80,200,240)),(1,(240,60,80)),(11,(90,220,120)))]
    cola(o,f,hx,hb,-14 if mo else (0 if not at else -5))
    # braço da frente e objeto
    if at: hx2,hy2=x+L+(17 if k==0 else 21),tp+(-4 if k==0 else 10)
    elif mo: hx2,hy2=x-L-6,CHAO-6
    else: hx2,hy2=x-L-2-s*6,tp+21-abs(s)*2
    if n=='climatico' and not mo: tinta(o,barra((hx2,CHAO-2 if not at else hy2+16),(hx2+(0 if not at else 6),hy2-26),3),pal((150,96,52))); tinta(o,pol([(hx2+(6 if at else 0)-6,hy2-28),(hx2+(6 if at else 0),hy2-40),(hx2+(6 if at else 0)+6,hy2-28),(hx2+(6 if at else 0),hy2-20)]),pal((120,220,255)),.7)
    if n in PUNHO and at: braco(x-L+4+lean,tp+8,hx2-4,hy2,True); cola(o,corta(n,PUNHO[n]),hx2+4,hy2+9)
    else: braco(x-L+3+lean,tp+8,hx2,hy2,True)
    if n=='trollzito': tinta(o,barra((hx2+2,hy2+3),(hx2+7,hy2-6),4),pal((60,60,76))); tinta(o,bola(hx2+9,hy2-10,5,5),pal((190,194,210)),.4)
    if n=='moneycoach' and not mo: tinta(o,pol([(hx2-2,hy2-12),(hx2+14,hy2-15),(hx2+16,hy2-6),(hx2,hy2-3)]),pal((80,200,96)),.4); tinta(o,bola(hx2+7,hy2-9,2,2),pal((222,250,200)))
    if n=='ragegamer': 
        tinta(o,bola(hx2+2,hy2-1,8,5),pal((66,64,92)),.3); o[int(hy2-1),int(hx2+5)]=(60,60,240,255); o[int(hy2-2),int(hx2+7)]=(80,220,80,255)
    if n=='guruzinha' and not mo: tinta(o,pol([(hx2-3,hy2-17),(hx2+7,hy2-17),(hx2+7,hy2+1),(hx2-3,hy2+1)]),pal((60,56,84))); o[pol([(hx2-1,hy2-15),(hx2+5,hy2-15),(hx2+5,hy2-3),(hx2-1,hy2-3)])]=(230,150,255,255)
    if n=='haterzinho' and not mo: cola(o,corta(n,NOTE,False),x+L+(2 if not at else 14),tp+(19 if not at else 13))
    if n=='teorico' and not mo: ox,oy=hx2+(10 if at else -5),hy2-15+2*math.sin(fz); tinta(o,bola(ox,oy,7,6),pal((236,232,246)),.6); tinta(o,bola(ox+2,oy,3,4),pal((150,60,220)),.6); o[bola(ox+2,oy,1,2)]=ESC+(255,)
    if n=='botnet': X=hx-8; yy=hb-f.shape[0]; tinta(o,barra((X,yy),(X-2,yy-9),2),pal((120,122,150))); tinta(o,bola(X-2,yy-11,3+(k%2),3+(k%2)),pal((255,70,50)),1.2)
    if mo: 
        for j,(a,b) in enumerate(((-22,-46),(2,-54),(26,-44))): tinta(o,pol([(hx+a+(4 if i%2==0 else 2)*math.sin(i*math.pi/5)*1.3,hb+b-(4 if i%2==0 else 2)*math.cos(i*math.pi/5)*1.3) for i in range(10)]),OU,.8)
    y,x_=np.where(o[...,3]>0); return o[y.min():y.max()+1,x_.min():x_.max()+1]
R0=cv2.imread('/home/claude/pack3/Ricky_World_Pacote_Unico_Chefes_Arenas_Audio/01_REFERENCIAS_VISUAIS/atlas_chefes_streamers.png')
RP=[(66,27),(72,22),(75,17),(84,14),(88,17),(92,12),(98,16),(104,18),(108,7),(112,7),(118,18),(122,15),(126,17),(126,26),(133,30),(138,38),(140,48),(142,57),(150,62),(159,60),(165,63),(169,69),(168,75),(163,82),(166,91),(171,98),(176,94),(181,87),(188,82),(199,77),(202,80),(194,88),(193,92),(204,95),(208,98),(205,101),(190,103),(186,103),(183,110),(178,121),(170,127),(160,128),(152,129),(153,133),(164,136),(172,141),(174,146),(148,151),(100,154),(74,152),(64,144),(70,137),(56,136),(46,131),(38,124),(30,126),(20,126),(10,128),(9,123),(16,114),(24,111),(14,105),(15,102),(30,103),(38,109),(48,108),(50,104),(34,101),(22,99),(8,99),(6,94),(10,89),(21,87),(23,84),(18,74),(19,65),(27,60),(40,58),(55,58),(57,55),(52,48),(55,42),(60,39),(67,38),(66,33)]
def _alto(k):
    I=R0[604:830,1026:1240]; m=np.zeros(I.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(RP,np.int32)],255); m[I.min(2)>232]*=(cv2.erode(m,np.ones((7,7)))[I.min(2)>232]>0).astype(np.uint8); w,h=round(214*k),round(156*k); J=I.copy(); J=cv2.inpaint(J,(m==0).astype(np.uint8),3,cv2.INPAINT_TELEA) if 0 else J
    a=m[:156].astype(np.float32)/255; g=I[:156].astype(np.float32); p=cv2.resize(np.dstack([g*a[...,None],a]),(w,h),interpolation=cv2.INTER_AREA); c=p[...,:3]/np.maximum(p[...,3:],1e-3); c=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),1.))*.75,0,255); al=p[...,3]>.5; cv2.setRNGSeed(3); q=c[al].astype(np.float32); _,l,ce=cv2.kmeans(q,44,None,(3,20,.5),1,cv2.KMEANS_PP_CENTERS); o=np.zeros((h,w,4),np.uint8); o[al,:3]=ce[l[:,0]].astype(np.uint8); o[al,3]=255
    n_,L,s_,_=cv2.connectedComponentsWithStats(al.astype(np.uint8),connectivity=8); o[L!=1+np.argmax(s_[1:,4])]=0; return borda(o)
def rainha(fs,pose,k=0,pom=None):
    esc=[.40,.44,.52][fs]; o=np.zeros((H,W,4),np.uint8); up=_alto(esc); mo=pose=='morto'; at=pose=='ataca'; an=pose=='anda'; bal=[0,1,0,1][k%4] if an else 0; r=pal([(214,20,48),(214,16,70),(196,10,60)][fs]); K=esc/.42; x=CXO; alt=int(33*K)-(12 if mo else 0); y0=CHAO-alt+bal; sw=[0,3,0,-3][k%4]*K if an else (4 if at else 0); m1,m2=17*K,42*K*(1.12 if mo else 1)
    for d in(-1,1): tinta(o,bola(x+d*12*K+(sw if d>0 else -sw)*.8,CHAO-2,7,3)&(YY<=CHAO),pal((250,190,60)),0)
    P=[(x-m1,y0-6*K),(x+m1,y0-6*K),(x+m1+9*K,y0+5*K),(x+m2-3+sw,CHAO-9),(x+m2+sw,CHAO-5),(x-m2+sw,CHAO-5),(x-m2+3+sw,CHAO-9),(x-m1-9*K,y0+5*K)]; sa=pol(P); tinta(o,sa,r,.1)
    if pom: # saia de pomar: cada gomo uma fruta
        cs=[pal((120,60,190)),pal((250,140,30)),pal((226,40,60)),pal((250,204,50)),pal((90,186,60)),pal((236,70,120))]; u=((XX-(x-m1-(m2-m1)*np.clip((YY-y0)/max(1,alt-5),0,1)**.8+sw*.5))/(2*(m1+(m2-m1)*np.clip((YY-y0)/max(1,alt-5),0,1)**.8)))*6
        for j in range(6): tinta(o,sa&(np.floor(np.clip(u,0,5.99))==j)&(YY>y0-2),cs[j],.2)
    for j in range(-3,4): # pregas
        xs=x+j*5.*K+((x+j*12.*K+sw)-(x+j*5.*K))*np.clip((YY-y0)/max(1,alt-5),0,1)**.8; o[sa&(np.abs(XX-xs)<.6)&(YY>y0)]=r[0]+(255,); o[sa&(np.abs(XX-xs-1.6*K)<.8)&(YY>y0+4)]=r[4]+(255,) if j<1 else r[3]+(255,)
    for a,b in((-26,18),(-13,12),(-15,24),(3,18),(14,11),(18,24),(30,20),(-32,26)): c_=pol([(x+a*K+sw*.6,y0+b*K*.86-3),(x+a*K+sw*.6+2.4,y0+b*K*.86),(x+a*K+sw*.6,y0+b*K*.86+3),(x+a*K+sw*.6-2.4,y0+b*K*.86)])&sa; o[c_]=(90,224,255,255)
    n=int(2*m2/7); cr=pal((255,226,236))
    for j in range(n+1): tinta(o,bola(x-m2+sw+j*2*m2/n,CHAO-5+(j%2),4,3)&(YY<=CHAO),cr,.6)
    if at: up=np.vstack([up,np.zeros((0,)+up.shape[1:],np.uint8)])
    g=-13 if mo else ([-7,5][k%2] if at else [0,1.5,0,-1.5][k%4]); cola(o,up,x+(122-117)*0+esc*0+ (3 if at else 0)-esc*9,y0+8*K+(4 if mo else 0),g)
    if pom:
        L_=['uva','laranja','melancia','kiwi','cereja','abacaxi','banana']
        for j,q in enumerate(L_): cola(o,pom[q],x+(j-3)*m2*.31+sw,CHAO-3-abs(j-3)*.8+3)
        yb=np.where(o[...,3].any(1))[0][0]; ox=np.where(o[yb+4,:,3]>0)[0].mean(); f=np.repeat(np.repeat(pom['abacaxi'],2,0),2,1); cola(o,f,ox,yb+9,g); cola(o,pom['banana'],ox-15,yb+16,20); cola(o,pom['cereja'],ox+17,yb+15); cola(o,pom['uva'],x-m1-13*K,y0-14*K)
    if fs==2 and not mo and not pom: 
        for a in range(6): A_=a*1.05+k*.5; tinta(o,bola(x+math.cos(A_)*52,CHAO-46*K+math.sin(A_)*36,2,2),pal((255,150,190)),.8)
    if mo: 
        for a,b in((-22,-84),(2,-92),(26,-82)): tinta(o,pol([(x+a+(4 if i%2==0 else 2)*math.sin(i*math.pi/5)*1.3,CHAO+b*K*.95-(4 if i%2==0 else 2)*math.cos(i*math.pi/5)*1.3) for i in range(10)]),OU,.8)
    y,x_=np.where(o[...,3]>0); return o[y.min():y.max()+1,x_.min():x_.max()+1]
QS=(('anda',4),('ataca',2),('morto',1))
def rainhas(): return {['rainha','rainha2','rainha3'][f]:{p:[rainha(f,p,k) for k in range(q)] for p,q in QS} for f in range(3)}
def rainhaf():
    from rickanjo import frutas
    F={k:borda(v) for k,v in frutas().items()}; return {'rainhaf_'+p:[rainha(2,p,k,F) for k in range(q)] for p,q in QS}
def tudo(): return {n+'_'+p:[quadro(n,p,k) for k in range(q)] for n in CAB for p,q in(('anda',4),('ataca',2),('morto',1))}
def sets():
    import chefes5; T=tudo(); S=dict(chefes5.SETS)
    for n in CAB: S[n]={p:T[n+'_'+p] for p in('anda','ataca','morto')}
    S.update(rainhas()); return S
if __name__=='__main__':
    Q=rainhaf(); v=np.full((300,1960,3),(150,120,90),np.uint8); x=5
    for p,k in(('anda',0),('anda',1),('ataca',0),('ataca',1),('morto',0)):
        f=Q['rainhaf_'+p][k]; f=np.repeat(np.repeat(f,3,0),3,1)[-298:]; h,w=f.shape[:2]; v=v if v.shape[0]>h else v; v[298-h:298,x:x+w]=np.where(f[...,3:]>0,f[...,:3],v[298-h:298,x:x+w]); x+=w+4
    cv2.imwrite('/tmp/a.png',v)

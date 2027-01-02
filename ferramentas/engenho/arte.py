"""peças das mecânicas novas na resolução do jogo (1 pixel = 1,1 unidade). Base: desenhos do nosso gerador (Modal); rotação, areia, vidro, luzes e dente-de-leão por código."""
import cv2, numpy as np, math, json, os, sys
from PIL import Image
sys.path.insert(0,'/home/claude/rw/finais'); from cores import paleta; import giro2 as G2; from giro2 import abre,maior,caixa,nitido
W2=2*math.pi; B='bruto/'
def limpa(n,cor):
    a=cv2.cvtColor(cv2.imread(B+n+'.png'),cv2.COLOR_BGR2RGB).astype(int); R,G,Bb=a[...,0],a[...,1],a[...,2]
    bg=(np.minimum(R,Bb)-G>70) if cor=='mg' else (G-np.maximum(R,Bb)>50)
    bg=bg.astype(np.uint8); n_,l=cv2.connectedComponents(bg); ar=np.bincount(l.ravel()); borda=set(np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]]))); m=np.ones(bg.shape,bool)
    for i in range(1,n_):
        if i in borda or ar[i]>60: m[l==i]=False
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))>0; n_,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); k=1+st[1:,4].argmax(); g=l==k
    for i in range(1,n_):
        if st[i,4]>900: g|=l==i
    ys,xs=np.nonzero(g); I=np.dstack([a,g*255]).astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1]; return I
def red(I,w=None,h=None,lim=128):
    H,W=I.shape[:2]; s=(w/W) if w else h/H; w,h=max(1,round(W*s)),max(1,round(H*s)); F=I.astype(np.float32); F[...,:3]*=F[...,3:]/255; R=cv2.resize(F,(w,h),interpolation=cv2.INTER_AREA); a=R[...,3]; O=np.zeros((h,w,4),np.uint8); m=a>lim; O[m,:3]=np.clip(R[m][:,:3]*255/a[m][:,None],0,255); O[m,3]=255; return O
def gira(I,an,w,c=None,pad=4): # gira em alta e reduz uma vez só
    H,W=I.shape[:2]; cx,cy=c or (W/2,H/2); D=int(math.hypot(W,H))+8; M=cv2.getRotationMatrix2D((cx,cy),-math.degrees(an),1.); M[0,2]+=D/2-cx; M[1,2]+=D/2-cy; F=I.astype(np.float32); F[...,:3]*=F[...,3:]/255; R=cv2.warpAffine(F,M,(D,D),flags=cv2.INTER_LINEAR); s=w/W; n=round(D*s); R=cv2.resize(R,(n,n),interpolation=cv2.INTER_AREA); a=R[...,3]; O=np.zeros((n,n,4),np.uint8); m=a>128; O[m,:3]=np.clip(R[m][:,:3]*255/a[m][:,None],0,255); O[m,3]=255; return O,(n/2,n/2)
def traco(I,cor=(24,18,40)):
    I=np.pad(I,((1,1),(1,1),(0,0))); m=(I[...,3]>0).astype(np.uint8); d=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))>0; b=d&(m==0); I[b]=(*cor,255); return I
S={} # nome -> [(img,ax,ay)]
def add(n,I,ax,ay): S.setdefault(n,[]).append((I,ax,ay))
rs=np.random.RandomState(5)
# ---- dente-de-leão: a planta inteira do ateliê balança; a cabeça solta vira paraquedas
TN=(20,14,26)
def corta(I): x0,y0,x1,y1=caixa(I); return I[y0:y1,x0:x1]
def reduz2(I,e,an=(0,0),lim=120):
    H,W=I.shape[:2]; w,h=max(1,round(W*e)),max(1,round(H*e)); F=I.astype(np.float32); F[...,:3]*=F[...,3:]/255; R=cv2.resize(F,(w,h),interpolation=cv2.INTER_AREA); a=R[...,3]; O=np.zeros((h,w,4),np.uint8); m=a>lim; O[m,:3]=np.clip(R[m][:,:3]*255/a[m][:,None],0,255); O[m,3]=255; return O,(an[0]*w/W,an[1]*h/H)
def planta(n,cab,raio): # o fundo rosa aparece entre os pelos: vira sombra azulada
    c=cv2.cvtColor(cv2.imread(n+'.png'),cv2.COLOR_BGR2RGB).astype(np.float32); H,W=c.shape[:2]; bg=np.median(np.concatenate([c[:20].reshape(-1,3),c[-20:].reshape(-1,3)]),0); yy,xx=np.mgrid[:H,:W]; d=np.hypot(xx-cab[0],yy-cab[1]); R,G,B=c[...,0],c[...,1],c[...,2]
    rosa=(np.minimum(R,B)-G>10); q=np.clip((G-bg[1])/(246-bg[1]),0,1); puro=np.abs(c-bg).max(2)<26; I=np.dstack([c,np.full((H,W),255,np.float32)]); S_=np.array([168,186,224]); L=np.array([250,252,255]); mis=S_+(L-S_)*np.clip((q-.25)/.6,0,1)[...,None]
    I[rosa,:3]=mis[rosa]; fora=(d>=raio)&(rosa&(q<.62)|puro); I[fora,3]=0; I[(d>raio*1.16)&rosa]=0; n_,l,st,_=cv2.connectedComponentsWithStats((I[...,3]>0).astype(np.uint8)); O=I.copy(); O[l!=1+st[1:,4].argmax()]=0; return O.clip(0,255).astype(np.uint8)
PL=planta('bruto8/dente_7',(425,310),236); CH,XC,YC,YT=1006,425,310,560; e_d=.1655/1.1
def curva(I,desl): # entorta a planta: o pé fica, a ponta anda
    H,W=I.shape[:2]; yy,xx=np.mgrid[:H,:W].astype(np.float32); k=np.clip((CH-60-yy)/(CH-60-YC),0,1.3); return cv2.remap(I,xx-desl*k*k,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def osso(I): return G2.traco(np.pad(nitido(I),((2,2),(2,2),(0,0))),(58,66,110)) if 0 else nitido(I)
yy_,xx_=np.mgrid[:PL.shape[0],:PL.shape[1]]; dc=np.hypot(xx_-XC,yy_-YC); CAB=PL.copy(); CAB[(dc>300)&(yy_>YC)|(yy_>YT+4)]=0; verde=(PL[...,1].astype(int)>PL[...,0].astype(int)+14)&(PL[...,1].astype(int)>PL[...,2].astype(int)+14); PE=PL.copy(); PE[yy_<YT-20]=0
for i in range(12): f=i/12; O,p=reduz2(curva(PL,26*math.sin(W2*f)+9*math.sin(W2*2*f+1)),e_d,(XC,CH)); add('en_dente',nitido(O),p[0],p[1])
def broto(t): # só o talo; a cabeça nasce na ponta
    D=PE.copy()
    for y in range(YC+40,YT-18): D[y]=np.where((np.abs(np.arange(D.shape[1])-437)<20)[:,None],PL[YT+30+(y%60)],0)
    if t>0: C=CAB.copy(); M=np.float32([[t,0,437-XC*t],[0,t,YC+44-(YC+230)*t]]); C=cv2.warpAffine(C,M,(C.shape[1],C.shape[0]),flags=cv2.INTER_AREA); m=C[...,3]>110; D[m]=C[m]; D[m,3]=255
    return D
for t in (0,.16,.38,.68): O,p=reduz2(broto(t),e_d,(XC,CH)); add('en_dente_b',nitido(O),p[0],p[1])
SE=PL.copy(); SE[yy_>YC+500]=0; SE[(yy_>YT)&(np.abs(xx_-430)>26)]=0 # cabeça com um pedaço do talo
for i in range(8):
    f=i/8; H,W=SE.shape[:2]; yy,xx=np.mgrid[:H,:W].astype(np.float32); ex=1+.035*math.sin(W2*f); ey=1-.035*math.sin(W2*f); k=np.clip((yy-YT)/250,0,1); J=cv2.remap(SE,((xx-XC)/np.where(yy<YT,ex,1)+XC-16*k*np.sin(W2*f+1)).astype(np.float32),((yy-YC-490)/ey+YC+490).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); O,p=reduz2(J,e_d*.92,(430,YC+478)); add('en_semente',nitido(O),p[0],p[1])
# ---- ampulheta: areia desce no vidro
A=limpa('ampulheta_11','mg'); H,W=A.shape[:2]; yy2,xx2=np.mgrid[:H,:W].astype(float); cxa=(W-1)/2; ua=(yy2-H*.215)/(H*.57); mei=np.abs(ua-.5)*2; wa=(.011+.222*np.minimum(1,mei*1.55)**.9)*W*1.03; va=(xx2-cxa)/wa; dentro=(ua>0)&(ua<1)&(np.abs(va)<=1)
def vidro(nivel,f):
    D=A.astype(float).copy(); ceu=np.stack([np.interp(va,[-1,-.55,-.2,.6,1],c) for c in((120,214,232,150,96),(176,240,248,204,156),(226,255,255,240,212))],-1)*(1-.10*(ua[...,None]>.5)); D[dentro,:3]=ceu[dentro]
    topo=.06+.42*(1-nivel); cima=dentro&(ua<.5)&(ua>topo+.035*(1-np.abs(va)**2)); pe=.985-.40*(1-nivel); baixo=dentro&(ua>=.5)&(ua>pe+.16*np.abs(va)**1.3*(1.2-nivel*.6)); jato=dentro&(np.abs(xx2-cxa)<W*.012)&(ua>.44)&(ua<.99)&(nivel>.02)
    lu=np.clip(.62-.42*va+.10*np.sin(xx2*.16+yy2*.11+f*W2)+.08*np.sin(xx2*.31-yy2*.23),0,1); areia=np.stack([np.interp(lu,[0,.35,.7,1],c) for c in((176,226,250,255),(84,134,182,226),(18,34,66,128))],-1); s=cima|baixo; D[s,:3]=areia[s]; lin=dentro&(ua<.5)&(np.abs(ua-(topo+.035*(1-np.abs(va)**2)))<.016); D[lin,:3]=(255,236,160); D[jato,:3]=(255,214,110)
    br=dentro&(np.abs(va+.62)<.10)&(np.abs(mei-.62)<.30); D[br,:3]=D[br,:3]*.35+np.array([255,255,255])*.65; bo=dentro&(np.abs(va)>.93); D[bo,:3]=D[bo,:3]*.55+np.array([58,92,140])*.45; return nitido(red(np.clip(D,0,255).astype(np.uint8),h=78))
for i in range(8): I=G2.traco(vidro(1.,i/8),(30,14,10)); add('en_ampu',np.pad(I,((1,1),(1,1),(0,0))),I.shape[1]/2+1,I.shape[0]+1)
for i in range(24): I=vidro(1-i/23,i/8); add('en_ampu_v',I,I.shape[1]/2,I.shape[0])
# ---- bola de neve: luz parada, galhos e marcas girando
_N=maior(abre('bruto10/bolada_7')); _b=caixa(_N); CN=(488.,484.); RN=386.; _y,_x=np.mgrid[:_N.shape[0],:_N.shape[1]].astype(np.float32); _r=np.hypot(_x-CN[0],_y-CN[1]); _m=((_r<RN-6)&(_N[...,3]>0)).astype(np.float32); _c=_N[...,:3].astype(np.float32)
_g=lambda v,s:cv2.GaussianBlur(v*_m[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(_m,(0,0),s),.04)[...,None]
_cor=(_c.max(2)-_c.min(2)>70)&(_m>0); _cor=cv2.dilate(_cor.astype(np.uint8),np.ones((5,5)))>0; _l=_c.mean(2,keepdims=True); _b2=_c.copy(); _b2[_cor]=_g(np.where(_cor[...,None],0,_c),30)[_cor]; DET=np.clip(_b2/_g(_b2,70),.72,1.22); DET=1+(DET-1)*1.5; ENF=np.dstack([_c,_cor.astype(np.float32)*255]) # relevo da neve e enfeites em separado
def bola(r,an):
    D_=_N.shape[0]; M=cv2.getRotationMatrix2D(CN,-math.degrees(an),1.); d=cv2.warpAffine(DET.astype(np.float32),M,(D_,D_),flags=cv2.INTER_LINEAR,borderValue=(1,1,1)); en=cv2.warpAffine(ENF,M,(D_,D_),flags=cv2.INTER_LINEAR); z=np.sqrt(np.clip(1-(_r/RN)**2,0,1)); l=np.clip((-(_x-CN[0])*.50-(_y-CN[1])*.74)/RN*.46+z*.46+.30,0,1)
    p0=np.array([92,128,204]); p1=np.array([176,208,244]); p2=np.array([252,254,255]); k=l[...,None]; cor=np.where(k<.5,p0+(p1-p0)*k*2,p1+(p2-p1)*(k-.5)*2)*d; a=np.clip(en[...,3:]/255*1.3,0,1); cor=cor*(1-a)+en[...,:3]*(.62+.50*k)*a; I=np.zeros((D_,D_,4),np.uint8); bo=_r<RN; I[bo,:3]=np.clip(cor,0,255)[bo]; I[bo,3]=255; tr_=bo&(_r>RN-RN*1.15/r); I[tr_,:3]=(34,52,110); x0,y0=int(CN[0]-RN)-2,int(CN[1]-RN)-2; J=I[y0:y0+2*int(RN)+4,x0:x0+2*int(RN)+4]; O,_p=reduz2(J,2*r/(2*RN)); return nitido(O)
TAM=(18,24,30,36,42)
for r in TAM:
    for i in range(10): I=bola(r,W2*i/10); add(f'en_bola{TAM.index(r)}',I,I.shape[1]/2,I.shape[0]-1)
# ---- balança de pedra e polia
I=red(limpa('balanca_47','mg'),w=112)
for i in range(6):
    J=I.copy(); q=(J[...,0].astype(int)-J[...,2]>90)&(J[...,0]>170); J[q,:3]=np.clip(J[q,:3]*(.72+.38*(.5+.5*math.sin(W2*i/6))),0,255); add('en_laje',J,J.shape[1]/2,11)
P=limpa('polia_11','mg'); H,W=P.shape[:2]; cy,cx=H*.5,W*.53; yy,xx=np.mgrid[:H,:W]; r0=min(H,W)*.5; Q=P.copy(); Q[np.hypot(xx-cx,yy-cy)>r0*.985]=0
for i in range(6): I,(ax,ay)=gira(Q,W2*i/6/6,44,(cx,cy)); add('en_polia',I,ax,ay)
# ---- concha do vento: casco gira, nuvem fica
N=maior(abre('concha_58'))
for i in range(13): I,p=G2.red(N,.146,(408,566),math.radians(-60+10*i)); add('en_concha',G2.traco(nitido(I),(22,16,40)),p[0],p[1])
# ---- espelho: o vidro roda em espiral
M=limpa('espelho_47','verde'); H,W=M.shape[:2]; yy,xx=np.mgrid[:H,:W].astype(float); R,G,Bb=[M[...,k].astype(int) for k in range(3)]; vid=(G>120)&(Bb>150)&(R<G+10); vid=cv2.morphologyEx(vid.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9))); vid=cv2.morphologyEx(vid,cv2.MORPH_CLOSE,np.ones((41,41)))>0; n_,l,st,_=cv2.connectedComponentsWithStats(vid.astype(np.uint8)); vid=l==(1+st[1:,4].argmax())
ys,xs=np.nonzero(vid); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; rx,ry=(xs.max()-xs.min())/2-2,(ys.max()-ys.min())/2-2; V=np.array([(30,18,84),(62,44,156),(74,98,214),(84,176,242),(150,232,255),(238,255,255)],float)
for i in range(12):
    f=i/12; dx,dy=(xx-cx)/rx,(yy-cy)/ry; rr=np.hypot(dx,dy); vid2=rr<=1; an=np.arctan2(dy,dx); v=.5+.34*np.sin(2*an+7*np.sqrt(rr)+W2*f)+.12*np.sin(3*an-5*rr-W2*f)+.10*np.sin(5*an+11*rr+W2*2*f); v=v*(1-.55*rr**3)+.28*np.exp(-(rr/.22)**2); v=np.clip(v,0,1)*5; J=M.copy(); k0=np.clip(v.astype(int),0,4); t_=(v-k0)[...,None]; t_=np.clip((t_-.5)*2.2+.5,0,1); c=V[k0]*(1-t_)+V[k0+1]*t_; so=np.clip((rr-.80)/.2,0,1)[...,None]; c=c*(1-.55*so); gl=np.clip(1-np.abs(dx*.8+dy*.35+.52)/.07,0,1)*(rr<.86); c=c+gl[...,None]*(255-c)*.42; J[vid2,:3]=np.clip(c,0,255)[vid2]; I=nitido(red(J,h=112)); I=G2.traco(np.pad(I,((1,1),(1,1),(0,0))),(20,10,40)); add('en_espelho',I,I.shape[1]/2,I.shape[0]-1)
# ---- roda de correr: um oitavo repetido oito vezes, para girar sem salto; os pilares e a base ficam parados
MQ=abre('bruto10/maquina_29'); n_,l_,s_,_=cv2.connectedComponentsWithStats((MQ[...,3]>0).astype(np.uint8)); 
for i in range(1,n_):
    if s_[i,4]<2000: MQ[l_==i]=0
CX,CY,RR=545.,439.,332.; H,W=MQ.shape[:2]; yy,xx=np.mgrid[:H,:W].astype(np.float32); an_=np.arctan2(xx-CX,CY-yy); ra=np.hypot(xx-CX,yy-CY); se=(an_+W2/16)%(W2/8)-W2/16
RO=cv2.remap(MQ,(CX+ra*np.sin(se)).astype(np.float32),(CY-ra*np.cos(se)).astype(np.float32),cv2.INTER_LINEAR); hub=ra<100; RO[hub]=MQ[hub]; RO[ra>RR]=0; e_r=75/RR/1.1; luz=(.93+.20*np.clip((-(xx-CX)*.5-(yy-CY)*.8)/RR,-1,1))[...,None]
for i in range(8):
    J=cv2.warpAffine(RO,cv2.getRotationMatrix2D((CX,CY),-45*i/8,1.),(W,H),flags=cv2.INTER_LINEAR); J[hub]=MQ[hub]; J[...,:3]=np.clip(J[...,:3]*luz,0,255); x0,y0=int(CX-RR)-4,int(CY-RR)-4; J=J[y0:y0+2*int(RR)+8,x0:x0+2*int(RR)+8]; O,p=reduz2(J,e_r,(CX-x0,CY-y0)); add('en_roda',nitido(O),p[0],p[1])
corte=int(CY+62/1.1/e_r); PI_=np.zeros_like(MQ); alt_=int(50); PI_[380:corte-alt_]=MQ[380:corte-alt_]; PI_[corte-alt_:corte]=MQ[782:782+alt_]; PI_[:,255:835]=0; O,p=reduz2(PI_[:corte+2],e_r,(CX,CY)); add('en_roda_p',nitido(O),p[0],p[1])
BS=np.zeros_like(MQ); BS[822:912]=MQ[822:912]; BS[822:836,255:835]=0; bb=caixa(BS); O,p=reduz2(BS[bb[1]:bb[3],bb[0]:bb[2]],e_r,(CX-bb[0],20)); add('en_roda_b',nitido(O),p[0],p[1]); print('base da roda',O.shape)
# ---- palco musical: apagado, aceso (luzes correm)
J0=corta(maior(abre('bruto3/palco_33'))); H,W=J0.shape[:2]; cor_=int(H*.56); cm=cv2.resize(np.float32(J0[:cor_])*np.array([1,1,1,1.]),(W,int(cor_*.74)),interpolation=cv2.INTER_AREA); sa=cv2.resize(np.float32(J0[cor_:]),(W,int((H-cor_)*.66)),interpolation=cv2.INTER_AREA); J0=np.vstack([cm,sa]); J0[...,3]=np.where(J0[...,3]>140,255,0); J0=J0.astype(np.uint8); H,W=J0.shape[:2]; PC=(W/2,int(cor_*.74*.46)); e=90/W
R,G,Bb=[J0[...,k].astype(int) for k in range(3)]; lamp=cv2.dilate(((R>228)&(G>196)).astype(np.uint8),np.ones((7,7)))>0; yy,xx=np.mgrid[:H,:W]; ang=np.arctan2((yy-PC[1])*2.4,xx-PC[0])
ap=J0.astype(float); g=ap[...,:3].mean(2,keepdims=True); ap[...,:3]=np.clip(ap[...,:3]*.16+g*np.array([.34,.34,.52])+np.array([18,16,44]),0,255); I,p=G2.red(ap.astype(np.uint8),e,PC); add('en_nota_x',G2.traco(nitido(I),(14,10,34)),p[0],p[1])
for i in range(8): # as lâmpadas correm em volta
    J=J0.astype(float); f=.5+.5*np.cos(4*ang-W2*i/8); J[...,:3]=np.where(lamp[...,None],np.clip(J[...,:3]*(.60+.52*f[...,None])+np.array([30,18,0])*f[...,None],0,255),J[...,:3]); I,p=G2.red(J.astype(np.uint8),e,PC); add('en_nota',G2.traco(nitido(I),(20,8,18)),p[0],p[1])
# ---- corrente, ponte ligada e seta
J=corta(maior(abre('bruto3/corrente_33'))); H,W=J.shape[:2]; per=(H*(1-2*.052))/7.0; I,p=G2.red(J,13/W,(W/2,0)); add('en_corrente',nitido(I),p[0],p[1])
J=corta(maior(abre('bruto3/ponte_5'))); H,W=J.shape[:2]; e=21/H; a0,a1=int(W*.17),int(W*.83)
R,G,Bb=[J[...,k].astype(int) for k in range(3)]; en=(Bb>150)&(G>150)&(R<190)
for i in range(8):
    K=J.astype(float); on=.5+.5*np.sin(np.arange(W)/W*W2*3-W2*i/8); K[...,:3]=np.where(en[...,None],np.clip(K[...,:3]*(.74+.36*on[None,:,None])+np.array([70,60,40])*(on[None,:,None]**4),0,255),K[...,:3]); I,p=G2.red(K.astype(np.uint8),e,(W/2,H*.10)); add('en_ponte',G2.traco(nitido(I),(16,10,20)),p[0],p[1])
K=J.astype(float); g=K[...,:3].mean(2,keepdims=True); K[...,:3]=K[...,:3]*.25+g*.30+np.array([14,14,30]); K[en,:3]=(26,34,66); I,p=G2.red(K.astype(np.uint8),e,(W/2,H*.10)); add('en_ponte_x',G2.traco(nitido(I),(16,10,20)),p[0],p[1]); print('ponte',I.shape)
# ---- placas que trocam no pulo
for n,src in (('a','estrela_3'),('b','coracao_3')):
    J0=corta(maior(abre(src))); H,W=J0.shape[:2]; e=92/W; R,G,Bb=[J0[...,k].astype(int) for k in range(3)]; neon=((G>170)&(Bb>170)&(R<140)) if n=='a' else ((R>200)&(Bb>150)&(G<150)); top=int(H*.045)
    for i in range(6):
        J=J0.copy().astype(float); q=.80+.28*(.5+.5*np.cos(W2*(i/6)-np.abs(np.arange(W)-W/2)/W*5))[None,:,None]; J[...,:3]=np.where(neon[...,None],np.clip(J[...,:3]*q+18*(q-.8),0,255),J[...,:3]); I,p=G2.red(J.astype(np.uint8),e,(W/2,top)); add('en_troca_'+n,G2.traco(nitido(I),(12,8,30)),p[0],p[1])
    I,p=G2.red(J0,e,(W/2,top)); m=I[...,3]>0; e_=cv2.erode(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))>0; yy,xx=np.mgrid[:I.shape[0],:I.shape[1]]; O=np.zeros_like(I); cl=(110,226,255) if n=='a' else (255,128,216); bo=m&~e_&(((xx+yy)//3)%3!=0); O[bo]=(*cl,255); add(f'en_troca_{n}x',O,p[0],p[1])
J=corta(maior(abre('bruto3/seta_5'))); H,W=J.shape[:2]
for i in range(4): I,p=G2.red(J,(34+abs(2-i))/H,(W/2,H)); add('en_seta',nitido(I),p[0],p[1])
def empacota(larg=1024):
    it=[(n,i,*v) for n,F in S.items() for i,v in enumerate(F)]; R={n:[None]*len(F) for n,F in S.items()}; T=np.zeros((2048,larg,4),np.uint8); x=y=1; h=0; q=[]
    for n,i,im,ax,ay in it:
        k_,l_,s_,_=cv2.connectedComponentsWithStats((im[...,3]>0).astype(np.uint8),connectivity=8); im=im.copy()
        if not n.endswith('x'):
            for u in range(1,k_):
                if s_[u,4]<10: im[l_==u]=0
        ys,xs=np.nonzero(im[...,3]); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; q.append((n,i,im[y0:y1,x0:x1],ax-x0,ay-y0))
    for n,i,im,ax,ay in sorted(q,key=lambda t:-t[2].shape[0]):
        H,W=im.shape[:2]
        if x+W+1>larg: x=1; y+=h+2; h=0
        T[y:y+H,x:x+W]=im; R[n][i]=[int(x),int(y),int(W),int(H),round(float(ax),1),round(float(ay),1)]; x+=W+2; h=max(h,H)
    return T[:y+h+1],R
if __name__=='__main__':
    import tom; tom.tudo(S); T,R=empacota(); T,er,_=paleta(T,224); T[T[...,3]==0]=0; AR='/home/claude/rw/jogo/arte/'; Image.fromarray(T).save(AR+'engenhos.png',optimize=True); m=json.load(open(AR+'sprites.json'))
    for n,q in R.items(): m[n]={'folha':'engenhos','k':1.1,'q':q}
    t=json.dumps(m,ensure_ascii=False,separators=(',',':')); json.loads(t); open(AR+'sprites.json.novo','w').write(t); os.replace(AR+'sprites.json.novo',AR+'sprites.json'); print(T.shape,os.path.getsize(AR+'engenhos.png')//1024,'KB erro',round(er,2)); I=T; a=I[...,3:]/255.; cv2.imwrite('/tmp/eng.png',cv2.resize((I[...,:3]*a+np.array([96,110,130])*(1-a)).astype(np.uint8)[...,::-1],None,fx=2,fy=2,interpolation=0))

"""arte dos mapas abertos (1.0): vales, praça, portais, casinhas, itens, chaves e enfeites -> arte/n99.png, sprites.json, fundos/vale_*"""
import cv2,numpy as np,json,zlib,os,sys
from PIL import Image
from mapas99 import chao,liga,regioes,prova,NO,Q
J='/home/claude/rw/jogo/'; sys.setrecursionlimit(9999)
def rgba(n): return cv2.cvtColor(cv2.imread(f'src/{n}.webp'),cv2.COLOR_BGR2RGB)
def tira(im,tol=16):
    """apaga o fundo liso a partir da borda"""
    h,w=im.shape[:2]; m=np.zeros((h+2,w+2),np.uint8); b=cv2.GaussianBlur(im,(3,3),0)
    for x in range(0,w,24):
        for y in (0,h-1):
            if not m[y+1,x+1]: cv2.floodFill(b,m,(x,y),0,(tol,)*3,(tol,)*3,4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(255<<8))
    bg=np.median(np.concatenate([im[:6].reshape(-1,3),im[-6:].reshape(-1,3)]),0); d=np.abs(im.astype(int)-bg).max(2)
    a=np.where(m[1:-1,1:-1]>0,0,255).astype(np.uint8)
    furo=cv2.morphologyEx((d<max(8,tol-2)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(furo)
    for i in range(1,n):
        if st[i,4]>260: a[l==i]=0
    a=cv2.erode(a,np.ones((3,3),np.uint8)); return np.dstack([im,a])
def pecas(im,junta=17,minimo=1500):
    a=cv2.dilate(im[:,:,3],np.ones((junta,junta),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(a); B=[st[i] for i in range(1,n) if (im[:,:,3][l==i]>0).sum()>minimo]
    return [(x,y,w,h) for x,y,w,h,_ in B]
def ordem(B,lin):
    B=sorted(B,key=lambda b:b[1]+b[3]); R=[]; 
    while B:
        y=B[0][1]+B[0][3]; L=[b for b in B if b[1]+b[3]<y+lin]; R+=sorted(L,key=lambda b:b[0]); B=[b for b in B if b not in L]
    return R
def corta(im,b):
    x,y,w,h=b; p=im[max(0,y):y+h,max(0,x):x+w]; ys,xs=np.nonzero(p[:,:,3]); return p[ys.min():ys.max()+1,xs.min():xs.max()+1]
def mede(p,alt=None,larg=None):
    """reduz na média e deixa o contorno duro, como o resto do jogo"""
    k=alt/p.shape[0] if alt else larg/p.shape[1]; w=max(2,round(p.shape[1]*k)); h=max(2,round(p.shape[0]*k)); f=p.astype(np.float32); f[:,:,:3]*=f[:,:,3:]/255; f=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA); a=f[:,:,3:]; c=np.where(a>1,f[:,:,:3]*255/np.maximum(a,1),0); return np.dstack([np.clip(c,0,255),np.where(a[:,:,0]>118,255,0)]).astype(np.uint8)
def matiz(p,dh,s=1.,v=1.,so=None):
    h=cv2.cvtColor(p[:,:,:3],cv2.COLOR_RGB2HSV).astype(int); m=np.ones(h.shape[:2],bool) if so is None else so(h); h[:,:,0]=np.where(m,(h[:,:,0]+dh)%180,h[:,:,0]); h[:,:,1]=np.where(m,np.clip(h[:,:,1]*s,0,255),h[:,:,1]); h[:,:,2]=np.where(m,np.clip(h[:,:,2]*v,0,255),h[:,:,2]); return np.dstack([cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2RGB),p[:,:,3]])
S={}
def poe(n,p,k=.5,**x): S[n]=(p,k,x)
# ---- portais: a boca vira buraco, para a luz girar por trás
def boca(p):
    h,w=p.shape[:2]; c0=np.median(p[int(h*.62):int(h*.72),int(w*.45):int(w*.55),:3].reshape(-1,3),0); e=((np.abs(p[:,:,:3].astype(int)-c0).max(2)<13)&(p[:,:,3]>0)).astype(np.uint8); e=cv2.morphologyEx(e,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)); n,l,st,ce=cv2.connectedComponentsWithStats(e); i=max(range(1,n),key=lambda i:st[i,4]-abs(ce[i][0]-w/2)*60); x,y,a,b=st[i,:4]; p=p.copy(); m=cv2.dilate((l==i).astype(np.uint8),np.ones((3,3),np.uint8)); p[(m>0),3]=0; return p,[x/w,y/h,a/w,b/h]
a1=tira(rgba('arcos1'),60); B=ordem(pecas(a1,9,8000),160); A=[corta(a1,b) for b in B]; a2=tira(rgba('arcos2'),30); C=[corta(a2,b) for b in ordem(pecas(a2,9,6000),120)]; print('arcos',len(A),len(C))
eng=A[6][int(A[6].shape[0]*.30):] # sem o cristal com asas em cima das engrenagens
cor9=A[7]; cor9=cor9[int(cor9.shape[0]*.285):].copy(); hz=cv2.cvtColor(cor9[:,:,:3],cv2.COLOR_RGB2HSV); cor9[(hz[:,:,0]>125)&(hz[:,:,0]<170)&(hz[:,:,1]>70)&(hz[:,:,2]>70),3]=0
for w,p in enumerate([A[0],A[1],A[2],C[0],C[1],C[2],C[3],eng,cor9,A[8]],1):
    p,v=boca(p); poe(f'pt_{w}',mede(p,alt=236),vao=[round(float(z),3) for z in v])
p,v=boca(A[5]); poe('pt_praca',mede(p,alt=220),vao=[round(float(z),3) for z in v])
# ---- casinhas dos vendedores
c=tira(rgba('casas'),26); B=ordem(pecas(c,9,6000),150); H=[corta(c,b) for b in B]; print('casas',len(H))
for w,i in enumerate([0,1,2,3,4,6,9,10,11],1):
    p=H[i].copy(); hz=cv2.cvtColor(p[:,:,:3],cv2.COLOR_RGB2HSV); yy=np.arange(p.shape[0])[:,None]
    if w not in (2,4): p[(hz[:,:,0]>42)&(hz[:,:,0]<72)&(hz[:,:,1]>90)&(yy>p.shape[0]*.6),3]=0 # sombra verde do fundo
    poe(f'casa_{w}',mede(corta(p,(0,0,p.shape[1],p.shape[0])),larg=300))
# ---- itens da loja e chaves
it=tira(rgba('itens'),26); B=ordem(pecas(it,21,3000),150); I=[corta(it,b) for b in B]; i2=tira(rgba('itens2'),22); B=ordem(pecas(i2,41,4000),200); K=[corta(i2,b) for b in B]; print('itens',len(I),len(K),[k.shape for k in K])
for n,i in zip(['coracao1','ima','folego_','rasteira','coracao3','cura','reserva','triplo','coracao5','mel','coracao7','radar','vidas','coracao9','estrela'],I): poe('it_'+n,mede(i,alt=104))
del S['it_folego_']; K=sorted(K,key=lambda k:k.shape[0]*k.shape[1])
trevo=[k for k in K if k.shape[1]<300 and k[:,:,1].mean()>k[:,:,0].mean()+8][0]; asas=[k for k in K if k.shape[1]>300][0]; mic=[k for k in K if k.shape[0]>480 and k[:,:,2].mean()>k[:,:,1].mean()+10][0]; can=[k for k in K if k.shape[0]>480 and k[:,:,0].mean()>k[:,:,2].mean()+10][0]
for n,p in (('escudo',trevo),('grito',mic),('folego',can)): poe('it_'+n,mede(p,alt=104))
poe('it_pouso',mede(asas,larg=124))
ch=tira(rgba('chaves'),40); B=sorted(pecas(ch,9,3000),key=lambda b:b[0]+b[2]/2); L=[corta(ch,b) for b in B]; print('chaves',len(L),[l.shape for l in L])
folha=[l for l in L if l.shape[0]>450][0]; hf=folha.shape[0]; cabo=folha[int(hf*.42):]; cx=int(np.nonzero(cabo[40,:,3])[0].mean())
def chave(cab,dh,s=1.,v=1.):
    c=matiz(cabo,dh,s,v); k=205/max(cab.shape[:2]); cab=cv2.resize(cab,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); W=280; o=np.zeros((cab.shape[0]+c.shape[0]-14,W,4),np.uint8); x0=W//2-cx
    o[cab.shape[0]-14:,x0:x0+c.shape[1]]=c; x=W//2-cab.shape[1]//2; r=o[:cab.shape[0],x:x+cab.shape[1]]; m=cab[:,:,3]>120; r[m]=cab[m]; return o
cr=C[3][:int(C[3].shape[0]*.24),int(C[3].shape[1]*.33):int(C[3].shape[1]*.67)]
neve=[l for l in L if l.shape[0]<330 and l[:,:,2].mean()>l[:,:,0].mean()][0]; fogo=[l for l in L if l.shape[0]<330 and l[:,:,0].mean()>l[:,:,2].mean()][0]; alt=[l for l in L if l.shape[0]>450]; asa=alt[-2]; cora=alt[-1]
en=asa[int(asa.shape[0]*.68):]; co=cora[int(cora.shape[0]*.71):]; cav=[l for l in alt if l[:120,:,:3].mean()>70 and abs(int(l[60,l.shape[1]//2,0])-int(l[60,l.shape[1]//2,2]))<30]
CH=[folha,alt[1],chave(neve,42),alt[2],chave(fogo,-52,1.1),chave(asa[:int(asa.shape[0]*.40)],0,.05,1.4),chave(cr,82),chave(en,-36,.8),chave(co,-60,1.2,.5)]
for w,p in enumerate(CH,1): poe(f'it_chave{w}',mede(p,alt=116))
# ---- enfeites que aparecem quando a fase é vencida
FORA={5:[7],7:[]}
for w in range(1,11):
    d=tira(rgba(f'd{w}'),15); B=ordem(pecas(d,19,2500),190); P=[corta(d,b) for b in B]
    if w==7: P=[matiz(p,88,.9) if i==4 else p for i,p in enumerate(P)] # cogumelos azuis de caverna
    if w==10: p=P[0].copy(); hh,ww=p.shape[:2]; p[int(hh*.055):int(hh*.19),int(ww*.2):int(ww*.86),:3]=(255,70,170); p[int(hh*.10):int(hh*.14),int(ww*.3):int(ww*.76),:3]=(255,235,120); P[0]=p
    P=[p for i,p in enumerate(P) if i not in FORA.get(w,[])]; print('enfeites',w,len(P))
    for i,p in enumerate(P): m=max(p.shape[:2]); poe(f'df{w}_{i}',mede(p,alt=p.shape[0]*168/300))
# ---- vales
def grava(n,im): cv2.imwrite('/tmp/v.webp',cv2.cvtColor(im,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,90]); os.replace('/tmp/v.webp',J+f'fundos/{n}.fundo')
def cheia(R):
    """cada ponto da pintura pertence à fase andável mais perto (para a neblina cobrir também paredão e água)"""
    d,l=cv2.distanceTransformWithLabels((R==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); t=np.zeros(l.max()+1,np.uint8); t[l[R>0]]=R[R>0]; return t[l]
V={}
for w in range(1,11):
    im=rgba(f'm{w}')
    if w==1: p=im[775:885,960:1225].copy(); m=np.zeros(p.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([[10,27],[80,8],[185,8],[256,27],[256,80],[196,82],[194,102],[166,102],[160,76],[104,76],[98,102],[74,102],[72,82],[10,80]],np.int32)],1); r=im[490:600,920:1185]; r[m>0]=p[m>0]
    if w==7:
        b=(im.min(2)>225).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(b); bg=np.zeros(b.shape,bool)
        for i in range(1,n):
            if st[i,4]>9000: bg|=l==i
        bg=cv2.dilate(bg.astype(np.uint8),np.ones((5,5),np.uint8))>0; rng=np.random.RandomState(7); f=np.zeros_like(im); f[:]=(24,12,46); t=cv2.resize(rng.rand(36,64).astype(np.float32),(512,288),interpolation=cv2.INTER_CUBIC); t=cv2.resize(np.digitize(t,[.35,.6,.8]).astype(np.uint8),(2048,1152),interpolation=cv2.INTER_NEAREST); f=np.clip(f+t[:,:,None]*np.array([9,5,15]),0,255).astype(np.uint8)
        for _ in range(150): x,y=rng.randint(0,510)*4,rng.randint(0,286)*4; f[y:y+4,x:x+4]=[(120,230,255),(255,130,230),(190,150,255)][rng.randint(3)]
        im=im.copy(); im[bg]=f[bg]
    grava(f'vale_{w}',im); s,g=chao(w); s,no,_=liga(s,NO[w]); R=regioes(s,no); assert not prova(w,s,R,no)[0],w; N=cheia(R)
    gr=R.copy(); gr[g&(R>0)]|=128; open(J+f'fundos/vale_{w}_g.fundo','wb').write(zlib.compress(gr.tobytes(),9)); open(J+f'fundos/vale_{w}_n.fundo','wb').write(zlib.compress(cv2.resize(N,(128,72),interpolation=cv2.INTER_NEAREST).tobytes(),9))
    # lugar de cada enfeite: dentro da região da fase, longe do portal, dos caminhos estreitos e dos outros
    pos=[(no[k][0]*Q,no[k][1]*Q) for k in no]; E=[]; qt=len([k for k in S if k.startswith(f'df{w}_')]); ks=[k for k in ([1,2,3,4,5,6,7,8,9] if w<10 else [1,2,3,4,5,6,7,8]) if k in no]; dt=cv2.distanceTransform(s.astype(np.uint8),cv2.DIST_L2,5)*Q
    for i in range(qt):
        k=ks[i%len(ks)] if i<len(ks) else 9; p=S[f'df{w}_{i}'][0]; larg=p.shape[1]/2; m=(R==k); best=None
        ys,xs=np.nonzero(m&(dt>min(larg*.42,dt[m].max()*.8)))
        for x,y in list(zip(xs*Q,ys*Q))[::7]:
            d=min([np.hypot(x-a,(y-b)*1.3) for a,b in pos]+[np.hypot(x-a[1],(y-a[2])*1.3) for a in E]); d=min(d,190)-abs(d-150)*.1
            if best is None or d>best[0]: best=(d,int(x),int(y))
        if best and best[0]>62: E.append([i,best[1],best[2],k])
    V[str(w)]={'nos':{str(k):[int(a*Q+2),int(b*Q+2)] for k,(a,b) in no.items()},'enf':E}; print(w,'enfeites postos',len(E),'de',qt)
# ---- praça central: a ilha do meio da pintura, com as ilhas dos dez mundos na ordem certa e a casa do Riky
pr=rgba('praca').copy(); i1=tira(rgba('ilhas1'),16); L=[corta(i1,b) for b in sorted(pecas(i1,31,20000),key=lambda b:b[0])]; i2=tira(rgba('ilhas2'),16); L+=[corta(i2,b) for b in sorted(pecas(i2,31,20000),key=lambda b:b[0])]; print('ilhas',len(L)); vul,ceu,cri,rel,cas,neo,lar=L
grama=lambda h:(h[:,:,0]>32)&(h[:,:,0]<75)&(h[:,:,1]>80)
vul=matiz(vul,-38,.75,.55,grama); cri=matiz(cri,80,.55,.95,grama); rel=matiz(rel,-28,.55,.72,grama); cas=matiz(cas,-46,1.05,.6,grama); neo=matiz(neo,72,.8,.75,grama)
TR=[ # caixa da ilha velha, centro do topo de grama, nova
 ((1525,225,1815,515),(1650,352),vul,5),((1660,430,1985,765),(1782,600),ceu,6),((1530,610,1840,1045),(1688,838),cri,7),((1120,785,1455,1152),(1306,925),rel,8),((598,835,928,1152),(742,935),cas,9),((212,672,530,1110),(415,880),neo,10),((20,455,365,830),(222,634),lar,23)]
velha=np.zeros(pr.shape[:2],np.uint8); hs=cv2.cvtColor(pr,cv2.COLOR_RGB2HSV)
for (x0,y0,x1,y1),_,_,_ in TR: velha[y0:min(1152,y1),x0:x1]=1
# fundo: céu em degradê de blocos e nuvens tiradas da própria pintura
sky=rgba('ceu')
# recorta o que fica da pintura (praça, pontes e as quatro primeiras ilhas)
fica=np.zeros(pr.shape[:2],np.uint8); PO=lambda *a: np.array(a,np.int32).reshape(-1,2)
fundo=(hs[:,:,0]>98)&(hs[:,:,0]<125)&(hs[:,:,1]>60)&(hs[:,:,2]<170)&(hs[:,:,2]>40); fundo|=(hs[:,:,1]<70)&(hs[:,:,2]>120)&(hs[:,:,0]>95)
cv2.ellipse(fica,(984,600),(316,182),0,0,360,1,-1); cv2.fillPoly(fica,[PO(676,600,1295,600,1262,740,1160,880,985,985,860,900,720,770)],1)
rocha=(pr[:,:,0].astype(int)>pr[:,:,2].astype(int)-14)|(pr.max(2)<46); low=(np.arange(1152)[:,None]>800)&(np.ones((1,2048))>0); q=cv2.morphologyEx(((fica>0)&rocha&low).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((21,21),np.uint8)); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((11,11),np.uint8)); fica[low]=q[low]
cv2.fillPoly(fica,[PO(925,470,935,340,1030,340,1040,470),PO(890,640,935,350,1035,350,1070,640)],1)
PT=[PO(408,400,450,395,745,515,700,560),PO(632,300,690,290,850,465,790,490),PO(960,245,1028,245,1022,430,960,430),PO(1290,300,1338,318,1190,480,1120,460),PO(1555,392,1600,425,1270,560,1240,515),PO(1290,568,1656,568,1656,636,1290,636),PO(1280,655,1580,765,1540,810,1235,700),PO(1145,745,1218,872,1146,872,1085,760),PO(840,762,915,765,888,880,812,880),PO(735,700,780,745,548,858,520,806),PO(350,590,690,582,690,645,350,650)]
for p in PT: cv2.fillPoly(fica,[p],1)
for x0,y0,x1,y1 in ((185,205,480,540),(470,95,775,425),(845,15,1145,385),(1205,60,1505,440)): r=np.zeros_like(fica); r[y0:y1,x0:x1]=1; r[fundo]=0; r[455:,:380]=0 if x0==185 else r[455:,:380]; r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(r); j=1+np.argmax(st[1:,4]); fica[cv2.morphologyEx((l==j).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))>0]=1
out=sky.copy(); q=mede(lar,larg=276); tp=int(np.argmax((q[:,:,3]>0).sum(1)))+18; q=q[tp:]; r=out[418:418+q.shape[0],192:192+q.shape[1]]; m=q[:,:,3]>0; r[m]=q[m][:,:3]; out[fica>0]=pr[fica>0]; CE={1:(330,395),2:(620,255),3:(995,215),4:(1360,250)}
for _,(cx,cy),sp,k in TR:
    q=mede(sp,larg=276); h,w=q.shape[:2]; larg=(q[:,:,3]>0).sum(1); topo=int(np.argmax(larg)); x,y=cx-w//2,cy-topo+4; y1=min(1152,y+h); r=out[max(0,y):y1,x:x+w]; qq=q[max(0,-y):y1-y]; m=qq[:,:,3]>0; r[m]=qq[m][:,:3]; CE[k]=(cx,cy+2)
grava('vale_11',out); cv2.imwrite('praca_.png',out[:,:,::-1])
# chão da praça
s=np.zeros((1152,2048),np.uint8); cv2.ellipse(s,(984,600),(270,150),0,0,360,255,-1); cv2.ellipse(s,(980,610),(84,40),0,0,360,0,-1)
FIM={1:((470,425),(720,530)),2:((672,315),(810,470)),3:((995,262),(992,440)),4:((1300,325),(1165,470)),5:((1570,425),(1190,560)),6:((1690,602),(1240,602)),7:((1575,790),(1230,680)),8:((1196,925),(1110,745)),9:((850,935),(880,745)),10:((530,860),(770,712)),23:((335,617),(730,612))}
NP={99:(984,700)}; 
for k,(a,b) in FIM.items():
    cv2.line(s,a,b,255,52); cx,cy=CE[k]; cv2.ellipse(s,(cx,cy+12),(100,30),0,0,360,255,-1); cv2.line(s,a,(cx,cy+12),255,50); NP[k]=(cx,cy+22) if k not in (1,2,3,4) else {1:(400,420),2:(640,290),3:(995,235),4:(1330,300)}[k]
s=cv2.erode(s,np.ones((9,15),np.uint8)); s=cv2.resize(s,(512,288),interpolation=cv2.INTER_AREA)>127; s,no,_=liga(s,NP); R=np.zeros(s.shape,np.uint8); yy,xx=np.mgrid[0:288,0:512]; el=((xx*4-984)/292.)**2+((yy*4-600)/172.)**2
R[s]=99; fora=s&(el>1); n,l=cv2.connectedComponents(fora.astype(np.uint8))
for k,(x,y) in no.items():
    if k!=99: assert l[y,x]>0,k; R[l==l[y,x]]=k
N=cheia(R)
for k in (23,1,2,3,4,5,6,7,8,9,10): cx,cy=CE[k]; al=300 if k in (9,10) else 240; N[max(0,(cy-al)//4):(cy+190)//4,max(0,(cx-152)//4):(cx+152)//4]=k
N[((xx*4-984)/330.)**2+((yy*4-600)/205.)**2<1]=99
open(J+'fundos/vale_11_g.fundo','wb').write(zlib.compress(R.tobytes(),9)); open(J+'fundos/vale_11_n.fundo','wb').write(zlib.compress(cv2.resize(N,(128,72),interpolation=cv2.INTER_NEAREST).tobytes(),9))
V['11']={'nos':{str(k):[int(a*4+2),int(b*4+2)] for k,(a,b) in no.items()},'enf':[]}
me=rgba('mesa'); grava('mesa_mapa',cv2.resize(me,(1536,864),interpolation=cv2.INTER_AREA))
json.dump(V,open(J+'fases/vales.json','w'))
import pickle; pickle.dump(S,open('S.pkl','wb'))

# ---- folha única
o=np.zeros((4096,2048,4),np.uint8); x=y=2; l=0; meta=json.load(open(J+'arte/sprites.json')); meta={k:v for k,v in meta.items() if v.get('folha')!='n99'}
for n,(p,k,e) in sorted(S.items(),key=lambda a:-a[1][0].shape[0]):
    h,w=p.shape[:2]
    if x+w+2>2048: x=2; y+=l+2; l=0
    o[y:y+h,x:x+w]=p; ys=np.nonzero(p[-6:,:,3].max(0))[0]; meta[n]={'folha':'n99','k':k,'q':[[x,y,w,h,w/2,h]],**e}; x+=w+2; l=max(l,h)
o=o[:y+l+2]; cv2.imwrite(J+'arte/n99.png',cv2.cvtColor(o,cv2.COLOR_RGBA2BGRA)); json.dump(meta,open(J+'arte/sprites.json','w'),separators=(',',':'),ensure_ascii=False); print('folha',o.shape,len(S))
im=out.copy(); C=np.random.RandomState(3).randint(60,255,(100,3)); mk=cv2.resize(R,(2048,1152),interpolation=cv2.INTER_NEAREST); im[mk>0]=(im[mk>0]*.6+C[mk[mk>0]]*.4).astype(np.uint8)
for k,(a,b) in no.items(): cv2.putText(im,str(k),(a*4-10,b*4),0,1,(255,255,255),3)
cv2.imwrite('praca_r.png',im[:,:,::-1])

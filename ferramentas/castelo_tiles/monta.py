"""Conjuntos de castelo: piso, parede, plataforma, beirada e moveis, no mesmo formato dos mundos (arte/mundo_<k>.png 3x + arte/mundos.json[k])."""
import cv2,numpy as np,json,sys
sys.path.insert(0,'/home/claude/rw/tools')
from mundos6 import corte
ESC=np.array((22,14,20)); TOP=6; J='/home/claude/rw/jogo/arte/'
# faixa: y0 topo, y1 junta onde o bloco de cima termina, x0..x1 trecho util, tira=linhas lisas que saem, R=fileiras da parede (y0,y1,desloca), aba=ate onde vai a beirada do tapete, esc=quanto a parede escurece
F={'c1':dict(f='1',y0=197,y1=312,x0=0,x1=1536,aba=271,R=[(312,388,0),(388,446,0),(446,508,0),(388,446,420)],esc=.80),
'c2':dict(f='2',y0=111,y1=268,x0=0,x1=1536,aba=152,R=[(268,337,0),(337,406,0),(406,475,0),(475,541,0)],esc=.80),
'c3':dict(f='3',y0=162,y1=362,x0=0,x1=1536,tira=[(176,212)],aba=250,R=[(363,410,0),(410,491,0),(491,532,0),(363,410,500),(491,532,360)],esc=.80),
'c4':dict(f='4',y0=113,y1=236,x0=140,x1=1400,aba=203,R=[(289,341,0),(341,393,0),(289,341,410),(341,393,700),(289,341,820)],esc=.92),
'c5':dict(f='5',y0=139,y1=250,x0=0,x1=1536,aba=180,R=[(250,303,0),(303,359,0),(359,405,0),(405,496,0)],esc=1.1,luz=1.45),
'c6':dict(f='6',y0=90,y1=275,x0=100,x1=1436,tira=[(112,154)],aba=183,R=[(276,341,0),(341,407,0),(407,472,0),(276,341,470)],esc=.84),
'c7':dict(f='7',y0=131,y1=252,x0=140,x1=1396,aba=205,R=[(253,306,0),(306,359,0),(359,406,0),(253,306,440),(306,359,700)],esc=.88),
'c8':dict(f='8',y0=194,y1=314,x0=140,x1=1380,aba=261,R=[(371,440,0),(440,510,0),(510,576,0),(371,440,430)],esc=.82),
'c9':dict(f='9',y0=183,y1=328,x0=0,x1=1360,aba=232,R=[(329,393,0),(393,446,0),(446,510,0),(329,393,520)],esc=.92),
'c10':dict(f='10',y0=187,y1=289,x0=135,x1=1390,aba=236,R=[(291,361,0),(240,276,0),(291,361,430),(240,276,300)],esc=.95),
'm':dict(f='m',y0=109,y1=254,x0=0,x1=1536,aba=192,R=[(256,430,0),(142,192,300)],esc=.70),
't':dict(f='t',y0=129,y1=266,x0=0,x1=1536,aba=172,R=[(267,313,0),(313,357,0),(357,448,0),(448,501,0)],esc=.80)}
# moveis: folha, caixa (x,y,l,a), altura em pixels de arte, chama (caixa na folha) opcional
B={1:(248,126,81),2:(244,132,73),3:(138,60,230),4:(237,125,93),5:(237,112,75),6:(107,201,99),7:(100,186,81),8:(99,186,76),9:(88,178,81),10:(111,197,85)}
M={'c1':[(1,(1016,42,472,458),104),(1,(40,50,436,446),100),(1,(508,82,478,414),96),(1,(1004,772,484,190),42),(1,(38,540,438,448),92),(1,(544,664,238,300),66),(1,(828,560,132,412),84,(838,575,112,140)),(4,(820,604,248,366),88)],
'c2':[(2,(60,56,436,440),106),(2,(60,552,440,414),102),(2,(1030,674,446,292),62),(2,(840,786,126,140),32),(2,(1032,62,446,434),106),(2,(676,258,300,198),42),(2,(566,588,160,336),80,(590,594,110,90)),(2,(545,104,444,392),92)],
'c3':[(3,(794,60,696,442),100),(3,(56,48,150,432),100),(3,(1112,572,378,404),82),(3,(446,586,308,400),80),(3,(478,110,206,386),84),(3,(232,300,262,178),38),(3,(796,600,280,378),76,(895,620,80,110),1),(3,(812,352,164,148),30)],
'c4':[(4,(62,50,284,390),92),(4,(488,52,178,394),94),(4,(802,182,276,256),54),(4,(44,455,398,110),27),(4,(820,604,248,370),92),(4,(62,616,288,358),86),(4,(466,626,228,348),82,(508,628,146,78)),(4,(1150,690,324,284),62)],
'c5':[(5,(536,48,472,452),104),(5,(56,54,430,446),100),(5,(1054,198,426,302),64),(5,(1290,808,180,162),38),(5,(44,572,434,402),102),(5,(308,352,122,88),25,None,1),(5,(788,640,206,330),80,(806,640,170,160)),(5,(1054,766,236,204),42)],
'c6':[(6,(64,60,474,444),104),(6,(64,60,154,444),104),(6,(588,248,452,256),58),(6,(1142,582,310,384),82),(6,(1116,70,348,434),102),(6,(548,604,240,360),84),(6,(843,612,178,354),82),(6,(76,543,356,422),98)],
'c7':[(7,(458,56,234,426),94),(7,(60,58,182,416),102),(7,(769,172,358,302),68),(7,(1112,772,366,200),44),(7,(1177,54,313,418),100),(7,(843,538,164,434),96),(7,(506,574,146,398),92,None,1),(7,(58,555,318,418),90)],
'c8':[(8,(99,62,244,396),96),(8,(482,84,474,376),90),(8,(1033,118,450,342),72),(8,(1046,730,426,232),52),(8,(48,609,341,354),92),(8,(438,610,358,354),84),(8,(916,624,116,338),82),(8,(1236,730,234,232),52)],
'c9':[(9,(1097,52,340,446),106),(9,(60,55,142,444),104),(9,(248,130,150,368),86),(9,(505,309,498,190),44),(9,(72,530,334,436),104),(9,(496,596,220,368),80),(9,(736,668,122,292),72,(744,672,106,56)),(9,(1158,656,304,314),60)],
'c10':[(10,(96,42,188,344),96),(10,(522,50,197,336),84),(10,(928,86,546,300),72),(10,(68,524,400,112),29),(10,(488,672,254,302),92),(10,(78,778,148,166),42),(10,(851,686,74,292),84),(10,(964,722,186,256),72)]}
M['m']=[M['c4'][0],M['c4'][1],M['c1'][5],M['c4'][3],M['c4'][4],M['c4'][2],M['c1'][6],M['c1'][3]]
M['t']=[M['c2'][7],M['c2'][4],M['c2'][2],M['c2'][3],M['c2'][1],M['c2'][5],M['c2'][6],M['c2'][3]]
LZ={'c1':(1,.7,.3),'c2':(1,.75,.3),'c3':(.4,.8,1),'c4':(.7,.35,1),'c5':(1,.45,.15),'c6':(1,.85,.5),'c7':(.3,.9,1),'c8':(1,.25,.2),'c9':(1,.45,.25),'c10':(1,.35,.95),'m':(1,.7,.3),'t':(1,.75,.3)}
def redz(a,w,h):
    """reduz por area e devolve o corte vivo da arte de pixel"""
    c=cv2.resize(a.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA); return np.clip(c+(c-cv2.GaussianBlur(c,(0,0),.9))*.75,0,255)
def cores(a,n):
    """paleta curta, para nao virar foto"""
    q=a[...,:3].reshape(-1,3).astype(np.float32); cv2.setRNGSeed(3); s=q[::max(1,len(q)//9000)]; _,_,ce=cv2.kmeans(s,n,None,(3,25,.4),2,cv2.KMEANS_PP_CENTERS)
    d=((q[:,None]-ce[None])**2).sum(2).argmin(1); o=a.copy(); o[...,:3]=ce[d].reshape(a[...,:3].shape); return o
def fecha(I,bg):
    """vao azul entre as pedras vira contorno escuro"""
    J_=I.astype(int); c=J_-J_.mean(2,keepdims=True); b=bg-bg.mean(); m=(np.abs(J_-bg).sum(2)<150)&(((c*b).sum(2)/(np.linalg.norm(b)**2))>.55); o=I.copy(); o[m]=ESC; return o
def laco(P,per,o=18):
    """escolhe o trecho cuja emenda some melhor"""
    m=None
    for x in range(0,P.shape[1]-per-o,3):
        a=P[:,x:x+o].astype(int); b=P[:,x+per:x+per+o].astype(int); v=np.abs(a-b).sum(2).min(1).mean()
        if m is None or v<m[0]: m=(v,x)
    return corte(P[:,m[1]:m[1]+per+o],o)[:,:per]
def rgba(a): return np.dstack([a[...,:3].astype(np.uint8),np.full(a.shape[:2],255,np.uint8)])
_v={}
def velho(k,p):
    """peça do mundo original, para copiar cor e textura"""
    w={'m':'1','t':'2'}.get(k,k[1:]) 
    if w not in _v: _v[w]=cv2.imread(J+f'mundo_{w}.png',-1)[::3,::3]
    x,y,a,h=json.load(open('mundos_antes.json'))[w][p]; return _v[w][y:y+h,x:x+a]
def cr(a): l=cv2.cvtColor(a[...,:3].astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32); return l
def combina(k,a,p,folga=1.45,grao=True):
    """puxa a saturação para perto da peça original do mundo e copia o grão (a textura fina) dela"""
    v=velho(k,p); mv=v[...,3]>0; lv=cr(v); cv_=np.hypot(lv[...,1]-128,lv[...,2]-128)[mv].mean(); m=a[...,3]>0 if a.shape[2]>3 else np.ones(a.shape[:2],bool); l=cr(a); c=np.hypot(l[...,1]-128,l[...,2]-128)[m].mean()
    f=min(1.,max(.94 if k=='c9' else .48,cv_*folga/max(c,1))); l[...,1:]=128+(l[...,1:]-128)*f
    if grao:
        L=lv[...,0]; hp=L-cv2.GaussianBlur(L,(0,0),2.2); H,W=a.shape[:2]; hp=np.tile(hp[:v.shape[0]//32*32 or v.shape[0],:v.shape[1]//32*32 or v.shape[1]],(3,8))[:H,:W]; d=lambda q:np.abs(np.diff(q,axis=1)).mean(); falta=(.5 if k=='c3' else 1.)*max(0.,min(.75,1.15-d(l[...,0])/max(d(L),1))); l[...,0]=np.clip(l[...,0]+hp*falta,0,255)
    o=a.copy(); o[...,:3]=cv2.cvtColor(np.clip(l,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR); return o
def terreno(k):
    d=F[k]; I=cv2.imread(f"faixa/{d['f']}.webp"); bg=np.median(I[:40].reshape(-1,3),0); I=fecha(I,bg); x0,x1=d['x0'],d['x1']
    L=[y for y in range(d['y0'],d['y1']) if not any(a<=y<b for a,b in d.get('tira',[]))]; T=I[L][:,x0:x1]; aba=sum(1 for y in L if y<d['aba'])/len(L)
    def topo(h):
        e=len(L)/h; r=redz(T,round(T.shape[1]/e),h); r[-1]=r[-1]*.35+ESC*.65; r[-2]=r[-2]*.75; return r
    t=np.clip(topo(32)*d.get('luz',1),0,255); t=cores(t,110); meio=laco(np.dstack([t,np.full(t.shape[:2],255.)]),256); meio=combina(k,meio,'meio',1.55,False); al=round(32*aba)
    m=np.zeros((38,256,4),np.uint8); m[TOP:]=rgba(meio); m[TOP,:,:3]=(m[TOP,:,:3]*.55+ESC*.45) # fio de contorno em cima
    # parede: fileiras inteiras, 64 linhas
    e=sum(b-a for a,b,_ in d['R'])/64; R=[]; 
    for a,b,s in d['R']: q=np.roll(I[a:b,x0:x1],-s,1); R.append(q)
    w=np.vstack(R); W=redz(w,round(w.shape[1]/e),64); W=cores(np.clip(W*d['esc'],0,255),110); corpo=laco(np.dstack([W,np.full(W.shape[:2],255.)]),192); corpo=combina(k,corpo,'corpo',1.5)
    co=rgba(corpo)
    # beirada: a pedra do canto, com contorno, luz e um bloco sim outro nao
    def beira(src,esq):
        h=src.shape[0]; o=src[:, :10].copy() if esq else src[:,-10:].copy(); f=o[...,:3].astype(float); X=np.arange(10) if esq else np.arange(10)[::-1]
        for i in range(10):
            g=[None,1.55 if esq else .70,1.25 if esq else .80,1.12 if esq else .88][X[i]] if X[i]<4 else 1
            f[:,i]=ESC if g is None else np.clip(f[:,i]*g+(10 if esq and g>1 else 0),0,255)
        o[...,:3]=f.astype(np.uint8); o[...,3]=255; return o
    le=beira(co,True); ld=beira(co[:, ::-1][:, ::-1],False)
    # pontas do piso: o tapete passa 5 pixels da parede e dobra
    def ponta(esq,alt,sob):
        s=m if esq else m[:,::-1]; o=np.zeros((38,40,4),np.uint8); o[:,8:]=s[:,8:40]; o[TOP:,8,:3]=ESC; o[TOP+al:,9,:3]=np.clip(o[TOP+al:,9,:3].astype(int)*1.4+8,0,255)
        o[TOP:TOP+al,8-sob:8]=s[TOP:TOP+al,48-sob:48]; b=8-sob-1; o[TOP:TOP+al,8,:]=s[TOP:TOP+al,48]; o[TOP+1:TOP+al,b]=(*ESC,255); o[TOP,b+1:9]=(*ESC,255); o[TOP+al-1,b+1:8]=(*ESC,255); o[TOP+1:TOP+al-1,b+1,:3]=np.clip(o[TOP+1:TOP+al-1,b+1,:3]*1.3+10,0,255)
        o[TOP:TOP+2,8-sob:12,:3]=np.clip(o[TOP:TOP+2,8-sob:12,:3]*1.0,0,255); return o if esq else o[:,::-1]
    es=ponta(True,38,5); di=ponta(False,38,5)
    # plataforma: 28 linhas de arte; o resto da peca fica vazio
    p=np.clip(topo(27)*d.get('luz',1),0,255); p=cores(p,110); pm_=laco(np.dstack([p,np.full(p.shape[:2],255.)]),96); pm_=combina(k,pm_,'meio',1.55,False); P=np.zeros((46,96,4),np.uint8); P[TOP:TOP+27]=rgba(pm_); P[TOP,:,:3]=P[TOP,:,:3]*.55+ESC*.45; P[TOP+27]=(*ESC,255); ap=round(27*aba)
    def pp(esq):
        s=P if esq else P[:,::-1]; o=np.zeros((46,56,4),np.uint8); o[:,6:]=s[:,6:56]; o[TOP:TOP+ap,2:6]=s[TOP:TOP+ap,50:54]; o[TOP+1:TOP+ap-1,1]=(*ESC,255); o[TOP,2:7]=(*ESC,255); o[TOP+ap-1,2:7]=(*ESC,255); o[TOP+ap:TOP+27,6]=(*ESC,255); o[TOP+ap:TOP+26,7,:3]=np.clip(o[TOP+ap:TOP+26,7,:3]*1.35+8,0,255)
        o[TOP+1:TOP+ap-1,2,:3]=np.clip(o[TOP+1:TOP+ap-1,2,:3]*1.3+10,0,255); o[TOP+27,6:8]=0; o[TOP+26,6]=0; o[TOP+26,7]=(*ESC,255); return o if esq else o[:,::-1]
    # barrado de baixo: dentes de pedra, como nas muralhas
    D=np.zeros((9,128,4),np.uint8); src=co[2:11,:128]
    for x in range(128):
        u=(x%16); hh=8 if 2<=u<13 else 3
        D[:hh,x]=src[:hh,x]; D[:hh,x,:3]=(D[:hh,x,:3]*(.92 if u<9 else .70)).astype(np.uint8); D[hh,x]=(*ESC,255)
        if u in(2,12): D[3:hh,x,:3]=ESC
        if u==3: D[3:hh,x,:3]=np.clip(D[3:hh,x,:3]*1.5+8,0,255)
    ex=lambda f,a,b:np.pad(f,((0,a),(0,b),(0,0)),mode='wrap')
    return dict(base=ex(D,0,1),meio=ex(m,0,1),esq=es,dir=di,corpo=ex(co,1,1),le=ex(le,1,0),ld=ex(ld,1,0),pe=pp(True),pm=ex(P,0,1),pd=pp(False),pi=np.hstack([pp(True),P,pp(False)]))
def movel(n,cx,alt,chama=None,halo=0):
    I=cv2.imread(f'movel/{n}.webp').astype(int); bg=np.array(B[n]); x,y,a,h=cx; I=I[y:y+h,x:x+a]; d=np.abs(I-bg).sum(2)
    # sombra do gerador no fundo: mesma cor, mais escura
    nb=bg/np.linalg.norm(bg); pr=(I@nb); res=np.linalg.norm(I-pr[...,None]*nb,axis=2); m=~((d<95)|((res<26)&(pr>np.linalg.norm(bg)*.55)))
    if halo: # brilho do gerador misturado com a cor do fundo
        if bg[0]>200: v=(I[...,0]>I[...,2]+22)&(I[...,0]>I[...,1]+14)
        else: v=(I[...,1]>I[...,0]*1.12)&(I[...,1]>I[...,2]*1.12) if bg[1]>150 else (I[...,2]>I[...,1]*1.08+6)&(I[...,0]>135)
        m=m&~v
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); n_,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8); g=max(s[1:,4]); 
    for i in range(1,n_):
        if s[i,4]<max(40,g*.0006): m[l==i]=0
    yy,xx=np.where(m); y0,y1,x0,x1=yy.min(),yy.max()+1,xx.min(),xx.max()+1; I=I[y0:y1,x0:x1]; m=m[y0:y1,x0:x1]; e=(y1-y0)/alt; w=max(6,round((x1-x0)/e))
    def faz(mk):
        p=cv2.resize(np.dstack([I*mk[...,None],mk]).astype(np.float32),(w,alt),interpolation=cv2.INTER_AREA); c=p[...,:3]/np.maximum(p[...,3:],1e-3); c=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),.9))*.75,0,255); al=p[...,3]>.45
        o=np.zeros((alt,w,4),np.uint8)
        if al.sum()<12: return o
        q=c[al].astype(np.float32); cv2.setRNGSeed(3); _,lb,ce=cv2.kmeans(q,min(34,len(q)),None,(3,25,.4),2,cv2.KMEANS_PP_CENTERS); o[al,:3]=ce[lb[:,0]]; o[al,3]=255; return o
    def cont(o):
        o=cv2.copyMakeBorder(o,1,0,1,1,cv2.BORDER_CONSTANT); g=cv2.dilate(o[...,3],cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))); v=(g>0)&(o[...,3]==0); o[v]=(*ESC,255); return o
    if not chama: return cont(faz(m)),None
    fx,fy,fa,fh=chama; fx=fx-x-x0; fy=fy-y-y0; c=np.zeros_like(m); H=I.astype(float); quente=(H.max(2)>150)&((H.max(2)-H.min(2))>70); yy0=max(0,fy); c[yy0:fy+fh,max(0,fx):fx+fa]=1; c=c&m&cv2.dilate(quente.astype(np.uint8),np.ones((5,5)))
    return cont(faz(m&~c)),faz(c)
# escadas: folha, x0,x1,y0,y1 (quatro degraus inteiros, começando entre dois)
E_={'c1':('A',112,248,152,421),'c2':('A',402,538,141,419),'c4':('A',686,818,146,420),'c5':('A',978,1116,138,415),'m':('A',1268,1404,213,488),'t':('A',402,538,141,419),'c6':('B',170,278,161,361),'c8':('B',606,716,161,361),'c9':('B',812,926,411,611),'c10':('B',1040,1156,161,361),'c3':('B',1258,1372,211,411),'c7':('B',1040,1156,161,361)}
def escada(k):
    f,x0,x1,y0,y1=E_[k]; I=cv2.imread(f'movel/esc{f}.webp').astype(int); bg=np.median(I[:40].reshape(-1,3),0); I=I[y0:y1,x0:x1]; b_=bg-bg.mean(); c=I-I.mean(2,keepdims=True); pj=(c*b_).sum(2)/np.linalg.norm(b_)**2; m=~((np.abs(I-bg).sum(2)<110)|((pj>.62)&(I.max(2)>90)))
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); I=I.astype(np.float32)
    if k=='c7': h=cv2.cvtColor(np.clip(I,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV); z=(h[...,1]>90)&(h[...,2]>110)&(h[...,0]>75)&(h[...,0]<100); h[...,0][z]=136; h[...,1][z]=130; h[...,2][z]=np.minimum(255,h[...,2][z].astype(int)+20); I=cv2.cvtColor(h,cv2.COLOR_HSV2BGR).astype(np.float32)
    if k=='t': I=I*np.array([.9,.60,.70])
    p=cv2.resize(np.dstack([I*m[...,None],m]).astype(np.float32),(32,64),interpolation=cv2.INTER_AREA); c=p[...,:3]/np.maximum(p[...,3:],1e-3); c=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),.9))*.7,0,255); al=p[...,3]>.45
    q=c[al].astype(np.float32); cv2.setRNGSeed(3); _,lb,ce=cv2.kmeans(q,min(26,len(q)),None,(3,25,.4),2,cv2.KMEANS_PP_CENTERS); o=np.zeros((64,32,4),np.uint8); o[al,:3]=ce[lb[:,0]]; o[al,3]=255
    g=np.vstack([o[-2:],o,o[:2]]); d=cv2.dilate(g[...,3],cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))); v=(d>0)&(g[...,3]==0); g[v]=(*ESC,255); return g[2:-2]
if __name__=='__main__':
    js=json.load(open(J+'mundos.json')); S=[]
    for k in (sys.argv[1:] or list(F)):
        d=terreno(k); d['esc']=combina(k,escada(k),'meio',1.6,False) if k in('c3','c4','c7') else escada(k); fogo={}
        for i,q in enumerate(M[k]):
            o,c=movel(*q); o=combina(k,o,f'p{i}',2.6,False) if k in('c3','c4','c6','c7') else o; d[f'p{i}']=o
            if c is not None and c[...,3].any(): yy,xx=np.where(c[...,3]>0); d[f'f{i}']=c[yy.min():yy.max()+1,xx.min():xx.max()+1]; fogo[str(i)]=[int(xx.min())+1,int(yy.min())+1]
        A=np.zeros((1400,512,4),np.uint8); x=y=1; ln=0; R={}
        for n,f in sorted(d.items(),key=lambda t:-t[1].shape[0]):
            h,w=f.shape[:2]
            if x+w+1>512: x=1; y+=ln+2; ln=0
            A[y:y+h,x:x+w]=f; R[n]=[x,y,w,h]; x+=w+2; ln=max(ln,h)
        A=A[:y+ln+1]; cv2.imwrite(J+f'mundo_{k}.png',np.repeat(np.repeat(A,3,0),3,1),[cv2.IMWRITE_PNG_COMPRESSION,9]); R['fogo']=fogo; R['luz']=LZ[k]; js[k]=R
        # previa: uma sala pequena
        V=np.full((230,420,3),(70,52,48),np.uint8)
        def cola(f,X,Y,_V=V):
            h,w=f.shape[:2]; a=max(0,Y); b=max(0,X); hh=min(h,V.shape[0]-Y); ww=min(w,V.shape[1]-X); g=f[a-Y:hh,b-X:ww]; z=V[a:Y+hh,b:X+ww]; v=g[...,3]>0; z[v]=g[v][...,:3]
        X=4
        for i in range(8):
            f=d[f'p{i}']
            if i in (0,3,6,2): cola(f,X,160-f.shape[0]+2); (str(i) in fogo) and cola(d[f'f{i}'],X+fogo[str(i)][0],160-f.shape[0]+2+fogo[str(i)][1]); X+=f.shape[1]+8
        for i in range(1,11): cola(d['meio'][:,(i%8)*32:(i%8)*32+32],i*32+8,154); cola(d['corpo'][:32,(i%6)*32:(i%6)*32+32],i*32+8,192); cola(d['corpo'][32:64,(i%6)*32:(i%6)*32+32],i*32+8,224)
        [cola(d['base'][:,(i%4)*32:(i%4)*32+32],300+(i-1)*32,20) for i in range(1,4)]; cola(d['le'][:32],40,192); cola(d['ld'][:32],8+10*32+22,192); cola(d['esq'][:, :24],32,154); cola(d['dir'][:,16:],8+10*32+16,154)
        cola(d['esc'],268,90); cola(d['pe'][:34,:38],300-6,60); cola(d['pm'][:34,32:64],332,60); cola(d['pd'][:34,18:],364,60); S.append(np.repeat(np.repeat(V,2,0),2,1)); print(k,A.shape,{n:v[2:] for n,v in R.items() if n[0]=='p'},fogo)
    json.dump(js,open(J+'mundos.json','w'),separators=(',',':')); 
    while len(S)%2: S.append(np.zeros_like(S[0]))
    cv2.imwrite('/tmp/ct.png',np.vstack([np.hstack(S[i:i+2]) for i in range(0,len(S),2)]))

"""Molduras da interface (9 partes), cenas da tela inicial, Ricky animado do titulo e mapas-mundi. Arte: pranchas do SpriteCook em sc/"""
import cv2,numpy as np,json
import itens6
from rotas import curva
UI='../jogo/arte/ui/'; J='../jogo/'
up=lambda f,k:np.repeat(np.repeat(f,k,0),k,1)
def e15(f): return cv2.resize(up(f,3),(f.shape[1]*3//2,f.shape[0]*3//2),interpolation=cv2.INTER_AREA)
def pecas():
    I=cv2.imread('sc/ui1.png',-1); I[I[...,3]<128]=0; n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate((I[...,3]>0).astype(np.uint8),np.ones((3,3))),connectivity=8); C=[]
    for i in range(1,n):
        if s[i,4]>300: f=I.copy(); f[l!=i]=0; y,x=np.where(f[...,3]>0); C.append((y.min(),x.min(),f[y.min():y.max()+1,x.min():x.max()+1]))
    r1=sorted([c for c in C if c[0]<60],key=lambda c:c[1]); r2=sorted([c for c in C if 60<=c[0]<195 and c[0]>150],key=lambda c:c[1]); r3=sorted([c for c in C if c[0]>=195],key=lambda c:c[1]); L=r1+r2+r3; assert len(L)==10,len(L)
    for n,(_,_,f) in zip(['m_painel','m_caixa','m_botao','m_ouro','m_aperta','m_off','m_barra','m_slot','m_medalha','m_faixa'],L): g=e15(f); cv2.imwrite(UI+n+'.png',g); print(n,g.shape)
    t=itens6.tudo()
    for a,b in (('i_play','__play'),('i_disquete','__disquete'),('coroa','__coroa'),('i_cadeado','__cadeado')): cv2.imwrite(UI+a+'.png',up(t[b][0][0],2))
def cenas():
    for w in range(1,10):
        I=cv2.imread('sc/cena1_a.png' if w==1 else f'sc/cena{w}_b.png')[...,:3]; cv2.imwrite('/tmp/f.webp',up(I,3),[cv2.IMWRITE_WEBP_QUALITY,101]); open(J+f'fundos/tela_{w}.fundo','wb').write(open('/tmp/f.webp','rb').read())
        h,wd=I.shape[:2]; yy,xx=np.mgrid[:h,:wd].astype(np.float32); a=np.clip((115-np.hypot(xx*.8,yy*1.15))/26,0,1); O=np.dstack([I,(a*255).astype(np.uint8)])[:110,:150]; b=np.dstack([I[:,::-1],(a*255).astype(np.uint8)])[:110,:150]; cv2.imwrite(UI+f'copa_{w}.png',up(np.hstack([O,b]),3))
        c=cv2.imread(UI+f'cartao_{w}.png',-1); H,W=c.shape[:2]; k=I[60:250]; r=W/H; cw=int(190*r); x=max(0,480-cw-10); k=k[:,x:x+cw]; cv2.imwrite(UI+f'cartao_{w}.png',cv2.resize(k,(W,H),interpolation=cv2.INTER_AREA))
def ricky():
    S=cv2.imread('sc/ricky_titulo.png',-1); w=640; o=[]
    for i in range(16):
        f=S[:,i*w:(i+1)*w].copy(); a=(f[...,3]>100).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(1-a,connectivity=4)
        for j in range(1,n): # furo fechado (dente que saiu transparente) volta a ser branco
            if s[j,4]<9000 and s[j,0]>0 and s[j,1]>0 and s[j,0]+s[j,2]<w and s[j,1]+s[j,3]<f.shape[0]: f[l==j]=(250,250,250,255)
        o.append(cv2.resize(f,(480,312),interpolation=cv2.INTER_AREA))
    cv2.imwrite(UI+'ricky_vivo.png',np.vstack([np.hstack(o[i:i+4]) for i in range(0,16,4)]))
D=1600/909.5; d=lambda L:{k:(x*D,y*D) for k,(x,y) in L.items()}
NOS=[{1:(154,662),2:(237,577),3:(443,511),14:(451,361),4:(557,452),5:(696,441),6:(798,549),7:(1013,425),8:(1190,407),9:(1306,468),10:(1314,321),11:(790,253),12:(1198,686),13:(1338,709)},
 d({1:(634,471),2:(708,417),3:(653,369),14:(749,335),4:(624,255),5:(586,213),6:(448,137),7:(356,322),8:(203,317),9:(141,202),10:(262,145),11:(627,166),12:(388,448),13:(241,414)}),
 d({1:(186,436),2:(304,404),3:(455,433),14:(245,335),4:(517,356),5:(577,313),6:(627,271),7:(572,215),8:(469,162),9:(523,126),10:(427,126),11:(761,211),12:(293,156),13:(195,190)}),
 d({1:(728,434),2:(564,432),3:(492,384),14:(393,439),4:(546,326),5:(672,242),6:(568,202),7:(433,182),8:(341,222),9:(225,246),10:(264,180),11:(660,135),12:(330,302),13:(286,382)}),
 d({1:(156,110),2:(214,175),3:(154,250),14:(393,216),4:(326,280),5:(390,338),6:(421,381),7:(623,443),8:(736,383),9:(665,317),10:(695,200),11:(488,256),12:(270,418),13:(154,434)}),
 d({1:(174,409),2:(364,442),3:(448,351),14:(592,426),4:(567,279),5:(411,236),6:(534,219),7:(715,296),8:(760,228),9:(706,158),10:(602,150),11:(305,198),12:(660,368),13:(726,451)}),
 d({1:(490,414),2:(387,372),3:(323,453),14:(326,327),4:(167,317),5:(89,277),6:(133,212),7:(272,160),8:(419,102),9:(527,207),10:(572,133),11:(194,105),12:(756,209),13:(817,150)}),
 d({1:(728,334),2:(664,272),3:(576,222),14:(644,155),4:(606,104),5:(480,127),6:(418,198),7:(420,310),8:(270,312),9:(200,253),10:(145,180),11:(508,362),12:(342,362),13:(199,377)}),
 d({1:(802,417),2:(735,357),3:(677,332),14:(790,304),4:(582,274),5:(478,320),6:(416,278),7:(342,310),8:(198,266),9:(319,193),10:(466,157),11:(650,196),12:(435,365),13:(557,430)})]
v1=lambda *p:[(x,y) for x,y in p]; v=lambda *p:[(x*D,y*D) for x,y in p]
# pontos por onde a estrada pintada passa; o que nao esta aqui e nao e vizinho direto vira salto
VIA=[{(1,2):v1((190,620)),(2,3):v1((330,560),(390,530)),(2,14):v1((240,520),(320,430),(350,390)),(14,4):v1((560,360),(640,370),(640,420)),(3,4):v1((500,480)),(4,5):v1((620,430)),(6,7):v1((860,530),(960,505),(1005,465)),(7,8):v1((1080,430),(1130,430)),(8,9):v1((1240,430)),(9,10):v1((1250,435),(1240,390),(1290,350)),(12,13):v1((1270,700)),(12,9):v1((1290,670),(1380,620),(1345,540)),(5,6):v1((740,490))},
 {(1,2):v((670,440)),(2,3):v((680,395)),(2,14):v((735,380)),(3,4):v((596,335),(590,290)),(14,4):v((730,283),(670,270)),(4,5):v((605,235)),(5,6):v((540,190),(500,150)),(6,7):v((420,170),(470,260),(410,300)),(7,8):v((280,300)),(8,9):v((130,315),(102,277),(110,225)),(9,10):v((200,180)),(12,13):v((310,440)),(12,9):v((241,414),(142,402),(95,340),(102,277))},
 {(1,2):v((240,430)),(2,3):v((390,410)),(2,14):v((250,390)),(3,4):v((580,430),(560,390)),(4,5):v((540,335)),(5,6):v((600,290)),(6,7):v((610,240)),(7,8):v((520,185)),(8,9):v((500,140)),(9,10):v((475,120)),(11,6):v((690,275)),(12,13):v((240,175)),},
 {(1,2):v((640,440)),(2,3):v((520,410)),(2,14):v((470,465)),(3,4):v((515,350)),(4,5):v((600,290)),(5,6):v((610,220)),(6,7):v((490,190)),(7,8):v((390,210)),(8,9):v((280,240)),(9,10):v((240,210)),(7,12):v((350,220),(380,270)),(12,13):v((330,345)),(12,9):v((250,300),(230,275))},
 {(1,2):v((200,140)),(2,3):v((170,215)),(2,14):v((290,195)),(14,4):v((370,250)),(4,5):v((360,310)),(5,6):v((410,360)),(6,7):v((500,430)),(7,8):v((680,420)),(8,9):v((700,350)),(9,10):v((597,260),(650,230)),(4,11):v((400,240)),(12,13):v((210,430))},
 {(1,2):v((250,440)),(2,3):v((410,390)),(3,4):v((520,310)),(4,5):v((480,300),(450,260)),(7,8):v((740,260)),(8,9):v((745,190)),(9,10):v((650,165)),(7,12):v((690,330)),(12,13):v((680,420))},
 {(1,2):v((440,390)),(2,3):v((370,420)),(2,14):v((360,345)),(3,4):v((200,450),(130,420),(110,350)),(14,4):v((270,370),(210,340)),(4,5):v((130,300)),(5,6):v((90,235)),(6,7):v((190,190)),(8,9):v((520,160)),(9,10):v((560,180)),(12,13):v((780,180)),(12,9):v((650,225)),(4,11):v((60,250),(140,200),(230,150))},
 {(1,2):v((690,300)),(2,3):v((620,250)),(2,14):v((680,200)),(14,4):v((640,130)),(4,5):v((540,120)),(5,6):v((440,160)),(6,7):v((400,250)),(7,8):v((340,300)),(8,9):v((230,285)),(9,10):v((180,215)),(7,12):v((390,350)),(12,13):v((270,390)),(12,9):v((280,330),(220,290))},
 {(1,2):v((770,390)),(2,3):v((700,350)),(2,14):v((770,340)),(3,4):v((630,300)),(4,5):v((540,290)),(5,6):v((440,300)),(6,7):v((380,295)),(7,8):v((260,290)),(8,9):v((250,230)),(9,10):v((400,175)),(12,13):v((500,400)),(14,4):v((740,260),(650,250))}]
CONEX=[(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,10),(2,14),(14,4),(4,11),(11,6),(7,12),(12,13),(12,9)]
QUE=[[(745,335,56,86),(940,580,90,140),(905,405,46,82),(960,295,64,50)],[(607,281,50,88),(721,281,50,95),(923,640,55,90),(1290,340,34,100),(1495,505,34,190)],[(830,290,60,90)],[(1015,480,55,80)],[(930,240,60,90),(240,410,34,80),(1360,390,40,110),(1200,700,36,90)],[(1120,330,70,90),(255,770,34,70),(790,790,30,60),(1445,560,40,90)],[(735,280,60,90),(575,130,40,60),(420,500,60,100)],[(455,370,70,120),(1165,360,60,70),(660,240,60,70)],[(405,365,55,110),(720,270,40,80),(910,260,40,80),(930,540,50,70)]]
def mapas():
    M={}; R={}
    for w in range(9):
        I=cv2.imread(f'sc/mapa{w+1}_a.png')[...,:3]; I=cv2.resize(I,(1024,576),interpolation=cv2.INTER_AREA).astype(np.float32); I=np.clip(I+(I-cv2.GaussianBlur(I,(0,0),.9))*.55,0,255).astype(np.uint8); cv2.imwrite('/tmp/f.webp',up(I,2),[cv2.IMWRITE_WEBP_QUALITY,96]); open(J+f'fundos/mapa_{w+1}.fundo','wb').write(open('/tmp/f.webp','rb').read()); cv2.imwrite(f'sc/mk{w+1}.png',I)
        k=1672/1600; n={a:(x*k,y*k) for a,(x,y) in NOS[w].items()}; T=[]
        for a,b in CONEX:
            vi=VIA[w].get((a,b)); L=curva([n[a],*[(x*k,y*k) for x,y in vi],n[b]]) if vi else [n[a],n[b]]; T.append(dict(a=a,b=b,j=0 if vi else 1,p=[[round(float(x)),round(float(y))] for x,y in L]))
        q=cv2.cvtColor(I,cv2.COLOR_BGR2HSV); az=((q[...,0]>78)&(q[...,0]<112)&(q[...,1]>90)&(q[...,2]>120)); az[:180]=0; yy,xx=np.where(cv2.erode(az.astype(np.uint8),np.ones((3,7)))>0); g=np.random.default_rng(w); s=g.choice(len(yy),min(60,len(yy)),replace=False) if len(yy) else []
        M[w]=dict(nos={str(a):[round(x),round(y)] for a,(x,y) in n.items()},trilhas=T,agua=[[int(xx[i]*1672/1024),int(yy[i]*1672/1024)] for i in s],esp=int(w in(1,3,7)))
    json.dump(M,open(J+'fases/mapas.json','w'),separators=(',',':'))
    v=[]
    for w in range(9):
        I=cv2.imread(f'sc/mk{w+1}.png'); s=1024/1672
        for t in M[w]['trilhas']: cv2.polylines(I,[np.int32(np.array(t['p'])*s)],False,(0,0,255) if t['j'] else (255,255,0),2)
        for a,(x,y) in M[w]['nos'].items(): cv2.putText(I,a,(int(x*s)-6,int(y*s)+5),0,.6,(0,0,0),4); cv2.putText(I,a,(int(x*s)-6,int(y*s)+5),0,.6,(255,255,255),1)
        for x,y,ww,h in QUE[w]: cv2.rectangle(I,(int(x*.64),int(y*.64)),(int((x+ww)*.64),int((y+h)*.64)),(255,0,255),1)
        v.append(I[:,:1024])
    cv2.imwrite('/tmp/a.jpg',np.vstack([np.hstack(v[i:i+2]) for i in (0,2,4)])); cv2.imwrite('/tmp/b.jpg',np.vstack([np.hstack(v[6:8]),np.hstack([v[8],v[8]*0])]))
def bracos():
    S=cv2.imread('sc/bracos_anim.png',-1); n=12; w=S.shape[1]//n; o=[]
    for i in range(n):
        f=S[:,i*w:(i+1)*w].copy(); a=(f[...,3]>100).astype(np.uint8); m,l,s,_=cv2.connectedComponentsWithStats(1-a,connectivity=4)
        for j in range(1,m):
            if s[j,4]<4000 and s[j,0]>0 and s[j,1]>0 and s[j,0]+s[j,2]<w and s[j,1]+s[j,3]<f.shape[0]: f[l==j]=(250,250,250,255)
        o.append(f)
    print('bracos',o[0].shape); cv2.imwrite(UI+'ricky_bracos_vivo.png',np.vstack([np.hstack(o[i:i+4]) for i in range(0,12,4)]))
if __name__=='__main__': bracos(); pecas(); cenas(); ricky(); mapas()

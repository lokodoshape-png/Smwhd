"""Ricky Mineiro com a picareta: carregada no ombro com as duas maos, e o golpe em 7 quadros. Tudo na grade de 1 pixel de arte, com pecas do proprio Ricky"""
import cv2,numpy as np
from pecas91 import _m,_H,PA,SO,AG,tira,limpa,tela,poe,fecha,solta,corta,corpo_pa,br_e,br_d,br_dir,so_corpo
def mi(n,i=0): q=_m['mineiro_'+n]['q'][i]; h=_H[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])][::2,::2].copy(); h[h[...,3]<=100]=0; h[h[...,3]>0,3]=255; return h,int(q[4]//2)
_I=cv2.imread('/home/claude/rw/jogo/arte/itens.png',-1); _q=_m['picareta']['q'][0]; PIC=_I[_q[1]:_q[1]+126,_q[0]:_q[0]+126][1::3,1::3].copy(); PIC[PIC[...,3]<=100]=0; PIC[PIC[...,3]>0,3]=255
def cabeca(n,i=0,cx=0):
    M,_=mi(n,i); R={'parado':PA,'soco':SO,'agacha':AG}[n]; d=M.shape[0]-R.shape[0]; b={'parado':((0,0,60,28+d),(14,29+d,35,33+d)),'soco':((0,0,60,26+d),(13,27+d,38,28+d),(17,29+d,36,33+d)),'agacha':((0,0,60,26+d),(17,27+d,41,30+d),(19,31+d,36,33+d))}[n]; return tira(M,*b),d
def gira(g,esp=False):
    """gira a picareta em torno da empunhadura (14,28 na peca) e devolve ja na grade; esp = virada para tras"""
    S=PIC[:,::-1] if esp else PIC; px,py=(27,28) if esp else (14,28); N=70; B=np.zeros((N*4,N*4,4),np.uint8); S4=cv2.resize(S,None,fx=4,fy=4,interpolation=0); Mt=cv2.getRotationMatrix2D((px*4+2,py*4+2),-g,1); Mt[:,2]+=[35*4-px*4,35*4-py*4]; O=cv2.warpAffine(S4,Mt,(N*4,N*4),flags=cv2.INTER_NEAREST)[2::4,2::4].copy(); O[O[...,3]<=100]=0
    if g%90: # refaz o contorno escuro que o giro comeu
        a=(O[...,3]>0).astype(np.uint8); b=(a>0)&(cv2.erode(a,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))==0); O[b,:3]=(30,18,24)
    return O
def pernas(n,i):
    M,ax=mi(n,i); H=M.shape[0]; hsv=cv2.cvtColor(M[...,:3],cv2.COLOR_BGR2HSV); y,x=np.mgrid[0:H,0:M.shape[1]]; a=M[...,3]>0; je=a&(hsv[...,0]>95)&(hsv[...,0]<125)&(hsv[...,1]>80)&(hsv[...,2]>50)&(y>=H-22); sa=a&(y>=H-15)&(hsv[...,2]<190)&(hsv[...,0]<22)&(hsv[...,1]>120); k=(je|sa).astype(np.uint8); k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); k=(cv2.dilate(k,np.ones((3,3),np.uint8))>0)&a&(k|(hsv[...,2]<75)).astype(bool); L=np.zeros_like(M); L[k]=M[k]; return solta(L),ax,H
TOR=limpa(corpo_pa,(0,54,60,90)); PUN=tira(SO,(9,35,14,45))[35:46,9:15]
from bracos91 import braco,mao
def rig(cab,pe=None,by=0,hx=0,G=(27,50),th=154,golpe=False,cdx=0,cdy=0):
    """G = ponta de baixo do cabo; th = direcao do cabo em graus. As duas maos ficam sobre o cabo e os bracos saem dos ombros"""
    T=tela(130,130); ox,oy=44,36; C,d=cab; ax=21; r=np.radians(th); u=np.array([np.cos(r),-np.sin(r)]); g=np.array(G,float)+(hx,by)
    if pe is None: poe(T,limpa(tira(PA,(0,53,60,80)),(0,53,9,56),(34,53,46,56)),ox,oy)
    else: L,lx,H=pe; poe(T,L,ox+ax-lx,oy+PA.shape[0]-H)
    o=np.array([ox,oy]); s1=o+(12 if not golpe else 16,38)+(hx,by); s2=o+(31,38)+(hx,by); m1,m2=(g+u*9.5,g) if not golpe else (g,g+u*9.5)
    braco(T,s2,o+m2,lado=1,escuro=.86); poe(T,TOR,ox+hx,oy+by)
    esp=np.cos(r)<0; P=gira(135-th,True) if esp else gira(45-th,False); q=g+u*2; pp=(int(round(ox+q[0]))-35,int(round(oy+q[1]))-35)
    if esp: braco(T,s1,o+m1,lado=1)
    poe(T,P,*pp); poe(T,C,ox+hx+cdx,oy+by+cdy-d)
    if not esp: braco(T,s1,o+m1,lado=1)
    mao(T,o+m2,.92); mao(T,o+m1)
    return corta(solta(T),ox+ax,oy+PA.shape[0])
c0=cabeca('parado'); cs=cabeca('soco'); ca=cabeca('agacha')
def bob(n,i): return mi('parado')[0].shape[0]-mi(n,i)[0].shape[0]
OMBRO={}
OMBRO['mineiro_p_parado']=[rig(cabeca('parado',i),None,by=[0,0,1,1,1,0][i],cdy=[0,0,0,1,0,0][i]) for i in range(6)]
for n in ('anda','corre'): OMBRO['mineiro_p_'+n]=[rig(c0,pernas(n,i),by=max(0,min(3,bob(n,i))),cdy=i%4==2) for i in range(8)]
from pecas91 import PU,CA
def ar(S,box,dx,dy): L=tira(S,box); return L
def salto(S,box,dx,dy,cab,by):
    T=tela(130,130); 
    L=tira(S,box); H=S.shape[0]; return rig(cab,(L,dx,H+dy),by=by)
OMBRO['mineiro_p_pula']=[salto(PU,(8,59,55,95),30,0,cs,-8)]; OMBRO['mineiro_p_cai']=[salto(CA,(18,59,72,95),39,0,cs,-6)]
OMBRO['mineiro_p_agacha']=[rig(ca,None,by=4,cdx=-2)]
G=[dict(cab=cs,hx=-1,G=(26,48),th=146),dict(cab=cs,by=-1,hx=-2,G=(28,43),th=134),dict(cab=cs,golpe=True,hx=1,G=(37,40),th=66),dict(cab=cs,by=1,golpe=True,hx=2,G=(38,43),th=12),dict(cab=cs,by=3,golpe=True,hx=4,G=(37,43),th=-20),dict(cab=cs,by=4,golpe=True,hx=4,G=(37,43),th=-22),dict(cab=cs,by=2,golpe=True,hx=3,G=(36,43),th=-6)]
OMBRO['mineiro_p_golpe']=[rig(**z) for z in G]; K_M=.635*2

# ---- ninja: katana na mao; submarino: lancador de arpao
def he(c): return (int(c[4:],16),int(c[2:4],16),int(c[:2],16),255)
def arte(ls,pal): return np.array([[he(pal[c]) if c!='.' else (0,0,0,0) for c in l.ljust(max(map(len,ls)),'.')] for l in ls],np.uint8)
KAT=arte(["......kk.........................","kkkkkkkgkkkkkkkkkkkkkkkkkkkkkkk..","krprprpkGwwwwwwwwwwwwwwwwwwwwwwk.","kprprprkGsssssssssssssssssssssswk","kkkkkkkgkkkkkkkkkkkkkkkkkkkkkkkk.","......kk........................."],{'k':'17121f','r':'c43a8c','p':'5a2450','g':'e8b13a','G':'ffe27a','w':'f4f8ff','s':'8fa3c4'})
ARP=arte(["............................k...","..kkkkkkkkkkkkkkkkkk........kk..",".kbBBBBBBBBBBBBBBBBkkkkkkkkkkwk.","kbkkbbbbbbbbbbbbbbbbkssssssssswwk",".kkkkbbkkkkkkkkkkbbkkkkkkkkkkwk.","...kyyk........kkk..........kk..","...kyyk.....................k...","...kkkk........................."],{'k':'161a26','b':'39607e','B':'76b4d2','y':'e0a02c','s':'a9b8c8','w':'eef6ff'})
def vira(S,g,px,py):
    if g==0: N=70; O=np.zeros((N,N,4),np.uint8); poe(O,S,35-px,35-py); return O
    N=70; S4=cv2.resize(S,None,fx=4,fy=4,interpolation=0); Mt=cv2.getRotationMatrix2D((px*4+2,py*4+2),-g,1); Mt[:,2]+=[140-px*4,140-py*4]; O=cv2.warpAffine(S4,Mt,(N*4,N*4),flags=cv2.INTER_NEAREST)[2::4,2::4].copy(); a=(O[...,3]>0).astype(np.uint8); b=(a>0)&(cv2.erode(a,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))==0); O[b,:3]=(31,18,23); return O
def de(pre,n,i=0): q=_m[pre+'_'+n]['q'][i]; f=_m[pre+'_'+n]['folha']; assert f=='heroi'; h=_H[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])][::2,::2].copy(); h[h[...,3]<=100]=0; h[h[...,3]>0,3]=255; return h
def arma(pre,n,S,g,px,py,mx,my,mao=6,dx=0):
    """corpo inteiro + arma na mao (mx,my); a mao volta por cima do cabo"""
    M=de(pre,n); T=tela(150,130); ox,oy=40,40; poe(T,M,ox,oy); poe(T,vira(S,g,px,py),ox+mx-35,oy+my-35); m=tira(M,(mx-mao+1,my-mao+1,mx+mao-1,my+mao-1)); poe(T,m,ox,oy) if mao else 0; q=_m[pre+'_'+n]['q'][0]; return corta(T,ox+int(round((q[4] if n!='lanca' or pre!='ninja' else 59.6)/2))-dx,oy+M.shape[0])
OMBRO['ninja_p_golpe']=[arma('ninja','lanca',KAT,-100,4,3,66,38,5),arma('ninja','lanca',KAT,-62,4,3,66,38,5),arma('ninja','lanca',KAT,-14,4,3,66,38,5,3),arma('ninja','lanca',KAT,34,4,3,66,38,5,5),arma('ninja','lanca',KAT,52,4,3,66,38,5,4)]
OMBRO['submarino_p_tiro']=[arma('submarino','lanca',ARP,g,5,6,53,38,0 if 0 else 5,d) for g,d in ((0,0),(-9,-4),(-3,-2))]
_k=vira(KAT,0,16,3); OMBRO['katana_costas']=[corta(vira(KAT,128,16,3),35,35)]

# ---- versao em uso enquanto nao chega a arte nova: corpo ORIGINAL intocado, picareta nas costas e golpe com as poses originais
for k in [k for k in OMBRO if k.startswith('mineiro_p_')]: del OMBRO[k]
def orig(n,i,S=None,g=0,pg=(14,28),mx=0,my=0,atras=False):
    q=_m['mineiro_'+n]['q'][i]; M,ax=mi(n,i); T=tela(150,130); ox,oy=45,42; P=None
    if S is not None: P=(vira(S,g,*pg),ox+mx-35,oy+my-35)
    if P and atras: poe(T,*P)
    poe(T,M,ox,oy)
    if P and not atras: poe(T,*P); poe(T,tira(M,(mx-5,my-5,mx+4,my+4)),ox,oy)
    return corta(T,ox+ax,oy+M.shape[0])
_s=mi('soco')[0]; _f=mi('festa')[0]; print('soco',_s.shape,'festa',_f.shape,'agacha',mi('agacha')[0].shape)
OMBRO['pic_costas']=[(lambda S:(lambda ys,xs:(S[ys.min():ys.max()+1,xs.min():xs.max()+1].copy(),0,0))(*np.nonzero(S[...,3])))(PIC[:,::-1])]; OMBRO['pic_costas']=[(OMBRO['pic_costas'][0][0],17,16)]
OMBRO['mineiro_p_golpe']=[orig('festa',0,PIC,-62,(14,28),56,31,True),orig('soco',0,PIC,-22,(14,28),49,43),orig('soco',0,PIC,28,(14,28),49,43),orig('soco',0,PIC,66,(14,28),49,43),orig('soco',0,PIC,52,(14,28),49,43)]
if __name__=='__main__':
    R=[]
    for k,v in OMBRO.items():
        L=[]
        for S,ax,ay in v:
            c=np.full((118,120,3),130,np.uint8); T=np.zeros((118,120,4),np.uint8); poe(T,S,60-ax,112-ay); a=T[...,3]>0; c[a]=T[a][:,:3]; L.append(c)
        while len(L)<8: L.append(np.full((118,120,3),130,np.uint8))
        R.append(np.hstack(L))
    cv2.imwrite('/tmp/gr.png',cv2.resize(np.vstack(R),None,fx=2,fy=2,interpolation=0))

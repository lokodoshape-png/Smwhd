"""munição própria de cada inimigo: pixel art arredondado, contorno escuro, 6 quadros. Sai em arte/tiros13.png"""
import numpy as np,cv2,json
A='/home/claude/rw/jogo/arte/'; he=lambda s:np.array([int(s[i:i+2],16) for i in(4,2,0)],np.uint8); TAU=2*np.pi; N=6; F={}
def tela(w,h): y,x=np.mgrid[0:h,0:w].astype(float); return x+.5-w/2,y+.5-h/2,np.zeros((h,w,4),np.uint8)
def pinta(S,M,ps,niv): # ps escuro->claro ; niv índice por pixel; contorno na cor 0
    P=np.stack([he(c) for c in ps.split()]); S[M,:3]=P[np.clip(niv,1,len(P)-1).astype(int)][M]; S[M,3]=255; m=(S[...,3]>0).astype(np.uint8); d=cv2.dilate(m,np.uint8([[0,1,0],[1,1,1],[0,1,0]]))>0; b=d&(m==0); S[b,:3]=P[0]; S[b,3]=255
def esfera(ps,r,t,esq=0,fator=1.0):
    x,y,S=tela(int(r*2+6),int(r*2+6)); d=np.hypot(x/(1+esq),y*(1+esq)); l=(-x-y)/r; n=np.where(l>.75,4,np.where(l>-.1,3,np.where(l>-.75,2,1))); pinta(S,d<r,ps,n); return S,x,y,d
for f in range(N):
    t=TAU*f/N; q=lambda k:F.setdefault(k,[])
    # espinho do cacto: agulha verde de ponta clara
    x,y,S=tela(26,9); w=(1-np.clip((x+9)/19,0,1))*2.4+.3; M=(np.abs(y)<w)&(x>-10)&(x<11); pinta(S,M,'14340c 3c8c24 70c43c d0f08c fffce0',np.where(x>6,4,np.where(y<0,3,2))); q('t_espinho').append(S)
    # veneno do ferrão: gota roxa e verde que balança
    x,y,S=tela(20,24); r=6.2+.5*np.sin(t); cy=2.5; M=(np.hypot(x,(y-cy))<r)|((np.abs(x)<np.clip((y+10)*.62,0,6))&(y<cy)&(y>-10)); pinta(S,M,'2c0838 6c1c84 b038c8 9cf048 f4ffc8',np.where((x+2)**2+(y-1)**2<5,4,np.where(y>4+1.5*np.sin(x+t),1,np.where(x<0,3,2)))); q('t_veneno').append(S)
    # poça de veneno: bolha que sobe
    x,y,S=tela(44,14); M=(x/20)**2+((y-3)/(3.4+.3*np.sin(t)))**2<1; bx=[-10,2,11][f//2]; br=1.6+(f%2)*1.4; M|=np.hypot(x-bx,y-1)<br+1; pinta(S,M,'2c0838 6c1c84 b038c8 9cf048 f4ffc8',np.where(np.hypot(x-bx,y-1)<br,3,np.where((y<2)&(np.sin(x*.7+t)>.1),3,np.where(y<4,2,1)))); q('t_poca').append(S)
    # magma do caranguejo: gosma acesa com rabinho
    x,y,S=tela(24,24); M=(np.hypot(x,y-2)<7+.6*np.sin(t*2))|(np.hypot(x-2*np.sin(t),y+6)<3.6)|(np.hypot(x-3*np.sin(t+1),y+10)<1.8); pinta(S,M,'5a0c08 c83008 fc7c14 ffc840 fff8c0',np.where(np.hypot(x+1,y-1)<2.6,4,np.where(np.hypot(x,y-2)<4.6,3,np.where(y<6,2,1)))); q('t_magma').append(S)
    # rocha do vulcão: pedra redonda com rachadura acesa, girando
    x,y,S=tela(26,26); a=np.arctan2(y,x)-t; d=np.hypot(x,y); R=8.6+.9*np.sin(a*3)+.5*np.sin(a*5+1); v=np.abs(np.sin(a*1.5)*d*.6-2+np.sin(d))<.75; n=np.where(-x-y>5,3,np.where(-x-y>-6,2,1)); pinta(S,d<R,'140808 38242a 5c4448 8c7470',n); S[v&(d<R-1.5),:3]=he('ff9020'); S[v&(d<R-4.5),:3]=he('ffe070'); q('t_rocha').append(S)
    # semente da planta: caroço com folhinha girando
    x,y,S=tela(24,24); c,s=np.cos(t),np.sin(t); u=x*c+y*s; w=-x*s+y*c; M=(u/7.5)**2+(w/5.2)**2<1; pinta(S,M,'2c1404 7c4414 b87830 e8b868 fff0c0',np.where(w<-2,4,np.where(w<1,3,np.where(w<3,2,1)))); fo=((u+9)/4)**2+((w+1)/2)**2<1; S[fo]=[*he('58b030'),255]; q('t_caroco').append(S)
    # olhar do olho flutuante: anel de íris
    x,y,S=tela(24,24); d=np.hypot(x,y); r=7.6+1.2*np.sin(t); pinta(S,(d<r)&(d>r-4.2),'200834 6820a0 b050e8 f0a8ff',np.where(d>r-1.6,2,np.where(np.sin(np.arctan2(y,x)*4+t)>0,3,1))); m=d<2.2; S[m]=[*he('f8d8ff'),255]; q('t_olhar').append(S)
    # laser do robô
    x,y,S=tela(38,11); M=(np.abs(y)<3.1-.5*(f%2))&(np.abs(x)<16-np.abs(y)*1.5); pinta(S,M,'5c0418 e01838 ff7060 fff0e8',np.where(np.abs(y)<1.2,3,np.where(np.abs(y)<2.2,2,1))); q('t_laser').append(S)
    # peixe do pinguim, batendo o rabo
    x,y,S=tela(32,20); ra=2.6*np.sin(t); M=((x-2)/9.5)**2+(y/5)**2<1; M|=(x<-6)&(x>-13)&(np.abs(y-ra*(-(x+6))/7)<(-(x+6))*.75+.8); pinta(S,M,'0c2448 2c68a4 58a8dc a8e0f4 ffffff',np.where(y>1.5,4,np.where(y>-1,3,np.where(x<-6,2,2)))); S[(np.abs(x-7.5)<1)&(np.abs(y+1.5)<1)]=[*he('0c1428'),255]; S[(np.abs(x-3)<.6)&(np.abs(y)<2.6)]=[*he('2c68a4'),255]; q('t_peixe').append(S)
    # bola de neve do boneco
    S,x,y,d=esfera('4878b0 a0c4e8 d4ecfc f4fcff ffffff',7.8,t); c=(np.hypot(x-4.5*np.cos(t),y-4.5*np.sin(t))<1.5)|(np.hypot(x+3.5*np.cos(t+1),y+3.5*np.sin(t+1))<1.1); S[c&(d<7)]=[*he('88b4e0'),255]; q('t_neve').append(S)
    # bola de sorvete com cobertura e granulado
    S,x,y,d=esfera('5c1838 d85890 f490b8 ffc4dc fff0f8',8.4,t); c=(d<8.2)&(y<-1.5+1.6*np.sin(x*.9+t)); S[c,:3]=he('6c3418'); S[c&(x+y<-6),:3]=he('a86434'); 
    for i,co in enumerate(('ffd840','60e0ff','8cf070')): a=t+i*2.1; m=np.hypot(x-4*np.cos(a),y+4.4-1.4*np.sin(a))<1; S[m&c,:3]=he(co)
    q('t_sorvete').append(S)
    # pena da coruja, virando no ar
    x,y,S=tela(28,12); w=3.6*np.abs(np.cos(t/2))+1.0; M=(np.abs(y)<w*np.sqrt(np.clip(1-((x-1)/11)**2,0,1))); pinta(S,M,'24140c 6c4828 a87848 e0bc88 fff0d0',np.where(np.abs(y)<.6,4,np.where((x*.8+np.abs(y)*1.2)%4<1,1,np.where(y<0,3,2)))); S[(np.abs(y)<.6)&(x<-9)]=[*he('e0bc88'),255]; q('t_pena').append(S)
    # bala da torre: ferro com pavio aceso
    x,y,S=tela(26,28); Y=y-2; d=np.hypot(x,Y); l=-x-Y; pinta(S,d<8.4,'08080c 24283c 444c68 7c88a8 e8f0ff',np.where(l>8,4,np.where(l>3,3,np.where(l>-5,2,1)))); S[(np.abs(x-4)<1.2)&(Y<-7)&(Y>-11)]=[*he('a8783c'),255]; k=np.hypot(x-4-np.sin(t),Y+11.5)<2.2+.6*np.sin(t*2); S[k]=[*he('ff8c1c'),255]; S[np.hypot(x-4-np.sin(t),Y+11.5)<1.1]=[*he('fff4a0'),255]; q('t_bala').append(S)
    # raio da nuvem: caindo em pé
    x,y,S=tela(18,46); z=3.4*np.where(((y+23)//7+f)%2>0,1,-1)*(1-np.abs(((y+23)%7)/3.5-1)); M=(np.abs(x-z)<2.6)&(np.abs(y)<21); pinta(S,M,'1c40a0 58b0ff c8f0ff ffffff',np.where(np.abs(x-z)<1.2,3,2)); q('t_raio').append(S)
    # caco de cristal devolvido pelo tatu
    x,y,S=tela(24,24); c,s=np.cos(t),np.sin(t); u=x*c+y*s; w=-x*s+y*c; M=np.abs(u)/9.5+np.abs(w)/5<1; pinta(S,M,'201058 5838c0 9080f4 70f0ff ffffff',np.where((u<0)&(w<0),4,np.where(w<0,3,np.where(u<0,2,1)))); q('t_caco').append(S)
    # osso do esqueleto, bumerangue
    x,y,S=tela(30,30); c,s=np.cos(t/1),np.sin(t/1); u=x*c+y*s; w=-x*s+y*c; M=(np.abs(u)<8)&(np.abs(w)<2.1); 
    for a in(-9,9):
        for b in(-2.6,2.6): M|=np.hypot(u-a,w-b)<3.1
    pinta(S,M,'2c2438 988ca0 d8d0d4 ffffff',np.where(w<-.6,3,np.where(w<1.6,2,1))); q('t_osso').append(S)
    # faixa da múmia: fita ondulando
    x,y,S=tela(42,18); o=3.4*np.sin(x*.32-t)*np.clip((18-x)/30,.15,1); M=(np.abs(y-o)<3.0)&(np.abs(x)<19); pinta(S,M,'3c2814 a88850 d8c08c f8ecc4',np.where((x+f*2)%7<1,1,np.where(y-o<-.5,3,2))); q('t_faixa').append(S)
    # sopro do dragãozinho: língua de fogo
    x,y,S=tela(36,24); u=(x+15)/30; W_=np.clip(np.sin(np.clip(u,0,1)*np.pi*.82)*8.5+1.2*np.sin(x*.8-t*2),0,11); M=(np.abs(y-1.3*np.sin(x*.4-t))<W_)&(x>-15)&(x<15); pinta(S,M,'8c1404 e84408 ff9820 ffd84c fffce0',np.where(np.abs(y)<W_*.28,4,np.where(np.abs(y)<W_*.55,3,np.where(np.abs(y)<W_*.8,2,1)))); q('t_sopro').append(S)
import tiros_hf
for k in tiros_hf.P: F[k]=tiros_hf.quadros(k)
_c=tiros_hf.comps()
for k in tiros_hf.P2: F[k]=tiros_hf.quadros2(k,_c)
W=512; X=Y=1; lin=0; pos={}; 
C=[]
for k,L in F.items():
    for i,S in enumerate(L):
        h,w=S.shape[:2]
        if X+w+1>W: X=1; Y+=lin+1; lin=0
        pos.setdefault(k,[]).append([X,Y,w,h]); C.append((X,Y,S)); X+=w+1; lin=max(lin,h)
O=np.zeros((Y+lin+1,W,4),np.uint8)
for a,b,S in C: O[b:b+S.shape[0],a:a+S.shape[1]]=S
cv2.imwrite(A+'tiros13.png',O); J=json.load(open(A+'sprites.json')); print(J['neve'],J['tiro_verde']['q'][0])
for k,L in pos.items(): J[k]={'folha':'tiros13','k':1.5,'q':[[x,y,w,h,w/2,h/2] for x,y,w,h in L]}
json.dump(J,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False)
B=np.zeros((*O.shape[:2],3),np.uint8)+np.uint8([110,80,70]); al=O[...,3:]/255; cv2.imwrite('/tmp/a.png',cv2.resize((B*(1-al)+O[...,:3]*al).astype(np.uint8),None,fx=3,fy=3,interpolation=0)); print(O.shape)

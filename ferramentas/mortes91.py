"""Efeitos das mortes de inimigos e chefes, desenhados quadro a quadro por campos de intensidade (receita: 8 quadros, cada um com forma propria, cores em degraus, cresce rapido e se parte no fim)"""
import cv2,math,numpy as np
S_=6
def cor(h,a=255): return (int(h[4:],16),int(h[2:4],16),int(h[:2],16),a)
def grade(w,h): y,x=(np.mgrid[0:h*S_,0:w*S_]+.5)/S_; return x-w/2,y-h/2
def baixa(v,w,h): return cv2.resize(np.clip(v,0,1.3).astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
def pinta(v,cs,lim):
    I=np.zeros((*v.shape,4),np.uint8)
    for c,l in zip(cs,lim): I[v>l]=cor(c)
    return I
FOGO=('7a120e','d8380e','ff8a1c','ffd23c','fffbe0'); L5=(.07,.22,.44,.68,.90)
P=[]; add=lambda n,o,k=1.5:P.append((n,o,k))
# pancada: estrela de impacto que abre num estalo e se parte
o=[]
for f in range(7):
    D=48; x,y=grade(D,D); r=np.hypot(x,y); a=np.arctan2(y,x); u=(f+1)/7; R=22*(1-(1-u)**3); p=.42+.58*np.abs(((a*8/math.tau+f*.13)%1)*2-1)**1.6; p*=1+.22*np.sin(a*3+f); den=max(0,(u-.35)/.65)*R*1.05
    v=np.minimum((R*p-r)/4,(r-den*p)/3.2+(1 if f<2 else 0))*(1.2-.6*u); o.append((pinta(baixa(v,D,D),('8a1a10','ff6a1c','ffc62e','fff08a','ffffff'),L5),24,24))
add('mt_pow',o)
# labareda em volta do corpo (laco de 8)
o=[]; rg=np.random.default_rng(3); fs=[(rg.uniform(-11,11),rg.uniform(.6,1.2),rg.uniform(0,1),rg.uniform(3.4,6.4)) for _ in range(30)]
for f in range(8):
    w,h=34,44; x,y=grade(w,h); v=np.zeros_like(x)
    for cx,vl,fa,rr in fs: u=(f/8+fa)%1; yy=18-u*36*vl; R=rr*(1-u)**.6*(1.25 if u<.5 else 1); xx=cx*(1-u*.55)+1.6*math.sin(u*9+fa*6); v+=np.clip(1-np.hypot(x-xx,(y-yy)*.66)/(R+.6),0,1)*.72
    o.append((pinta(baixa(v,w,h),FOGO,(.10,.28,.55,.85,1.15)),17,41))
add('mt_chama',o)
# bloco de gelo: inteiro, trincado, quase partido
o=[]
for f in range(3):
    w,h=40,42; I=np.zeros((h,w,4),np.uint8); K=cor('1c4a8c',235); cv2.rectangle(I,(2,1),(w-3,h-2),K,-1); I[1:3,2:4]=0; I[1:3,w-4:w-2]=0; a=cor('8fd6ff',150); I[2:h-2,3:w-3]=a; I[2:5,4:w-4]=cor('ffffff',235); I[5:7,4:w-4]=cor('c8efff',190); I[2:h-3,3:6]=cor('d8f4ff',215); I[h-6:h-2,3:w-3]=cor('4a9ce0',185); I[5:h-3,w-6:w-3]=cor('5fb0ec',180)
    for k in range(5): I[9+k,24+4-k]=cor('ffffff',235); I[10+k,24+4-k]=cor('ffffff',200)
    for k in range(9): I[24+k,16-k if 16-k>6 else 6]=cor('e8faff',200)
    if f:
        for pts in ([(20,1),(17,9),(23,15),(18,24)],[(18,24),(9,29),(5,38)],[(23,15),(33,19),(36,27)])[:3 if f==2 else 2]: cv2.polylines(I,[np.array(pts)],False,cor('ffffff',255),1); cv2.polylines(I,[np.array(pts)+[1,0]],False,cor('1c4a8c',255),1)
    if f==2: cv2.polylines(I,[np.array([(18,24),(26,31),(24,40)])],False,cor('1c4a8c',255),1); cv2.polylines(I,[np.array([(17,9),(7,12),(3,20)])],False,cor('ffffff',255),1)
    o.append((I,20,40))
add('mt_gelo',o)
def lasca(pts,cs,D=15):
    I=np.zeros((D,D,4),np.uint8); p=np.array(pts); cv2.fillPoly(I,[p],cor(cs[1])); m=p.mean(0).astype(int); cv2.fillPoly(I,[np.array([p[0],p[1],m])],cor(cs[0])); cv2.fillPoly(I,[np.array([p[-1],p[-2],m])],cor(cs[2])); cv2.polylines(I,[p],True,cor(cs[3]),1); return I
FO=[[(7,1),(11,6),(8,13),(3,8)],[(2,4),(9,2),(12,9),(6,12)],[(4,3),(10,5),(9,11)],[(3,6),(8,3),(11,7),(7,10)]]
add('mt_cristal',[(lasca(q,('ffffff','8fdcff','4a9ce0','1c4a8c')),7,7) for q in FO]); add('mt_pedra',[(lasca(q,('c9c4bc','938c84','5f5a58','2a2628')),7,7) for q in FO])
# choque: raios que correm em volta
o=[]
for f in range(6):
    w,h=50,56; I=np.zeros((h,w,4),np.uint8); g=np.random.default_rng(40+f)
    for b in range(4):
        a=g.uniform(0,math.tau); p=[np.array([w/2+math.cos(a)*g.uniform(4,9),h/2+math.sin(a)*g.uniform(6,14)])]
        for s in range(5): a+=(1 if s%2 else -1)*g.uniform(.9,1.7); p.append(np.clip(p[-1]+np.array([math.cos(a),math.sin(a)])*g.uniform(4,8),2,[w-3,h-3]))
        q=np.array(p).astype(int); cv2.polylines(I,[q],False,cor('d88a10'),3); 
        cv2.polylines(I,[q],False,cor('ffe04a'),2); cv2.polylines(I,[q],False,cor('ffffff'),1)
    o.append((I,25,50))
add('mt_raio',o)
# redemoinho
o=[]
for f in range(8):
    w,h=52,62; I=np.zeros((h,w,4),np.uint8)
    for y in range(h):
        u=1-y/h; R=5+18*u**1.15; cx=w/2+3.2*math.sin(y*.13+f/8*math.tau)
        for x in range(w):
            d=(x+.5-cx)/R
            if abs(d)<1:
                a=math.asin(d); s=((a/math.pi*1.35+y*.085-f/8)%1); 
                if s<.42 or abs(d)>.86: I[y,x]=cor(('ffffff','dff2ff','a8cdf0','6f9ad0')[0 if s<.12 else 1 if s<.26 else 2 if s<.42 else 3],255 if s<.42 else 210)
    o.append((I,26,60))
add('mt_vento',o)
# corte: meia-lua que varre
o=[]
for f in range(6):
    D=72; x,y=grade(D,D); xx=x*.707+y*.707; yy=-x*.707+y*.707; u=(f+1)/6; c=-34+68*min(1,u*1.7); t0=-34+68*max(0,u*1.7-.7); larg=(3.4*(1-u)**.5+.35)*np.clip(1-((xx-(c+t0)/2)/(max(4,(c-t0))*.56))**2,0,1)
    v=(larg-np.abs(yy+ (xx/34)**2*5-2.5))/1.5; v[(xx>c)|(xx<t0)]=0; o.append((pinta(baixa(v,D,D),('4a2a8c','a88aff','e6dcff','ffffff'),(.10,.35,.62,.85)),36,36))
add('mt_corte',o)
# bolha: 4 balancando + 4 estourando
o=[]
for f in range(8):
    D=52; x,y=grade(D,D); 
    if f<4:
        q=f/4*math.tau; rx,ry=22+1.2*math.sin(q),22-1.2*math.sin(q); r=np.hypot(x/rx,y/ry); I=np.zeros((D,D,4),np.uint8); b=baixa((r<1)*1.,D,D)>.5; bi=baixa((r<.93)*1.,D,D)>.5; bb=baixa((r<.84)*1.,D,D)>.5; I[b]=cor('2f7fd0',235); I[bi]=cor('8fdcff',150); I[bb]=cor('b8ecff',62)
        yy,xx=np.mgrid[0:D,0:D]-D/2+.5; I[(np.hypot(xx+9,yy+10)<4.2)&(np.hypot(xx+7,yy+8)>2.6)]=cor('ffffff',255); I[(np.abs(xx-10)<2)&(np.abs(yy-11)<1.2)]=cor('ffffff',220)
    else:
        u=(f-3)/4; a=np.arctan2(y,x); r=np.hypot(x,y); v=(1.5-np.abs(r-(20+4.5*u))/1.7)*(np.sin(a*10+f)>-.5+u*1.25); I=pinta(baixa(v,D,D),('2f7fd0','8fdcff','ffffff'),(.15,.5,.85))
    o.append((I,26,26))
add('mt_bolha',o)
# cinza, engrenagem, tecla
def tx(l,c): return np.array([[c.get(z,(0,0,0,0)) for z in r] for r in l],np.uint8)
add('mt_cinza',[(tx(l,{'a':cor('6a6468'),'b':cor('3c383e'),'k':cor('1a181c')}),2,2) for l in (["kbk.","baab",".bbk"],[".ab","bbk","kk."],["ab","bk"])])
o=[]
for f in range(4):
    D=19; x,y=grade(D,D); r=np.hypot(x,y); a=np.arctan2(y,x)+f/4*math.tau/8; R=7.2+1.7*np.sign(np.sin(a*8)); k=baixa((r<R+.9)*1.,D,D)>.5; m=baixa((r<R-.3)*1.,D,D)>.5; I=np.zeros((D,D,4),np.uint8); I[k]=cor('1c1a22'); I[m]=cor('8d95a8'); yy,xx=np.mgrid[0:D,0:D]-D/2+.5; I[m&(xx+yy<-3)]=cor('d2dae8'); I[m&(xx+yy>4)]=cor('565c70'); I[np.hypot(xx,yy)<3.4]=cor('1c1a22'); I[np.hypot(xx,yy)<2.2]=0; o.append((I,9.5,9.5))
add('mt_engre',o)
I=np.zeros((17,17,4),np.uint8); I[1:16]=cor('1a1620'); I[:,1:16]=cor('1a1620'); I[0,0]=I[0,16]=I[16,0]=I[16,16]=0; I[1:16,1:16]=cor('8a8fa6'); I[1:13,2:15]=cor('eef0f8'); I[1,2:15]=cor('ffffff'); I[12,2:15]=cor('c2c7da'); add('mt_tecla',[(I,8.5,8.5)])
# cogumelo de fumaca e fogo
o=[]
for f in range(9):
    w,h=104,104; x,y=grade(w,h); u=f/8; g=np.random.default_rng(9); v=np.zeros_like(x); cal=np.zeros_like(x); top=44-72*(1-(1-u)**2); R=10+19*u**.6
    for k in range(26):
        a=k*2.4; q=(k%7)/7; bx=math.cos(a)*R*1.05*math.sqrt(q+.15); by=top+math.sin(a)*R*.52*math.sqrt(q+.15); rr=g.uniform(6,10)*(.55+.6*u)*(1.0 if u<.7 else 1.1-.5*(u-.7)/.3*((k%3)/1.0)); d=1-np.hypot(x-bx,y-by)/rr; v=np.maximum(v,d); cal=np.maximum(cal,np.where(d>0,1-np.hypot(x-bx+rr*.3,y-by+rr*.35)/(rr*1.2),0))
    for k in range(9):
        yy=44-(44-top)*k/9; rr=(5.5+2.2*math.sin(k*2+f)+ (4 if k<2 else 0))*(1 if u<.75 else 1.6-.8*u); d=1-np.hypot(x-2*math.sin(k*1.7+f*.7),y-yy)/rr; v=np.maximum(v,d); cal=np.maximum(cal,np.where(d>0,1-np.hypot(x+2,y-yy+2)/(rr*1.2),0))
    V,Cq=baixa(v,w,h),baixa(cal,w,h); I=np.zeros((h,w,4),np.uint8); fr=('fffbe0','ffd23c','ff8a1c','d8380e','7a120e') if u<.35 else ('ffd23c','ff8a1c','c8481c','6a3430','2e2228') if u<.62 else ('b8a8a0','8a7a78','5e5258','3c343c','1e1a22')
    a=V>.04; I[a]=cor(fr[4])
    for c,l in ((fr[3],.18),(fr[2],.36),(fr[1],.56),(fr[0],.76)): I[(V>.10)&(Cq>l)]=cor(c)
    if u>.8: yy,xx=np.mgrid[0:h,0:w]; I[((xx//3*7+yy//3*13)%11)<(u-.8)*32]=0
    o.append((I,52,98))
add('mt_cogu',o,2.25)
if __name__=='__main__':
    R=[]
    for n,o,k in P:
        r=[]
        for I,_,_ in o[:9]: b=np.full((108,108,3),(90,60,40),np.float32); h,w=I.shape[:2]; y,x=(108-h)//2,(108-w)//2; a=I[...,3:]/255.; b[y:y+h,x:x+w]=b[y:y+h,x:x+w]*(1-a)+I[...,:3]*a; r.append(cv2.resize(b.astype(np.uint8),None,fx=2,fy=2,interpolation=0))
        while len(r)<9: r.append(r[0]*0)
        R.append(np.hstack(r))
    cv2.imwrite('/tmp/mt.png',cv2.resize(np.vstack(R),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))

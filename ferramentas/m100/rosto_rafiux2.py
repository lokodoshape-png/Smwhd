"""rosto do Rafiux para o "RAFIUX apresenta": retrato gerado por modelo de imagem a partir da descrição dele (sem enviar a foto), passado para a grade de pixel art de verdade e ajustado à mão (barba rala, bigode fino, piscada)"""
import cv2,numpy as np,glob
I=cv2.imread('/home/claude/m100/src/rafiux_flux.webp'); K=8; N=128
Z=cv2.bilateralFilter(I,7,30,7).reshape(-1,3).astype(np.float32); cv2.setRNGSeed(3); _,l,c=cv2.kmeans(Z[::7],40,None,(3,40,.5),3,cv2.KMEANS_PP_CENTERS)
d=np.stack([((Z-q)**2).sum(1) for q in c],1).argmin(1).reshape(1024,1024); q=np.zeros((N,N),int)
for y in range(N):
    for x in range(N): q[y,x]=np.bincount(d[y*K+1:y*K+K-1,x*K+1:x*K+K-1].ravel()).argmax()
A=c[q].astype(np.uint8); hx=lambda s:np.uint8([int(s[4:6],16),int(s[2:4],16),int(s[0:2],16)])
yy,xx=np.mgrid[:N,:N]; hsv=cv2.cvtColor(A,cv2.COLOR_BGR2HSV); H,S,V=[hsv[...,i].astype(int) for i in range(3)]
# fundo: tudo que é o roxo do fundo ligado à borda, e o contorno roxo-claro vira a aura
fundo=((np.abs(A.astype(int)-A[2,2].astype(int)).sum(2)<46)).astype(np.uint8); f=fundo.copy(); m=np.zeros((N+2,N+2),np.uint8)
for p in ((0,0),(127,0),(0,100),(127,90)): 
    if f[p[1],p[0]]==1: cv2.floodFill(f,m,p,2)
al=(f!=2)
A0=A.copy(); PL=A[(H<20)&(S>60)&(S<130)&(V>235)]; PL=np.median(PL,0).astype(np.uint8)
marrom=(H<16)&(S>90)&(V>35)&(V<135)
pele,sombra,rala,linha=hx('f2be94'),hx('d9976c'),hx('b57a56'),hx('8a5638')
barba=marrom&(yy>=72)&(xx>=36)&(xx<=80)&~((yy<80)&(xx>=36)&(xx<71)); A[barba]=sombra; x_=(xx+yy)%2==0; A[barba&x_]=rala
big=marrom&(yy>=70)&(yy<80)&(xx>=36)&(xx<72); A[big]=PL
fino=big&(yy>=73)&(yy<=77)&(xx>=43)&(xx<=63); A[fino]=linha; A[fino&((xx+yy)%3==0)]=hx('a8704c')
for x,y in ((38,75),(39,76),(40,76),(68,71),(69,71),(67,72)): pass
esc=(V<40)&(yy>=70)&(yy<80)&(((xx>=36)&(xx<43))|((xx>63)&(xx<=70))); A[esc&(xx>39)&al]=PL
def boca(A,ri):
    for x in range(44,64): y=79+int(round(((x-54)/10.)**2*-2.2+1)); A[y,x]=hx('5a1a20')
    if ri:
        for x in range(46,63): y=79+int(round(((x-54)/10.)**2*-2.2+1)); A[y-1,x]=hx('5a1a20'); A[y,x]=hx('ffffff'); A[y+1,x]=hx('ffffff') if 48<x<61 else hx('5a1a20'); A[y+2,x]=hx('5a1a20') if 48<x<61 else A[y+2,x]
P=[A.copy(),A.copy()]; B=P[1]
# piscada: fecha o olho de perto, desce a sobrancelha
reg=(yy>=57)&(yy<=65)&(xx>=57)&(xx<=69); B[reg]=PL
for x in range(59,69): t=(x-63.5)/4.6; y=62-int(round((1-t*t)*2.4)); B[y,x]=hx('1a0c12'); B[y+1,x]=hx('1a0c12') if abs(t)<.85 else B[y+1,x]
for x in range(60,68): B[64,x]=sombra
boca(P[0],False); boca(P[1],True)
R=[]
for n,a in zip(('raf_rosto','raf_pisca'),P):
    o=np.dstack([a,np.where(al,255,0).astype(np.uint8)]); yb=yy>112; cort=(yy-112)/16.; o[...,3][(np.abs(xx-64)>62-26*np.clip(cort,0,1)**2)&yb]=0; o=o[:,::-1]; o=cv2.resize(o,None,fx=4,fy=4,interpolation=0); cv2.imwrite(f'/home/claude/rw/jogo/arte/ui/{n}.png',o); w=o[...,3:]/255.; R.append((o[...,:3]*w+np.array([32,8,13])*(1-w)).astype(np.uint8))
cv2.imwrite('/tmp/rr.png',cv2.resize(np.hstack(R),None,fx=1.6,fy=1.6,interpolation=0))

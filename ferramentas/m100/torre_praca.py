"""torre da praça vira peça separada: o Riky passa por trás dela. A antena, que vinha cortada na pintura, é redesenhada"""
import cv2,numpy as np,os,json
J='/home/claude/rw/jogo/'; f=J+'fundos/vale_11.fundo'; bk='/home/claude/rw/tools/chao_antes/vale_11_torre.webp'
if not os.path.exists(bk): open(bk,'wb').write(open(f,'rb').read())
a=cv2.imread(bk); X,Y=1270,520; S=2.4; hx=lambda s:np.array([int(s[i:i+2],16) for i in (4,2,0)])
T=lambda *p: np.int32([[x/S+X,y/S+Y] for x,y in p])
col=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(col,[T((420,350),(532,350),(545,425),(588,468),(580,535),(558,560),(572,680),(590,735),(598,785),(640,790),(665,825),(722,880),(712,935),(690,1000),(598,1055),(372,1055),(312,1000),(252,930),(244,880),(300,812),(345,780),(362,715),(396,680),(405,560),(372,505),(384,460),(425,418))],255)
sp=np.dstack([a,col])
# limpa a antena da pintura: ponte continua por baixo e o céu fecha dos lados
b=a.copy(); y0,y1=538,672
for y in range(y0,y1): 
    q=y0-1-((y-y0)%110); b[y,1436:1536]=a[q,1436:1536] if y<652 else b[y,1436:1536]
for y in range(y0,628):
    for x0,x1,xs in ((1404,1436,1360),(1536,1552,1580)): b[y,x0:x1]=a[y,xs:xs+x1-x0]
m=np.zeros(a.shape[:2],np.uint8); m[628:676,1396:1440]=255; m[628:676,1532:1548]=255; b=cv2.inpaint(b,m,5,cv2.INPAINT_TELEA)
cv2.imwrite('/tmp/v11.webp',b,[cv2.IMWRITE_WEBP_QUALITY,92]); os.replace('/tmp/v11.webp',f)
# antena nova, em grade de 3 pontos
G=3; w,h=64,52; D=np.zeros((h,w,4),np.uint8); yy,xx=np.mgrid[:h,:w]; an=np.deg2rad(-22); cx,cy=32,24
u=(xx-cx)*np.cos(an)+(yy-cy)*np.sin(an); v=-(xx-cx)*np.sin(an)+(yy-cy)*np.cos(an)
boca=(u/27)**2+(v/9.5)**2<=1; casco=(v>=0)&((u/27)**2+(v/21)**2<=1); tudo=boca|casco; ct=cv2.dilate(tudo.astype(np.uint8),np.uint8([[0,1,0],[1,1,1],[0,1,0]]))>0
def p(m,c): D[m]=[*hx(c),255]
p(ct,'1a1836'); p(casco,'8f93b8'); p(casco&(v>9),'6c6f98'); p(casco&(v>15),'4d4f78'); p(casco&(u<-8)&(v<12),'b9bddb'); p(boca,'f2f4ff'); dentro=(u/24)**2+(v/7.4)**2<=1; p(dentro,'59628f'); p(dentro&(v>-1.5),'7480b0'); p(dentro&(v>3),'9aa6d0'); r=np.abs((u/14)**2+(v/4.2)**2-1)<.17; p(r&dentro,'8a95c4')
fx,fy=32,7
for q in ((12,30),(51,16),(33,29)): cv2.line(D,q,(fx,fy),(*map(int,hx('2a2850')),255),1)
for R,c in ((5,'1a1836'),(4,'1fb6d8'),(3,'6fefff'),(1.6,'ffffff')): p((xx-fx)**2+(yy-fy)**2<=R*R,c)
D=cv2.resize(D,None,fx=G,fy=G,interpolation=0); H,W=D.shape[:2]; px,py=1470-W//2,532; z=D[...,3]>0; sp[py:py+H,px:px+W][z]=D[z]
ys,xs=np.nonzero(sp[...,3]); x0,x1,yy0,yy1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; cv2.imwrite(J+'arte/mapa/torre.png',sp[yy0:yy1,x0:x1]); print('TORRE',x0/1.5,yy0/1.5,(x1-x0)/1.5,(yy1-yy0)/1.5,'orbe',(px+fx*3)/1.5,(py+fy*3)/1.5)
o=b.copy(); al=sp[...,3:]>0; o=np.where(al,sp[...,:3],o); cv2.imwrite('/tmp/t.png',cv2.resize(np.hstack([b[400:1010,1200:1740],o[400:1010,1200:1740]]),None,fx=1.2,fy=1.2))

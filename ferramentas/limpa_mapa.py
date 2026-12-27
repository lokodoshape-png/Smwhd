import cv2,numpy as np
K='/home/claude/pack7/Ricky_World_WorldMap_Kit/01_REFERENCIA_COMPLETA/Area_Mapa.png'
a=cv2.imread(K); m=np.zeros(a.shape[:2],np.uint8); R=lambda x0,y0,x1,y1:cv2.rectangle(m,(x0,y0),(x1,y1),255,-1); P=lambda *p:cv2.fillPoly(m,[np.array(p,np.int32)],255)
R(28,0,470,158); R(0,275,68,368); R(1602,275,1672,365)            # placa e setas
P((200,412),(200,335),(222,312),(262,312),(294,335),(294,390),(300,415),(270,418),(225,418)) # Ricky
for x,y in((484,350),(726,381),(901,429),(1036,358),(1202,326)): R(x-42,y-20,x+42,y+22)     # numeros
for x,y in((484,276),(723,304),(899,351),(1034,275)): P((x-52,y+20),(x-52,y-10),(x-18,y-24),(x+18,y-24),(x+52,y-10),(x+52,y+20)) # estrelas
R(1140,208,1240,262)                                              # coroa
P((728,120),(728,90),(770,58),(800,58),(842,95),(842,120),(815,140),(752,140)); R(640,478,758,558) # estrela e caixa
s=1; b=cv2.cvtColor(a,cv2.COLOR_BGR2Lab); o=np.zeros_like(b); cv2.xphoto.inpaint(b,255-m,o,cv2.xphoto.INPAINT_SHIFTMAP); o=cv2.cvtColor(o,cv2.COLOR_Lab2BGR); o=np.where(m[...,None]>0,o,a)
cv2.imwrite('/home/claude/rw/tools/base_mapa.png',o); cv2.imwrite('/tmp/a.png',np.vstack([o,np.where(m[...,None]>0,(a*.3).astype(np.uint8),a)]))

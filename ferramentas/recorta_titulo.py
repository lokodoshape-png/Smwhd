"""Recorta o Ricky e o logotipo da referência da tela inicial (contorno preto como limite)."""
import cv2,numpy as np
def corta(im,fg,bg_poly,it=6,dx=0):
    fg=[[(x+dx,y) for x,y in p] for p in fg]; bg_poly=[(max(0,x+dx),y) for x,y in bg_poly]
    m=np.full(im.shape[:2],cv2.GC_BGD,np.uint8); cv2.fillPoly(m,[np.array(bg_poly,np.int32)*2],cv2.GC_PR_FGD)
    for p in fg: cv2.fillPoly(m,[np.array(p,np.int32)*2],cv2.GC_FGD)
    cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK); a=np.isin(m,(1,3)).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(a); a=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
    inv=1-a; n,l,s,_=cv2.connectedComponentsWithStats(inv,connectivity=4); b=[l[0,0],l[0,-1],l[-1,0],l[-1,-1]]; a=np.where(np.isin(l,b)|(np.array([s[k,4] for k in range(n)])[l]>9000)&(inv==1),0,1).astype(np.uint8)
    return a
t=cv2.imread('ref_t2.png'); tr=cv2.imread('ref_r2.png'); m=cv2.imread('ref_m2.png')
# título (coordenadas do recorte 480x470): Ricky em cima, logo embaixo
rick=corta(tr,[[(160,40),(270,30),(290,90),(280,135),(200,145),(155,120)],[(340,60),(385,65),(385,100),(345,105)],[(180,150),(290,140),(300,170),(170,172)],[(300,130),(330,120),(335,150),(305,165)]],[(122,60),(150,15),(215,0),(290,10),(315,55),(345,38),(395,45),(405,95),(385,130),(375,178),(125,178),(135,150),(128,110)])
logo=corta(t,[[(65,190),(120,190),(130,240),(75,240)],[(160,190),(390,190),(380,230),(160,235)],[(30,270),(80,265),(90,320),(60,325)],[(100,280),(370,270),(370,305),(110,325)],[(395,250),(440,250),(430,290),(400,290)]],[(-8,250),(40,240),(40,170),(130,160),(180,168),(262,168),(290,163),(320,166),(350,160),(400,158),(412,215),(470,245),(465,300),(445,335),(330,352),(55,362),(30,356),(-8,268)],dx=10)
br=corta(m,[[(75,40),(190,40),(215,120),(190,190),(90,170),(60,110)],[(40,230),(240,210),(270,300),(230,350),(60,300)]],[(35,90),(50,40),(100,10),(190,10),(240,60),(245,130),(215,180),(236,196),(262,222),(272,262),(292,290),(292,424),(120,424),(110,390),(80,340),(20,320),(0,280),(10,210),(75,180),(45,140)])
def sai(im,a,n,azul=0,lente=None):
    im=im.copy(); h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); 
    if azul:
        z=((h[...,0]>95)&(h[...,0]<150)&(h[...,1]>110)&(h[...,2]>70)).astype(np.uint8); fora=1-a
        for _ in range(azul): fora=np.maximum(fora,cv2.dilate(fora,np.ones((3,3)))*z)
        a=a*(1-fora)
    if lente: x,y,w,hh=lente; r=im[y:y+hh,x:x+w]; q=h[y:y+hh,x:x+w]; v=((q[...,0]<10)|(q[...,0]>165))&(q[...,1]>70)&(q[...,2]>90); r[cv2.dilate(v.astype(np.uint8),np.ones((5,5)))>0]=(250,248,248)
    a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5))); al=cv2.GaussianBlur(cv2.erode(a*255,np.ones((3,3))),(0,0),1.0); y,x=np.where(al>8); o=np.dstack([im,al])[y.min():y.max()+1,x.min():x.max()+1]; cv2.imwrite(n,o); print(n,o.shape); return o
L=[sai(tr,rick,'t_ricky.png',10,(546,148,30,44)),sai(t,logo,'t_logo.png',26),sai(m,br,'t_bracos.png',0,(396,186,36,48))]
H=max(o.shape[0] for o in L); v=np.full((H,sum(o.shape[1] for o in L)+40,3),(120,230,120),np.uint8); x=0
for o in L: h,w=o.shape[:2]; al=o[...,3:]/255.; v[:h,x:x+w]=v[:h,x:x+w]*(1-al)+o[...,:3]*al; x+=w+20
cv2.imwrite('v8.png',v)
# acabamento
def lim(o,x0,x1,y0,y1):
    r=o[y0:y1,x0:x1]; h=cv2.cvtColor(r[...,:3],cv2.COLOR_BGR2HSV); v=((h[...,0]<12)|(h[...,0]>160))&(h[...,1]>60); v=cv2.dilate(v.astype(np.uint8),np.ones((5,5)))>0; r[...,:3][v&(h[...,2]>70)]=(250,246,246)
def contorno(o,k,fecha):
    o=cv2.copyMakeBorder(o,k+2,k+2,k+2,k+2,cv2.BORDER_CONSTANT,value=(0,0,0,0)); m=(o[...,3]>128).astype(np.uint8); c=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(fecha,fecha)))
    d=cv2.GaussianBlur(cv2.dilate(c,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,2*k+1)))*255,(0,0),1.1); a=o[...,3:]/255.; o[...,:3]=o[...,:3]*a+np.array([16,8,14])*(1-a); o[...,3]=np.maximum(d,o[...,3]); return o
r,l,b=L; lim(r,294,320,142,178); lim(b,392,432,185,240)
h=cv2.cvtColor(b[...,:3],cv2.COLOR_BGR2HSV); z=np.zeros(b.shape[:2],bool); z[385:460,392:480]=True; b[...,3][z&(h[...,0]>100)&(h[...,0]<170)&(h[...,2]>120)&(h[...,1]>40)]=0
n,q,s,_=cv2.connectedComponentsWithStats((b[...,3]>60).astype(np.uint8)); b[...,3][q!=1+np.argmax(s[1:,4])]=0; b=b[:742]
A='../jogo/arte/ui/'; import os; os.makedirs(A,exist_ok=True)
cv2.imwrite(A+'ricky_punho.png',contorno(r,3,9)); cv2.imwrite(A+'logo.png',contorno(l,5,21)); cv2.imwrite(A+'ricky_bracos.png',contorno(b,3,9))

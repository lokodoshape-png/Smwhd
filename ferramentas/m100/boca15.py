"""bocas da fala "Riky World!" (3a e 4a fileiras de ricky_titulo.png) tiradas só de bocas pintadas: as redondas são a boca aberta pintada apertada por deformação suave, com queixo e bochecha acompanhando"""
import cv2,numpy as np
P='/home/claude/rw/jogo/arte/ui/ricky_titulo.png'; I=cv2.imread(P,-1)[:960]; f=lambda i:I[i//4*480:i//4*480+480,i%4*480:i%4*480+480].copy()
B=f(2); ref=B[135:215,130:335,:3]; CX,CY=242,250
def alinha(i): r=cv2.matchTemplate(f(i)[115:235,110:355,:3],ref,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(r); return p[0]+110-130,p[1]+115-135
M=np.zeros((480,480),np.float32); cv2.ellipse(M,(243,254),(60,44),0,0,360,1,-1); M=cv2.GaussianBlur(M,(0,0),2.5)[...,None]
def cola(T): o=B.copy(); o[...,:3]=(B[...,:3]*(1-M)+T*M).astype(np.uint8); return o
def pega(i): dx,dy=alinha(i); return cv2.warpAffine(f(i)[...,:3],np.float32([[1,0,-dx],[0,1,-dy]]),(480,480),flags=cv2.INTER_NEAREST)
def aperta(T,kx,ky,sobe=0,rx=58,ry=40): # kx<1 estreita a boca; o efeito some na borda do rosto
    y,x=np.mgrid[0:480,0:480].astype(np.float32); u=(x-CX)/rx; v=(y-CY-3)/ry; w=np.clip(1-(u*u+v*v),0,1); w=w*w*(3-2*w); sx=1+(1/kx-1)*w; sy=1+(1/ky-1)*w
    Z=cv2.remap(cv2.resize(T,None,fx=1,fy=1),CX+(x-CX)*sx,CY+(y-CY)*sy+sobe*w,cv2.INTER_NEAREST); return Z
A=pega(2); G=pega(7); D=pega(3); H=pega(1); F=pega(0)
L=[('EE',D),('K',H),('U',aperta(H,.50,1.12)),('OH',aperta(A,.68,1.04)),('OR',aperta(A,.80,.86)),('L',H),('D',D),('A',G)]
C=[cola(T) for _,T in L]; W=np.concatenate([I,np.concatenate(C[:4],1),np.concatenate(C[4:],1)],0); cv2.imwrite(P,W); print(W.shape)
v=np.concatenate([x[90:330,60:400] for x in C[:5]]+[C[7][90:330,60:400]],1); a=v[...,3:]/255.; cv2.imwrite('/tmp/bo.png',(v[...,:3]*a+np.array([170,150,120])*(1-a)).astype(np.uint8))

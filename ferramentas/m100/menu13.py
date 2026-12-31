"""Riky do menu principal: 16 quadros de 480x640 (arte/ui/riky_menu.png, 8x2) das folhas menu-B e menu-C, com a cabeça sempre no mesmo lugar"""
import sys,cv2,numpy as np; sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']
import gente13 as G0
D='/home/claude/rw/tools/hf13/'; Q=[]
for f in('menu-B','menu-C'):
    Z=G0.limpa(G0.chave(cv2.imread(D+f+'.jpeg'),True),900); n,l,s,ct=cv2.connectedComponentsWithStats((Z[...,3]>0).astype(np.uint8))
    for i in range(8):
        r,c=divmod(i,4); m=np.isin(l,[k for k in range(1,n) if int(ct[k][0]//624)==c and int(ct[k][1]//832)==r]); F=np.zeros((832+200,624+400,4),np.uint8); y0,x0=r*832-100,c*624-200
        a0,a1=max(0,y0),min(1664,y0+1032); b0,b1=max(0,x0),min(2496,x0+1024); P=Z[a0:a1,b0:b1].copy(); P[...,3]*=m[a0:a1,b0:b1]; F[a0-y0:a1-y0,b0-x0:b1-x0]=P; F[...,:3]*=(F[...,3:]>0); Q.append(F)
ref=Q[0]; T=cv2.cvtColor(ref[130:260,310:640,:3],cv2.COLOR_BGR2GRAY); W=np.zeros((1280,3840,4),np.uint8); C=[]
for i,F in enumerate(Q):
    R=cv2.matchTemplate(cv2.cvtColor(F[60:380,220:760,:3],cv2.COLOR_BGR2GRAY),T,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(R); dx,dy=p[0]+220-310,p[1]+60-130; ys,xs=np.nonzero(F[...,3]); C.append((dx,dy,xs.min()-dx,xs.max()-dx,ys.min()-dy,ys.max()-dy)); print(i,round(v,2),C[-1])
xa=min(c[2] for c in C); xb=max(c[3] for c in C); ya=min(c[4] for c in C); e=min(480/(xb-xa+8),.77); print(xa,xb,ya,e)
base=min(c[5] for c in C)
for i,(F,c) in enumerate(zip(Q,C)):
    M=np.float32([[1,0,-c[0]-xa+4],[0,1,-c[1]]]); S=cv2.warpAffine(F,M,(int(480/e),1032),flags=cv2.INTER_NEAREST)[:base+1]
    h=int(640/e); S=S[-h:] if S.shape[0]>=h else np.vstack([np.zeros((h-S.shape[0],S.shape[1],4),np.uint8),S]); K=G0.reduz(S,e); K=cv2.copyMakeBorder(K,max(0,640-K.shape[0]),0,0,max(0,480-K.shape[1]),cv2.BORDER_CONSTANT)[-640:,:480]; K[...,:3]*=(K[...,3:]>0); r,q=divmod(i,8); W[r*640:r*640+640,q*480:q*480+480]=K
cv2.imwrite('/home/claude/rw/jogo/arte/ui/riky_menu.png',W); a=W[...,3:]/255.; cv2.imwrite('/tmp/menu.jpg',cv2.resize((W[...,:3]*a+np.array([150,90,60])*(1-a)).astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))

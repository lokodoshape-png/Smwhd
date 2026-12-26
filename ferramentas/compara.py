import cv2,numpy as np
s=cv2.imread('up_rgb.png'); at=cv2.imread('/home/claude/pack/Ricky_World_Sprite_Pack/00_REFERENCIA/sprite_atlas_completo_REFERENCIA.png'); u3=cv2.imread('up3x.png'); u45=cv2.imread('up45.png'); a3=cv2.imread('atlas3x.png'); a2=cv2.imread('atlas2x.png')
def cel(im,k,b,alt=215): x0,y0,x1,y1=b; c=im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]; f=alt/c.shape[0]; return cv2.resize(c,(int(c.shape[1]*f),alt),interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC)
def nn(im,b,alt=215): x0,y0,x1,y1=b; c=im[y0:y1,x0:x1]; f=alt/c.shape[0]; g=cv2.resize(c,None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST); return cv2.resize(g,(int(c.shape[1]*f),alt),interpolation=cv2.INTER_AREA)
B=[(284,118,322,180),(436,118,470,180),(655,118,698,180),(702,118,740,180),(282,205,325,268),(580,205,625,268),(286,286,325,350)]
P=[(12,6,62,90),(244,14,292,90),(292,14,338,90),(440,20,492,90),(486,14,538,90),(382,14,434,90),(1000,14,1042,90)]
def lin(l,t): 
    r=np.hstack([np.pad(i,((0,0),(0,12),(0,0))) for i in l]); r=np.pad(r,((28,8),(0,max(0,1500-r.shape[1])),(0,0)))[:,:1500]; cv2.putText(r,t,(6,20),0,.6,(255,255,255),1,cv2.LINE_AA); return r
o=[lin([nn(s,b) for b in B],'1 PRANCHA original, pixels sem alterar'),lin([cel(s,1,b) for b in B],'2 PRANCHA original suavizada'),lin([cel(u3,3,b) for b in B],'3 PRANCHA ampliada 1 passada (v0.3)'),lin([nn(at,b) for b in P],'4 PRIMEIRO PACOTE original, pixels sem alterar'),lin([cel(at,1,b) for b in P],'5 PRIMEIRO PACOTE suavizado'),lin([cel(a2,2,b) for b in P],'6 PRIMEIRO PACOTE ampliado')]
cv2.imwrite('v20.png',np.vstack(o))

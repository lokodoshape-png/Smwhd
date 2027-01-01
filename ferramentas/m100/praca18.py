"""praça nova do Labs: fundo, torre e estátua viram peças por cima (mesmo desenho, mesmo lugar)"""
import cv2,numpy as np,json
J='/home/claude/rw/jogo/'; a=cv2.imread('/home/claude/rw/tools/hf13/s18_praca.jpeg'); a=cv2.resize(a,(3072,1728),interpolation=cv2.INTER_LANCZOS4)
cv2.imwrite('/tmp/v11.webp',a,[cv2.IMWRITE_WEBP_QUALITY,90]); open(J+'fundos/vale_11.fundo','wb').write(open('/tmp/v11.webp','rb').read())
K=3072/1600
def corta(x0,y0,x1,y1,poly,nome):
    x0,y0,x1,y1=[int(v*K) for v in (x0,y0,x1,y1)]; c=a[y0:y1,x0:x1]; m=np.full(c.shape[:2],cv2.GC_BGD,np.uint8); P=np.int32([[p[0]*K-x0,p[1]*K-y0] for p in poly]); cv2.fillPoly(m,[P],cv2.GC_PR_FGD)
    nuc=np.zeros_like(m); cv2.fillPoly(nuc,[P],1); nuc=cv2.erode(nuc,np.ones((19,19),np.uint8)); m[nuc>0]=cv2.GC_FGD if nome=='estatua' else cv2.GC_PR_FGD
    b,f=np.zeros((1,65)),np.zeros((1,65)); cv2.grabCut(c,m,None,b,f,6,cv2.GC_INIT_WITH_MASK); s=((m==1)|(m==3)).astype(np.uint8)
    s=cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(s); s=(l==1+st[1:,4].argmax()).astype(np.uint8)
    o=np.dstack([c,s*255]); cv2.imwrite(J+f'arte/mapa/{nome}.png',o); print(nome,'Rect2(%.2f, %.2f, %.2f, %.2f)'%(x0/1.5,y0/1.5,(x1-x0)/1.5,(y1-y0)/1.5),round(s.mean(),2)); return np.where(s[...,None]>0,c,(200,0,200)).astype(np.uint8)
t=corta(700,295,832,508,[(757,300),(773,300),(776,318),(798,322),(798,340),(782,358),(792,372),(790,388),(780,395),(786,432),(794,440),(822,462),(824,478),(797,502),(735,502),(706,480),(708,462),(737,440),(745,432),(750,395),(741,388),(740,372),(750,358),(732,340),(732,322),(754,318)],'torre')
e=corta(612,370,684,500,[(630,378),(662,378),(668,400),(664,416),(673,440),(668,448),(674,460),(677,480),(662,493),(634,493),(618,482),(620,460),(627,448),(622,440),(630,416),(627,398)],'estatua')
h=max(t.shape[0],e.shape[0]); W=np.zeros((h,t.shape[1]+e.shape[1]+10,3),np.uint8); W[:t.shape[0],:t.shape[1]]=t; W[:e.shape[0],t.shape[1]+10:]=e; cv2.imwrite('/tmp/te.png',cv2.resize(W,None,fx=1.8,fy=1.8))

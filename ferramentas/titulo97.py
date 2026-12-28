"""Ricky da tela de título sem falar: sorriso parado, uma olhadinha e a piscada (3 quadros)"""
import cv2,numpy as np
U='/home/claude/rw/jogo/arte/ui/'; a=cv2.imread(U+'ricky_vivo.png',-1); g=lambda i:a[i//6*312:i//6*312+312,i%6*480:i%6*480+480].copy()
b=g(10); p=b.copy(); s=cv2.resize(p[::4,::4][:78],(120,78),interpolation=0); pele=(128,190,252,255); esc=(18,14,22,255)
for x0,y0,x1,y1 in ((37,30,49,36),(62,33,67,38)): s[y0:y1+1,x0:x1+1]=pele
for cx,cy,n in ((44,33,4),(65,35,2)):
    for d in range(-n,n+1): s[cy+(d*d)//(n*n),cx+d]=esc
p=cv2.resize(s,(480,312),interpolation=0); m=np.zeros((312,480),bool); m[112:164,146:276]=1; o=b.copy(); o[m]=p[m]
cv2.imwrite(U+'ricky_titulo.png',np.hstack([b,o,g(17)])); v=np.hstack([b,o]); al=v[...,3:]/255.; cv2.imwrite('/tmp/pt.jpg',cv2.resize((v[...,:3]*al+90*(1-al)).astype(np.uint8)[60:220],None,fx=1.6,fy=1.6,interpolation=0))

"""Recorta a prancha 'Pacote completo de assets' nos pixels originais."""
import cv2,numpy as np,os
P=cv2.imread('/home/claude/pack5/Ricky_World_Atlas_Visual.png')
def mascara(x0,y0,x1,y1,nome):
    f=f'm5_{nome}.png'
    if not os.path.exists(f): from ampliar2p import up; cv2.imwrite(f,up(P[y0:y1,x0:x1]))
    im=cv2.imread(f); g=cv2.GaussianBlur(im,(0,0),1.5); k=np.ones((3,3)); gr=(cv2.dilate(g,k)-cv2.erode(g,k)).max(2); l=cv2.erode((gr<12).astype(np.uint8),np.ones((3,3))); n,lab,s,_=cv2.connectedComponentsWithStats(l,connectivity=4); bg=np.isin(lab,[i for i in range(1,n) if s[i,4]>9000]).astype(np.uint8); return 1-cv2.dilate(bg,np.ones((6,6)))
def pecas(x0,y0,x1,y1,nome,minimo=350):
    fg=mascara(x0,y0,x1,y1,nome); a=cv2.resize(fg*255,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); d=(a>120).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(d); r=[]
    for i in sorted(range(1,n),key=lambda i:s[i,0]):
        x,y,w,h,ar=s[i]
        if ar>=minimo: r.append(((x+x0,y+y0,w,h),np.dstack([P[y0+y:y0+y+h,x0+x:x0+x+w],((l[y:y+h,x:x+w]==i)*255).astype(np.uint8)])))
    return r
def painel(x0,y0,x1,y1,minimo=60):
    """peças sobre o painel azul-escuro"""
    f=P[y0:y1,x0:x1]; h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); b=((h[...,0]>100)&(h[...,0]<135)&(h[...,2]<78)&(h[...,2]>30)&(h[...,1]>70)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(b,connectivity=4); b=np.isin(l,[i for i in range(1,n) if s[i,4]>14]); d=(~b).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate(d,np.ones((2,2)))); return [((s[i,0]+x0,s[i,1]+y0,s[i,2],s[i,3]),np.dstack([f[s[i,1]:s[i,1]+s[i,3],s[i,0]:s[i,0]+s[i,2]],(((l==i)&(d>0))[s[i,1]:s[i,1]+s[i,3],s[i,0]:s[i,0]+s[i,2]]*255).astype(np.uint8)])) for i in sorted(range(1,n),key=lambda i:s[i,0]) if s[i,4]>minimo]
if __name__=='__main__':
    a=pecas(14,112,714,180,'ric'); b=pecas(14,226,714,293,'for'); t=painel(938,116,1158,181)
    v=np.full((420,1500,3),(230,170,90),np.uint8)
    for y,L in ((130,a),(270,b),(410,t)):
        x=4
        for (_,_,w,h),f in L:
            f=np.repeat(np.repeat(f,2,0),2,1); h,w=f.shape[:2]
            if x+w<1500: al=f[...,3:]/255; v[y-h:y,x:x+w]=v[y-h:y,x:x+w]*(1-al)+f[...,:3]*al; x+=w+6
    cv2.imwrite('w3.png',v); print(len(a),len(b),[(q[0]) for q in t])

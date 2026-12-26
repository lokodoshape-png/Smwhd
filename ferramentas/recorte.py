"""Tira o fundo do atlas 2x: inunda o degradê suave a partir das bordas; o contorno escuro segura a inundação."""
import cv2,numpy as np
im=cv2.imread('atlas2x.png'); H,W=im.shape[:2]
g=cv2.GaussianBlur(im,(0,0),1.0).astype(np.int16)
# gradiente local
def grad(a,k=3):
    a=a.astype(np.uint8); return (cv2.dilate(a,np.ones((k,k)))-cv2.erode(a,np.ones((k,k)))).max(2)
gr=grad(g,3)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
livre=(gr<13).astype(np.uint8)
livre=cv2.erode(livre,np.ones((2,2)))
n,lab,st,_=cv2.connectedComponentsWithStats(livre,connectivity=4)
bg=np.isin(lab,[i for i in range(1,n) if st[i,4]>60000]).astype(np.uint8)
print('fundo',bg.mean(),[int(s) for s in sorted(st[1:,4])[-6:]])
bg=cv2.dilate(bg,np.ones((3,3)))
cv2.imwrite('mask0.png',(1-bg)*255)
v=im.copy(); v[bg==1]=(255,0,255); cv2.imwrite('v0.png',cv2.resize(v,(W//2,H//2),interpolation=cv2.INTER_AREA))
# vãos internos: regiões lisas com a cor do fundo ao redor
small=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA); m8=(cv2.resize((bg*255).astype(np.uint8),(W//8,H//8),interpolation=cv2.INTER_AREA)<250).astype(np.uint8)
fundo=cv2.resize(cv2.GaussianBlur(cv2.inpaint(small,m8,5,cv2.INPAINT_TELEA),(0,0),2),(W,H),interpolation=cv2.INTER_CUBIC)
dif=np.abs(im.astype(int)-fundo).max(2)
cand=((dif<26)&(bg==0)&(gr<30)).astype(np.uint8); n2,l2,s2,_=cv2.connectedComponentsWithStats(cand,connectivity=4)
ok=[i for i in range(1,n2) if s2[i,4]>70 and dif[l2==i].mean()<15]; furos=np.isin(l2,ok).astype(np.uint8)
print('vaos',len(ok)); bg|=cv2.dilate(furos,np.ones((3,3)))
fg=1-bg
n3,l3,s3,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8)); 
for i in range(1,n3):
    if s3[i,4]<25: fg[l3==i]=0
a=cv2.GaussianBlur(cv2.erode(fg.astype(np.uint8)*255,np.ones((2,2))),(0,0),.8)
# descontamina a borda: puxa a cor de dentro
core=cv2.erode(fg.astype(np.uint8),np.ones((5,5))); cor=im.copy().astype(np.float32)
num=cv2.GaussianBlur(cor*core[...,None],(0,0),2.2); den=cv2.GaussianBlur(core.astype(np.float32),(0,0),2.2)
borda=(core==0)&(den>.02); mix=np.where((borda)[...,None],num/np.maximum(den,.02)[...,None]*.8,cor)
esc=np.minimum(mix,cor); mix=np.where(borda[...,None],esc,cor)
cv2.imwrite('limpo.png',np.dstack([mix.clip(0,255).astype(np.uint8),a]))
# lista de componentes por linha
j=cv2.morphologyEx((a>40).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); n4,l4,s4,_=cv2.connectedComponentsWithStats(j)
B=sorted([(int(y),int(x),int(w),int(h)) for x,y,w,h,ar in s4[1:] if ar>500])
R=[(0,94),(94,194),(194,256),(256,318),(318,381),(381,442),(442,560),(560,630),(630,695),(695,765),(765,840),(840,940),(940,1024)]
for k,(p,q) in enumerate(R):
    r=sorted((x/2,y/2,(x+w)/2,(y+h)/2) for y,x,w,h in B if p<=(y+h/2)/2<q); print(k,len(r),' '.join(f'{x0:.0f}-{x1:.0f}' for x0,y0,x1,y1 in r))
t=cv2.imread('limpo.png',-1); al=t[...,3:]/255.; v=(t[...,:3]*al+np.array([255,230,120])*(1-al)).astype(np.uint8)
cv2.imwrite('v1.png',np.vstack([v[0:390,0:1500],v[0:390,1500:3000]]))

"""Ricky Capa caindo de pé, com a capa esvoaçando para cima (8 quadros). Corpo recortado dos quadros que já existem; capa desenhada na mesma grade e paleta."""
import json,cv2,numpy as np
A='/home/claude/rw/jogo/arte/'; sp=json.load(open(A+'sprites.json')); g=cv2.imread(A+'heroi.png',-1)
def q(k,i): x,y,w,h=map(int,sp[k]['q'][i][:4]); return g[y:y+h,x:x+w].copy()
def pol(f,*ps): m=np.zeros(f.shape[:2],np.uint8); [cv2.fillPoly(m,[np.array(p)],1) for p in ps]; o=f.copy(); o[m==0]=0; return o
P=q('capa_parede',0); B=q('capa_borda',1); H,W=250,230; ox,oy=74,72
def cola(T,f,x,y):
    f=f[:T.shape[0]-y,:T.shape[1]-x]; h,w=f.shape[:2]; m=f[...,3]>100; T[y:y+h,x:x+w][m]=f[m]
corpo=np.zeros((H,W,4),np.uint8)
pernas=pol(B,[(44,121),(114,121),(114,174),(44,174)]); rr=pernas[...,2].astype(int); pg=pernas[...,1].astype(int); pb=pernas[...,0].astype(int); xx=np.arange(pernas.shape[1])[None,:]; pernas[(xx<57)&(rr>pb+20)&(pg<rr*.45)&(np.arange(pernas.shape[0])[:,None]<152)]=0; pernas[:152,:53]=0; cola(corpo,pernas,ox+84-82,oy+102-121)
cabeca=pol(P,[(46,0),(120,0),(120,46),(116,56),(114,60),(104,72),(82,72),(66,62),(62,60),(50,54),(46,30)])
tronco=pol(P,[(58,66),(84,66),(114,62),(118,64),(118,76),(106,82),(107,104),(66,104),(64,88),(56,78)])
braco=pol(P,[(44,74),(58,74),(60,96),(57,104),(55,114),(36,114),(36,98),(42,94)]); r=braco[...,2].astype(int); gg=braco[...,1].astype(int); braco[(r>70)&(gg<r*.36)]=0
cola(corpo,tronco,ox,oy); cola(corpo,braco,ox,oy); esp=braco[:,::-1]; cola(corpo,esp,ox+(56+111)-braco.shape[1]+1,oy); cola(corpo,cabeca,ox,oy)
R=[(88,16,24),(122,20,28),(168,26,32),(214,38,38),(242,74,60)]; F=[]; T=8
for i in range(T):
    t=i/T*2*np.pi; h,w=H//2,W//2; c=np.zeros((h,w,4),np.uint8); y0=(oy+70)//2; cx=(ox+82)/2; topo=9+int(2*np.sin(t)); M=np.zeros((h,w),bool); V=np.zeros((h,w)); 
    for y in range(h):
        u=(y0-y)/(y0-topo)
        if u<-.12 or u>1.12: continue
        uu=max(0,u); c0=cx-uu**1.25*26+np.sin(uu*4.6-t)*4.2*uu; hl=19+uu*9+np.sin(uu*5.4-t+1)*2.2*uu; hr=15+uu*4+np.sin(uu*5-t+2.6)*2.2*uu
        for x in range(w):
            d=(x+.5-c0); d=d/(hl if d<0 else hr)
            if abs(d)>1: continue
            lim=1.0+.10*np.sin(d*5.5+t*1)-.10*abs(d) # barra ondulada
            if u>lim: continue
            M[y,x]=True; dob=np.sin(d*7.5+np.sin(uu*5-t)*.9)+.35*np.sin(uu*7-t*1+d*2); V[y,x]=dob-.7*(1-uu)*.6
    tom=np.digitize(V,[-.75,-.1,.62,1.08]); 
    for y,x in zip(*np.where(M)): c[y,x]=(*R[tom[y,x]][::-1],255)
    bord=M&~(cv2.erode(np.pad(M.astype(np.uint8),1),np.ones((3,3),np.uint8)*np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))[1:-1,1:-1]>0); c[bord]=(18,8,28,255)
    c=cv2.resize(c,(W,H),interpolation=0); cola(c,corpo,0,0); F.append(c)
n=cv2.imread(A+'n98.png',-1); y=n.shape[0]; lin=np.zeros((H+2,n.shape[1],4),np.uint8); qs=[]; pe=np.where(corpo[...,3].any(1))[0].max()+1
for i,f in enumerate(F): lin[:H,2+i*(W+2):2+i*(W+2)+W]=f; qs.append([2+i*(W+2),y,W,H,ox+80,int(pe)])
cv2.imwrite(A+'n98.png',np.vstack([n,lin])); sp['capa_heroi']=dict(folha='n98',q=qs,k=.60); json.dump(sp,open(A+'sprites.json','w'),ensure_ascii=False)
v=np.hstack(F); a=v[...,3:]/255; cv2.imwrite('/tmp/heroi.png',cv2.resize((v[...,:3]*a+np.array([190,150,110])*(1-a)).astype(np.uint8),None,fx=1,fy=1)); z=np.hstack(F[:2]); a=z[...,3:]/255; cv2.imwrite('/tmp/heroi2.png',cv2.resize((z[...,:3]*a+np.array([190,150,110])*(1-a)).astype(np.uint8),None,fx=3,fy=3,interpolation=0))

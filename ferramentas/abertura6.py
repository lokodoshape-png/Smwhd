"""quadros da abertura (SpriteCook) -> grades .fundo + abertura.json"""
import cv2,numpy as np,json
N=dict(marcha=16,selfie=24,encosta=24,corre=24,susto=24,heroi=24,escorrega=16,ave=16,mao=16); J='../jogo/'; E=.66; M={}
def quadros(n): I=cv2.imread(f'sc/ab{n}_v.png',-1); w=I.shape[1]//N[n]; return [I[:,i*w:(i+1)*w].copy() for i in range(N[n])]
def limpa(f,m=60):
    k=(f[...,3]>30).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(k)
    for i in range(1,n):
        if s[i][4]<m: f[l==i]=0
    return f
def amarelo(f): h=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV); return (h[...,0]>17)&(h[...,0]<30)&(h[...,1]>150)&(h[...,2]>150)&(f[...,3]>200)
def estrela():
    f=quadros('selfie')[20]; m=amarelo(f).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5)))); i=1+np.argmax(s[1:,4]); x,y,w,h=s[i][:4]; c=f[y-2:y+h+2,x-2:x+w+2].copy(); c[...,3]=cv2.dilate((l[y-2:y+h+2,x-2:x+w+2]==i).astype(np.uint8),np.ones((3,3)))*255; return c
S=estrela(); print('estrela',S.shape)
def conserta(F):
    for i,f in enumerate(F):
        # manchas laranja soltas atras do corpo
        m=amarelo(f); m[:200]=0; k=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); n,l,s,c=cv2.connectedComponentsWithStats(k)
        A=[j for j in range(1,n) if s[j][4]>250 and 120<c[j][0]<330]
        if i>=8 and A:
            j=max(A,key=lambda j:s[j][4]); x,y,w,h=s[j][:4]
            if h>45:
                cx,cy=x+w//2,y+h//2; z=cv2.dilate((l==j).astype(np.uint8),np.ones((9,9)))>0; f[z,:3]=(38,34,32); sh,sw=S.shape[:2]; k_=max(.85,min(1.1,h/sh*.95)); T=cv2.resize(S,None,fx=k_,fy=k_,interpolation=cv2.INTER_AREA); sh,sw=T.shape[:2]; R=f[cy-sh//2:cy-sh//2+sh,cx-sw//2:cx-sw//2+sw]; q=T[...,3]>127; R[q]=T[q]
        g=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV); o=(g[...,0]>12)&(g[...,0]<24)&(g[...,1]>95)&(g[...,1]<190)&(g[...,2]>150)&(f[...,3]>0); o=o.astype(np.uint8); o[:, 130:310]=0; n,l,s,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(o,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)))
        if False:
            for j in range(1,n):
                if s[j][4]>60: f[cv2.dilate((l==j).astype(np.uint8),np.ones((9,9)))>0]=0
    return F
def salva(n,I,q=90): ok,b=cv2.imencode('.webp',I,[cv2.IMWRITE_WEBP_QUALITY,q]); b.tofile(J+f'fundos/ab_{n}.fundo'); print(n,I.shape,len(b)//1024,'KB')
if __name__=='__main__':
    import sys
    for n in N:
        F=[limpa(f) for f in quadros(n)]
        if n=='heroi': 
            F=[limpa(f,400) for f in conserta(F)]; b=F[16]; h,w=b.shape[:2]
            for i_,k_ in ((17,.95),(18,.89)): z=cv2.resize(b,(int(w*(2-k_)),int(h*k_)),interpolation=cv2.INTER_AREA); o=np.zeros_like(b); x=(z.shape[1]-w)//2; o[h-z.shape[0]:]=z[:,x:x+w]; pe=np.where((b[...,3]>60).any(1))[0][-1]; po=np.where((o[...,3]>60).any(1))[0][-1]; F[i_]=np.roll(o,pe-po,0)
        if n=='ave': # corpo sem o celular e o celular sozinho
            pol=np.array([[204,430],[214,424],[404,404],[414,410],[424,508],[418,518],[232,554],[218,546]],np.int32); m=np.zeros(F[0].shape[:2],np.uint8); cv2.fillPoly(m,[pol],255); m=cv2.dilate(m,np.ones((9,9),np.uint8)); cel=F[0].copy(); cel[m==0]=0
            v=cel[::-1,::-1]; cx,cy=2*311,2*481; M_=np.float32([[-1,0,cx],[0,-1,cy]]); v=cv2.warpAffine(cel,M_,(640,608),flags=cv2.INTER_NEAREST); cel[395:462,248:384]=v[395:462,248:384]; cel=limpa(cel,300)[int(608*.655):]; L=[] # a borda de baixo, girada, refaz a de cima onde estavam as garras
            for f in F: # o passarinho fica com as patinhas
                f=f.copy(); h_=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV); o=((h_[...,0]<27)&(h_[...,0]>3)&(h_[...,1]>120)&(h_[...,2]>110)&(f[...,3]>60)).astype(np.uint8); o[:390]=0; o=cv2.morphologyEx(o,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); p_=cv2.dilate(o,np.ones((9,9),np.uint8))>0; z=np.zeros_like(p_); z[398:]=True; f[z&~p_]=0; e_=z&p_&(o==0); f[e_,:3]=(24,30,62); L.append(limpa(f,120))
            F=F+L; salva('celular',cv2.resize(cel,None,fx=E,fy=E,interpolation=cv2.INTER_AREA))
        a=F[0][...,3]>60; ys=np.where(a.any(1))[0]; xs=np.where(a[int(ys[-1]*.55):].any(0))[0]; fx=(xs[0]+xs[-1])/2; fy=ys[-1]+1
        G=[cv2.resize(f,None,fx=E,fy=E,interpolation=cv2.INTER_AREA) for f in F]; h,w=G[0].shape[:2]; c=6 if len(G)==24 else (8 if len(G)==32 else 4); G=np.vstack([np.hstack(G[i:i+c]) for i in range(0,len(G),c)]); salva(n,G); M[n]=[c,len(F),w,h,fx*E,fy*E]
    # pecas de cenario: arvore, pedra, gelo, assombrada, cristal, nuvem
    I=cv2.imread('sc/abrec.png',-1); H,W=I.shape[:2]; P=[]; X=0; alt=0
    for i in range(6):
        c=I[i//3*H//2:(i//3+1)*H//2,i%3*W//3:(i%3+1)*W//3]; a=c[...,3]>40; ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; c=c[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; k=4
        c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST); c=cv2.copyMakeBorder(c,8,8,8,8,cv2.BORDER_CONSTANT)
        if i<5: a=c[...,3:]/255.; p=(c[...,:3]*a); p=cv2.GaussianBlur(np.dstack([p,a[...,0]*255]).astype(np.float32),(0,0),3.2); al=np.maximum(p[...,3:]/255,1e-3); c=np.dstack([np.clip(p[...,:3]/al*.62,0,255),p[...,3]]).astype(np.uint8)
        P.append(c)
    alt=max(p.shape[0] for p in P); S_=np.zeros((alt,sum(p.shape[1] for p in P),4),np.uint8); R=[]
    for p in P: h,w=p.shape[:2]; S_[:h,X:X+w]=p; R.append([X,0,w,h]); X+=w
    M['pecas']=R; salva('pecas',S_)
    d=cv2.imread('sc/abred.png',-1)[...,:3]; salva('penhasco',cv2.resize(d,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST),92)
    json.dump(M,open(J+'fases/abertura.json','w'))
    F=[cv2.resize(f,(240,349)) for f in conserta(quadros('heroi'))][8:24:2]
    o=np.hstack(F); a=o[...,3:]/255.; o=(o[...,:3]*a+np.array([150,130,110])*(1-a)).astype(np.uint8); L=cv2.imread(J+'arte/ui/logo.png',-1); L=cv2.resize(L,(936,384)); a=L[...,3:]/255.; q=np.full((384,o.shape[1],3),120,np.uint8); q[:,:936]=L[...,:3]*a+q[:,:936]*(1-a); v=cv2.resize(cv2.imread('/dev/null') if 0 else S_,(960,int(960*S_.shape[0]/S_.shape[1]))); a=v[...,3:]/255.; q[:v.shape[0],950:950+960]=v[...,:3]*a+q[:v.shape[0],950:950+960]*(1-a) if v.shape[0]<=384 else 0
    cv2.imwrite('/tmp/b.jpg',np.vstack([o,q]))

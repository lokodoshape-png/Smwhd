"""troca parte da munição pelos desenhos do Hugging Face (Z-Image): recorta, gira na resolução alta e só então reduz ao pixel do jogo"""
import cv2,numpy as np,glob
B='/home/claude/rw/tools/hf13/'
a=cv2.imread(glob.glob(B+'*m6ajmx*')[0]); b=cv2.imread(glob.glob(B+'*zqm4gj*')[0])
def rec(I,x0,y0,x1,y1):
    S=I[y0:y1,x0:x1]; f=I[4,4].astype(int); d=np.abs(S.astype(int)-f).max(-1); bg=(d<44).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(bg,connectivity=4); borda=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); m=~(np.isin(l,[q for q in borda if q])&(bg>0)); return np.dstack([S,(m*255).astype(np.uint8)])
P={'t_veneno':(a,650,30,825,255,24),'t_peixe':(a,300,325,550,505,24),'t_neve':(a,950,300,1185,530,20),'t_osso':(a,600,590,850,815,25),'t_bala':(a,935,575,1185,825,25),'t_caroco':(b,85,330,360,565,23),'t_pena':(b,1190,55,1425,295,26),'t_olhar':(b,1190,335,1420,565,21),'t_sorvete':(b,1190,600,1425,830,21)}
G=cv2.imread('/home/claude/rw/tools/hf13/gpt01.png')
def comps():
    import sys; sys.path.insert(0,'/home/claude/sk/atelie-de-sprites/scripts'); import atelie as T
    I=np.dstack([G,np.full(G.shape[:2],255,np.uint8)]); L=T.recorta(I,70); O=[]
    for S in L: z=(S[...,0]>140)&(S[...,1]<70)&(S[...,2]<70); S=S.copy(); S[z]=0; O.append(S)
    return O
# do ChatGPT: índice do desenho, tamanho, giro para apontar para a frente
P2={'t_magma':(0,24,135),'t_espinho':(1,22,0),'t_poca':(2,38,0),'t_rocha':(4,22,0),'t_raio':(5,44,0),'t_sopro':(6,32,0),'t_caco':(7,24,0),'t_faixa':(8,34,0),'t_laser':(9,32,0)}
GIRA={'t_osso','t_caroco','t_neve'}
def quadros(k):
    I,x0,y0,x1,y1,n=P[k]; S=rec(I,x0,y0,x1,y1); h,w=S.shape[:2]; L=int(np.hypot(h,w))+8; T=np.zeros((L,L,4),np.uint8); T[(L-h)//2:(L-h)//2+h,(L-w)//2:(L-w)//2+w]=S; O=[]; esc=n/max(h,w); N=int(round(L*esc))
    for f in range(6):
        ang={'t_osso':-60*f,'t_caroco':-60*f,'t_neve':-60*f,'t_pena':-38+8*np.sin(f*np.pi/3),'t_peixe':7*np.sin(f*np.pi/3),'t_sorvete':14*np.sin(f*np.pi/3),'t_bala':10*np.sin(f*np.pi/3)}.get(k,0); s=1+(.05*np.sin(f*np.pi/3) if k in('t_olhar','t_veneno') else 0)
        M=cv2.getRotationMatrix2D((L/2,L/2),ang,s); R=cv2.warpAffine(T,M,(L,L),flags=cv2.INTER_NEAREST); al=(R[...,3:]>0).astype(np.float32); c=cv2.resize(R[...,:3]*al,(N,N),interpolation=cv2.INTER_AREA); m=cv2.resize(al[...,0],(N,N),interpolation=cv2.INTER_AREA); Z=np.zeros((N,N,4),np.uint8); Z[...,:3]=np.clip(c/np.maximum(m,.01)[...,None],0,255); Z[...,3]=(m>.5)*255
        # poucas cores e contorno firme
        q=Z[...,3]>0; Z[q,:3]=np.clip(np.round(Z[q,:3]/20.)*20,0,255); e=cv2.erode(q.astype(np.uint8),np.uint8([[0,1,0],[1,1,1],[0,1,0]]),borderValue=0)>0; bd=q&~e; Z[bd,:3]=(Z[bd,:3]*.35+np.array([24,10,20])*.65).astype(np.uint8); ys,xs=np.nonzero(q); O.append(Z)
    return O

def quadros2(k,L=None):
    L=L or comps(); i,n,g0=P2[k]; S=L[i]
    if k=='t_laser': S=S[:,int(S.shape[1]*.24):]
    h,w=S.shape[:2]; D=int(np.hypot(h,w))+8; T=np.zeros((D,D,4),np.uint8); T[(D-h)//2:(D-h)//2+h,(D-w)//2:(D-w)//2+w]=S; O=[]; e=n/max(h,w); N=int(round(D*e)); y,x=np.mgrid[0:D,0:D].astype(np.float32)
    for f in range(6):
        t=f*np.pi/3; R=cv2.warpAffine(T,cv2.getRotationMatrix2D((D/2,D/2),g0+(-60*f if k in('t_rocha','t_caco') else 0),1+(.05*np.sin(t) if k in('t_magma','t_laser') else 0)),(D,D),flags=cv2.INTER_NEAREST)
        if k in('t_faixa','t_sopro','t_magma'): am={'t_faixa':.055,'t_sopro':.03,'t_magma':.03}[k]*D; R=cv2.remap(R,x,(y+am*np.sin(x/D*7-t)*np.clip(1-x/D+(.25 if k=='t_faixa' else 0),0,1)).astype(np.float32),cv2.INTER_NEAREST)
        if k=='t_raio' and f%2: R=R[:,::-1]
        if k=='t_poca': R=cv2.remap(R,(D/2+(x-D/2)/(1+.04*np.sin(t))).astype(np.float32),(D/2+h/2-(D/2+h/2-y)/(1-.10*np.sin(t))).astype(np.float32),cv2.INTER_NEAREST)
        al=(R[...,3:]>0).astype(np.float32); c=cv2.resize(R[...,:3]*al,(N,N),interpolation=cv2.INTER_AREA); m=cv2.resize(al[...,0],(N,N),interpolation=cv2.INTER_AREA); Z=np.zeros((N,N,4),np.uint8); Z[...,:3]=np.clip(c/np.maximum(m,.01)[...,None],0,255); q=m>.5; Z[...,3]=q*255; ed=q&~(cv2.erode(q.astype(np.uint8),np.uint8([[0,1,0],[1,1,1],[0,1,0]]),borderValue=0)>0); Z[ed,:3]=(Z[ed,:3]*.4+np.array([20,10,24])*.6).astype(np.uint8); O.append(Z)
    return O

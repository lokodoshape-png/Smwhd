"""ataque dos inimigos refeito a partir do desenho bom: 8 quadros (arma 0-4, golpe 5, volta 6-7). Sai em arte/ataque13.png"""
import numpy as np,cv2,json,glob
A='/home/claude/rw/jogo/arte/'; J=json.load(open(A+'sprites.json')); _v=json.load(open('/home/claude/rw/tools/pinguim_original.json')); J['pinguim_anda']=_v; FO={g.split('/')[-1][:-4]:g for g in glob.glob(A+'**/*.png',recursive=True)}; IM={}
he=lambda s:np.array([int(s[i:i+2],16) for i in(4,2,0)],np.uint8)
def pega(k,i):
    m=J[k]; f=m['folha']; 
    if f not in IM: IM[f]=cv2.imread(FO[f],-1)
    q=m['q'][i%len(m['q'])]; return IM[f][q[1]:q[1]+q[3],q[0]:q[0]+q[2]].copy(),q[4],q[5],m['k']
PAD=46
def quadro(S,ax,ay): # tela maior, com os pés sempre no mesmo ponto
    h,w=S.shape[:2]; T=np.zeros((h+PAD+8,w+PAD*2,4),np.uint8); T[PAD:PAD+h,PAD:PAD+w]=S; return T,ax+PAD,ay+PAD
def amostra(T,sx,sy): return cv2.remap(T,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def dobra(T,ax,ay,lean,sq,emp,alt): # inclina a partir do pé, abaixa e empurra o tronco; a base não sai do lugar
    h,w=T.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(float); hh=np.clip((ay-y)/alt,0,1.3); sy=ay-(ay-y)/sq; u=np.clip((ay-sy)/alt,0,1.2); sx=ax+(x-ax-lean*alt*u**1.25-emp*u)/(1+(1/sq-1)*.7); return amostra(T,sx,sy)
LEAN=[-.05,-.11,-.15,-.16,-.13,.20,.13,.04]; SQ=[.97,.93,.90,.90,.92,1.03,.99,1.0]; EMP=[-1,-3,-4,-4,-4,7,4,1]
VO=[0,-2,-4,-4,-3,5,3,1]
def geral(k,fo=1.0,anda=True,voa=False):
    R=[]
    for f in range(8):
        S,ax,ay,kk=pega(k+'_anda',f if anda else 0); T,X,Y=quadro(S,ax,ay)
        if voa: # gira em volta do meio
            h=S.shape[0]; a=[8,16,20,20,16,-20,-12,-4][f]*fo; M=cv2.getRotationMatrix2D((X,Y-h/2),a,1.0); M[0,2]+=[-1,-4,-6,-6,-5,10,6,2][f]; T=cv2.warpAffine(T,M,(T.shape[1],T.shape[0]),flags=cv2.INTER_NEAREST)
        else: T=dobra(T,X,Y,LEAN[f]*fo,1-(1-SQ[f])*fo,EMP[f]*fo,S.shape[0])
        R.append((T,X,Y,kk))
    return R
# cauda do escorpião: a espinha do rabo é uma linha que se dobra; cada pixel acompanha o trecho dele
RABO=np.float32([(24,70),(21,48),(22,30),(29,14),(44,7),(57,10),(63,22),(59,37)])
def curva(P,n=140):
    t=np.linspace(0,len(P)-1,n); P2=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); O=[]
    for v in t:
        i=min(int(v),len(P)-2); u=v-i; a,b,c,d=P2[i],P2[i+1],P2[i+2],P2[i+3]; O.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.float32(O)
def escorpiao():
    S,ax,ay,kk=pega('escorpiao_anda',0); h,w=S.shape[:2]; y,x=np.mgrid[0:h,0:w]; rab=(S[...,3]>0)&((y<44)&(x<72)|(x<31)&(y<62)&(y<62-(x-20)*0.0)); rab&=~((y>=40)&(x>32)); corpo=S.copy(); corpo[rab&(y<56)]=0
    L=np.linspace(0,1,8); base=RABO
    POSE=[RABO, # descanso
     np.float32([(24,70),(19,50),(14,33),(14,17),(24,6),(37,4),(46,13),(46,27)]),
     np.float32([(24,70),(17,51),(7,36),(1,20),(4,5),(16,-3),(28,2),(33,14)]),
     np.float32([(24,70),(16,52),(4,39),(-6,25),(-8,9),(0,-3),(12,-5),(21,4)]),
     np.float32([(24,70),(17,51),(7,35),(1,18),(8,2),(23,-6),(37,-1),(43,11)]),
     np.float32([(24,70),(23,47),(33,29),(50,18),(69,17),(87,27),(99,43),(105,62)]), # ferroada por cima da cabeça
     np.float32([(24,70),(22,47),(28,28),(41,14),(58,10),(75,16),(86,30),(89,47)]),
     np.float32([(24,70),(21,48),(23,29),(32,13),(48,6),(62,10),(69,22),(66,37)])]
    C0=curva(RABO); d0=np.gradient(C0,axis=0); d0/=np.linalg.norm(d0,axis=1,keepdims=True)+1e-6; n0=np.stack([-d0[:,1],d0[:,0]],1); R=[]
    for f,P in enumerate(POSE):
        T,X,Y=quadro(corpo,ax,ay); H,W=T.shape[:2]; T=dobra(T,X,Y,[0,-.02,-.05,-.07,-.04,.09,.05,.01][f],[1,.98,.95,.93,.95,1.0,1,1][f],0,h); C=curva(P); d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6; n=np.stack([-d[:,1],d[:,0]],1)
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); Q=np.stack([xx-PAD,yy-PAD],-1).reshape(-1,2); D=((Q[:,None]-C[None])**2).sum(-1); i=D.argmin(1); dist=np.sqrt(D[np.arange(len(i)),i]); off=((Q-C[i])*n[i]).sum(1); al=((Q-C[i])*d[i]).sum(1); esc=np.linalg.norm(np.gradient(C,axis=0),axis=1)[i]/(np.linalg.norm(np.gradient(C0,axis=0),axis=1)[i]+1e-6)
        src=C0[i]+n0[i]*off[:,None]+d0[i]*np.clip(al,-6,6)[:,None]; ra=np.where(rab[...,None],S,0).astype(np.uint8); Z=amostra(ra,src[:,0].reshape(H,W),src[:,1].reshape(H,W)); ok=(dist.reshape(H,W)<15); Z[~ok]=0
        m=Z[...,3]>0; T2=T.copy()
        if f in(5,6,7,4): T2[m]=Z[m]
        else: T2=Z.copy(); b=T[...,3]>0; T2[b]=T[b]
        if f in(2,3,4): # gota de veneno crescendo no ferrão
            c=(P[-1]+PAD+(0,3)).astype(int); r=[2,3,4][f-2]; cv2.circle(T2,(int(c[0]),int(c[1])),r+2,(56,8,44,255),-1); cv2.circle(T2,(int(c[0]),int(c[1])),r,(200,56,176,255),-1); cv2.circle(T2,(int(c[0])-1,int(c[1])-1),max(1,r-2),(72,240,156,255),-1)
        R.append((T2,X,Y,kk))
    return R
def pinguim(peixe): # a bola some e entra um peixe na nadadeira; depois do lançamento as mãos ficam vazias
    R=[]; S,ax,ay,kk=pega('pinguim_anda',0); h,w=S.shape[:2]; y,x=np.mgrid[0:h,0:w]; bola=(np.hypot((x-90)/23,(y-92)/24)<1)&(S[...,3]>0); azul=(S[...,0].astype(int)-S[...,2]>25)&(S[...,1]>70); B=bola&azul|(bola&(S[...,:3].min(-1)>185)&(y>74)); B=cv2.morphologyEx(B.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0
    L=S.copy(); dn=np.uint8([72,40,30,255]); L[B]=dn; L[B&(x>84)]=(48,26,20,255); L[B&(x<78)]=(232,236,244,255); er=cv2.erode(B.astype(np.uint8),np.ones((5,5)))>0; L[B&~er&(x>84)]=(24,14,14,255)
    for f in range(8):
        T=L.copy(); T,X,Y=quadro(T,ax,ay); T=dobra(T,X,Y,LEAN[f]*.9,1-(1-SQ[f]),EMP[f],h)
        if f<5: P=cv2.resize(peixe,None,fx=2.2,fy=2.2,interpolation=0); M=cv2.getRotationMatrix2D((P.shape[1]/2,P.shape[0]/2),[10,25,40,45,30][f],1); g=70; Q=np.zeros((g*2,g*2,4),np.uint8); a=g-P.shape[0]//2; b=g-P.shape[1]//2; Q[a:a+P.shape[0],b:b+P.shape[1]]=P; M=cv2.getRotationMatrix2D((g,g),[10,25,40,45,30][f],1); Q=cv2.warpAffine(Q,M,(g*2,g*2),flags=0); cx=int(X+34-[0,6,10,11,6][f]); cy=int(Y-34-[0,3,8,10,16][f]); y0=max(0,cy-g); x0=max(0,cx-g); q=Q[y0-(cy-g):,x0-(cx-g):]; q=q[:T.shape[0]-y0,:T.shape[1]-x0]; m=q[...,3]>0; T[y0:y0+q.shape[0],x0:x0+q.shape[1]][m]=q[m]
        R.append((T,X,Y,kk))
    return R,L
def mumia(): # os dois braços recuam e a faixa sai da mão
    R=[]
    for f in range(8):
        S,ax,ay,kk=pega('mumia_anda',0); h,w=S.shape[:2]; T,X,Y=quadro(S,ax,ay); H,W=T.shape[:2]; y,x=np.mgrid[0:H,0:W].astype(float); br=np.clip((x-(PAD+62))/40,0,1)*((y>PAD+38)&(y<PAD+90)); s=[-6,-14,-20,-22,-18,14,8,2][f]; up=[0,4,8,10,8,-4,-2,0][f]
        T=amostra(T,x-br*s*(br>0),y+br*up); T=dobra(T,X,Y,LEAN[f],SQ[f],EMP[f],h); R.append((T,X,Y,kk))
    return R
if __name__=='__main__':
    t=J['t_peixe']['q'][0]; pe=cv2.imread(A+'tiros13.png',-1)[t[1]:t[1]+t[3],t[0]:t[0]+t[2]]; pg,mao=pinguim(pe); G={'escorpiao':escorpiao(),'pinguim':pg,'mumia':mumia()}
    for k in 'lesma polvo slime escaravelho brasa lobo patrulha foca boneco pingente geodo bateria iglu sorvete planta quartzo ima ventilador tatu esqueleto ourico'.split(): G[k]=geral(k,1.0 if k not in('patrulha','iglu','geodo','ventilador','pingente') else .7,k in('brasa','lobo','ventilador','bateria','polvo'))
    J['pinguim_anda']['q']=J['pinguim_anda']['q'][:8]; G['pinguim_an']=[(dobra(T,X,Y,.05*np.sin(f*np.pi/4),1-.02*(1-np.cos(f*np.pi/4)),0,132),X,Y,kk) for f,(T,X,Y,kk) in enumerate([pg[0]]*8)]
    for k in 'corvo peixe aranha raio morangovoa balao cegonha aguaviva'.split(): G[k]=geral(k,.8 if k not in('raio','balao','aguaviva') else .4,True,True)
    LW=4096; X=Y=2; lin=0; C=[]; bk=json.load(open(A+'sprites.json'))
    for k,L in G.items():
        q=[]
        for T,ax,ay,kk in L:
            ys,xs=np.nonzero(T[...,3]>20); a,b,c,d=xs.min(),xs.max()+1,ys.min(),ys.max()+1; Z=T[c:d,a:b]; h,w=Z.shape[:2]
            if X+w+2>LW: X=2; Y+=lin+2; lin=0
            C.append((X,Y,Z)); q.append([int(X),int(Y),int(w),int(h),round(float(ax-a),1),round(float(ay-c),1)]); X+=w+2; lin=max(lin,h)
        J[k+'_ataca' if k!='pinguim_an' else 'pinguim_anda']={'folha':'ataque13','k':kk,'q':q}
    O=np.zeros((Y+lin+2,LW,4),np.uint8)
    for a,b,Z in C: O[b:b+Z.shape[0],a:a+Z.shape[1]]=Z
    cv2.imwrite(A+'ataque13.png',O); json.dump(J,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); print(O.shape,len(G))

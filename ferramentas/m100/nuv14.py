"""nuvens da neblina da praça, a partir da fumaça pintada (tools/hf13/fumaca.jpeg) -> arte/mapa/nuvens14.png
só tons (vermelho): contorno 0.05 e 6 degraus; 6 nuvens x 8 quadros borbulhando + linha de fiapos para quando se desfaz"""
import sys,cv2,numpy as np,math,random; sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']
import gente13 as G0
Z=G0.limpa(G0.chave(cv2.imread('/home/claude/rw/tools/hf13/fumaca.jpeg'),False),12)
def puff(i,alt):
    r,c=divmod(i,4); K=Z[r*832:r*832+832,c*624:c*624+624]; ys,xs=np.nonzero(K[...,3]>90); K=K[ys.min():ys.max()+1,xs.min():xs.max()+1]; e=alt/K.shape[0]; K=G0.reduz(K,e)
    g=cv2.cvtColor(K[...,:3],cv2.COLOR_BGR2GRAY).astype(float)/255; a=K[...,3]>0; q=g[a]; lo,hi=np.percentile(q,3),np.percentile(q,97); t=np.clip((g-lo)/(hi-lo),0,1)
    if i<5: # sem as faíscas soltas
        n_,l_,s_,_=cv2.connectedComponentsWithStats(a.astype(np.uint8)); a=l_==1+s_[1:,4].argmax()
    return cv2.GaussianBlur(t,(0,0),.7),a
P={}
def pf(i,alt):
    if (i,alt) not in P: P[i,alt]=puff(i,alt)
    return P[i,alt]
W,H,N=200,104,8; CO=6
folha=np.zeros((H*(CO+1),W*N,4),np.uint8)
def nuvem(sem,f):
    rn=random.Random(sem); T=np.zeros((H,W)); A=np.zeros((H,W),bool); L=[]
    n=[5,6,4,5,4,3][sem%CO]; larg=[150,166,130,156,110,84][sem%CO]
    for k in range(n): # de trás para a frente: alto no meio, baixinho nas pontas
        u=(k+.5)/n*2-1; u+=rn.uniform(-.1,.1); a=int((74-34*abs(u)**1.4)*rn.uniform(.88,1.1)); L.append([u,a,rn.choice([2,3,4]),rn.random()*6.28,rn.random()<.5,0])
    for k in range(n-1): u=(k+1)/n*2-1; L.append([u*.92,int(rn.uniform(38,50)*(1-.2*abs(u))),rn.choice([2,3,4]),rn.random()*6.28,rn.random()<.5,1])
    L.sort(key=lambda z:(z[5],-z[1]))
    for u,a,i,ph,fl,fr in L:
        w=2*math.pi*f/N+ph; ale=max(12,int(round(a*(1+.07*math.sin(w))/2)*2)); t,m=pf(i,ale)
        if fl: t,m=t[:,::-1],m[:,::-1]
        h,l=t.shape; cx=W/2+u*larg/2*.82+2.4*math.cos(w); by=(H-10 if fr else H-20)+1.6*math.sin(w+1); x=int(cx-l/2); y=int(by-h); 
        X0,Y0=max(0,x),max(0,y); X1,Y1=min(W,x+l),min(H,y+h)
        s=np.s_[Y0:Y1,X0:X1]; tt=t[Y0-y:Y1-y,X0-x:X1-x]; mm=m[Y0-y:Y1-y,X0-x:X1-x]
        ys=np.arange(Y0,Y1)[:,None]; luz=1.3-.98*np.clip((ys-14)/(H-24),0,1) # a luz vem de cima; a base é escura
        ed=cv2.erode(np.pad(mm,1).astype(np.uint8),np.ones((3,3),np.uint8))[1:-1,1:-1]==0
        rel=1.18-.62*np.clip((ys-y)/h,0,1); val=np.where(ed,.62,1)*(.16+.74*tt)*rel*np.clip(luz,.35,1.12) # entre um tufo e outro o traço é macio, só o contorno de fora é firme
        T[s]=np.where(mm,val,T[s]); A[s]|=mm
    return T,A
def grava(T,A,x,y):
    q=np.clip(np.round(np.clip(T,0,1)*7)/7,.143,1); fora=cv2.erode(np.pad(A,1).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))[1:-1,1:-1]==0; q=np.where(fora&A,.05,q)
    folha[y:y+H,x:x+W,2]=np.where(A,(q*255).astype(np.uint8),0); folha[y:y+H,x:x+W,3]=A*255
for c in range(CO):
    for f in range(N): grava(*nuvem(c,f),f*W,c*H)
for f in range(N): # fiapos da nuvem se abrindo
    T=np.zeros((H,W)); A=np.zeros((H,W),bool); i=[4,5,5,6,6,7,7,7][f]
    for k,(dx,al) in enumerate([(-46,58),(44,54),(0,70)]):
        t,m=pf(i,al+f*2); h,l=t.shape; x=int(W/2+dx*(1+f*.06)-l/2); y=H-12-h-f*2; X0,Y0=max(0,x),max(0,y); X1,Y1=min(W,x+l),min(H,y+h); s=np.s_[Y0:Y1,X0:X1]; mm=m[Y0-y:Y1-y,X0-x:X1-x]; T[s]=np.where(mm,.3+.7*t[Y0-y:Y1-y,X0-x:X1-x],T[s]); A[s]|=mm
    grava(T,A,f*W,CO*H)
cv2.imwrite('/home/claude/rw/jogo/arte/mapa/nuvens14.png',folha); print(folha.shape)
# prova colorida
esc,cla=np.array([0x9a,0x63,0x59])/255,np.array([0xee,0xcf,0xc3])/255; r=folha[...,2:3]/255.; cor=esc*.95+(esc+(cla-esc)*.62-esc*.95)*np.clip((r-.1)/.9,0,1)**1.25; cor=np.where(r<.1,esc*.55,cor); bg=np.array([.35,.6,.4]); a=(folha[...,3:]>0); o=np.where(a,cor,bg); cv2.imwrite('/tmp/nv.png',(o[:, :W*4]*255).astype(np.uint8))

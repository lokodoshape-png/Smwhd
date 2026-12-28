"""monta jogo/arte/mestres/<id>.png e as entradas em sprites.json a partir de hf2/chefe_*.pkl"""
import cv2,numpy as np,pickle,json,os,sys
sys.path.insert(0,'/home/claude/rw/tools'); from chefes93 import ID,S,J,K
from filme93 import maior
os.makedirs(J+'arte/mestres',exist_ok=True); B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
IX={'0':range(0,32,2),'a':range(17),'e':range(17),'l':range(16),'m':range(0,49,2),'d':range(0,16,2)}
ESP={('clima','a'):[0,1,2,13,14,15,16],('rage','a'):[0,2,4,5,6,7,8,9],('money','0'):[0,1,2,3,4,5,6,7,25,26,27,28,29,30,31,32],('money','m'):[0,2,4,6,8,10,12,14,20,22,24,26,28,30,32,34,36,38,40,42,44,46,48]}
RET={'troll':(36,0,56,64),'money':(38,0,44,50),'clima':(32,12,52,58),'teo':(42,2,48,62),'rage':(32,0,54,62),'hater':(14,0,52,60),'bot':(50,14,66,75),'mz':(6,0,56,64)}
NOME={'0':'anda','a':'ataca','e':'especial','l':'esp_l','m':'cai','d':'caido'}
def borda(R,n):
    """o que encosta no fim do video some em pontilhado, sem corte reto"""
    h,w=R.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; d=np.minimum(yy,np.minimum(xx,w-1-xx)); a=R[...,3]>0; t=np.clip(d/n,0,1); R=R.copy(); R[a&(t<=B4[yy%4,xx%4])&(d<n)]=0; return R
def solta(R,m):
    n,l,s,_=cv2.connectedComponentsWithStats((R[...,3]>0).astype(np.uint8),connectivity=8); R=R.copy(); q=np.array([0]+[s[z][4]<m for z in range(1,n)],bool); R[q[l]]=0; return R
ARO={'bot':(48,60,214),'clima':(236,190,104),'hater':(226,196,70),'rage':(22,92,214),'teo':(214,96,164)}
def aro(I,ax,ay,b):
    if b not in ARO: return I,ax,ay
    I=cv2.copyMakeBorder(I,1,1,1,1,cv2.BORDER_CONSTANT); a=(I[...,3]>0).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(a,connectivity=8); g=np.isin(l,[z for z in range(1,n) if s[z][4]>400]).astype(np.uint8); e=cv2.dilate(g,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8)); I[(e>0)&(a==0)]=(*ARO[b],255); return I,ax+1,ay+1
def quadros(b):
    O=pickle.load(open(S+f'chefe_{b}.pkl','rb')); r={}
    for t,L in O['c'].items():
        q=[]; Y=O['Y'] if b!='mz' else O['pe'].get({'l':'e','m':'e','0':'0','e':'e','d':'d'}[t])
        for i in ESP.get((b,t),IX[t]):
            R,ox,oy=L[i]; R=solta(borda(R,10 if t=='m' and b in('clima','rage') else 2 if t=='m' else 0) if t=='m' else R,3 if t=='m' else 5); 
            y0=Y if not(b=='mz' and t=='m') else Y+(O['pe']['d']-Y)*min(1,i/40)
            ys,xs=np.nonzero(R[...,3]); q.append((R[ys.min():ys.max()+1,xs.min():xs.max()+1].copy(),int(round(O['X']-ox))-int(xs.min()),int(round(y0-oy))-int(ys.min())))
        r[NOME[t]]=q
    r={n:[aro(*z,b) for z in q] for n,q in r.items()}
    if b=='mz': r['ataca']=r['especial']
    r['fala']=r['anda'][::2]; r['morto']=r['caido'][:1]; return r
if __name__=='__main__':
    M=json.load(open(J+'arte/sprites.json')); 
    for b,i in ID.items():
        r=quadros(b); U={}; P=[]
        for n,q in r.items():
            for z,(I,ax,ay) in enumerate(q):
                if id(I) not in U: U[id(I)]=None; P.append(I)
        P.sort(key=lambda I:-I.shape[0]); W=2044; x=y=1; hh=0
        for I in P:
            h,w=I.shape[:2]
            if x+w+2>W: x=1; y+=hh+2; hh=0
            U[id(I)]=(x,y); x+=w+2; hh=max(hh,h)
        A=np.zeros((y+hh+2,W,4),np.uint8)
        for I in P: x,y=U[id(I)]; A[y:y+I.shape[0],x:x+I.shape[1]]=I
        cv2.imwrite(J+f'arte/mestres/{i}.png',A); print(i,A.shape,len(P))
        for n,q in r.items(): M[i+'_'+n]={'folha':'mestres/'+i,'k':K,'q':[[*U[id(I)],I.shape[1],I.shape[0],float(ax),float(ay)] for I,ax,ay in q]}
        fx=M[i+'_anda']['q'][0]; c=RET[b]; M['ret_'+i]={'folha':'mestres/'+i,'k':1.3,'q':[[fx[0]+c[0],fx[1]+c[1],c[2],c[3],c[2]/2,float(c[3])]]}
        L=[]
        for n in ('anda','ataca','especial','esp_l','cai','caido'):
            q=r[n]; ix=np.linspace(0,len(q)-1,9).astype(int); C=np.full((150,9*190,3),(110,120,90),np.uint8)
            for c,z in enumerate(ix):
                I,ax,ay=q[z]; y0=int(146-ay); x0=int(190*c+95-ax); ys,xs=np.nonzero(I[...,3]); g=(ys+y0>=0)&(ys+y0<150)&(xs+x0>=0)&(xs+x0<1710); C[ys[g]+y0,xs[g]+x0]=I[ys[g],xs[g],:3]
            L.append(C)
        cv2.imwrite(f'/tmp/fo_{b}.png',np.vstack(L))
    A=cv2.imread(J+'arte/chefes.png',-1); C=[k for k in M if M[k]['folha']=='chefes']; P=[]
    for k in C:
        for z,q in enumerate(M[k]['q']): P.append((k,z,A[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])].copy()))
    P.sort(key=lambda t:-t[2].shape[0]); W=4092; x=y=1; hh=0; pos=[]
    for k,z,I in P:
        h,w=I.shape[:2]
        if x+w+2>W: x=1; y+=hh+2; hh=0
        pos.append((x,y)); M[k]['q'][z][:2]=[x,y]; x+=w+2; hh=max(hh,h)
    B=np.zeros((y+hh+2,W,4),np.uint8)
    for (k,z,I),(x,y) in zip(P,pos): B[y:y+I.shape[0],x:x+I.shape[1]]=I
    cv2.imwrite(J+'arte/chefes.png',B); print('chefes',B.shape)
    json.dump(M,open(J+'arte/sprites.json','w'))

"""Mimizinha, a que chora por tudo: chefe do mundo 6. Quadros dos videos em hf2/f_mz*, lencos da folha de poses"""
import cv2,numpy as np,pickle,os
import filme93 as F
S='/home/claude/rw/hf2/'; K=1.24; P0=7.0
def grade(I,p):
    I=I.astype(np.int16); r=[]
    for ax in (0,1): g=np.abs(np.diff(I,axis=ax)).sum(2).sum(1-ax).astype(float); g=np.minimum(g,np.percentile(g,99)); x=np.arange(len(g)); r.append((-np.angle((g*np.exp(-2j*np.pi*(x+1)/p)).sum())/(2*np.pi)*p)%p)
    return r
def parada(a,k,p=P0,junto=True):
    I=cv2.imread(S+a+'.png')[:,1024*k:1024*k+1024]; f=np.median(I[:16].reshape(-1,3),0); oy,ox=grade(I,p); ny=int((1024-oy)/p); nx=int((1024-ox)/p); O=np.zeros((ny,nx,3),np.uint8); m=p*.28
    for j in range(ny):
        for i in range(nx): y=oy+j*p; x=ox+i*p; O[j,i]=np.median(I[int(y+m):int(y+p-m)+1,int(x+m):int(x+p-m)+1].reshape(-1,3),0)
    d=np.abs(O.astype(int)-f).max(2); fu=(d<20).astype(np.uint8); n,l=cv2.connectedComponents(fu,connectivity=4); bo=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); c=np.bincount(l.ravel()); A=~np.isin(l,[z for z in range(1,n) if z in bo or c[z]>=5]); R=np.dstack([O,A.astype(np.uint8)*255]); R[~A]=0
    return R if not junto else F.maior(R)
def corta(R): ys,xs=np.nonzero(R[...,3]); return R[ys.min():ys.max()+1,xs.min():xs.max()+1]
def filme(v,ref):
    c=S+v+'.pkl'
    if not os.path.exists(c): np.save(S+ref+'.npy',parada(*REF[ref])); pickle.dump(F.quadros(v,[ref],P0*480/1024),open(c,'wb'))
    return pickle.load(open(c,'rb'))
REF={'mz_a':('mz',3),'mz_g':('mzg',1),'mz_d':('mzd',1)}
def anima(v,ref,ix,cx=None):
    L=filme(v,ref); q=[]; X=None
    for i in ix:
        R,ox,oy=L[i]; R=F.maior(R); ys,xs=np.nonzero(R[...,3]); b=ys.max(); 
        if X is None: k=ys>b-6; X=(xs[k].min()+xs[k].max())/2+ox; Y=b+1+oy
        x0,y0=xs.min(),ys.min(); I=R[y0:b+1,x0:xs.max()+1].copy(); q.append((I,int(round(X-ox))-x0,int(round(Y-oy))-y0))
    return q
def cor(h): return (int(h[4:],16),int(h[2:4],16),int(h[:2],16),255)
def gota(w,h):
    """lagrima gorda de pixel art, com brilho"""
    I=np.zeros((h+2,w+2,4),np.uint8); 
    for y in range(h):
        t=(y+.5)/h; r=w/2*(np.sqrt(max(0,1-((t-.66)/.34)**2)) if t>.66 else (t/.66)**1.25)
        for x in range(w):
            u=x+.5-w/2
            if abs(u)<=r: s=u/(w/2)*.7+(t-.6); I[y+1,x+1]=cor('1f8fe0') if s>.42 else (cor('46c4ff') if s>-.12 else cor('8fe6ff'))
    a=(I[...,3]>0).astype(np.uint8); e=cv2.erode(a,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8)); I[(a>0)&(e==0)]=cor('123c78'); yb=int(h*.55); I[yb:yb+3,int(w*.32)]=cor('ffffff'); I[yb,int(w*.32)+1]=cor('ffffff'); return I
def quadros():
    O={}; O['guruzinha_anda']=anima('mza','mz_a',range(0,32,2)); O['guruzinha_fala']=O['guruzinha_anda'][::2]; O['guruzinha_ataca']=anima('mzg','mz_g',range(0,16)); d=anima('mzd','mz_d',range(0,16,2)); O['guruzinha_caido']=d; O['guruzinha_morto']=d[:1]
    R=parada('mzr',0,12.5); R=corta(R); O['ret_guruzinha']=[(R,R.shape[1]/2,R.shape[0])]
    O['lagrima']=[(g,g.shape[1]/2,g.shape[0]) for g in (gota(13,20),gota(14,18),gota(15,17),gota(14,18))]
    T=parada('mz_lenco',0,junto=False); n,l,s,_=cv2.connectedComponentsWithStats((T[...,3]>0).astype(np.uint8),connectivity=8); z=sorted([k for k in range(1,n) if 60<s[k][4]<400],key=lambda k:-s[k][4])[:1]; T[l!=z[0]]=0; T=corta(T); O['lenco']=[(q,q.shape[1]/2,q.shape[0]/2+7) for q in (np.rot90(T,k).copy() for k in range(4))]
    O['moedao']=[(m,m.shape[1]/2,m.shape[0]) for m in (moedao(22),moedao(16),moedao(8),moedao(16))]
    return O
def moedao(w,h=24):
    """moedona de ouro com cifrao, girando"""
    I=np.zeros((h+2,w+2,4),np.uint8); y,x=np.mgrid[0:h,0:w]; r=((x+.5-w/2)/(w/2))**2+((y+.5-h/2)/(h/2))**2; a=r<=1; J=I[1:-1,1:-1]
    J[a]=cor('f2b01e'); J[a&(r<.62)]=cor('ffd24a'); J[a&(x+.5<w*.32)&(r>.62)]=cor('ffe98a'); J[a&(x+.5>w*.7)&(r>.62)]=cor('b56a12')
    if w>12:
        S=['..#..','.####','#.#..','.###.','..#.#','####.','..#..']
        for j,l in enumerate(S):
            for i,c in enumerate(l):
                if c=='#': q=int(w/2-5*(w/22)+i*2*(w/22)); J[5+j*2:7+j*2,q:q+max(1,int(2*w/22))]=cor('8a4a0a')
    b=(I[...,3]>0).astype(np.uint8); e=cv2.dilate(b,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8)); I[(e>0)&(b==0)]=cor('3a1606'); return I
if __name__=='__main__':
    O=quadros(); L=[]
    for n,q in O.items():
        r=[]
        for I,ax,ay in q[:16]:
            c=np.full((150,150,3),130,np.uint8); h,w=I.shape[:2]; y=int(146-ay) if h>40 else 60; x=int(75-ax); k=I[...,3]>0; k=k[max(0,-y):]; I=I[max(0,-y):]; y=max(0,y); h=min(I.shape[0],150-y); x1=max(0,-x); w2=min(w,150-x); c[y:y+h,x+x1:x+w2][k[:h,x1:w2]]=I[:h,x1:w2][k[:h,x1:w2]][:,:3]; r.append(c)
        while len(r)<16: r.append(r[0]*0)
        cv2.putText(r[0],n,(1,9),0,.3,(0,255,255),1); L.append(np.hstack(r)); print(n,len(q),q[0][0].shape,q[0][1:])
    cv2.imwrite('/tmp/mi.png',np.vstack(L))

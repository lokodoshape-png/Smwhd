import cv2,numpy as np,glob
from filme93 import fase
S='/home/claude/rw/hf2/'; he=lambda s:np.array([int(s[4:],16),int(s[2:4],16),int(s[:2],16)],float)
R={'fogo':['7a1008','c41c0c','ea5a0c','fb9a14','ffd23c','fff6b8'],'gelo':['123a78','1c62b8','2f97e4','6cc8fa','b4ecff','f4ffff'],'verde':['0e4a1c','1a7a26','3cb42e','86dc3c','ccf678','f8ffd8'],'roxo':['4a1068','7c1ca0','b838d0','e46cec','fab0f6','fff0ff']}
def quadros():
    p=11.42*480/1024; L=[]
    for a in sorted(glob.glob(S+'f_fogo/*.png'))[:16]:
        I=cv2.imread(a); oy,ox=fase(I,p); G=cv2.warpAffine(I,np.array([[8/p,0,-ox*8/p],[0,8/p,-oy*8/p]]),(int((480-ox)/p)*8,int((480-oy)/p)*8),flags=cv2.INTER_CUBIC); h,w=G.shape[0]//8,G.shape[1]//8
        O=np.median(G.reshape(h,8,w,8,3).transpose(0,2,1,3,4)[:,:,2:6,2:6].reshape(h,w,16,3),2); b,g,r=O[...,0],O[...,1],O[...,2]; A=(r>b+20)&(r>130)
        base=int((880*480/1024-oy)/p); A[base:]=False; n,l,s,_=cv2.connectedComponentsWithStats(A.astype(np.uint8),connectivity=8); A=np.isin(l,[z for z in range(1,n) if s[z][4]>=2])
        v=(r*.35+g*.65); q=np.digitize(v,[62,95,135,178,222]); bo=A&(cv2.erode(A.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))==0); q=np.where(bo,np.minimum(q,1),q); L.append((A,q,int(round(512*480/1024/p-ox/p)),base))
    O={}
    for n,cs in R.items():
        c=np.array([he(x) for x in cs]).astype(np.uint8); O['jato_'+n]=[]
        for A,q,ax,ba in L:
            I=np.dstack([c[q],A.astype(np.uint8)*255]); I[~A]=0; ys,xs=np.nonzero(A); O['jato_'+n].append((I[ys.min():ba,xs.min():xs.max()+1].copy(),ax-xs.min(),ba-ys.min()))
    return O
if __name__=='__main__':
    O=quadros(); r=[]
    for n,Q in O.items():
        l=[]
        for I,ax,ay in Q: c=np.full((80,44,3),(60,40,40),np.uint8); ys,xs=np.nonzero(I[...,3]); y=ys+78-ay; x=xs+22-ax; k=(y>=0)&(x>=0)&(x<44); c[y[k],x[k]]=I[ys[k],xs[k],:3]; l.append(c)
        r.append(np.hstack(l))
    cv2.imwrite('/tmp/fg.png',cv2.resize(np.vstack(r[:2]),None,fx=2.4,fy=2.4,interpolation=0))

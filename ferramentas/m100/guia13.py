"""Folhas-guia de movimento: as melhores poses do Riky em grade 8x4, para o gerador copiar o movimento em outra roupa."""
import sys; sys.argv=['x']
import riky13 as R,cv2,numpy as np
S={f:R.celas(R.T.le(R.D+f'riky-ricky-{f}.png')) for f in(1,2,3,4)}
G={'A':[[(1,0,0),(1,0,2),(1,0,4),(2,1,0),(2,1,2),(2,1,3),(2,1,4),(2,1,6)],[(1,1,i) for i in range(8)],[(1,2,1),(1,2,5),(1,2,0),(1,2,2),(1,2,3),(3,3,7),(3,3,6),(3,3,0)],[(1,3,i) for i in range(8)]],
   'B':[[(2,2,i) for i in range(8)],[(3,0,i) for i in range(8)],[(3,1,i) for i in range(8)],[(2,3,i) for i in range(8)]],
   'C':[[(2,0,i) for i in range(8)],[(3,2,0),(3,2,1),(3,2,2),(3,2,3),(3,3,1),(3,3,2),(3,3,3),(3,3,4)],[(4,3,i) for i in range(8)],[(4,0,i) for i in range(8)]]}
for n,L in G.items():
    I=np.zeros((1024,1536,3),np.uint8); I[:]=(0,255,0)
    for r,l in enumerate(L):
        for c,(f,a,b) in enumerate(l):
            Z,q=S[f][a][b]; ys,xs=np.nonzero(Z[...,3]); P=Z[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=min(1,178/P.shape[1],232/P.shape[0]); P=cv2.resize(P,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h,w=P.shape[:2]
            chao=max(S[f][a][z][1][1]+S[f][a][z][1][3] for z in range(8)); sobe=max(0,min(16,int((chao-ys.max())*k*.5))); x=c*192+96-w//2; y=max(2,r*256+246-h-sobe); al=P[...,3:]/255.; I[y:y+h,x:x+w]=I[y:y+h,x:x+w]*(1-al)+P[...,:3]*al
    cv2.imwrite(f'/home/claude/rw/tools/guias/movimento-{n}.png',I)

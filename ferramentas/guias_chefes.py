"""quadros-chave dos chefes: tira a sombra do chao, alinha os pes com a pose base e poe em tela larga"""
import cv2,glob,numpy as np
D='/home/claude/rwgit/ferramentas/guias/'; T='/tmp/claude-tool-results/*/*'
P={'troll':('b6ad91ad',1,'3d3f3c00',1,'76e56701',0),'money':('b6ca3cab',0,'c881f847',1,'f2956d8d',0),'clima':('ba2bb9ef',1,'1bd5b005',1,'df4a4298',0),'teo':('a267371b',1,'22f2fe19',1,'244f7017',1),'rage':('bee719c6',1,'fd38615e',1,'85f23066',0),'hater':('72f7ace3',1,'2b183926',1,'bba3ad47',0),'bot':('25abd642',1,'f6ed2dfe',1,'4e942e3c',0)}
G=(200,200,200)
def limpa(I,n):
    f=np.median(I[:16].reshape(-1,3),0); d=np.abs(I.astype(int)-f).max(2); s=I.max(2).astype(int)-I.min(2); v=I.max(2); y=np.arange(1024)[:,None]
    lim=int(1024*(.72 if n!='bot' else .74)); som=(s<26)&(v>118)&(v<205)&(y>lim); q=((d<14)|som).astype(np.uint8); m,l=cv2.connectedComponents(q,connectivity=4); b=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); b.discard(0); F=np.isin(l,list(b))&(q>0)
    c=np.bincount(l.ravel()); 
    for z in range(1,m):
        if z not in b and c[z]>=250 and (d[l==z]<14).mean()>.5: F|=l==z
    if n=='hater': F|=(y>930)&(I[...,0]>110)&(I[...,2]>60)&(I[...,2]<140)&(np.arange(1024)[None]<1024)&(s<95) # poca embaixo do dedao
    O=I.copy(); O[F]=G; A=(~F).astype(np.uint8); m,l,st,_=cv2.connectedComponentsWithStats(A,connectivity=8)
    for z in range(1,m):
        if st[z][4]<150: O[l==z]=G; A[l==z]=0
    return O,A
def pes(A): ys,xs=np.nonzero(A); b=ys.max(); k=ys>b-45; return (xs[k].min()+xs[k].max())/2,b+1
if __name__=='__main__':
    L=[]
    for n,(a,ia,e,ie,d,ide) in P.items():
        B,A0=limpa(cv2.imread(f'hf2/b_{n}.png'),n); px,py=pes(A0); r=[]
        for t,(h,i) in {'0':(None,0),'a':(a,ia),'e':(e,ie),'d':(d,ide)}.items():
            if h: I,A=limpa(cv2.imread(glob.glob(T+h+'.png')[0])[:,1024*i:1024*i+1024],n)
            else: I,A=B,A0
            x,y=pes(A); 
            if t in 'ade' : # centro do corpo quando os pes mudam muito
                xs=np.nonzero(A)[1]; bx=np.nonzero(A0)[1]; x=np.median(xs); rx=np.median(bx)
            else: rx=x
            ybase=py if n not in('hater',) or t!='a' else py+0
            dx=int(round((rx-x)/7))*7; dy=int(round((ybase-y)/7))*7; C=np.empty((1024,1776,3),np.uint8); C[:]=G; M=np.float32([[1,0,376+dx],[0,1,dy]]); W=cv2.warpAffine(I,M,(1776,1024),flags=0,borderValue=G); C=W; cv2.imwrite(D+f'w_{n}_{t}.png',C); r.append(cv2.resize(C,(444,256),interpolation=3)); print(n,t,dx,dy)
        L.append(np.hstack(r))
    cv2.imwrite('/tmp/gc.jpg',np.vstack(L))

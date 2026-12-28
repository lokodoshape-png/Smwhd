"""Poses novas do Ricky (redesenhadas no editor a partir dos sprites originais): recorta, volta para a grade de pixels e grava no tamanho do jogo"""
import cv2,numpy as np
S='/home/claude/rw/hf2/'
def grade(I):
    """tamanho do pixel e deslocamento, pelas bordas das colunas e linhas"""
    I=I.astype(np.int16); r=[]
    for ax in (0,1):
        g=np.abs(np.diff(I,axis=ax)).sum(2).sum(1-ax).astype(float); g=np.minimum(g,np.percentile(g,99)); n=len(g); b=(-1,0,0); x=np.arange(n)
        for p in np.arange(7.6,10.6,.02):
            w=np.exp(-2j*np.pi*(x+1)/p); s=abs((g*w).sum())/g.sum()
            if s>b[0]: b=(s,p,(-np.angle((g*w).sum())/(2*np.pi)*p)%p)
        r.append(b)
    return r
def pega(arq,k,corte=None):
    I=cv2.imread(S+arq+'.png'); I=I[:,1024*k:1024*(k+1)]; fundo=np.median(I[:40].reshape(-1,3),0); (sy,py,oy),(sx,px,ox)=grade(I)
    if abs(py-px)>.15: p=py if sy>sx else px; 
    else: p=(py+px)/2
    ys=np.arange(oy,1024-p,p); xs=np.arange(ox,1024-p,p); m=p*.28; O=np.zeros((len(ys),len(xs),3),np.uint8)
    for j,y in enumerate(ys):
        for i,x in enumerate(xs): O[j,i]=np.median(I[int(round(y+m)):max(int(round(y+m))+1,int(round(y+p-m))),int(round(x+m)):max(int(round(x+m))+1,int(round(x+p-m)))].reshape(-1,3),0)
    d=np.abs(O.astype(int)-fundo).max(2); f=(d<20).astype(np.uint8); n,l=cv2.connectedComponents(f,connectivity=4); bo=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); c=np.bincount(l.ravel()); F=np.isin(l,[z for z in range(1,n) if z in bo or c[z]>=5]); a=(~F).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(a,connectivity=8); a=l==1+np.argmax(s[1:,4]); # sombra cinza clara no chao
    sb=(O.max(2).astype(int)-O.min(2)<14)&(O.max(2)>120)&(np.arange(len(ys))[:,None]>np.nonzero(a.any(1))[0].max()-4); a&=~sb
    R=np.dstack([O,a.astype(np.uint8)*255]); y,x=np.nonzero(a); R=R[y.min():y.max()+1,x.min():x.max()+1]; R[R[...,3]==0]=0; return R,round(p,2)
P={'m_ombro':('m_ombro',3),'m_ergue':('m_ergue',0),'m_bate':('m_bate',0),'jab1':('r_jab',3),'jab2':('r_jab',1),'esc1':('r_escada',1),'esc2':('r_escada',3),'direto':('r_direto',1),'guarda':('r_guarda',1),'n_ergue':('n_ergue',2),'n_corta':('n_corta',1),'b_arma':('b_arma',2),'g_ergue':('g_ergue',1),'g_soca':('g_soca',1),'s_arpao':('s_arpao',1)}
if __name__=='__main__':
    import sys; sys.path.insert(0,'/home/claude/rw/tools'); from pecas91 import SO,PA; L=[]
    for n,(a,k) in P.items():
        R,p=pega(a,k); print(n,p,R.shape); np.save(S+n+'.npy',R); L.append(R)
    L=[SO,PA]+L; C=np.full((2*106*3,9*110*2,3),130,np.uint8); C=np.full((2*110,9*106,3),130,np.uint8)
    for z,R in enumerate(L):
        y0=110*(z//9)+106-R.shape[0]; x0=106*(z%9)+2; h,w=R.shape[:2]; a=R[...,3]>0; y1=max(0,-y0); C[y0+y1:y0+h,x0:x0+min(w,C.shape[1]-x0)][a[y1:,:min(w,C.shape[1]-x0)]]=R[y1:,:min(w,C.shape[1]-x0)][a[y1:,:min(w,C.shape[1]-x0)]][:,:3]
    cv2.imwrite('/tmp/ps.png',cv2.resize(C,None,fx=2,fy=2,interpolation=0))

"""Transforma os quadros do video em sprites: volta para a grade de 1 pixel, prende as cores na paleta do quadro-chave e tira o fundo"""
import cv2,numpy as np,glob,sys
S='/home/claude/rw/hf2/'
def paleta(I,n=56):
    p=I.reshape(-1,3).astype(np.float32); cv2.setRNGSeed(3); _,l,c=cv2.kmeans(p[np.random.default_rng(1).permutation(len(p))[:min(len(p),20000)]],n,None,(3,30,.5),2,cv2.KMEANS_PP_CENTERS); return c
def fase(I,p):
    I=I.astype(np.int16); r=[]
    for ax in (0,1): g=np.abs(np.diff(I,axis=ax)).sum(2).sum(1-ax).astype(float); x=np.arange(len(g)); r.append((-np.angle((g*np.exp(-2j*np.pi*(x+1)/p)).sum())/(2*np.pi)*p)%p)
    return r
def quadros(v,ref,p=9*832/1776,guarda=None,n=56):
    """ref: lista de sprites nativos (npy) de onde sai a paleta"""
    cor=np.concatenate([np.load(S+r+'.npy').reshape(-1,4) for r in ref]); pal=paleta(cor[cor[:,3]>0][:,:3],n); L=[]
    for a in sorted(glob.glob(S+f'f_{v}/*.png')):
        I=cv2.imread(a); fundo=np.median(np.concatenate([I[60:-4,:40].reshape(-1,3),I[60:-4,-40:].reshape(-1,3)]),0); oy,ox=fase(I,p); G=cv2.warpAffine(I,np.array([[8/p,0,-ox*8/p],[0,8/p,-oy*8/p]]),(int((I.shape[1]-ox)/p)*8,int((I.shape[0]-oy)/p)*8),flags=cv2.INTER_CUBIC); h,w=G.shape[0]//8,G.shape[1]//8
        C=G.reshape(h,8,w,8,3).transpose(0,2,1,3,4)[:,:,2:6,2:6].reshape(h,w,16,3); O=np.median(C,2)
        d=np.abs(O-fundo).max(2); f=(d<26).astype(np.uint8); n,l=cv2.connectedComponents(f,connectivity=4); bo=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); c=np.bincount(l.ravel()); F=np.isin(l,[z for z in range(1,n) if z in bo or c[z]>=6]); A=(~F).astype(np.uint8)
        D=((O[:,:,None]-pal[None,None])**2).sum(3); Q=pal[D.argmin(2)].astype(np.uint8); R=np.dstack([Q,A*255]); R[A==0]=0; L.append((R,ox/p,oy/p))
    return L
def maior(R,extra=0):
    n,l,s,_=cv2.connectedComponentsWithStats((R[...,3]>0).astype(np.uint8),connectivity=8); z=1+np.argmax(s[1:,4]); k=l==z
    if extra: k|=np.isin(l,[q for q in range(1,n) if s[q][4]>=extra])
    R=R.copy(); R[~k]=0; return R
if __name__=='__main__':
    D={'golpe':['m_ergue','m_bate'],'corre':['m_ombro'],'ninja':['n_ergue','n_corta'],'gigante':['g_ergue','g_soca'],'pedra':['b_arma'],'jab':['guarda','jab1'],'direto':['guarda','direto'],'gancho':['guarda','direto'],'chora':['chora'],'cai':['cai'],'esc':['esc1'],'rcorre':['rc'],'randa':['rc']}
    import poses93 as P
    for n,a,k in (('chora','r_chora',2),('cai','r_cai',2)): R,p=P.pega(a,k); np.save(S+n+'.npy',R)
    import pickle; T={}
    for v in (sys.argv[1:] or D): T[v]=quadros(v,D[v],4.2163 if v!='esc' else 9*480/1024); pickle.dump(T[v],open(S+v+'.pkl','wb'))
    for v,L in T.items():
        C=[]
        for i,(R,_,_) in enumerate(L):
            h,w=R.shape[:2]; m=max(0,(w-128)//2); r=R[:, m:m+128]; c=np.full((h,r.shape[1],3),130,np.uint8); k=r[...,3]>0; c[k]=r[k][:,:3]; cv2.putText(c,str(i),(2,10),0,.35,(0,255,255),1); C.append(cv2.resize(c,(128,114),interpolation=0) if c.shape!=(114,128,3) else c)
        while len(C)%12: C.append(C[0]*0)
        cv2.imwrite(f'/tmp/q_{v}.png',cv2.resize(np.vstack([np.hstack(C[i:i+12]) for i in range(0,len(C),12)]),None,fx=1.6,fy=1.6,interpolation=0)); print(v,len(L),L[0][0].shape)

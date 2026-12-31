"""Rafiux da abertura (arte/ui/raf_novo.png, 8 quadros) e Kyra (arte/kyra13.png + metas). Pode repetir."""
import sys,json,cv2,numpy as np; sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']
D='/home/claude/rw/tools/hf13/'; A='/home/claude/rw/jogo/arte/'
def chave(I,verde):
    J=I.astype(int); b,g,r=J[...,0],J[...,1],J[...,2]
    s=(g-np.maximum(r,b)) if verde else (np.minimum(r,b)-g)
    lim=90 if verde else 70; a=(s<lim)
    if not verde: a|=(b<150)|(r<150) # roxo e rosa da pele ficam
    O=I.copy(); borda=cv2.dilate((~a).astype(np.uint8),np.ones((9,9),np.uint8))>0
    if verde: t=np.maximum(r,b); q=borda&(g>t); O[...,1][q]=t[q].astype(np.uint8)
    else: t=np.minimum(r,b); q=borda&(t>g+25); e=(t-g)[q]; O[...,0][q]=np.clip(b[q]-e,0,255); O[...,2][q]=np.clip(r[q]-e,0,255)
    return np.dstack([O,(a*255).astype(np.uint8)])
def limpa(Z,mn):
    n,l,s,_=cv2.connectedComponentsWithStats((Z[...,3]>0).astype(np.uint8)); Z=Z.copy(); Z[...,3][np.isin(l,[i for i in range(1,n) if s[i,4]<mn])]=0; return Z
def reduz(Z,e):
    a=(Z[...,3:]>0).astype(np.float32); N=(round(Z.shape[1]*e),round(Z.shape[0]*e)); c=cv2.resize(Z[...,:3]*a,N,interpolation=cv2.INTER_AREA); m=cv2.resize(a[...,0],N,interpolation=cv2.INTER_AREA)
    return np.dstack([np.clip(c/np.maximum(m,.01)[...,None],0,255).astype(np.uint8),((m>.5)*255).astype(np.uint8)])
def tudo():
    global X
    # Rafiux: gola sempre no mesmo x, base sempre no horizonte
    I=cv2.imread(D+'gm-rafiux.jpeg'); K=2496/2352; ax=[312,893,1497,2056,314,882,1503,2085]; W=np.zeros((416,8*400,4),np.uint8)
    Z=limpa(chave(I,True),1500)
    for i,x in enumerate(ax):
        r,c=divmod(i,4); y0=r*832; n,l,s,_=cv2.connectedComponentsWithStats((Z[y0:y0+832,:,3]>0).astype(np.uint8)); C=np.zeros((832,800,4),np.uint8); cx=int(x*K)
        m=l==max(range(1,n),key=lambda k:s[k,4] if s[k,0]<=cx<=s[k,0]+s[k,2] else 0); F=Z[y0:y0+832].copy(); F[...,3]*=m
        x0=cx-400; a0,a1=max(0,x0),min(2496,x0+800); C[:,a0-x0:a1-x0]=F[:,a0:a1]; W[:,i*400:i*400+400]=reduz(C,.5)
    cv2.imwrite(A+'ui/raf_novo.png',W)
    # Kyra
    I=cv2.imread(D+'gk-kyra.jpeg'); Z=limpa(chave(I,False),60); S=json.load(open(A+'sprites.json')); P=[]; X=2; L=np.zeros((420,2200,4),np.uint8)
    def poe(F,y): 
        global X; h,w=F.shape[:2]; L[y:y+h,X:X+w]=F; q=[X,y,w,h]; X+=w+3; return q
    def corta(F): ys,xs=np.nonzero(F[...,3]); return F[ys.min():ys.max()+1,xs.min():xs.max()+1],xs.min(),ys.max()+1
    def linha(e,y):
        global X; X=2; Q=[]
        for i in range(8):
            F=Z[310:830,i*312:(i+1)*312]; G,x0,_=corta(F); R=reduz(G,e); Q.append(poe(R,y)+[round((156+(6 if i==5 else 0)-x0)*e,1)-0,R.shape[0]])
        return Q
    a=linha(80/485,2); b=linha(80/485,90)
    S['npg_kyra']={'folha':'kyra13','k':round(126*1.5/80,3),'q':a}; S['np_kyra']={'folha':'kyra13','k':round(57/80,3),'q':[b[0],b[1],b[2],b[3]]}
    X=2
    for k,i,alt in(('it_coracao1',0,46),('it_escudo',2,46),('kyra_colmeia',3,46),('kyra_trevo',2,20)):
        F,_,_=corta(Z[860:1160,i*312:(i+1)*312]); R=reduz(F,alt/F.shape[0]); q=poe(R,180); S[k]={'folha':'kyra13','k':round(52/46,3) if alt==46 else 1,'q':[q+[q[2]/2,q[3]]]}
    cv2.imwrite(A+'kyra13.png',L[:240,:1000]); json.dump(S,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False)
    def fundo(M,c): a=M[...,3:]/255.; return (M[...,:3]*a+np.array(c)*(1-a)).astype(np.uint8)
    cv2.imwrite('/tmp/raf.png',cv2.resize(fundo(W,(90,40,60)),None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST)); cv2.imwrite('/tmp/ky.png',cv2.resize(fundo(L[:240,:600],(90,120,90)),None,fx=2.5,fy=2.5,interpolation=cv2.INTER_NEAREST))
if __name__=='__main__': tudo()

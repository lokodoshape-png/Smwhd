"""pisos novos dos mundos 1 a 9 (tools/hf13/terNN.jpeg): mesmas caixas de guiater.py; parede 192x128 sem emenda no lugar da de 96x64"""
import cv2,json,numpy as np,sys,os; sys.path[:0]=['/home/claude/m100']
from guiater import L,BL,J0
A='/home/claude/rw/jogo/arte/'; JS=json.load(open(A+'mundos.json')); PV=[]
def costura(P,w,h):
    """fecha a textura: a sobra depois de w volta sobre o começo, cortada no caminho de menor diferença"""
    def x(P,w):
        s=P.shape[1]-w; a=P[:,:s].astype(float); b=P[:,w:].astype(float); d=((a-b)**2).sum(2); C=d.copy()
        for y in range(1,len(C)): q=np.pad(C[y-1],1,constant_values=1e18); C[y]+=np.minimum(np.minimum(q[:-2],q[1:-1]),q[2:])
        O=P[:,:w].copy(); k=int(C[-1].argmin())
        for y in range(len(C)-1,-1,-1):
            O[y,:k]=P[y,w:w+k]
            if y: l=max(0,k-1); k=l+int(C[y-1][l:k+2].argmin())
        return O
    P=x(P,w); return x(P.transpose(1,0,2),h).transpose(1,0,2)
def le(I,verde,x,y,z,w,h,chave=True):
    k=I.shape[1]/1536; P=np.zeros((h,w,4),np.uint8)
    for r in range(h):
        y0=int(round((y+r*z+z*.24)*k)); y1=max(y0+1,int(round((y+(r+1)*z-z*.24)*k)))
        if y1>I.shape[0]: break
        for c in range(w):
            x0=int(round((x+c*z+z*.24)*k)); x1=max(x0+1,int(round((x+(c+1)*z-z*.24)*k))); q=I[y0:y1,x0:x1]
            if q.size==0: continue
            m=np.median(q.reshape(-1,3),0).astype(int); b,g,v=m
            if chave:
                s=g-max(b,v) if verde else min(b,v)-g
                if s>(80 if verde else 90): continue
                if s>14 and (verde or abs(b-v)<60): 
                    if verde: m[1]=max(b,v)
                    else: m[0]-=s; m[2]-=s
            P[r,c]=[*np.clip(m,0,255),255]
    n,l,s,_=cv2.connectedComponentsWithStats((P[...,3]>0).astype(np.uint8)); P[np.isin(l,[i for i in range(1,n) if s[i,4]<3])]=0; return P
for w in map(int,sys.argv[1:] or range(1,10)):
    J=JS[str(w)]; O=J0[str(w)]; F=A+f'mundo_{w}.png'; B=f'/home/claude/rw/tools/enf_original/com_enf_{w}.png'
    if not os.path.exists(B): cv2.imwrite(B,cv2.imread(F,-1)); 
    M=cv2.imread(B,-1); I=cv2.imread(f'/home/claude/rw/tools/hf13/ter{w:02d}.jpeg'); vd=w in(4,7,9)
    def bota(a,P): P=P[:a[3],:a[2]]; M[a[1]*3:(a[1]+P.shape[0])*3,a[0]*3:(a[0]+P.shape[1])*3]=cv2.resize(P,None,fx=3,fy=3,interpolation=0)
    R={k:le(I,vd,x+(200 if k=='pi' else 0),y,z,256 if k=='meio' else O[k][2],O[k][3]) for k,(x,y,z) in L.items()}
    me=R['meio']; me=np.hstack([me,me[:,:1]]); bota(O['meio'],me)
    for k in('pi','le','ld','esq','dir'): bota(O[k],R[k])
    bota(O['pe'],R['pi'][:,:56]); bota(O['pd'],R['pi'][:,-56:]); bota(O['pm'],R['pi'][:,56:56+O['pm'][2]])
    # nas beiras da parede a textura nao pode ter furo
    c=le(I,vd,BL[0]+4,BL[1]+4,4,197,122,False)[...,:3]; c=np.vstack([c,c[58:70]]) # o desenho repete a cada 64: o fim sai do meio
    co=costura(c,192,128); co=np.dstack([co,np.full(co.shape[:2],255,np.uint8)]); y=((M.shape[0]+5)//3); N=np.zeros((y*3+(co.shape[0]+1)*3,M.shape[1],4),np.uint8); N[:M.shape[0]]=M; M=N
    ce=np.vstack([co,co[:1]]); ce=np.hstack([ce,ce[:,:1]]); J['corpo']=[0,y,192,co.shape[0]]; bota([0,y,193,co.shape[0]+1],ce); cv2.imwrite(F,M); print(w,co.shape,M.shape)
    V=np.zeros((230,620,3),np.uint8); V[:]=(120,90,80)
    def poe(P,x,y): h,q=P.shape[:2]; h=min(h,230-y); q=min(q,620-x); a=P[:h,:q,3:]/255.; V[y:y+h,x:x+q]=V[y:y+h,x:x+q]*(1-a)+P[:h,:q,:3]*a
    poe(R['meio'],0,4); poe(R['meio'],256,4); 
    for i in range(2):
        for j in range(3): poe(co[:,:],j*192,42+i*co.shape[0])
    poe(R['pi'],380,150); poe(R['esq'],340,60); poe(R['dir'],380,60); PV.append(V)
json.dump(JS,open(A+'mundos.json','w'),separators=(',',':')); 
if len(PV)%2: PV.append(PV[0]*0)
cv2.imwrite('/tmp/ter9.png',np.vstack([np.hstack(PV[i:i+2]) for i in range(0,len(PV),2)]))

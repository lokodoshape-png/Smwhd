"""enfeites novos (tools/hf13/enfNN.jpeg, 2x4 = p0..p7) -> acrescenta em arte/mundo_N.png e troca as medidas em mundos.json. Guarda o original e pode repetir."""
import sys,os,json,shutil,cv2,numpy as np; sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']
import gente13 as G0, atelie as T
A='/home/claude/rw/jogo/arte/'; D='/home/claude/rw/tools/hf13/'; O='/home/claude/rw/tools/enf_original/'; os.makedirs(O,exist_ok=True)
if not os.path.exists(O+'mundos.json'): shutil.copy(A+'mundos.json',O)
J=json.load(open(O+'mundos.json')); PV=[]
FICA={1:[6]} # a plaquinha do mundo 1 tem desenho entalhado por cima
for w in range(1,11):
    if not os.path.exists(O+f'mundo_{w}.png'): shutil.copy(A+f'mundo_{w}.png',O)
    if not os.path.exists(D+f'enf{w:02d}.jpeg'): continue
    M=cv2.imread(O+f'mundo_{w}.png',-1); I=cv2.imread(D+f'enf{w:02d}.jpeg'); verde=I[5,5,2]<120; Z=G0.limpa(G0.chave(I,verde),260); H,W=Z.shape[:2]
    n,l,s,c=cv2.connectedComponentsWithStats((Z[...,3]>0).astype(np.uint8)); L=[]; linha=0; X=0; tiras=[]
    for i in range(8):
        r,k=divmod(i,4); m=np.isin(l,[q for q in range(1,n) if int(c[q][0]//(W/4))==k and int(c[q][1]//(H/2))==r]); F=Z.copy(); F[...,3]*=m; ys,xs=np.nonzero(m); F=F[ys.min():ys.max()+1,xs.min():xs.max()+1]
        a=J[str(w)][f'p{i}']; ow,oh=a[2],a[3]
        if i in FICA.get(w,[]): continue
        e=min(oh/F.shape[0],ow*1.12/F.shape[1]); h=max(6,round(F.shape[0]*e)); P=T.pixel(F,h,40,False); L.append((i,P))
    y0=((M.shape[0]+5)//3)*3; x=0; al=0; U=[]
    for i,P in L:
        if (x+P.shape[1]+2)*3>M.shape[1]: x=0; y0+=al*3+6; al=0
        U.append((i,P,x,y0//3)); x+=P.shape[1]+2; al=max(al,P.shape[0])
    N=np.zeros((y0+al*3,M.shape[1],4),np.uint8); N[:M.shape[0]]=M
    for i,P,x,y in U:
        R=cv2.resize(P,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST); N[y*3:y*3+R.shape[0],x*3:x*3+R.shape[1]]=R; a=J[str(w)][f'p{i}']; J[str(w)][f'p{i}']=[x,y,P.shape[1],P.shape[0]]+a[4:]
    cv2.imwrite(A+f'mundo_{w}.png',N); print(w,verde,N.shape,[(i,P.shape[1],P.shape[0]) for i,P,_,_ in U])
    B=np.full((300,1000,3),((150,120,90) if w%2 else (90,70,60)),np.uint8); x=4
    for i,P,_,_ in U:
        h,q=P.shape[:2]; al_=P[...,3:]/255.
        if x+q<1000: S=B[290-h:290,x:x+q]; S[:]=S*(1-al_)+P[...,:3]*al_; x+=q+6
    PV.append(B[150:])
json.dump(J,open(A+'mundos.json','w'),separators=(',',':')); cv2.imwrite('/tmp/enfn.png',np.vstack(PV)) if PV else None

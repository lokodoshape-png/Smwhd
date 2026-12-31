"""piso novo do mundo 10: recorta nas mesmas caixas da guia, tira o verde, reduz por maioria e grava por cima no atlas atual"""
import cv2,json,numpy as np,sys; sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']
import gente13 as G0
J=json.load(open('/home/claude/rw/jogo/arte/mundos.json'))['10']; F='/home/claude/rw/jogo/arte/mundo_10.png'; M=cv2.imread(F,-1); I=cv2.imread('/home/claude/rw/tools/hf13/ter10.jpeg'); k=I.shape[1]/1536; Z=I.astype(int)
def pega(x,y,z,w,h,chave=True):
    P=np.zeros((h,w,4),np.uint8)
    for r in range(h):
        for c in range(w):
            x0,x1=(x+c*z+z*.22)*k,(x+(c+1)*z-z*.22)*k; y0,y1=(y+r*z+z*.22)*k,(y+(r+1)*z-z*.22)*k; q=I[int(round(y0)):max(int(round(y1)),int(round(y0))+1),int(round(x0)):max(int(round(x1)),int(round(x0))+1)]
            if q.size==0: continue
            m=np.median(q.reshape(-1,3),0); g=m[1]-max(m[0],m[2])
            if chave and g>90 and m[0]<150: continue
            if chave and g>12 and m[1]>m[0]*1.25: m[1]=max(m[0],m[2])
            P[r,c]=[*m,255]
    return P
def bota(n,P):
    a=J[n]; h=min(a[3],P.shape[0]); w=min(a[2],P.shape[1]); R=cv2.resize(P[:h,:w],None,fx=3,fy=3,interpolation=0); M[a[1]*3:(a[1]+h)*3,a[0]*3:(a[0]+w)*3]=R
me=pega(0,40,6,256,38); me=np.hstack([me,me[:,:1]]); bota('meio',me)
pi=pega(108,330,6,224,46); bota('pi',pi)
# pe/pm/pd saem da mesma plataforma, com emenda no mesmo ponto
bota('pe',pi[:,:56]); bota('pd',pi[:,-56:]); pm=pi[:,56:153].copy(); 
for i in range(10): a=(i+1)/11; pm[:,96-9+i]=np.where(a>.5,pm[:,i],pm[:,96-9+i])
bota('pm',pm)
co=pega(40,640,5,96,65,False); co=np.hstack([co,co[:,:1]]); bota('corpo',co)
bota('le',pega(560,640,5,10,65)); bota('ld',pega(660,640,5,10,65)); bota('esq',pega(780,660,6,40,38)); bota('dir',pega(1080,660,6,40,38))
cv2.imwrite(F,M); a=M[...,3:]/255.; cv2.imwrite('/tmp/m10.png',(M[...,:3]*a+np.array([120,90,80])*(1-a)).astype(np.uint8)[350:900])

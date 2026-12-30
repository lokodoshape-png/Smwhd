"""chao dos vales em alta: 3072x1728 com mato, pedrinha e brilho pintados nas areas lisas -> fundos/vale_N.fundo"""
import cv2,numpy as np,os,sys
J='/home/claude/rw/jogo/fundos/'; O='/home/claude/m100/orig/'; os.makedirs(O,exist_ok=True)
for w in map(int,sys.argv[1:]):
    f=J+f'vale_{w}.fundo'
    if not os.path.exists(O+f'{w}.webp'): open(O+f'{w}.webp','wb').write(open(f,'rb').read())
    H=cv2.imread(f'/home/claude/m100/hd_{w}.png'); I=cv2.resize(H,(3072,1728),interpolation=cv2.INTER_AREA).astype(np.float32); I=I+.55*(I-cv2.GaussianBlur(I,(0,0),1.1))
    og=cv2.resize(cv2.imread(O+f'{w}.webp').astype(np.float32),(3072,1728),interpolation=cv2.INTER_CUBIC); I+=(og-cv2.GaussianBlur(og,(0,0),4))*.35 # textura do pincel original
    rg=np.random.default_rng(w); g=cv2.cvtColor(np.clip(I,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32); mu=cv2.blur(g,(41,31)); sd=np.sqrt(np.maximum(cv2.blur(g*g,(41,31))-mu*mu,0)); liso=sd<{4:7,5:7,7:8,9:7,10:0,11:0}.get(w,9)
    n=0; I=np.clip(I,0,255)
    for _ in range(5200):
        x,y=int(rg.integers(20,3050)),int(rg.integers(20,1708))
        if not liso[y,x]: continue
        c=I[y-3:y+4,x-3:x+4].reshape(-1,3).mean(0); n+=1; gr=c[1]>c[2]+8 and c[1]>c[0]+8
        if w in (1,4,6) and gr: # tufos de capim: tres folhinhas
            for k in (-1,0,1):
                al=int(rg.integers(3,7))
                for q in range(al): xx=x+k*2+(k*q)//3; I[y-q,xx]=np.clip(c*(1.10+.05*q) if q else c*.80,0,255)
            I[y+1,x-3:x+4]=I[y+1,x-3:x+4]*.90
        elif w in (2,5,8,9): # pedrinha com sombra
            r=int(rg.integers(1,3)); I[y,x-r:x+r+1]=c*1.13; I[y+1,x-r:x+r+1]=c*.80
            if r>1: I[y-1,x-1:x+1]=c*1.18
        elif w==3: # onda fofa de neve
            l=int(rg.integers(5,12)); I[y,x-l:x+l]=I[y,x-l:x+l]*.965; I[y+1,x-l+2:x+l-2]=I[y+1,x-l+2:x+l-2]*.982
        elif w==7: I[y,x]=np.minimum(255,c*1.5+40); I[y+1,x]=c*1.2; I[y,x+1]=c*1.2
    V=np.clip(I,0,255).astype(np.uint8); cv2.imwrite('/tmp/as.webp',V,[cv2.IMWRITE_WEBP_QUALITY,88]); os.replace('/tmp/as.webp',f); print(w,n,os.path.getsize(f)//1024,'KB')

import cv2,numpy as np,shutil,os,sys; from PIL import Image
sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']; import gente13 as G0
A='/home/claude/rw/jogo/arte/'; B='/home/claude/rw/tools/ui_0132/'; I='/home/claude/rw/instalador/'
for f in(A+'icone.png',A+'icone192.png',A+'icone_frente.png',A+'icone_mono.png',I+'riky.ico',I+'lado.bmp',I+'topo.bmp'):
    if not os.path.exists(B+os.path.basename(f)): shutil.copy(f,B)
Z=G0.chave(cv2.imread('/home/claude/rw/tools/hf13/titulo.jpeg'),True)[838:1664,4:620]; Z=G0.limpa(Z,900); Z=Z[:440]; ys,xs=np.nonzero(Z[...,3]); Z=Z[ys.min():,xs.min():xs.max()+1]
L=cv2.imread(A+'ui/logo.png',-1); ys,xs=np.nonzero(L[...,3]); L=L[ys.min():ys.max()+1,xs.min():xs.max()+1]
def cola(M,P,x,y):
    h,w=P.shape[:2]; x0,y0=max(0,x),max(0,y); x1,y1=min(M.shape[1],x+w),min(M.shape[0],y+h); P=P[y0-y:y1-y,x0-x:x1-x].astype(float); S=M[y0:y1,x0:x1].astype(float); a=P[...,3:]/255; b=S[...,3:]/255; o=a+b*(1-a); S[...,:3]=(P[...,:3]*a+S[...,:3]*b*(1-a))/np.maximum(o,1e-6); S[...,3:]=o*255; M[y0:y1,x0:x1]=S.astype(np.uint8)
def esc(P,w): a=P[...,3:]/255.; Q=cv2.resize(np.dstack([P[...,:3]*a,P[...,3]]).astype(np.float32),(w,round(P.shape[0]*w/P.shape[1])),interpolation=cv2.INTER_AREA if w<P.shape[1] else cv2.INTER_LINEAR); al=Q[...,3:]/255; Q[...,:3]/=np.maximum(al,1e-4); return np.clip(Q,0,255).astype(np.uint8)
def contorno(P,r):
    P=cv2.copyMakeBorder(P,r,0,r,r,cv2.BORDER_CONSTANT); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); a=cv2.GaussianBlur(cv2.dilate(P[...,3],k),(3,3),0); M=np.dstack([np.full_like(a,26),np.full_like(a,10),np.full_like(a,20),a]); cola(M,P,0,0); return M
f=cv2.imread(A+'icone_fundo.png',-1); f=f if f.shape[2]==4 else np.dstack([f,np.full(f.shape[:2],255,np.uint8)])
M=cv2.resize(f,(512,512),interpolation=cv2.INTER_CUBIC); M[...,3]=255; R=contorno(esc(Z,520),7); cola(M,R,-4,512-R.shape[0]+18+0); l=esc(L,404); cola(M,l,54,10)
old=cv2.imread(B+'icone.png',-1); M[...,3]=old[...,3]; cv2.imwrite(A+'icone.png',M); cv2.imwrite(A+'icone192.png',cv2.resize(M,(192,192),interpolation=cv2.INTER_AREA))
F=np.zeros((432,432,4),np.uint8); R=contorno(esc(Z,262),4); cola(F,R,82,350-R.shape[0]+10); l=esc(L,196); cola(F,l,118,96); cv2.imwrite(A+'icone_frente.png',F)
mo=np.zeros_like(F); mo[...,:3]=255; mo[...,3]=cv2.imread(B+'icone_mono.png',-1)[...,3]; 
Image.fromarray(cv2.cvtColor(M,cv2.COLOR_BGRA2RGBA)).save(I+'riky.ico',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
cv2.imwrite('/tmp/ic.png',np.hstack([M,cv2.resize(F,(512,512)),cv2.resize(cv2.copyMakeBorder(cv2.imread(I+'lado.bmp'),0,0,0,0,0),(270,512)).repeat(1,0).__array__()[...,[0,1,2]].copy() if False else np.zeros((512,4,4),np.uint8)]))

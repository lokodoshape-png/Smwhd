"""balanço de cada mundo: corda em gomos que emendam, ponta, gancho de teto e apoio que nasce do chão. Mais os apoios das outras mecânicas. Base: desenhos do nosso gerador (Modal)."""
import cv2, numpy as np, math, json, os, sys
from PIL import Image
sys.path.insert(0,'/home/claude/rw/finais'); from cores import paleta; import giro2 as G2; from giro2 import abre,maior,caixa,nitido,red
S={}; META={}; K=1.1; GO=24/K; TN=(20,14,26)
def add(n,I,ax,ay): S.setdefault(n,[]).append((I,ax,ay))
def limpo(I,minimo=160):
    n,l,st,_=cv2.connectedComponentsWithStats((I[...,3]>0).astype(np.uint8)); O=I.copy()
    for i in range(1,n):
        if st[i,4]<minimo: O[l==i]=0
    return O
def parte(I,y0,y1,x0=0,x1=None): O=np.zeros_like(I); O[max(0,y0):y1,x0:x1]=I[max(0,y0):y1,x0:x1]; return O
def traca(I,p): return G2.traco(I,TN),p # G2.traco mantém o tamanho
exec(open('/home/claude/rw/engenho/apoios.py').read()); exec(open('/home/claude/rw/engenho/cordas.py').read())
def empacota(larg=2048):
    it=[(n,i,*v) for n,F in S.items() for i,v in enumerate(F)]; R={n:[None]*len(F) for n,F in S.items()}; T=np.zeros((4096,larg,4),np.uint8); x=y=1; h=0; q=[]
    for n,i,im,ax,ay in it:
        if not im[...,3].any(): print('VAZIO',n,i,im.shape); im=np.zeros((2,2,4),np.uint8); im[0,0]=255
        bb=caixa(im); q.append((n,i,im[bb[1]:bb[3],bb[0]:bb[2]],ax-bb[0],ay-bb[1]))
    for n,i,im,ax,ay in sorted(q,key=lambda t:-t[2].shape[0]):
        H,W=im.shape[:2]
        if x+W+1>larg: x=1; y+=h+2; h=0
        T[y:y+H,x:x+W]=im; R[n][i]=[int(x),int(y),int(W),int(H),round(float(ax),1),round(float(ay),1)]; x+=W+2; h=max(h,H)
    return T[:y+h+1],R
if __name__=='__main__':
    import tom; tom.tudo(S); T,R=empacota(); AR='/home/claude/rw/jogo/arte/'; T[T[...,3]==0]=0; Q,er,_=paleta(T,256); Q[Q[...,3]==0]=0; Image.fromarray(Q).save(AR+'engmundos.png',optimize=True); m=json.load(open(AR+'sprites.json'))
    for n in [k for k in m if k.startswith(('en_corda','en_prende','en_apoio','en_col_','en_gru','en_jato','en_fole','en_coxim')) or k in('en_cipo','en_cipo_f')]: del m[n]
    for n,q in R.items():
        m[n]={'folha':'engmundos','k':K,'q':q}
        if n in META: m[n].update(META[n])
    t=json.dumps(m,ensure_ascii=False,separators=(',',':')); json.loads(t); open(AR+'sprites.json.novo','w').write(t); os.replace(AR+'sprites.json.novo',AR+'sprites.json'); print(T.shape,os.path.getsize(AR+'engmundos.png')//1024,'KB erro',round(er,2)); cv2.imwrite('/tmp/em.png',cv2.cvtColor((Q[...,:3]*(Q[...,3:]/255.)+np.array([96,110,124])*(1-Q[...,3:]/255.)).astype(np.uint8),cv2.COLOR_RGB2BGR))

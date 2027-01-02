"""tira das folhas de sprites o que nenhum cadastro usa mais (sobras de versões antigas). O desenho usado não muda um pixel"""
import cv2,json,numpy as np,collections,sys,os,shutil
J='/home/claude/rw/jogo/arte/'; S=json.load(open(J+'sprites.json')); D=collections.defaultdict(list)
for k,v in S.items():
    for q in v['q']: D[v.get('folha','novos')].append(q[:4])
PULA=set(sys.argv[2].split(',')) if len(sys.argv)>2 else set(); R=[]
for n,l in D.items():
    f=J+n+'.png'
    if n in PULA or not os.path.exists(f): continue
    I=cv2.imread(f,-1); 
    if I is None or I.ndim<3 or I.shape[2]<4: continue
    M=np.zeros(I.shape[:2],bool)
    for x,y,w,h in l: M[max(0,int(y)-2):int(np.ceil(y+h))+2,max(0,int(x)-2):int(np.ceil(x+w))+2]=True
    a=I[...,3]>0; sobra=int((a&~M).sum()); 
    if sobra<2000: continue
    R.append((sobra/max(1,a.sum()),sobra,n,os.path.getsize(f)>>10))
    if sys.argv[1]=='grava':
        b=f'/home/claude/rw/tools/folhas_antes/{n}.png'; os.makedirs(os.path.dirname(b),exist_ok=True); shutil.copy(f,b); I[~M]=0; cv2.imwrite(f,I,[cv2.IMWRITE_PNG_COMPRESSION,9]); R[-1]+=(os.path.getsize(f)>>10,)
for r in sorted(R,key=lambda r:-r[0]*r[3]): print(*[round(z,2) if isinstance(z,float) else z for z in r])

"""Os oito chefes novos: le os videos de hf2/f_<chefe>_<clipe>, volta para a grade de pixels e grava uma folha por chefe em arte/mestres/<id>.png
clipes: 0 andando, a golpe normal, e entrada do especial, l especial em laco, m derrota, d derrotado respirando"""
import cv2,numpy as np,pickle,os,sys,json
sys.path.insert(0,'/home/claude/rw/tools'); import filme93 as F, mimi93 as MM
from multiprocessing import Pool
S='/home/claude/rw/hf2/'; D='/home/claude/rwgit/ferramentas/guias/'; J='/home/claude/rw/jogo/'; P=7.0; PV=P*480/1024; K=1.24
ID={'troll':'trollzito','money':'moneycoach','clima':'climatico','teo':'teorico','rage':'ragegamer','hater':'haterzinho','bot':'botnet','mz':'guruzinha'}
def grade(I):
    oy,ox=MM.grade(I,P); ny=int((I.shape[0]-oy)/P); nx=int((I.shape[1]-ox)/P); m=P*.28; O=np.zeros((ny,nx,3),np.uint8)
    for j in range(ny):
        for i in range(nx): y=oy+j*P; x=ox+i*P; O[j,i]=np.median(I[int(y+m):int(y+P-m)+1,int(x+m):int(x+P-m)+1].reshape(-1,3),0)
    f=np.median(I[:16].reshape(-1,3),0); d=np.abs(O.astype(int)-f).max(2); A=d>=18; R=np.dstack([O,A.astype(np.uint8)*255]); R[~A]=0; return R,ox/P,oy/P
def refs(b): return {t:cv2.imread(D+(f'w_{b}_{t}.png' if b!='mz' else {'0':'wz_a.png','e':'wz_g.png','d':'wz_d.png'}[t])) for t in ('0aed' if b!='mz' else '0ed')}
def faz(b):
    c=S+f'chefe_{b}.pkl'
    if os.path.exists(c): return
    G={t:grade(I) for t,I in refs(b).items()}; np.save(S+f'pal_{b}.npy',np.concatenate([g[0].reshape(-1,4) for g in G.values()])); R=G['0'][0]; A=F.maior(R); ys,xs=np.nonzero(A[...,3]); B=ys.max(); k=ys>B-6; X=(xs[k].min()+xs[k].max())/2+G['0'][1]; Y=B+1+G['0'][2]; pe={t:np.nonzero(F.maior(g[0])[...,3])[0].max()+1+g[2] for t,g in G.items()}
    V={'0':f'{b}_0','a':f'{b}_a','e':f'{b}_e','l':f'{b}_l','m':f'{b}_m','d':f'{b}_d'} if b!='mz' else {'0':'mza','e':'mz_t','l':'mzg','m':'mz_m','d':'mzd'}
    O={'X':X,'Y':Y,'pe':pe,'c':{t:F.quadros(v,[f"pal_{b}"],PV,n=80) for t,v in V.items()}}; pickle.dump(O,open(c,'wb')); print(b,X,Y,pe)
if __name__=='__main__':
    cv2.setNumThreads(1)
    with Pool(2) as p: p.map(faz,list(ID),1)
    os.makedirs(J+'arte/mestres',exist_ok=True)

import json,cv2,numpy as np
A='/home/claude/rw/jogo/arte/';J=json.load(open(A+'sprites.json'));F={}
def fr(k,i):
    m=J[k];f=m['folha']
    if f not in F:F[f]=cv2.imread(A+f+'.png',-1)
    a=[int(z) for z in m['q'][min(i,len(m['q'])-1)][:4]];return F[f][a[1]:a[1]+a[3],a[0]:a[0]+a[2]]
IM={'trollzito':4,'moneycoach':13,'climatico':4,'teorico':8,'ragegamer':7,'haterzinho':6,'botnet':12,'guruzinha':3}
B={b:[(b+'_anda',0),(b+'_ataca',IM[b]),(b+'_esp_l',4)] for b in IM}
for i,r in enumerate(('rainha','rainha2','rainha3','rainhaf')): B[r]=[(r+'_anda',0),(r+'_ataca',4),(r+'_ataca',5)]
for t in('tt1','tt2','tt3','tt4','tt5'): B[t]=[(t+'_anda',0),(t+'_ataca',4),(t+'_ataca',6)]
for b,l in B.items():
    Z=[fr(*x) for x in l];H=max(z.shape[0] for z in Z)+20;W=max(z.shape[1] for z in Z)+20;V=np.zeros((H,W*3,3),np.uint8);V[:]=(255,0,0)
    for i,z in enumerate(Z):
        h,w=z.shape[:2];y=H-10-h;x=i*W+(W-w)//2;P=V[y:y+h,x:x+w];M=z[...,3]>120;P[M]=z[...,:3][M]
    V=cv2.resize(V,None,fx=4,fy=4,interpolation=0);cv2.imwrite(f'/mnt/user-data/outputs/refs/ref-chefe-{b}.png',V);print(b,H,W,J[b+'_anda']['k'])

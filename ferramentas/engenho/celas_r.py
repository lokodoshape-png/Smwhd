"""tira das folhas originais do Riky, em alta, as poses de pendurar, escada e salto de cada forma"""
import sys,os,pickle,cv2,numpy as np; sys.argv=['x']; sys.path.insert(0,'/home/claude/m100'); sys.path.insert(0,'/root/.claude/skills/synced/aa048c7c-e586-4184-bcbd-3614880e3098_d0d393f5-ae66-4dad-8a11-eda38f2eea3e/atelie-de-sprites/scripts'); import riky13 as R
OUT='/home/claude/rw/engenho/celas_r.pkl'; O={}
for b in('ricky','capa','ninja','gelo','eletrico','gigante','mineiro','nuvem','submarino','blindado','cabeludo','rickanjo'):
    S={}; gm=b in R.GM
    for f in(1,2,3,4):
        I=(R.le_gm(b,f) if f<4 else None) if gm else (R.T.le(R.D+f'riky-{b}-{f}.png') if os.path.exists(R.D+f'riky-{b}-{f}.png') else None)
        if I is not None: S[f]=R.celas(I)
    P=R.P if b=='ricky' else(R.PG if gm else R.PF); ref=np.median([q[3] for _,q in S[1][0][:8 if b=='ricky' else 3]]); esc=R.BASE*R.ALT.get(b,1)/ref/R.KU
    for n in('pendura',):
        if n not in P: continue
        f,r,qs,an=P[n]
        if n=='pendura' and gm and 3 not in S: f,r,qs=1,2,(7,)
        if f not in S: continue
        for i in sorted(set(qs)):
            Z,q=S[f][r][i]; Z=Z.copy(); fora=np.ones(Z.shape[:2],bool); m=14; fora[max(0,q[1]-m):q[1]+q[3]+m,max(0,q[0]-m):q[0]+q[2]+m]=False; Z[fora,3]=0; ys,xs=np.nonzero(Z[...,3]); O[(b,n,i)]=(Z[ys.min():ys.max()+1,xs.min():xs.max()+1],esc)
    print(b,esc,[k[1:] for k in O if k[0]==b and k[1]=='pendura'])
pickle.dump(O,open(OUT,'wb'))

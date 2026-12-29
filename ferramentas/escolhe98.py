"""para cada fase testa várias sementes e guarda a ordem da mais diferente para a mais parecida com as outras"""
import sys,json,os
R='/home/claude/rw/'; sys.path.insert(0,R+'tools'); import fases98 as F, audita98 as A
P='/tmp/esc/'; os.makedirs(P,exist_ok=True); A.P=P[:-1]; ids=[f'{w}-{n}' for w in F.PLANO for n in F.PLANO[w]]; K=int(sys.argv[1]) if len(sys.argv)>1 else 10; L={}; C={}; U={}
for i in ids:
    w,n=map(int,i.split('-')); C[i]={}
    for z in range(K):
        try: r=F.grava(w,n,z,P)
        except Exception as e: r=None; print('erro',i,z,repr(e)[:80])
        if r: C[i][z]=A.le(i); U[(i,z)]=len(r['usou'])
    L[i]=min(C[i])
for v in range(3):
    for i in ids:
        O=[C[j][L[j]] for j in ids if j!=i]; nota={}
        for z,f in C[i].items(): s=sorted((A.sim(f,g) for g in O),reverse=True)[:3]; nota[z]=s[0]*.7+sum(s)/3*.3-.008*(U[(i,z)]*.8+len(set(f['pecas'])))
        L[i]=min(nota,key=nota.get); C[i]=dict(C[i]); U[i]=sorted(nota,key=nota.get)
    print('volta',v,flush=True)
json.dump({i:U[i] for i in ids},open('/tmp/ordem98.json','w')); json.dump(L,open(R+'tools/sementes98.json','w'))

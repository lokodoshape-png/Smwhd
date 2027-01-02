"""quais colunas de cada fase precisam mudar: a primeira fase que tem o trecho fica com ele, as outras mudam"""
import collections,sys,json
P='/home/claude/rw/jogo/fases/'; N=16
ids=[f'{m}-{n}' for m in range(1,11) for n in range(1,15 if m<10 else 9)]
def le(i): return [l for l in open(P+i+'.txt').read().split('---\n',1)[1].split('\n') if l]
def chave(L,x,N=N):
    b=[l[x:x+N].replace('o','.') for l in L]
    while b and set(b[0])<=set('.'): b.pop(0)
    while len(b)>1 and (b[-1]==b[-2] or set(b[-1])<=set('#') and set(b[-2])<=set('#')): b.pop()
    s=''.join(b); pe=sum(c not in '.#w~' for c in s); deg=sum(1 for r in b for a,c in zip(r,r[1:]) if (a=='#')!=(c=='#'))
    return None if pe+deg<9 or len(b)>26 else '\n'.join(b)
def marca():
    dono={}; M=collections.defaultdict(list); com=collections.defaultdict(set)
    for i in ids:
        L=le(i); W=len(L[0]); u=-99
        for x in range(1,W-N-1):
            k=chave(L,x)
            if k is None: continue
            if k in dono and (dono[k][0]!=i or x-dono[k][1]>=N): M[i].append(x); com[i,x].add(dono[k][0]+'@%d'%dono[k][1])
            else: dono.setdefault(k,(i,x))
    R={}
    for i,v in M.items():
        iv=[]
        for x in v:
            if iv and x<=iv[-1][1]: iv[-1][1]=x+N
            else: iv.append([x,x+N,sorted(com[i,x])[0]])
        R[i]=iv
    return R
if __name__=='__main__':
    R=marca(); print(sum(len(v) for v in R.values()),'trechos em',len(R),'fases; colunas',sum(b-a for v in R.values() for a,b,_ in v))
    for i,v in R.items(): print(i,' '.join(f'{a}-{b}({c})' for a,b,c in v))

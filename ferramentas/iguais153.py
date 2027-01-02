"""trechos iguais entre fases diferentes: janela de N colunas, comparando só as linhas com coisa (altura na tela não importa)"""
import collections,sys
P='/home/claude/rw/jogo/fases/'; N=int(sys.argv[1]) if len(sys.argv)>1 else 14
ids=[f'{m}-{n}' for m in range(1,11) for n in range(1,15 if m<10 else 9)]; V=collections.defaultdict(list)
for i in ids:
    L=[l for l in open(P+i+'.txt').read().split('---\n',1)[1].split('\n') if l]; W=len(L[0])
    for x in range(1,W-N-1):
        b=[l[x:x+N].replace('o','.') for l in L]; 
        while b and set(b[0])<=set('.'): b.pop(0)
        while len(b)>1 and (b[-1]==b[-2] or set(b[-1])<=set('#') and set(b[-2])<=set('#')): b.pop()
        s=''.join(b); pe=sum(c not in '.#w~' for c in s); deg=sum(1 for r in b for a,c in zip(r,r[1:]) if (a=='#')!=(c=='#'))
        if pe+deg<9 or len(b)>26: continue
        V['\n'.join(b)].append((i,x))
par=collections.defaultdict(list)
for k,v in V.items():
    f={a for a,_ in v}
    if len(f)>1: par[tuple(sorted(f))].append(v)
for f,v in sorted(par.items(),key=lambda z:-len(z[1]))[:60]:
    at={}
    for o in v:
        for a,x in o: at.setdefault(a,[]).append(x)
    print(len(v),'janelas iguais:',', '.join(f'{a}({min(x)}-{max(x)+N})' for a,x in at.items()))

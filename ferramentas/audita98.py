"""Auditoria de repetição: compara cada fase com todas as outras em 5 medidas (perfil do chão, vocabulário de trechos, peças, inimigos, ritmo). 1 = igual."""
import glob,re,sys,json,numpy as np
from collections import Counter
P=sys.argv[1] if len(sys.argv)>1 else '/home/claude/rw/jogo/fases'
def le(id):
    h,g=open(f'{P}/{id}.txt').read().split('---\n'); L=[l for l in g.split('\n') if l]; W=len(L[0]); info=dict(l.split('=',1) for l in h.strip().split('\n') if not l.startswith('inimigo')); ini=[l.split('=')[1].split() for l in h.split('\n') if l.startswith('inimigo')]
    D=set('#BCPSRJmZXhf><b'); top=[]
    for x in range(W):
        y=next((y for y in range(3,len(L)) if L[y][x] in '#/\\'),len(L)); top.append(len(L)-y)
    top=np.array(top)
    sig=[]; # trechos de 12 colunas: forma relativa do chão + peças presentes
    for x in range(0,W-12,6):
        t=top[x:x+12]; t=t-t[0]; pe=''.join(sorted(set(''.join(l[x:x+12] for l in L))&set('=BCPS^~HwcgxYRJmZX><unMVQE!TaeOL'))); sig.append((tuple(np.round(t/2).astype(int)),pe))
    # sequência de situações
    return dict(id=id,W=W,H=len(L),top=top,sig=Counter(sig),pecas=Counter(''.join(L)),ini=Counter(i[0] for i in ini),info=info,L=L,ni=len(ini))
def cos(a,b):
    k=set(a)|set(b); u=np.array([a.get(i,0) for i in k],float); v=np.array([b.get(i,0) for i in k],float); return float(u@v/(np.linalg.norm(u)*np.linalg.norm(v)+1e-9))
def perfil(a,b):
    n=120; u=np.interp(np.linspace(0,1,n),np.linspace(0,1,a['W']),a['top']); v=np.interp(np.linspace(0,1,n),np.linspace(0,1,b['W']),b['top']); u=u-u.mean(); v=v-v.mean(); return max(0,float(u@v/(np.linalg.norm(u)*np.linalg.norm(v)+1e-9)))
def sim(a,b):
    pa={k:np.log1p(v) for k,v in a['pecas'].items() if k not in '.#o'}; pb={k:np.log1p(v) for k,v in b['pecas'].items() if k not in '.#o'}
    return .3*cos(a['sig'],b['sig'])+.25*perfil(a,b)+.25*cos(pa,pb)+.1*cos(a['ini'],b['ini'])+.1*(1-min(1,(abs(a['W']-b['W'])/120+abs(a['H']-b['H'])/20)))
if __name__=="__main__":
    ids=[f'{m}-{n}' for m in range(1,10) for n in range(1,15)]; F=[le(i) for i in ids]; S=np.zeros((126,126))
    for i in range(126):
        for j in range(i): S[i,j]=S[j,i]=sim(F[i],F[j])
    mx=S.max(1); print('média da maior semelhança %.3f  pares>.70: %d  >.60: %d'%(mx.mean(),(np.tril(S)>.7).sum(),(np.tril(S)>.6).sum()))
    o=np.argsort(-np.tril(S).ravel())[:14]
    for k in o: i,j=divmod(k,126); print(ids[i],ids[j],round(S[i,j],2),end=' | ')
    print(); print('larguras',sorted(Counter(f['W']//20*20 for f in F).items()),'alturas',sorted(Counter(f['H'] for f in F).items()))
    pc=Counter()
    for f in F:
        for k in f['pecas']: pc[k]+=1
    print('em quantas fases cada peça aparece',dict(pc))
    alt=[f['top'].max()-f['top'][f['top']>0].min() for f in F]; print('variação vertical média do chão',np.mean(alt)); json.dump(dict(ids=ids,mx=mx.tolist(),par=[ids[int(S[i].argmax())] for i in range(126)]),open('/tmp/aud.json','w'))

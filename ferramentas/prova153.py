"""prova trechos contra a versão guardada: prova153.py pasta_antiga id:a:b ..."""
import sys; A=sys.argv[1]; Q=sys.argv[2:]; sys.argv=['x','20','1']; sys.path.insert(0,'/home/claude/rw/tools')
import varia153 as v, repete153 as r
def le(p,i):
    a,b=open(f'{p}/{i}.txt').read().split('---\n',1); return a.split('\n')[:-1],[list(l) for l in b.split('\n') if l]
js=[]
for k,z in enumerate(Q):
    i,a,b=z.split(':')
    for l in 'LR':
        v.recorte(le(A,i),int(a),int(b),f'zv{k}{l}',l,r.JT+'fases/'); v.recorte(v.abre(i),int(a),int(b),f'zn{k}{l}',l,r.JT+'fases/'); js+=[(f'zv{k}{l}',l),(f'zn{k}{l}',l)]
res=r.prova(js)
for k,z in enumerate(Q):
    m=[r.melhor_ou_igual(res[f'zv{k}{l}',l],res[f'zn{k}{l}',l]) if (f'zn{k}{l}',l) in res and (f'zv{k}{l}',l) in res else 'sem resposta' for l in 'LR']
    print(z,'OK' if not any(m) else m, '' if not any(m) else [res.get((f'zn{k}{l}',l)) for l in 'LR'])

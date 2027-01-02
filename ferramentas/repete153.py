"""laço: acha trechos iguais, propõe mudança, prova nos dois sentidos, grava. uso: repete153.py N rodadas [semente]"""
import sys,random,collections,hashlib,json,os,subprocess,math,time
from varia153 import *
N=int(sys.argv[1]); RODADAS=int(sys.argv[2]); R=random.Random(int(sys.argv[3]) if len(sys.argv)>3 else 7)
JT='/home/claude/rw/jt/'; G='/home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64'
ids=[f'{m}-{n}' for m in range(1,11) for n in range(1,15 if m<10 else 9)]
def chave(L,x):
    b=[''.join(l[x:x+N]).replace('o','.') for l in L]
    while b and set(b[0])<=set('.'): b.pop(0)
    while len(b)>1 and (b[-1]==b[-2] or set(b[-1])<=set('#') and set(b[-2])<=set('#')): b.pop()
    s=''.join(b); pe=sum(c not in '.#w~' for c in s); deg=sum(1 for r in b for a,c in zip(r,r[1:]) if (a=='#')!=(c=='#'))
    return None if pe+deg<9 or len(b)>26 else '\n'.join(b)
T={i:abre(i) for i in ids}; ch=lambda i,F:[chave(F[1],x) for x in range(len(F[1][0])-N)]
K={i:ch(i,T[i]) for i in ids}
def indice():
    D=collections.defaultdict(list)
    for i in ids:
        for x,k in enumerate(K[i]):
            if k and x: D[k].append((i,x))
    return D
def repetidos(D):
    M={}
    for i in ids:
        v=[x for x,k in enumerate(K[i]) if k and x and any((j,z)!=(i,x) and (ids.index(j),z)<(ids.index(i),x) and (j!=i or x-z>=N) for j,z in D[k])]; iv=[]
        for x in v:
            if iv and x<=iv[-1][1]: iv[-1][1]=x+N
            else: iv.append([x,x+N])
        if iv: M[i]=iv
    return M
MEMO='/tmp/troco_memo.json'; memo=json.load(open(MEMO)) if os.path.exists(MEMO) else {}
def prova(jobs):
    """jobs: [(nome,lado)] já escritos em jt/fases; devolve {nome;lado: [bordas, falta, presos, nos]}"""
    res={}; fal=[]
    for n,l in jobs:
        h=hashlib.md5((l+open(JT+'fases/'+n+'.txt').read()).encode()).hexdigest()
        if h in memo: res[n,l]=memo[h]
        else: fal.append((n,l,h))
    ps=[]
    for k in (0,1):
        q=fal[k::2]
        if not q: continue
        a=f'/tmp/troco{k}.txt'; open(a,'w').write('\n'.join(f'{n};{l}' for n,l,_ in q)+'\n')
        ps.append((subprocess.Popen([G,'--headless','--path','.','--','--troco',a,'--teto','700','--leve','1','--rapido','1'],cwd=JT,stdout=open(a+'.log','w'),stderr=subprocess.STDOUT,env=dict(os.environ,XDG_DATA_HOME=f'/tmp/troco_d{k}')),a))
    for p,a in ps:
        p.wait()
        for l in open(a+'.log',errors='ignore'):
            if l.startswith('TROCO '):
                q=l[6:].rstrip('\n').split(';')
                if q[2]!='vazio': res[q[0],q[1]]=[q[2].split(),q[3].split(),int(q[4]),int(q[5])]
                else: res[q[0],q[1]]=[[],[],0,0]
    for n,l,h in fal:
        if (n,l) in res: memo[h]=res[n,l]
    json.dump(memo,open(MEMO,'w')); return res
tipo=lambda s:s.split('_')[0]
def melhor_ou_igual(v,n):
    if 'TETO' in v[1] or 'TETO' in n[1]: return 'teto'
    if not set(v[0])<=set(n[0]): return 'borda '+' '.join(sorted(set(v[0])-set(n[0])))
    a=collections.Counter(map(tipo,v[1])); b=collections.Counter(map(tipo,n[1]))
    for k in b:
        if b[k]>a[k]: return 'falta '+k
    return 'preso' if n[2]>v[2] else ''
falhou=collections.Counter()
def main():
    for rod in range(RODADAS):
        t0=time.time(); D=indice(); M=repetidos(D); tot=sum(len(v) for v in M.values())
        print(f'RODADA {rod} restam {tot} trechos em {len(M)} fases',flush=True)
        if not tot: break
        jobs=[]; lote=[]
        for i,iv in M.items():
            F=T[i]; pr=presos_cab(F); u=-99; W=len(F[1][0]); ped=[]
            for a,b in iv:
                n=max(1,round((b-a)/30)); ped+=[(a+(b-a)*k//n,a+(b-a)*(k+1)//n) for k in range(n)]
            R.shuffle(ped); usados=[]
            for a,b in sorted(ped,key=lambda z:falhou[i,z[0]//10]):
                a=max(4,a); b=min(W-5,b)
                if any(a-28<q and b+28>p for p,q in usados): continue
                bom=None
                for _ in range(14):
                    C,us=candidato(F,a+1,b-1,R,max(2,math.ceil((b-a)/10)),pr)
                    if not C: continue
                    ks=[chave(C[1],x) for x in range(max(1,a-N+1),min(b,W-N-1))]; rep=sum(1 for z,k in enumerate(ks) if k and any(j!=i or abs(x-(a-N+1+z))>=N and not a-N<x<b for j,x in D.get(k,())))
                    nota=rep*10-len(set(us))
                    if bom is None or nota<bom[0]: bom=(nota,C,us,rep)
                    if rep==0 and len(set(us))>1: break
                if not bom: falhou[i,a//10]+=1; continue
                usados.append((a,b)); k=len(lote); lote.append((i,a,b,bom))
                for l in 'LR':
                    recorte(F,a,b,f'zv{k}{l}',l,JT+'fases/'); recorte(bom[1],a,b,f'zn{k}{l}',l,JT+'fases/'); jobs+=[(f'zv{k}{l}',l),(f'zn{k}{l}',l)]
        res=prova([j for j in jobs if j[1]=='L'])
        bons={k for k in range(len(lote)) if (f'zv{k}L','L') in res and (f'zn{k}L','L') in res and not melhor_ou_igual(res[f'zv{k}L','L'],res[f'zn{k}L','L'])}
        print(f'   ida: {len(bons)} de {len(lote)} em {time.time()-t0:.0f}s',flush=True)
        res.update(prova([j for j in jobs if j[1]=='R' and int(j[0][2:-1]) in bons])); ok=0; mot=collections.Counter(); novos=set()
        for k,(i,a,b,bom) in enumerate(lote):
            m=''
            for l in 'LR':
                v,n=res.get((f'zv{k}{l}',l)),res.get((f'zn{k}{l}',l)); m=m or ('sem resposta' if not v or not n else melhor_ou_igual(v,n))
            if m: mot[m.split(' ')[0]+(' '+m.split(' ')[1] if m.startswith('falta') else '')]+=1; falhou[i,a//10]+=1; continue
            # só as colunas do trecho mudam: junta com o que já foi aceito na mesma fase
            L=T[i][1]; C=bom[1]
            for y in range(len(L)): L[y][a-2:b+3]=C[1][y][a-2:b+3]
            for z,(p,q) in enumerate(zip(T[i][0],C[0])):
                if p!=q: T[i][0][z]=mescla(T[i][0][z],q,a-2,b+3)
            ok+=1; novos.add(i)
        for i in novos: K[i]=ch(i,T[i]); grava(i,T[i])
        print(f'   provados {ok} de {len(lote)}; recusas {dict(mot)}; {time.time()-t0:.0f}s',flush=True)
    print('REPFIM',flush=True)
def mescla(velha,nova,a,b):
    """junta duas versões da mesma linha do cabeçalho: cada item vem da versão em que mudou"""
    if velha.startswith('inimigo='): return nova
    n,v=velha.split('=',1); w=nova.split('=',1)[1]; o=[]
    for p,q in zip(v.split(';'),w.split(';')): o.append(q if a<=int(q.split(':')[0])<=b else p)
    return n+'='+';'.join(o)
if __name__=='__main__': main()

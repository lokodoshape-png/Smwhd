"""gera, prova o alcance de cada fase com a física do jogo e troca a semente das que não passam"""
import subprocess,json,sys,os,re,glob
R='/home/claude/rw/'; ids=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='todas' else None; mx=int(sys.argv[2]) if len(sys.argv)>2 else 8
sys.path.insert(0,R+'tools'); import fases98 as F
if ids is None: ids=[f'{w}-{n}' for w in F.PLANO for n in F.PLANO[w]]
S=json.load(open(R+'tools/sementes98.json')) if os.path.exists(R+'tools/sementes98.json') else {}; D=json.load(open('/tmp/f98.json')) if os.path.exists('/tmp/f98.json') else {}
def ger(i,z):
    w,n=map(int,i.split('-'))
    while True:
        r=F.grava(w,n,z)
        if r: S[i]=z; D[i]=r; return
        z+=1
for i in ids: ger(i,S.get(i,0))
falta=ids; hist={}; ORD=json.load(open('/tmp/ordem98.json')) if os.path.exists('/tmp/ordem98.json') else {}
for volta in range(mx):
    for i in falta:
        if os.path.exists(f'/tmp/alc/{i}.txt'): os.remove(f'/tmp/alc/{i}.txt')
    subprocess.run(['bash',R+'tools/alc98.sh',*falta]); ruim=[]
    for i in falta:
        try: l=open(f'/tmp/alc/{i}.txt').read()
        except: ruim.append(i); continue
        a,m=l.split('|'); 
        if ' OK ' in a:
            fo=re.findall(r'moeda (\d+),(\d+)',m)
            if fo: # moeda fora de alcance sai da fase
                h,g=open(F.J+i+'.txt').read().split('---\n'); G=[list(x) for x in g.split('\n') if x]
                for x,y in fo: G[int(y)][int(x)]='.'
                open(F.J+i+'.txt','w').write(h+'---\n'+'\n'.join(''.join(x) for x in G)+'\n'); D[i]['moedas_tiradas']=len(fo)
        else: ruim.append(i); hist.setdefault(i,[]).append(a.split('ms=')[1][:60].strip())
    print('volta',volta,'faltam',len(ruim),' '.join(f"{i}({D[i]['estr']})" for i in ruim),flush=True)
    json.dump(S,open(R+'tools/sementes98.json','w')); json.dump(D,open('/tmp/f98.json','w')); falta=ruim
    if not ruim: break
    if volta<mx-1:
        for i in ruim:
            o=ORD.get(i,[]); k=o.index(S[i])+1 if S[i] in o else 99; ger(i,o[k] if k<len(o) else max(o+[S[i]])+1)
print({i:hist[i][-1] for i in falta if i in hist})

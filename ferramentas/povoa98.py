"""completa os inimigos: nenhum trecho plano comprido fica vazio, formações variam (sozinho, par, chão + ar), nada nasce perto do começo, de bandeira ou de arena"""
import random,re,sys,json
sys.path.insert(0,'/home/claude/rw/tools'); import fases98 as F
def faz(i):
    w,n=map(int,i.split('-')); e=F.PLANO[w][n]
    if e=='B': return 0
    p=F.J+i+'.txt'; h,g=open(p).read().split('---\n'); G=[l for l in g.split('\n') if l]; W,H=len(G[0]),len(G); R=random.Random(i+'pov'); em=lambda x,y:G[y][x] if 0<=x<W and 0<=y<H else '#'
    ini=[(l.split()[0][8:],int(l.split()[1]),int(l.split()[2])) for l in h.split('\n') if l.startswith('inimigo=')]; s=F.T(R,w,n); s.ult=[a[0] for a in ini[-2:]]
    ent=[(x,y) for y in range(H) for x in range(W) if G[y][x] in '@FTGEW']; a0=re.search(r'arena=(\d+)',h); lim=int(a0[1])-2 if a0 else W; d=min(1.2,s.d); dist=int(17-7*d); novos=[]
    vagas=[]
    for y in range(2,H-1):
        x=1
        while x<W-1:
            b=x
            while x<W-1 and em(x,y) in '.o' and em(x,y-1) in '.o' and em(x,y+1) in '#=><': x+=1
            if x-b>=5: vagas.append((b,x-1,y))
            x=max(x,b+1)
    R.shuffle(vagas)
    for b,c,y in vagas:
        for _ in range(1+(c-b)//14):
            x=R.randint(b+2,c-1)
            if x>=lim or any(abs(x-a)+abs(y-q)<(13 if G[q][a]=='@' else 5) for a,q in ent) or any(abs(x-a)<dist and abs(y-q)<5 for _,a,q in ini+novos): continue
            if any(em(x+k,y-j) in 'KD123f' for k in range(-2,3) for j in range(3)): continue
            k='a' if s.ae and R.random()<.22 and y>5 else 'c'; s.in_=[]; s.ini(x,y if k=='c' else y-3,k,c-b); f=s.in_[0]; novos.append((f[0],x,f[2]))
            if k=='c' and d>.35 and c-b>9 and R.random()<.35 and x+3<c: s.in_=[]; s.ini(x+3,y,'c',c-b); novos.append((s.in_[0][0],x+3,y))
    mx=int((W*(1 if H<70 else 1.7)/20+H/12)*(.7+d*.6)); novos=novos[:max(0,mx-len(ini))]
    if novos: open(p,'w').write(h.rstrip('\n')+'\n'+'\n'.join(f'inimigo={a} {x} {y}' for a,x,y in novos)+'\n---\n'+g)
    return len(ini)+len(novos)
if __name__=='__main__':
    ids=sys.argv[1].split(',') if len(sys.argv)>1 else [f'{w}-{n}' for w in F.PLANO for n in F.PLANO[w]]; print({i:faz(i) for i in ids})

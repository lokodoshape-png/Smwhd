"""espinho agora é sólido de verdade: revê cada fileira. Precisa de chão para correr dos dois lados, altura para pular e distância de bandeira, pedestal, chão especial e início."""
import glob,re,sys,collections
SOL='#SBCPfhRJmZu'; VAZ='.o123'
ct=collections.Counter(); aplica='-a' in sys.argv
for p in sorted(glob.glob('fases/*-*.txt'),key=lambda x:[int(z) for z in re.findall(r'\d+',x)]):
    s=open(p).read(); h,b=s.split('---\n',1); L=[list(l) for l in b.split('\n') if l]; H=len(L); W=len(L[0]); g=lambda x,y: L[y][x] if 0<=x<W and 0<=y<H else '#'
    im=[(x,y) for y in range(H) for x in range(W) if L[y][x] in '@FTGKDE']; mud=0
    for y in range(H):
        x=0
        while x<W:
            if L[y][x]!='^': x+=1; continue
            a=x
            while x<W and L[y][x]=='^': x+=1
            z=x-1; n=x-a; ct['fileiras']+=1; ct['casas']+=n
            base=all(g(k,y+1) in '#' for k in range(a,z+1))
            def livre(k): return g(k,y) in VAZ+'FTKG@' and g(k,y+1) in '#=S/\\' and g(k,y-1) in VAZ+'FTKG@' 
            e=0
            while e<4 and livre(a-1-e): e+=1
            d=0
            while d<4 and livre(z+1+d): d+=1
            alto=min(min([k for k in range(1,9) if g(c,y-k) in SOL+'=^'] or [9]) for c in range(a-1,z+2))
            borda=lambda k: g(k,y) not in VAZ+'FTKG@'  # parede ao lado: fundo de poço, ninguem corre ali
            fund=borda(a-1) and borda(z+1)
            r=[]
            if not fund:
                if n>6: r.append('longa')
                if alto<3: r.append('teto')
                if e<2 and d<2 and not borda(a-1) and not borda(z+1): r.append('esq%d'%e)
                if any(abs(y-v)<3 and a-3<=u<=z+3 for u,v in im): r.append('marco')
                if any(g(k,y+1) in '<>' for k in range(a-4,z+5)): r.append('solo')
            else: ct['poço']+=1
            if r:
                for q in r: ct[q.rstrip('0123')]+=1
                ct['ruins']+=1
                if r==['longa']:
                    for k in range(a+5,z+1): L[y][k]='.'
                    # deixa 5, abre 4 e continua se sobrar 3 ou mais
                    k=a+9
                    while z-k>=2:
                        for c in range(k,min(k+5,z+1)): L[y][c]='^'
                        k+=9
                else:
                    for k in range(a,z+1): L[y][k]='.'
                mud+=1
    if mud and aplica: open(p,'w').write(h+'---\n'+'\n'.join(''.join(l) for l in L)+'\n')
print(ct)

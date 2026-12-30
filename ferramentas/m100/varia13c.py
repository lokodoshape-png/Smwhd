"""terceira passada: colunas dentro da água e proteções dos canhões. Cada uma ganha largura, comprimento, posição e ponta próprias."""
import sys,random,hashlib
sys.argv=[sys.argv[0]]; sys.path.insert(0,'/home/claude/m100'); import varia13 as V
AG='wc'
def main():
    ma=mc=0; fz=set()
    for i in V.ids:
        h,g=open(V.J+i+'.txt').read().split('---\n',1); G=[list(l) for l in g.split('\n') if l]; W=len(G[0]); H=len(G)
        ini=[(float(a[1]),float(a[2])) for a in (l.split('=')[1].split() for l in h.splitlines() if l.startswith('inimigo='))]; perto=lambda x,y:any(abs(a-x)<2 and abs(b-y)<2.2 for a,b in ini)
        R=random.Random(hashlib.md5((i+'agua').encode()).hexdigest()); feito=set(); ult=None
        for y in range(2,H-3): # linha da superfície
            x=1
            while x<W-1:
                if not(G[y][x]=='#' and G[y][x-1] in AG): x+=1; continue
                a=x
                while x<W-1 and G[y][x]=='#': x+=1
                b=x-1
                if b-a>4 or G[y][x] not in AG or any((c,y) in feito for c in range(a,b+1)): continue
                # corpo inteiro: sobe e desce enquanto a largura for a mesma e os lados forem água ou ar
                mesmo=lambda z:0<=z<H and all(G[z][c]=='#' for c in range(a,b+1)) and G[z][a-1]!='#' and G[z][b+1]!='#'
                t=y
                while mesmo(t-1): t-=1
                f=y
                while mesmo(f+1): f+=1
                for z in range(t,f+1): feito.update((c,z) for c in range(a-3,b+4))
                cima=t>0 and G[t-1][a]=='#' ; baixo=f<H-1 and any(G[f+1][c]=='#' for c in range(a,b+1)); pend=cima or t<=1 or G[t-1][a]=='.'
                for _ in range(24):
                    lar=R.choice([2,3,4]); s=R.randint(-2,2); d=R.choice([-3,-2,-1,1,2,3]); na=a+s; nb=na+lar-1; nt,nf=t,f
                    if baixo and not cima and G[t-1][a] in AG: nt=t+d
                    elif not baixo: nf=f+d
                    if (lar,s,d)==ult or nf-nt<1 or na<2 or nb>W-3 or cima: 
                        if cima: # preso no teto: a raiz não anda
                            na=a; nb=b; 
                            if nf-nt<1: continue
                        else: continue
                    velho={(c,z) for c in range(a,b+1) for z in range(t,f+1)}; novo={(c,z) for c in range(na,nb+1) for z in range(nt,nf+1)}
                    if nf-nt>=2 and not baixo: novo-={(na if R.random()<.5 else nb,nf)}|({(na,nf),(nb,nf)} if lar==4 else set()) # ponta gasta, não quadrada
                    if nf-nt>=2 and baixo and not cima and G[t-1][a] in AG: novo-={(na if R.random()<.5 else nb,nt)}
                    if any(G[z][c] not in 'wc.' for c,z in novo-velho if 0<=z<H) or any(z<0 or z>=H for _,z in novo) or any(perto(c,z) for c,z in novo): continue
                    # passagem de 3 blocos por baixo ou por cima
                    if not baixo and not all(nf+q<H and G[nf+q][c] in AG for c in range(na,nb+1) for q in(1,2,3)): continue
                    if baixo and not cima and G[t-1][a] in AG and not all(G[nt-q][c] in AG for c in range(na,nb+1) for q in(1,2,3)): continue
                    if any(G[z][c]=='#' for z in range(nt,nf+1) for c in(na-1,na-2,nb+1,nb+2) if (c,z) not in velho): continue
                    if baixo and any(G[f+1][c]!='#' for c in range(na,nb+1)): continue
                    sup=min((z for z in range(H) if G[z][a-1] in AG),default=y)
                    for c,z in velho-novo:
                        G[z][c]='w' if z>=sup and (G[z][a-1] in AG or G[z][b+1] in AG) else '.'
                    for c,z in novo: G[z][c]='#'
                    ult=(lar,s,d); ma+=1; fz.add(i); break
        # canhões
        for y in range(4,H-1):
            for c in range(3,W-4):
                if G[y][c] not in 'Lr': continue
                ch=int(hashlib.md5(f'{i}{c}{y}'.encode()).hexdigest(),16); sg=-1 if G[y][c]=='L' else 1; n=0
                for q in range(3,22):
                    x=c+sg*q
                    if not 3<x<W-4: break
                    y1=y+1 # base do canhão
                    if G[y1][x]=='#' and G[y1][x-1] in '.o' and G[y1][x+1] in '.o' and G[y1-1][x] in '#.' and G[y1+1][x]=='#' or G[y1][x]=='#' and G[y1-1][x]=='#' and G[y1-2][x] in '.o' and G[y1][x-1] in '.o' and G[y1][x+1] in '.o':
                        z0=y1
                        while G[z0+1][x]=='#' and G[z0+1][x-1]!='#': z0+=1
                        t=y1
                        while G[t-1][x]=='#': t-=1
                        hh=z0-t+1
                        if hh>3 or perto(x,t): continue
                        nh=[1,2,3,2][(ch>>(n*4))%4]; sh=[0,1,-1,0][(ch>>(n*4+2))%4]; lar=1+((ch>>(n*4+7))%3==0); xs=[x+sh+k for k in range(lar)]
                        if any(G[z][k] not in '.#o' or (k!=x and G[z][k]=='#') for k in xs+[xs[0]-1,xs[-1]+1] for z in range(z0-nh-3,z0+1)) or any(G[z0+1][k]!='#' or perto(k,z0) for k in xs): n+=1; continue
                        for z in range(t,z0+1): G[z][x]='.'
                        for k in xs:
                            for z in range(z0-nh+1,z0+1): G[z][k]='#'
                        mc+=1; n+=1
        open(V.J+i+'.txt','w').write(h+'---\n'+'\n'.join(''.join(l) for l in G)+'\n')
    print('colunas na água refeitas',ma,'em',len(fz),'fases | proteções de canhão',mc)
main()

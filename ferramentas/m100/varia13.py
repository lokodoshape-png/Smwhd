"""tira a cara de carimbo: onde o mesmo desenho de chão aparece em outra parte da fase ou em outras fases, cada morro ganha altura e forma próprias.
Não mexe em caminho, porta, pedestal, caixa nem inimigo; o alcance é provado depois pelo robô."""
import glob,os,collections,hashlib,sys
O='/home/claude/rw/tools/fases_0121/'; J='/home/claude/rw/jogo/fases/'; w=14; SOLO='#'
SO=sys.argv[1].split(',') if len(sys.argv)>1 else None
ids=sorted((os.path.basename(f)[:-4] for f in glob.glob(O+'*-*.txt')),key=lambda z:[int(q) for q in z.split('-')])
H_={}; G_={}
for i in ids: h,g=open(O+i+'.txt').read().split('---\n',1); H_[i]=h; G_[i]=[list(l) for l in g.split('\n') if l]
def pisos(G,x): # todas as superfícies de terra expostas da coluna
    return [y for y in range(1,len(G)) if G[y][x]=='#' and G[y-1][x] not in '#BCPSRJZXf']
def janelas(G):
    W=len(G[0]); H=len(G)
    for x in range(W-w):
        for y in pisos(G,x):
            k=[(0,'')]; ya=y; ok=1
            for q in range(1,w):
                c=[z for z in pisos(G,x+q) if abs(z-ya)<=6]
                if not c: ok=0; break
                z=min(c,key=lambda z:abs(z-ya)); ya=z; k.append((z-y,G[z-1][x+q] if G[z-1][x+q] in '^~w' else ''))
            if ok and len(set(k))>=3 and sum(k[q]!=k[q+1] for q in range(w-1))>=3: yield x,y,tuple(k)
def grupos(Gs):
    D=collections.defaultdict(list)
    for i,G in Gs.items():
        for x,y,k in janelas(G): D[k].append((i,x,y))
    return D
def conta(Gs):
    D=grupos(Gs); den=set(); ent=set()
    for v in D.values():
        c=collections.Counter(i for i,_,_ in v)
        for i,x,y in v:
            if any(j==i and abs(x-z)>=w for j,z,_ in v): den.add((i,x))
            if len(c)>3: ent.add((i,x))
    return den,ent
def main():
    d0,e0=conta(G_); print('antes: colunas repetidas dentro da fase',len(d0),'| em mais de 3 fases',len(e0))
    marca=collections.defaultdict(set)
    for i,x in d0|e0: marca[i].update(range(x,x+w))
    mud=0
    for i in ids:
        if SO and i not in SO: continue
        G=G_[i]; W=len(G[0]); H=len(G); I=dict(l.split('=',1) for l in H_[i].splitlines() if '=' in l and not l.startswith('inimigo')); ar=float(I['arena'].split()[0])-6 if 'arena' in I else 1e9
        ini=[(float(a[1]),float(a[2])) for a in (l.split('=')[1].split() for l in H_[i].splitlines() if l.startswith('inimigo='))]; n=0; feito=set()
        livre=lambda x,y0,y1:all(0<=y<H and G[y][x] in '.o' for y in range(y0,y1))
        for y in range(4,H-1):
            x=1
            while x<W-1:
                if not(G[y][x]=='#' and G[y-1][x] in '.o^'): x+=1; continue
                a=x
                while x<W-1 and G[y][x]=='#' and G[y-1][x] in '.o': x+=1
                b=x-1; L=b-a+1
                if x==a: x+=1; continue
                if L<3 or not(set(range(a,b+1))&marca[i]) or b>=ar: continue
                ch=int(hashlib.md5(f'{i}:{a}:{y}'.encode()).hexdigest(),16)
                def sobe(p,q,alt): # levanta o chão das colunas p..q, levando as moedas junto
                    for c in range(p,q+1):
                        if not livre(c,y-alt-4,y) or any(abs(ex-c)<2 and -3<=ey-y<=3 for ex,ey in ini) : return False
                        for dy in range(1,5):
                            if G[y-dy][c-1] in 'THF@KDGEQMVWPCB123LrH=u!' or G[y-dy][min(W-1,c+1)] in 'THF@KDGEQMVWPCB123LrH=u!': return False
                    for c in range(p,q+1):
                        for z in range(y-alt-3,y): # moedas sobem junto
                            if z+alt<y+1 and z+alt>=0: pass
                        m=[z for z in range(y-4,y) if G[z][c]=='o']
                        for z in m: G[z][c]='.'
                        for z in range(y-alt,y): G[z][c]='#'
                        for z in m:
                            if G[z-alt][c]=='.': G[z-alt][c]='o'
                    return True
                borda=[G[y][a-1] not in '#/\\' ,G[y][b+1] not in '#/\\']
                if L<=7 and all(borda): # morro ou ilha: seis formas
                    f=ch%6; r=False; m=(a+b)//2
                    if f==0: r=sobe(a,b,1)
                    elif f==1: r=sobe(a,m,1)
                    elif f==2: r=sobe(m+1,b,1)
                    elif f==3 and L>=4: r=sobe(a+1,b-1,1)
                    elif f==4 and L>=4:
                        r=sobe(a+1,b-1,1)
                        if r and G[y-1][a]=='.' and G[y-1][b]=='.': G[y-1][a]='/'; G[y-1][b]='\\'
                    elif f==5 and L>=3:
                        r=sobe(a+1,b,1)
                        if r and G[y-1][a]=='.': G[y-1][a]='/'
                    n+=r
                elif L>=8: # chão comprido: uma ondulação própria, nunca no mesmo lugar
                    p=a+2+ch%max(1,min(6,L-6)); u=2+(ch>>8)%3; q=min(p+u,b-2); f=(ch>>16)%4
                    while p<=b-5:
                        if sobe(p,q,1):
                            n+=1
                            if f in(0,1) and G[y-1][p-1]=='.' and G[y][p-1]=='#': G[y-1][p-1]='/'
                            if f in(0,2) and G[y-1][q+1]=='.' and G[y][q+1]=='#': G[y-1][q+1]='\\'
                            if q-p>=2 and (ch>>20)%3==0: # segundo degrau
                                yy=y; 
                                if all(G[y-k][c]=='.' for k in(2,3,4,5) for c in range(p+1,q+1)): 
                                    for c in range(p+1,q): G[y-2][c]='#'
                            p=q+9+(ch>>24)%7
                        else: p+=1
                        q=min(p+u,b-2); f=(f+1)%4
        if n: mud+=1
        open(J+i+'.txt','w').write(H_[i]+'---\n'+'\n'.join(''.join(l) for l in G)+'\n')
    d1,e1=conta(G_); print('depois: dentro da fase',len(d1),'| em mais de 3 fases',len(e1),'| fases mexidas',mud)
if __name__=='__main__': main()

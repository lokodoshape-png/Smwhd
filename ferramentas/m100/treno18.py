"""3-14 vira a descida de treno: a pe ate a coluna 66, depois trenó com a avalanche atras"""
src=open('/home/claude/rw/fases_0150/3-14.txt').read().split('---\n'); L=src[1].rstrip('\n').split('\n')
A=62; C0=60; g=17; cols=[]  # cada coluna: dict linha->letra
def base(g,topo='#'): return {y:'#' for y in range(g,A)}
def F(n):
    for _ in range(n): cols.append(base(g))
def D(n):
    global g
    for _ in range(n): c=base(g); c[g]='\\'; cols.append(c); g+=1
def U(n):
    global g
    for _ in range(n): g-=1; c=base(g); c[g]='/'; cols.append(c)
def G(n,liq=True,fundo=3):
    for _ in range(n):
        c={y:'#' for y in range(g+fundo+2,A)}; 
        if liq: c[g+fundo]='~'; c[g+fundo+1]='~'
        cols.append(c)
def X(): return len(cols)
PO=[]
def poe(x,y,c): PO.append((x,y,c))
def arco(x,y,n,h):
    for i in range(n): t=(i/(n-1))*2-1; poe(x+i,round(y-h*(1-t*t)),'o')
def linha(x,y,n,p=1):
    for i in range(0,n,p): poe(x+i,y,'o')
def bloco(x,w,h,gr):
    for i in range(w):
        for k in range(h): cols[x+i][gr-1-k]='#'
def teto(x0,x1,alto,esp,dentes=()):
    for x in range(x0,x1):
        gr=min(y for y,c in cols[x].items() if c in '#/\\~'); b=min(gr-alto,teto.b if teto.b else 999); 
        for y in range(b-esp,b): cols[x][y]='#'
E0=[]
def ini(f,x,y): E0.append((f,x+C0,y))
teto.b=None
# 1 embarque e primeira ladeira
F(13); linha(8,g-2,5); D(5); F(5); x=X(); G(3); arco(x-3,g-3,9,2); F(8); bloco(X()-3,1,1,g); F(6)
# 2 ladeira longa com moedas coladas no chão; lobo no fim para atropelar
x=X(); D(7); 
for i in range(0,7,2): poe(x+i,g-7+i-1,'o')
F(9); ini('lobo',X()-3,g-1); F(6)
# 3 duas lombadas de alturas diferentes
U(2); F(3); D(2); F(5); U(3); F(2); x=X(); D(4); poe(x+1,g-9,'2'); F(7)
# 4 rio gelado largo com uma pedra no meio
x=X(); G(4); F(4); G(4); arco(x-1,g-3,6,2); arco(x+7,g-3,6,2); F(7)
flag1=X(); F(4)
# 5 caverna: teto baixo, espinhos no chão; não dá para pular alto
c0=X(); D(3); F(8); x=X(); F(2); poe(x,g-1,'^'); poe(x+1,g-1,'^'); F(9); ini('pinguim',X()-2,g-1); F(5); D(4); F(7); x=X(); G(3,fundo=4); linha(x,g-3,3); F(6); c1=X()
for a,b,al,es in ((c0+2,c0+16,7,9),(c0+16,c0+27,6,12),(c0+27,c1-9,8,10),(c1-9,c1-1,7,8)):
    gs=[min(y for y,c in cols[x].items() if c in '#/\\~') for x in range(a,b)]; b0=min(gs)-al
    for x in range(a,b):
        for y in range(b0-es,b0): cols[x][y]='#'
# 6 saída da caverna: rampa de salto sobre o desfiladeiro
F(4); U(3); F(1); x=X(); G(6,fundo=6); arco(x-1,g-4,8,3); g+=3; F(8)
# 7 degraus de gelo descendo, cada um com largura própria
F(3); g+=1; F(6); g+=2; F(4); g+=1; F(8); g+=2; F(5); 
# 8 troncos: um, dois seguidos, um alto
bloco(X()-1,1,1,g); F(9); x=X(); F(7); bloco(x+1,1,1,g); bloco(x+5,1,1,g); F(8); x=X(); F(3); bloco(x,2,2,g); linha(x-1,g-5,4); F(7)
flag2=X(); F(4)
# 9 ladeira final mais funda, com dois vãos no meio dela
D(4); F(4); x=X(); G(3); arco(x-2,g-3,7,2); F(3); D(5); F(5); x=X(); G(5,fundo=5); arco(x-1,g-3,7,3); F(6); ini('boneco',X()-2,g-1); F(5)
# 10 pontes curtas no ar: cristas de gelo
x=X(); G(3,fundo=5); F(7); G(2,fundo=5); F(7); U(1); F(10); G(4,fundo=6); F(5); poe(X()-4,g-5,'3'); D(3); F(9)
fim=X(); F(12); x=X(); F(20)
for a_,b_,c_ in PO:
    if c_=='o': cols[a_].setdefault(b_,c_)
    else: cols[a_][b_]=c_
saida=x+6
W=C0+len(cols); M=[['.']*W for _ in range(A)]
for y in range(A):
    for x in range(C0):
        M[y][x]=L[y][x] if y<len(L) else ('#' if L[-1][x]=='#' else '.')
# a colina antiga encosta na nova: fecha degrau
for i,c in enumerate(cols):
    for y,ch in c.items(): 
        if 0<=y<A: M[y][C0+i]=ch
M[16][C0+flag1]='.'
def topo(i): return min(y for y,c in cols[i].items() if c in '#/\\' and all(k not in cols[i] or cols[i][k] in 'o123' for k in (y-1,)) and y>8) 
def chao(i):
    for y in range(A-1,0,-1):
        if M[y][C0+i] not in '#~/\\' : return y+1
M[chao(flag1+1)-1][C0+flag1+1]='F'; M[chao(flag2+1)-1][C0+flag2+1]='F'; M[chao(saida)-1][C0+saida]='G'
for k in range(-3,4,1): 
    y=chao(saida)-4; 
    if M[y][C0+saida+k]=='.' and abs(k)>1: M[y][C0+saida+k]='o'
cab=src[0].split('\n'); H=[]
for l in cab:
    if l.startswith('caca='): l=f'caca=406 {C0+fim-4} {C0+9}\ntreno={C0+9} {C0+fim}'
    if l.startswith('caixas='): l='caixas=48:13:cabeludo'
    if l.startswith('surpresa='): continue
    if l.startswith('nome='): l='nome=Descida da Avalanche'
    if l.startswith('estrutura='): l='estrutura=corrida de trenó'
    if l.startswith('ped='): continue
    if l.startswith('inimigo='):
        p=l.split('=')[1].split()
        if int(p[1])>=C0-2: continue
    if l: H.append(l)
for f,x,y in E0: H.append(f'inimigo={f} {x} {y}')
open('/home/claude/rw/jogo/fases/3-14.txt','w').write('\n'.join(H)+'\n---\n'+'\n'.join(''.join(r) for r in M)+'\n')
print(W,C0+fim,'\n'.join(H))
for r in M: print(''.join(r)[56:236])
print()
for r in M[20:]: print(''.join(r)[232:])

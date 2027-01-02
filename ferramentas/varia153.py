"""muda a silhueta dos trechos repetidos entre fases e prova cada mudança num recorte, antes de gravar.
fase = (cab, L): cab é a lista de linhas do cabeçalho, L a grade (lista de listas)"""
import random,re,sys,os,collections,subprocess,tempfile,json
sys.path.insert(0,'/home/claude/rw/tools')
P='/home/claude/rw/jogo/fases/'
DURO=set('#SBCPJRYyXZhfgLr<>nmb'); MOV=set('o123^xK'); FIXO=set('@GEF!TDKWMVQHuaeLrYyXRZmbhfnc<>')
def abre(i):
    a,b=open(P+i+'.txt').read().split('---\n',1); return a.split('\n')[:-1],[list(l) for l in b.split('\n') if l]
def grava(i,F,pasta=P):
    p=pasta+i+'.txt'; open(p+'.novo','w').write('\n'.join(F[0])+'\n---\n'+'\n'.join(''.join(l) for l in F[1])+'\n'); os.replace(p+'.novo',p)
def copia(F): return list(F[0]),[list(l) for l in F[1]]
# ---- coordenadas escritas no cabeçalho
def desloca(F,cond,dx,dy):
    """move o que o cabeçalho diz que está na célula (x,y), para quem cond(x,y) aceita"""
    for k,l in enumerate(F[0]):
        if l.startswith('inimigo='):
            q=l.split(' ')
            if cond(int(q[1]),int(q[2])): q[1]=str(int(q[1])+dx); q[2]=str(int(q[2])+dy); F[0][k]=' '.join(q)
        elif l.startswith(('caixas=','flores=','surpresa=')):
            n,v=l.split('=',1); o=[]
            for z in v.split(';'):
                u=z.split(':')
                if cond(int(u[0]),int(u[1])): u[0]=str(int(u[0])+dx); u[1]=str(int(u[1])+dy)
                o.append(':'.join(u))
            F[0][k]=n+'='+';'.join(o)
def presos_cab(F):
    """colunas que o cabeçalho prende: arena, lâmpadas com degraus, trenó, caçada"""
    r=set()
    for l in F[0]:
        n,_,v=l.partition('=')
        if n=='arena': a,b=map(float,v.split(' ')[:2]); r|=set(range(int(a)-4,int(b)+4))
        if n in('lampadas','treno'): 
            for z in re.findall(r'\d+[:,]\d+',v): x=int(re.split('[:,]',z)[0]); r|=set(range(x-2,x+3))
            if n=='treno': a,b=map(int,v.split(' ')[-2:]); r|=set(range(a-3,b+4))
    return r
def g(L,x,y): return L[y][x] if 0<=y<len(L) and 0<=x<len(L[0]) else '#'
def livre(L,x,y): return g(L,x,y)=='.' or g(L,x,y)=='o'
# ---- operações: devolvem True se mudaram a fase
def chaos(L,a,b):
    """pedaços de chão plano: (x1,x2,y)"""
    r=[]
    for y in range(4,len(L)-1):
        x=a
        while x<=b:
            if g(L,x,y)=='#' and g(L,x,y-1) not in DURO:
                u=x
                while x+1<=b and g(L,x+1,y)=='#' and g(L,x+1,y-1) not in DURO: x+=1
                if x-u>=6: r.append((u,x,y))
            x+=1
    return r
def sobe(F,a,b,R,pr):
    L=F[1]; c=chaos(L,a,b)
    if not c: return False
    u,v,y=R.choice(c); h=R.choice([1,1,1,2]); ramp=R.random()<.7; w=R.randint(3,7)
    m=h if ramp else 0; tot=w+2*m
    if v-u+1<tot+2: return False
    x=R.randint(u+1,v-tot); x1=x+m; x2=x1+w-1
    for k in range(x-1,x+tot+1):
        if k in pr: return False
        for z in range(y-5-h,y):
            q=g(L,k,z)
            if z<0 or q in DURO or q in FIXO or q in '=~wcgI/\\' : return False
    for k in range(x,x+tot):
        d=h if x1<=k<=x2 else (k-x+1 if k<x1 else x+tot-k)
        if k<x1 or k>x2:
            if any(g(L,k,z) in '^x' for z in range(y-h-2,y)): return False
        col=[g(L,k,z) for z in range(y-5-h,y)]; cima=col[d:]+['#']*d if True else col
        if any(q in MOV for q in col[:d]): return False
        for i,z in enumerate(range(y-5-h,y)): L[z][k]=cima[i]
        desloca(F,lambda X,Y:X==k and y-5-h<=Y<y,0,-d)
        if k<x1: L[y-d][k]='/'
        if k>x2: L[y-d][k]='\\'
    return True
def desce(F,a,b,R,pr):
    L=F[1]; c=chaos(L,a,b)
    if not c: return False
    u,v,y=R.choice(c); w=R.randint(3,6); tot=w+2
    if v-u+1<tot+2 or y+3>=len(L): return False
    x=R.randint(u+1,v-tot)
    for k in range(x-1,x+tot+1):
        if k in pr or any(g(L,k,z)!='#' for z in (y+1,y+2)): return False
        for z in range(y-4,y):
            q=g(L,k,z)
            if q in DURO or q in FIXO or q in '=~wcg/\\': return False
    if g(L,x,y-1) in '^x' or g(L,x+tot-1,y-1) in '^x': return False
    L[y][x]='\\'; L[y][x+tot-1]='/'
    for k in range(x+1,x+tot-1):
        for z in range(y,y-3,-1): L[z][k]=g(L,k,z-1) if g(L,k,z-1) in MOV|{'.'} else '.'
        if L[y-3][k]!=L[y-2][k] or L[y-3][k] in MOV: L[y-3][k]='.'
        desloca(F,lambda X,Y:X==k and y-3<=Y<y,0,1)
    return True
def suspensos(L,a,b):
    r=[]
    for y in range(4,len(L)-3):
        x=a
        while x<=b:
            if g(L,x,y) in '=BCP#S' and not g(L,x-1,y) in DURO|{'=','/','\\'}:
                u=x
                while x<b+12 and g(L,x+1,y) in '=BCP#S': x+=1
                if x<=b and x-u+1<=9 and not g(L,x+1,y) in DURO|{'/','\\','='} and all(g(L,k,y+1) not in DURO|FIXO|{'=','~','w'} for k in range(u,x+1)) and all(g(L,k,y-1) not in DURO for k in range(u,x+1)): r.append((u,x,y))
            x+=1
    return r
def move(F,a,b,R,pr):
    L=F[1]; c=suspensos(L,a,b)
    if not c: return False
    u,v,y=R.choice(c); dx,dy=R.choice([(0,-1),(0,1),(1,0),(-1,0),(2,0),(-2,0),(1,-1),(-1,-1),(1,1),(-1,1),(0,-2),(2,-1),(-2,-1),(0,0)]); so='='==g(L,u,y) or all(g(L,k,y)=='#' for k in range(u,v+1))
    dw=R.choice([-2,-1,1,2]) if so and (dx,dy)==(0,0) or so and R.random()<.4 else 0
    if (dx,dy,dw)==(0,0,0): return False
    w=v-u+1+dw
    if w<2 or w>9 or any(k in pr for k in range(u-3,v+4)): return False
    bl={}
    for k in range(u,v+1):
        bl[k,y]=g(L,k,y); z=y-1
        while z>=0 and g(L,k,z) in MOV|{'T','E','F'} and y-z<=3: bl[k,z]=g(L,k,z); z-=1
    if any(q in 'TEF' for q in bl.values()): return False
    N=copia(F); M=N[1]
    for (k,z) in bl: M[z][k]='.'
    fim=u+w-1
    for (k,z),q in bl.items():
        X=min(k,fim) if z<y else k
        if k>fim and z==y: continue
        X+=dx; Z=z+dy
        if not(a-1<=X<=b+1) or Z<2 or g(M,X,Z) not in '.': return False
        M[Z][X]=q
    for k in range(v+1,fim+1):
        if g(M,k+dx,y+dy)!='.': return False
        M[y+dy][k+dx]=bl[u,y]
    x1=u+dx; x2=fim+dx; Y=y+dy
    for k in range(x1-1,x2+2):
        for z in (Y+1,Y+2,Y+3): 
            if g(M,k,z) in DURO|{'='} and not (g(L,k,z-dy) in DURO|{'='}): return False
        for z in (Y-1,Y-2,Y-3):
            if g(M,k,z) in DURO|{'='} and not (g(L,k,z-dy) in DURO|{'='}): return False
    if g(M,x1-1,Y) in DURO|{'=','/','\\'} or g(M,x2+1,Y) in DURO|{'=','/','\\'}: return False
    desloca(N,lambda X,Z:(X,Z) in bl or u<=X<=v and Z==y-1,dx,dy); F[0][:]=N[0]; F[1][:]=M
    return True
def perigo(F,a,b,R,pr):
    L=F[1]; c=[]
    for y in range(3,len(L)-1):
        x=a
        while x<=b:
            if g(L,x,y) in '^x' and g(L,x,y+1)=='#':
                u=x; q=g(L,x,y)
                while x<b+12 and g(L,x+1,y)==q: x+=1
                if x<=b: c.append((u,x,y,q))
            x+=1
    if not c: return False
    u,v,y,q=R.choice(c); dx=R.choice([-3,-2,-1,1,2,3,0]); dw=R.choice([-1,0,0,1]); w=v-u+1+dw
    if (dx,dw)==(0,0) or w<1 or w>(4 if q=='^' else 7): return False
    for k in range(u,v+1): L[y][k]='.'
    for k in range(u+dx-(2 if q=='^' else 0),u+dx+w+(2 if q=='^' else 0)):
        if g(L,k,y)!='.' or g(L,k,y+1)!='#' or k in pr or not a-1<=k<=b+1: return False
    for k in range(u+dx,u+dx+w): L[y][k]=q
    return True
def buraco(F,a,b,R,pr):
    """aproxima ou afasta a beirada de um buraco do chão em uma coluna"""
    L=F[1]; c=[]
    for x1,x2,y in chaos(L,a-3,b+3):
        if a<x2<b and g(L,x2+1,y) in '.~w=' and g(L,x2+1,y-1) not in DURO: c.append((x2,1,y))
        if a<x1<b and g(L,x1-1,y) in '.~w=' and g(L,x1-1,y-1) not in DURO: c.append((x1,-1,y))
    if not c: return False
    x,s,y=R.choice(c); d=0
    while g(L,x+s*(1+d),y) not in DURO|{'/','\\'} and d<14: d+=1
    enche=d>=5 or d>=3 and R.random()<.55
    if not enche and d>=5: return False
    de,pa=(x,x+s) if enche else (x+s,x)
    if pa in pr or de in pr: return False
    if any(g(L,pa,z) in FIXO|{'^','x','K'} for z in range(y-4,len(L))) or any(g(L,de,z) in FIXO for z in range(y,len(L))): return False
    for z in range(y,len(L)):
        q=g(L,de,z); L[z][pa]='.' if q=='o' else q
        if not enche and q in '#' and g(L,pa+(-s),z)=='#' : pass
    return True
def solto(F,a,b,R,pr):
    """plataforma que anda, sobe ou cai: muda de lugar, com a moeda que fica em cima"""
    L=F[1]; c=[(x,y) for y in range(3,len(L)-2) for x in range(a,b+1) if g(L,x,y) in 'VMQ']
    if not c: return False
    x,y=R.choice(c); q=g(L,x,y); dx,dy=R.choice([(0,-1),(0,1),(1,0),(-1,0),(1,-1),(-1,-1),(0,-2),(1,1),(-1,1)]); X,Y=x+dx,y+dy
    if X in pr or not a<=X<=b: return False
    mo=[(x,z) for z in (y-1,y-2,y-3) if g(L,x,z)=='o'][:1]; L[y][x]='.'
    for m in mo: L[m[1]][m[0]]='.'
    raio=3 if q=='M' else 1; alt=2 if q=='V' else 0
    for k in range(X-raio,X+raio+1):
        for z in range(Y-2-alt,Y+2+alt):
            if g(L,k,z) in DURO|{'~','^'} or g(L,k,z) in 'VMQ=ae' and (k,z)!=(x,y): 
                if abs(z-Y)<=alt+1: return False
    if g(L,X,Y)!='.': return False
    L[Y][X]=q
    for m in mo:
        if g(L,m[0]+dx,m[1]+dy)!='.': return False
        L[m[1]+dy][m[0]+dx]='o'
    return True
def pisca(F,a,b,R,pr):
    """piso que acende e apaga: outro lugar, altura ou largura"""
    L=F[1]; c=[]
    for y in range(4,len(L)-2):
        x=a
        while x<=b:
            if g(L,x,y) in 'ae' and g(L,x-1,y)!=g(L,x,y):
                u=x; q=g(L,x,y)
                while x<b+12 and g(L,x+1,y)==q: x+=1
                if x<=b: c.append((u,x,y,q))
            x+=1
    if not c: return False
    u,v,y,q=R.choice(c); dx,dy=R.choice([(0,-1),(0,1),(1,0),(-1,0),(1,-1),(-1,-1),(0,0),(1,1),(-1,1)]); w=max(2,min(5,v-u+1+R.choice([-1,0,0,1,1])))
    if (dx,dy,w)==(0,0,v-u+1): return False
    mo=[(k,z) for k in range(u,v+1) for z in range(y-3,y) if g(L,k,z)=='o']
    for k in range(u,v+1): L[y][k]='.'
    for k,z in mo: L[z][k]='.'
    for k in range(u+dx-1,u+dx+w+1):
        if k in pr or not a-1<=k<=b+1: return False
        for z in range(y+dy-2,y+dy+2):
            if g(L,k,z) in DURO|set('=VMQ~^') or g(L,k,z) in 'ae' and z==y+dy: return False
    for k in range(u+dx,u+dx+w):
        if g(L,k,y+dy)!='.': return False
        L[y+dy][k]=q
    for k,z in mo:
        K=min(k+dx,u+dx+w-1)
        if g(L,K,z+dy)!='.': return False
        L[z+dy][K]='o'
    return True
def estacas(F,a,b,R,pr):
    """passarela de estacas (#===#===#): as estacas mudam de lugar, com o espinho de cada uma"""
    L=F[1]
    for y in range(4,len(L)-1):
        t=''.join(g(L,k,y) for k in range(a,b+1))
        for m in re.finditer(r'(?:#={2,5}){2,}#',t):
            u=a+m.start(); v=a+m.end()-1; c=[k for k in range(u+1,v) if g(L,k,y)=='#']
            if not c or any(k in pr for k in range(u,v+1)): continue
            x=R.choice(c); d=R.choice([-1,1]); X=x+d
            if g(L,X,y)!='=' or g(L,X+d,y)!='=': return False
            for z in range(y-1,y-3,-1):
                if g(L,x,z) in '^o' and g(L,X,z)=='.': L[z][X]=L[z][x]; L[z][x]='.'
            L[y][x]='='; L[y][X]='#'
            for z in range(y+1,len(L)):
                if g(L,x,z)=='#' and g(L,X,z)!='#' : return False
                if g(L,x,z)!='#': break
            return True
    return False
def sopro(F,a,b,R,pr):
    L=F[1]; c=[(x,y) for y in range(4,len(L)-3) for x in range(a,b-1) if g(L,x,y)=='u' and g(L,x-1,y)!='u' and g(L,x,y-1)!='u']
    if not c: return False
    x,y=R.choice(c); w=1
    while g(L,x+w,y)=='u': w+=1
    d=R.choice([-2,-1,1,2]); mo=[(k,z) for k in range(x-1,x+w+1) for z in range(y-4,y) if g(L,k,z)=='o']
    for k,z in mo: L[z][k]='.'
    for k in range(x,x+w):
        if d<0:
            if any(g(L,k,z)!='.' for z in range(y+d-2,y)): return False
            for z in range(y+d,y): L[z][k]='u'
        else:
            if g(L,k,y+d+2)!='u': return False
            for z in range(y,y+d): L[z][k]='.'
    for k,z in mo:
        if g(L,k,z+d)!='.': return False
        L[z+d][k]='o'
    return True
OPS=[(solto,6),(pisca,6),(estacas,6),(sopro,3),(sobe,5),(desce,2),(move,6),(perigo,3),(buraco,3)]
def candidato(F,a,b,R,n,pr):
    N=copia(F); feitos=0; usos=[]
    for _ in range(200):
        if feitos>=n: break
        T=copia(N); op=R.choices([o for o,_ in OPS],[p for _,p in OPS])[0]
        if op(T,a,b,R,pr): N=T; feitos+=1; usos.append(op.__name__)
    return (N,usos) if feitos>=max(1,n-1) else (None,usos)
def recorte(F,a,b,nome,lado,pasta,m=12):
    cab,L=F; W=len(L[0]); x0=max(0,a-m); x1=min(W,b+m+1); c=[]
    ts=sorted(x for l in L for x,q in enumerate(l) if q=='T'); k0=sum(x<x0 for x in ts); kn=sum(x0<=x<x1 for x in ts)
    for l in cab:
        n,_,v=l.partition('=')
        if n=='ped':
            z=v.split(','); z=[z[min(k,len(z)-1)] for k in range(k0,k0+kn)]
            if z: c.append('ped='+','.join(z))
            continue
        if n in('tema','tipo','piso','gelo','grav','regra','ped','agua','poder','fundo','nome','estrutura','id'): c.append(l if n not in('nome','estrutura') else n+'=x')
        if n=='caixas':
            z=[u.split(':') for u in v.split(';')]; z=[f'{int(u[0])-x0}:{u[1]}:{u[2]}' for u in z if x0<=int(u[0])<x1]
            if z: c.append('caixas='+';'.join(z))
    M=[[('.' if q in '@G' else q) for q in l[x0:x1]] for l in L]
    for x in ([1,2,3] if lado=='L' else [x1-x0-2,x1-x0-3,x1-x0-4]):
        for y in range(3,len(M)-1):
            if M[y][x]=='.' and M[y-1][x] not in DURO and (M[y+1][x] in '#=' or M[y][x]=='w'): M[y][x]='@'; break
        else: continue
        break
    grava(nome,(c,M),pasta)

"""segunda passada: refaz de verdade os trechos carimbados. Mesma largura, mesma entrada e saída, mesmo tipo de perigo; desenho único por fase.
Medidas do Riky: parado sobe 3 blocos, andando cruza 3,5, correndo 6,5."""
import random,sys,collections,hashlib
sys.argv=[sys.argv[0]]; sys.path.insert(0,'/home/claude/m100'); import varia13 as V
LIV='.o'
def alt(G,c,y0): # altura do bloco sobre a base, o que há em cima, ou None se tem coisa que não pode mexer
    h=0; topo=''
    while y0-1-h>=0 and G[y0-1-h][c] in '#/\\<>': 
        if G[y0-1-h][c] in '<>': topo=G[y0-1-h][c]
        h+=1
    if h>5: return None
    z=y0-1-h
    if G[z][c] in '^~':
        if h>0 and G[z][c]=='~': return None
        topo+=G[z][c]; z-=1
        if G[z][c]=='~': return None
    if not topo and h==0 and False: return None
    for y in range(max(0,y0-8),z+1):
        if G[y][c] not in LIV: return None
    if y0<9: return None
    return h,topo
def refaz(i,G,ini,x0,x1,y0,info,R):
    hE=info[0][0]; hS=info[-1][0]; lava=any('~' in t for _,t in info); esp=any('^' in t for _,t in info); est=sum(1 for _,t in info if '<' in t or '>' in t); hm=max(h for h,_ in info); W=x1-x0+1
    moe=sum(G[y][c]=='o' for c in range(x0,x1+1) for y in range(y0-8,y0)); base=max(1,min(4,sorted(h for h,t in info if '~' not in t)[len(info)//3] if lava else 0)) if lava else 0
    P=[None]*W; T=['']*W; P[0]=hE; P[-1]=hS; x=1; h=hE; T[0]=info[0][1]; T[-1]=info[-1][1]
    if '^' in T[0] or '~' in T[0] or '^' in T[-1] or '~' in T[-1]: return False
    pcs=[]; ult=None
    while x<W-1:
        r=W-1-x
        if lava or R.random()<.75: # vão: lava, espinho ou chão livre
            g=R.choice([2,3,3,4] if lava else [1,2,2,3,4]); 
            if ult=='vao': g=0
            if r-g<3: g=0
            if g:
                for q in range(g): P[x+q]=0; T[x+q]='~' if lava else ''
                if not lava and esp and g>=2:
                    k=R.randint(1,min(2,g-1)); s=R.randint(0,g-k)
                    for q in range(k): T[x+s+q]='^'
                x+=g; ult='vao'; r=W-1-x
        l=R.choice([2,3,3,4,5,6]); usa=est>0 and R.random()<.55
        if usa: l=R.choice([4,5,6,7,8])
        l=min(l,r)
        if 0<r-l<3 and not lava: l=r
        if 0<r-l<4 and lava: l=r
        fim=l==r; lo=1 if not lava else max(1,base-1); hi=max(lo+1,min(4,hm+1)); C=[z for z in range(lo,hi+1) if z-h<=2 and (not fim or hS-z<=2)] or [max(1,min(h,hS))]
        nh=R.choice([z for z in C if z!=h] or C)
        f=R.choice(['reto','reto','degrau_e','degrau_d','ramp_e','ramp_d','cume','fenda']) if l>=3 and not usa else 'reto'
        for q in range(l): P[x+q]=nh
        if f=='degrau_e' and nh>lo: P[x]=nh-1
        elif f=='degrau_d' and nh>lo: P[x+l-1]=nh-1
        elif f=='ramp_e' and nh>=1: P[x]=nh; T[x]='/'
        elif f=='ramp_d': T[x+l-1]='\\'
        elif f=='cume' and nh+1-h<=2: 
            for q in range(1,l-1): P[x+q]=nh+1
        elif f=='fenda' and l>=5 and nh>=2: P[x+l//2]=nh-1
        if usa:
            d=R.choice('<>')
            for q in range(l): T[x+q]=d
            if l>=6 and esp: T[x+R.randint(2,l-3)]+='^'
        pcs.append((x,l,nh)); h=P[x+l-1]; x+=l; ult='bloco'
    # escreve
    for k in range(W):
        c=x0+k
        for y in range(y0-8,y0): G[y][c]='.'
        hh=P[k]; t=T[k]
        for q in range(hh): G[y0-1-q][c]='#'
        if t in('/','\\') and hh>0: G[y0-hh][c]=t
        elif t and t[0] in '<>' and hh>0: G[y0-hh][c]=t[0]
        if '^' in t: G[y0-1-hh][c]='^'
        if t=='~': G[y0-1][c]='~'
    def oo(c,y):
        nonlocal moe
        if moe>0 and x0<=c<=x1 and y>y0-9 and G[y][c]=='.': G[y][c]='o'; moe-=1
    ordem=pcs[:]; R.shuffle(ordem)
    for x,l,nh in ordem: # moedas com desenho próprio: fila, arco, coluna ou escadinha
        k=R.choice(['fila','arco','coluna','sobe','desce']); c=x0+x; b=y0-1-nh-R.choice([1,1,2])
        for q in range(l):
            if k=='fila': oo(c+q,b-1)
            elif k=='arco': oo(c+q,b-1-min(q,l-1-q))
            elif k=='coluna' and q==l//2: [oo(c+q,b-1-z) for z in range(3)]
            elif k=='sobe': oo(c+q,b-1-q//2)
            elif k=='desce': oo(c+q,b-1-(l-1-q)//2)
    for x,l,nh in ordem:
        for q in range(l): oo(x0+x+q,y0-4-nh); oo(x0+x+q,y0-3-nh)
    for e in ini: # inimigo de chão volta para um lugar firme
        if x0<=e[1]<=x1 and y0-9<=e[2]<=y0:
            c0=int(e[1]); firm=[q for q in range(W) if T[q]=='' and 0<q<W-1 and P[q]==P[max(0,q-1)]==P[min(W-1,q+1)] and '^' not in T[q-1]+T[q+1] and '~' not in T[q-1]+T[q+1]]
            if firm: q=min(firm,key=lambda q:abs(x0+q-c0)); alt0=y0-e[2]; e[1]=x0+q+(e[1]%1); e[2]=e[2] if e[3] else y0-P[q]-1+(e[2]%1); e[4]=True
            else: e[4]=True
    return True
VOA=set('corvo abelha morcego cegonha balao raio foguete olho ventilador cbdrone cbcaveira fantasma tornado coruja nuvemma'.split())
def main():
    Gs={}; Hs={}
    for i in V.ids: h,g=open(V.J+i+'.txt').read().split('---\n',1); Hs[i]=h; Gs[i]=[list(l) for l in g.split('\n') if l]
    tot=0; fz=set()
    for vez in range(3):
        d,e=V.conta(Gs); print('passada',vez,'dentro',len(d),'entre fases',len(e))
        marca=collections.defaultdict(set)
        for i,x in d|e: marca[i].update(range(x,x+V.w))
        for i in V.ids:
            if i not in marca: continue
            G=Gs[i]; W=len(G[0]); H=len(G); L=Hs[i].splitlines(); I=dict(l.split('=',1) for l in L if '=' in l and not l.startswith('inimigo')); ar=float(I['arena'].split()[0])-6 if 'arena' in I else 1e9
            ini=[]
            for n,l in enumerate(L):
                if l.startswith('inimigo='): a=l.split('=')[1].split(); ini.append([a[0],float(a[1]),float(a[2]),a[0] in VOA,False,n])
            ocup=set()
            for y0 in range(H-2,9,-1):
                inf=[alt(G,c,y0) if G[y0][c]=='#' and G[y0+1][c]=='#' and c in marca[i] and c<ar and 3<c<W-4 and (c,y0) not in ocup else None for c in range(W)]
                c=0
                while c<W:
                    if inf[c] is None: c+=1; continue
                    a=c
                    while c<W and inf[c] is not None: c+=1
                    b=c-1
                    while a<b and (inf[a][1] or (inf[a][0]==0 and inf[a+1][1])): a+=1
                    while b>a and (inf[b][1] or (inf[b][0]==0 and inf[b-1][1])): b-=1
                    S=inf[a:b+1]
                    if len(S)<9 or len(set(S))<2 or sum(S[q]!=S[q+1] for q in range(len(S)-1))<3: continue
                    R=random.Random(hashlib.md5(f'{i}:{a}:{y0}:{vez}'.encode()).hexdigest())
                    if refaz(i,G,ini,a,b,y0,S,R): tot+=1; fz.add(i); ocup.update((q,z) for q in range(a,b+1) for z in range(y0-9,y0+1))
            for e in ini:
                if e[4]: a=L[e[5]].split('=')[1].split(); a[1]=f'{e[1]:g}'; a[2]=f'{e[2]:g}'; L[e[5]]='inimigo='+' '.join(a)
            Hs[i]='\n'.join(L)+'\n'
    d,e=V.conta(Gs); print('fim: dentro',len(d),'entre fases',len(e),'| trechos refeitos',tot,'em',len(fz),'fases')
    for i in V.ids: open(V.J+i+'.txt','w').write(Hs[i]+'---\n'+'\n'.join(''.join(l) for l in Gs[i])+'\n')
main()

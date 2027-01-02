"""pente fino estático das 134 fases: coisa solta no ar, perigo em cima de começo/bandeira/porta, peça inútil, trecho repetido dentro da fase"""
import glob,re,collections
P='/home/claude/rw/jogo/fases/'; DU=set('#BCPSgxYRJmZX><hfaeLr'); CH=DU|set('=/\\'); R=collections.defaultdict(list)
ids=[f'{m}-{n}' for m in range(1,11) for n in range(1,15 if m<10 else 9)]
VOA=set('morcego corvo drone fantasma abelha coruja cegonha olho brasa pingente nuvem ventilador cbdrone morcristal peixe polvo camera tornado bruxa lanterna'.split())
for i in ids:
    h,g=open(P+i+'.txt').read().split('---\n',1); L=[l for l in g.split('\n') if l]; W=len(L[0]); H=len(L); info=dict(l.split('=',1) for l in h.strip().split('\n') if '=' in l and not l.startswith('inimigo'))
    em=lambda x,y:'#' if x<0 or x>=W else '.' if y<0 or y>=H else L[y][x]
    duro=lambda x,y: em(x,y) in DU
    piso=lambda x,y: em(x,y) in CH
    ini=[l.split('=')[1].split() for l in h.split('\n') if l.startswith('inimigo')]; ini=[(a[0],float(a[1]),float(a[2])) for a in ini]
    if any(len(l)!=W for l in L): R['linha torta'].append(i)
    pos=collections.defaultdict(list)
    for y in range(H):
        for x in range(W): pos[L[y][x]].append((x,y))
    for c,n in (('@','começo'),('G','saída'),('F','bandeira'),('D','porta secreta'),('T','pedestal'),('E','mola')):
        for x,y in pos[c]:
            if not piso(x,y+1) and not (em(x,y+1) in '/\\') and c not in 'G': R[n+' sem chão'].append(f'{i} {x},{y}')
            for dx in range(-1,2):
                if em(x+dx,y)=='^': R[n+' ao lado de espinho'].append(f'{i} {x},{y}')
                if em(x+dx,y)=='!': R[n+' ao lado de jato'].append(f'{i} {x},{y}')
    if not pos['@']: R['sem começo'].append(i)
    for x,y in pos['@']:
        for n,a,b in ini:
            if abs(a-x)<6 and abs(b-y)<4: R['inimigo colado no começo'].append(f'{i} {n} {a:.0f},{b:.0f} (começo {x},{y})')
    for x,y in pos['F']:
        for n,a,b in ini:
            if abs(a-x)<3 and abs(b-y)<3: R['inimigo colado na bandeira'].append(f'{i} {n} {a:.0f},{b:.0f}')
        for c,d in (('L',-1),('r',1)):
            for a,b in pos[c]:
                if b==y and (x-a)*d>0 and abs(x-a)<5: R['bandeira na boca do canhão'].append(f'{i} {x},{y}')
    for x,y in pos['^']:
        if not duro(x,y+1) and not duro(x,y-1) and not duro(x-1,y) and not duro(x+1,y): R['espinho solto no ar'].append(f'{i} {x},{y}')
    for c,d in (('L',-1),('r',1)):
        for x,y in pos[c]:
            n=1
            while n<8 and not duro(x+d*n,y): n+=1
            if n<4: R['canhão atirando na parede'].append(f'{i} {x},{y} livre {n-1}')
    for x,y in pos['!']:
        n=1
        while n<8 and not duro(x,y-n): n+=1
        if n<4: R['jato sem espaço'].append(f'{i} {x},{y} livre {n-1}')
        if not duro(x,y+1): R['jato sem chão'].append(f'{i} {x},{y}')
    for x,y in pos['E']:
        n=1
        while n<8 and not duro(x,y-n): n+=1
        if n<5: R['mola sob teto baixo'].append(f'{i} {x},{y} livre {n-1}')
    # escadas
    vis=set()
    for x,y in pos['H']:
        if (x,y) in vis: continue
        b=y
        while em(x,b)=='H': vis.add((x,b)); b+=1
        ok=any(piso(x+d,y+k) and not duro(x+d,y+k-1) for d in(-1,1) for k in(-1,0,1)) or piso(x,y-1)
        if not ok and not(em(x-1,y)=='H' or em(x+1,y)=='H'): R['escada que não leva a lugar nenhum'].append(f'{i} {x},{y}-{b-1}')
        if not piso(x,b) and not any(piso(x+d,b) for d in(-1,1)) and em(x,b) not in 'w~': R['escada sem pé'].append(f'{i} {x},{b-1}')
    # terra solta
    vis=set()
    for y in range(H):
        for x in range(W):
            if L[y][x] not in '#/\\' or (x,y) in vis: continue
            f=[(x,y)]; vis.add((x,y)); G=[]
            while f:
                a,b=f.pop(); G.append((a,b))
                for d,e in((1,0),(-1,0),(0,1),(0,-1)):
                    p=(a+d,b+e)
                    if 0<=p[0]<W and 0<=p[1]<H and p not in vis and L[p[1]][p[0]] in '#/\\': vis.add(p); f.append(p)
            if len(G)<=2 and not any(em(a+d,b+e) in DU or em(a+d,b+e) in '=LrwcH~' for a,b in G for d,e in((1,0),(-1,0),(0,1),(0,-1)) if (a+d,b+e) not in G): R['pedacinho de terra solto'].append(f'{i} {G[0][0]},{G[0][1]} ({len(G)})')
    # plataforma de 1 só
    for x,y in pos['=']:
        if em(x-1,y)!='=' and em(x+1,y)!='=' and not duro(x-1,y) and not duro(x+1,y): R['plataforma de um quadrado'].append(f'{i} {x},{y}')
    # inimigo dentro de sólido ou em cima de espinho
    for n,a,b in ini:
        x,y=int(a),int(b)
        if em(x,y) in '#BCPS': R['inimigo dentro de bloco'].append(f'{i} {n} {x},{y}')
        if em(x,y)=='^': R['inimigo no espinho'].append(f'{i} {n} {x},{y}')
    # trecho repetido
    vz=collections.defaultdict(list); N=12
    for x in range(2,W-N-2):
        blk=tuple(l[x:x+N] for l in L); s=''.join(blk); ch=[y for y in range(H) if any(c in CH or c in '^~HwE!LrMVQ' for c in blk[y])]
        if not ch: continue
        t=tuple(b for b in blk[:]); pe=sum(c not in '.#o~w' for c in s); ry=[b.replace('o','.') for b in blk]
        if pe<5: continue
        k='\n'.join(r for r in ry).strip('\n.'); vz[k].append(x)
    u=-99
    for k,v in vz.items():
        for a,b in zip(v,v[1:]):
            if b-a>=N and a-u>N: R['trecho igual na mesma fase'].append(f'{i} colunas {a} e {b}'); u=a
for k,v in sorted(R.items(),key=lambda z:-len(z[1])): print(f'{k}: {len(v)}'); print('   ',' | '.join(v[:28]))
print('---- segunda parte'); R.clear()
for i in ids:
    h,g=open(P+i+'.txt').read().split('---\n',1); L=[l for l in g.split('\n') if l]; W=len(L[0]); H=len(L)
    em=lambda x,y:'#' if x<0 or x>=W else '.' if y<0 or y>=H else L[y][x]
    ini=[l.split('=')[1].split() for l in h.split('\n') if l.startswith('inimigo')]; ini=[(a[0],int(float(a[1])),int(float(a[2]))) for a in ini]
    for y in range(H):
        for x in range(W):
            c=L[y][x]
            # '/' sobe para a direita: encosta em sólido à direita, aberto à esquerda e em cima
            if c=='/' and em(x-1,y) in DU: R['rampa enterrada'].append(f'{i} / {x},{y}')
            if c=='\\' and em(x+1,y) in DU: R['rampa enterrada'].append(f'{i} \\ {x},{y}')
            if c in '/\\' and em(x,y-1) in DU: R['rampa com teto em cima'].append(f'{i} {c} {x},{y}')
            if c in '/\\' and not (em(x,y+1) in DU or em(x,y+1) in '/\\='): R['rampa sem chão embaixo'].append(f'{i} {c} {x},{y}')
            if c=='/' and em(x+1,y) not in DU and em(x+1,y-1) not in '/#' : R['rampa que não chega em nada'].append(f'{i} / {x},{y}')
            if c=='\\' and em(x-1,y) not in DU and em(x-1,y-1) not in '\\#': R['rampa que não chega em nada'].append(f'{i} \\ {x},{y}')
            if c=='o' and all(em(x+d,y+e) in DU for d,e in((1,0),(-1,0),(0,1),(0,-1))): R['moeda enterrada'].append(f'{i} {x},{y}')
            if c=='~' and em(x,y+1)=='.' : R['lava/água ruim sem fundo'].append(f'{i} {x},{y}')
            if c=='^' and em(x,y-1) in DU and em(x,y+1) in DU: R['espinho espremido'].append(f'{i} {x},{y}')
    for n,x,y in ini:
        if n in('peixe','polvo') and not any(em(x+d,y+e) in 'wc' for d in(-1,0,1) for e in(0,1,2)): R['bicho de água no seco'].append(f'{i} {n} {x},{y}')
        if em(x,y) in '/\\' or em(x,y+1) in '/\\': R['inimigo nascendo em rampa'].append(f'{i} {n} {x},{y}')
        if n not in VOA:
            k=0
            while k<6 and em(x,y+1+k) not in CH: k+=1
            if k>=6: R['inimigo de chão sem chão'].append(f'{i} {n} {x},{y}')
            a=x
            while em(a-1,y+1) in CH and em(a-1,y) not in DU and x-a<20: a-=1
            b=x
            while em(b+1,y+1) in CH and em(b+1,y) not in DU and b-x<20: b+=1
            if b-a+1<4 and k==0: R['inimigo em chão curto'].append(f'{i} {n} {x},{y} ({b-a+1})')
for k,v in sorted(R.items(),key=lambda z:-len(z[1])): print(f'{k}: {len(v)}'); print('   ',' | '.join(v[:60]))

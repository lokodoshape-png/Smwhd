"""Cofres de poder: salas suspensas com uma parede que so a transformacao daquela fase abre. Opcionais: dentro ha moedas e o caminho normal continua livre por baixo"""
import glob,re,random
F='/home/claude/rw/jogo/fases/'; V='/home/claude/rw/velho/fases_092/'
POR={'cabeludo':'x','eletrico':'Y','blindado':'R','mineiro':'J','gigante':'Z','mini':'m','ninja':'x','capa':'x'}
tot={}
for p in sorted(glob.glob(V+'[1-9]-*.txt')):
    i=p.split('/')[-1][:-4]; s=open(p).read(); c,b=s.split('---\n'); m=re.search(r'^ped=(.*)',c,re.M)
    if not m or i.endswith('-10') or 'tipo=forte' in c or re.search(r'^chefe=',c,re.M): open(F+i+'.txt','w').write(s); continue
    pw=[z for z in m.group(1).split(',') if z in POR]
    L=[list(l) for l in b.split('\n') if l]; H=len(L); W=len(L[0]); rnd=random.Random(i); T=[(x,y) for y in range(H) for x in range(W) if L[y][x]=='T']; ini=[(int(q[1]),int(q[2])) for q in (l.split('=')[1].split() for l in c.split('\n') if l.startswith('inimigo='))]
    fim=[x for y in range(H) for x in range(W) if L[y][x]=='G']; fim=fim[0] if fim else W-20
    n=0; ult=-99; quer=3 if 'mineiro' in pw else 2
    if pw:
        l=POR[pw[0]]; x0=min(t[0] for t in T)+9 if T else 40; x=x0
        while x<fim-26 and n<quer:
            ok=False
            for g in range(9,H-1):
                larg=9
                if all(L[g][x+k] in '#/\\' for k in range(-5,6)) and all(L[y][x+k] in '.o' for y in range(g-7,g) for k in range(-5,7)) and not any(-5<=ex-x<=7 and g-8<=ey<=g-4 for ex,ey in ini): ok=True; break
            if not ok or x-ult<34: x+=1; continue
            y3=g-4; w=6 # chao da sala; por baixo sobram 3 casas livres
            for k in range(w): L[y3][x+k]='#'; L[y3-3][x+k]='#'
            for y in (y3-1,y3-2): L[y][x+w-1]='#'; L[y][x]=l
            for k in range(1,w-1):
                L[y3-1][x+k]='o'
                if k in (2,3): L[y3-2][x+k]='o'
            L[y3][x-1]='='; L[y3][x-2]='='; L[y3][x-3]='='; L[y3+2][x-5]='='
            if l=='Y': L[y3-1][x-1]='y'
            n+=1; ult=x; x+=34+rnd.randint(0,30)
    tot[i]=n; open(F+i+'.txt','w').write(c+'---\n'+'\n'.join(''.join(l) for l in L)+'\n')
print(sum(tot.values()),'cofres em',sum(v>0 for v in tot.values()),'fases'); print({k:v for k,v in tot.items() if v==0})

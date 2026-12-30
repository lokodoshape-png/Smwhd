"""põe os poderes que faltam: capa antes de cada lugar alto, e um poder no começo, depois de cada retorno e em trechos longos.
Só acrescenta: nenhum bloco, inimigo ou moeda da fase sai do lugar."""
import json,sys,os,math,collections
J='/home/claude/rw/jogo/fases/'; O='/home/claude/rw/tools/fases_0110/'
DURO=set('#BCPSRJmZXfhngaeLr><'); PISO=DURO|set('=/\\'); MAU=set('~^!wc'); OBST={'g':'fogo','x':'fogo','Y':'ele','y':'ele','R':'pedra','J':'cavar','m':'mini','Z':'gig','b':'peso'}
def le(i):
    h,g=open(O+i+'.txt').read().split('---\n',1); return h,[list(l) for l in g.split('\n') if l]
class F:
    def __init__(s,i):
        s.i=i; s.h,s.G=le(i); s.W=len(s.G[0]); s.H=len(s.G); s.I=dict(l.split('=',1) for l in s.h.splitlines() if '=' in l and not l.startswith('inimigo'))
        s.ini=[(float(a[1]),float(a[2])) for a in (l.split('=')[1].split() for l in s.h.splitlines() if l.startswith('inimigo='))]
        s.d=json.load(open(f'/tmp/altos/{i}.json')); s.pe={(x//48,(y+2)//48) for _,x,y in s.d['hoje']}
        s.cam=[(x//48,(y+2)//48) for _,x,y in s.d['caminho']]; ac=0; s.ac=[]
        for k,c in enumerate(s.cam):
            if k: ac+=math.dist(c,s.cam[k-1])
            s.ac.append(ac)
        ped=s.I.get('ped','').split(','); T=sorted((x,y) for y in range(s.H) for x in range(s.W) if s.G[y][x]=='T'); s.T=[[x,y,ped[min(k,len(ped)-1)]] for k,(x,y) in enumerate(T)]; s.novo=[]; s.agua='submersa' in s.I.get('estrutura','')
    def c(s,x,y): return '#' if x<0 or x>=s.W else ('.' if y<0 or y>=s.H else s.G[y][x])
    def livre(s,x,y): return s.c(x,y) not in PISO and s.c(x,y) not in MAU and s.c(x,y) not in 'HMVQWETFGDK@u'
    def vazio(s,x,y): return s.c(x,y)=='.'
    def pisado(s,x,y): return any((x+a,y+b) in s.pe for a in (-1,0,1) for b in (-1,0,1))
    def altos(s):
        ar=set(); fila=collections.deque()
        for (x,y) in s.pe:
            if 0<=y-1<s.H: fila.append((x,y-1)); ar.add((x,y-1))
        while fila:
            x,y=fila.popleft()
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                n=(x+a,y+b)
                if 0<=n[0]<s.W and 0<=n[1]<s.H and n not in ar and s.G[n[1]][n[0]] not in DURO: ar.add(n); fila.append(n)
        R=[]
        for y in range(3,s.H):
            x=0
            while x<s.W:
                a=x
                while x<s.W and s.G[y][x] in PISO and s.G[y-1][x] not in PISO|MAU and s.G[y-2][x] not in DURO: x+=1
                if x-a>=2 and not any((q,z) in s.pe for q in range(a,x) for z in(y-1,y,y+1)) and (a,y-1) in ar and not s.muro(a,x-1,y): R.append((a,x-1,y))
                x+=1
        return R
    def muro(s,a,b,y): # beirada da fase, topo de parede e arena do chefe são cenário, não lugar para ir
        if a==0 or b>=s.W-1 or (s.i,a,y) in (('1-7',8,8),('4-12',92,15),('6-2',79,8)): return True
        if b-a<3 and y<=9 and all(s.c((a+b)//2,y+k) in DURO for k in range(1,12)): return True
        if 'arena' in s.I and a>=float(s.I['arena'].split()[0])-4: return True
        return False
    def pos(s,x,y): # distância já andada no caminho principal até este ponto
        k=min(range(len(s.cam)),key=lambda k:math.dist((x,y),s.cam[k])); return s.ac[k],math.dist((x,y),s.cam[k])
    def chao_bom(s,x,fy,lar,alt):
        return all(s.c(x+a,fy) in '#=S' and all(s.livre(x+a,fy-b) for b in range(1,alt+1)) for a in range(-lar,lar+1)) and s.pisado(x,fy) and all(abs(e[0]-x)>3 or abs(e[1]-fy)>3 for e in s.ini) and not any(s.c(x+a,fy-b) in 'TFGDKE@M' for a in range(-3,4) for b in range(0,6))
    def cruza(s,x,fy): # entre um traje e o obstáculo que pede esse traje?
        for (a,b,k) in s.T:
            if k=='capa' or k=='submarino': continue
            ob=[q for y in range(s.H) for q in range(s.W) if s.G[y][q] in OBST and a<q<a+70]
            if ob and a-2<=x<=max(ob)+1: return True
        return False
    def fontes(s): return [s.pos(x,y) for x,y,_ in s.T]+[s.pos(x,y) for y in range(s.H) for x in range(s.W) if s.G[y][x]=='P']
    def poe_ped(s,x,fy,k): s.G[fy-1][x]='T'; s.T.append([x,fy-1,k]); s.novo.append((k,x,fy-1))
    def traje_zona(s,x): # dentro do trecho de um traje, a caixa repete o mesmo traje
        for (a,b,k) in s.T:
            if k in ('capa','submarino'): continue
            ob=[q for y in range(s.H) for q in range(s.W) if s.G[y][q] in OBST and a<q<a+70]
            if ob and a-2<=x<=max(ob)+1: return k
    def escolhe(s): # cada caixa dá o poder que resolve o que vem logo depois dela
        N={'cabeludo':'mumia:3 iglu:2.5 sorvete:2.5 boneco:2 arbusto:2.5 pinguim:1 lobo:1 planta:1.2 aranha:1 cacto:.7 slime:.6 cogumelo:.6 besouro:.6 abelha:.5 moranguinho:.6 garcom:.6 camaleao:.5',
           'gelo':'chama:4 brasa:2 vulcao:1.6 caranguejo:.9 escorpiao:.8 peixe:.7 abobora:1.1 pingente:.3 cegonha:.7 corvo:.5',
           'eletrico':'fantasma:5 bateria:2.6 cbtv:1.2 cbcao:1.1 cbrato:1.1 cbdrone:1.5 cbbomba:1 cbtanque:1.5 cbninja:1 cbcaveira:1 drone:1.4 patrulha:1.1 impressora:1.3 camera:.9 ima:1.1 olho:.9 morcego:1 foguete:.7',
           'blindado':'rochedo:4 geodo:1.2 quartzo:1.8 torre:1.6 cavaleiro:1.1 pingente:1.6 tatu:.6 esqueleto:.6 maoleve:.4',
           'mineiro':'geodo:3.2 toupeira:2 rochedo:2.6 quartzo:1.4 morcristal:.8 tatu:1','ninja':'coruja:4 pipa:3 moderador:2.2 vigia:1.8 ventilador:.8 camaleao:.9 maoleve:.9 garcom:.6 clone:1.2 esqueleto:.6',
           'capa':'tornado:4 pipa:2.5 chama:1.2 ventilador:1.2 balao:1.2','mini':'elefante:9','submarino':'aguaviva:3 peixe:1.4','gigante':'','nuvem':'cegonha:.8 balao:1 morangovoa:.8 corvo:.6 abelha:.4'}
        N={k:{a.split(':')[0]:float(a.split(':')[1]) for a in v.split()} for k,v in N.items()}
        fam=[l[8:].split()[0] for l in s.h.splitlines() if l.startswith('inimigo=')]; es=s.I.get('estrutura',''); s.dentro={}; ant=[]
        P=sorted((s.pos(x,y)[0],x,y) for y in range(s.H) for x in range(s.W) if s.G[y][x]=='P')
        for p,x,y in P:
            if (s.i,x,y)==('6-5',73,33): s.dentro[(x,y)]=('capa','lugar alto ao lado'); ant.append('capa'); USO['capa']+=1; continue
            if s.traje_zona(x): s.dentro[(x,y)]=(s.traje_zona(x),'traje do obstáculo'); ant=[s.dentro[(x,y)][0]]; continue
            nota=collections.Counter(); pq=collections.defaultdict(list); chao_=0
            for k,(ex,ey) in zip(fam,s.ini):
                q,ds=s.pos(ex,ey)
                if not(-3<=q-p<=58 and ds<16): continue
                chao_+=1
                for n in N:
                    if k in N[n]: nota[n]+=N[n][k]; pq[n].append(k)
            ch=set(); lava=agua=0
            for q,(cx,cy) in zip(s.ac,s.cam):
                if 0<=q-p<=58:
                    for z in range(cx-8,cx+9): ch.add(z)
            for z in ch:
                col=[s.c(z,w) for w in range(max(0,y-3),min(s.H,y+14))]
                if '~' in col: lava+=1
                elif 'w' in col or 'c' in col: agua+=1
                elif not any(c in PISO for c in col): nota['ninja']+=.09; nota['nuvem']+=.10
            nota['gelo']+=min(3,lava*.13); nota['submarino']+=min(6,agua*.16); 
            if lava>8: pq['gelo'].append('lava')
            if agua>8: pq['submarino'].append('água')
            if es in('ilhas','pilares de precisão','rodas e plataformas móveis','pouca gravidade') or s.I['tipo']=='ar': nota['nuvem']+=2.2; nota['ninja']+=1.6; pq['nuvem'].append('vãos'); pq['ninja'].append('vãos')
            if es in('perigo que sobe','torre'): nota['ninja']+=2; nota['nuvem']+=2.2; pq['nuvem'].append('subida'); pq['ninja'].append('subida')
            if es in('perseguição','velocidade'): nota['eletrico']+=1.6; pq['eletrico'].append('corrida')
            if chao_>=5 and es in('jornada','fábrica','castelo','velocidade','perseguição','dois caminhos') and all(s.c(x,w) not in PISO for w in range(y-2,y)): nota['gigante']+=.55*chao_; pq['gigante'].append(f'{chao_} inimigos')
            for k in s.I.get('poder','').split(','): nota[k]+=.45 # o tema do mundo desempata
            for k in ant[-1:]: nota[k]-=3.2
            for k in ant[:-1]: nota[k]-=1.7
            for k in USO: nota[k]-=USO[k]*.022
            if agua<=8 and nota['submarino']<4: nota['submarino']=-9
            if 'elefante' not in fam: nota['mini']=-9
            k=max(nota,key=nota.get); ant.append(k); USO[k]+=1; s.dentro[(x,y)]=(k,'+'.join(sorted(set(pq[k]))) or 'apoio geral')
    def grava(s):
        s.escolhe(); s.T.sort(); ls=[l for l in s.h.splitlines() if not l.startswith('ped=') and not l.startswith('caixas=')]
        if s.dentro: ls.insert(1,'caixas='+';'.join(f'{x}:{y}:{k}' for (x,y),(k,_) in s.dentro.items()))
        if s.T: ls.insert(1,'ped='+','.join(t[2] for t in s.T))
        open(J+s.i+'.txt','w').write('\n'.join(ls)+'\n---\n'+'\n'.join(''.join(l) for l in s.G)+'\n')
USO=collections.Counter()
def faz(i):
    f=F(i); al=f.altos(); f.sem=[]
    if not f.cam: print('SEM CAMINHO',i); return f,al
    chaos=[(x,y) for y in range(4,f.H) for x in range(3,f.W-3) if f.chao_bom(x,y,1,3) and f.vazio(x,y-1)]
    # capa antes dos altos
    al2=sorted(al,key=lambda s:f.pos((s[0]+s[1])//2,s[2])[0]); capa=[]
    for a,b,y in al2:
        m=(a+b)/2; pa=f.pos(int(m),y)[0]
        if any(0<=pa-q[0]<=55 and abs(q[1]-m)<=60 for q in capa): continue
        ca=[]
        for x,fy in chaos:
            if f.cruza(x,fy) or fy<y: continue
            pp,ds=f.pos(x,fy); an=pa-pp
            if ds>9 or an<-4 or an>38 or abs(x-m)>34: continue
            ca.append((abs(an-12)+ds*1.5+(6 if a-1<=x<=b+1 else 0),x,fy,pp))
        if not ca: f.sem.append((a,b,y)); continue
        _,x,fy,pp=min(ca); f.poe_ped(x,fy,'capa'); capa.append((pp,x)); chaos=[c for c in chaos if abs(c[0]-x)>4 or abs(c[1]-fy)>4]
    for a,b,y in al: # quem sobe acha alguma coisa lá em cima
        if (a,b,y) in f.sem: continue
        if not any(f.c(x,z) in 'o123KD' for x in range(a,b+1) for z in range(y-5,y)):
            m=(a+b)//2
            for x in range(max(a,m-2),min(b,m+2)+1):
                if f.vazio(x,y-2): f.G[y-2][x]='o'
    # poderes ao longo do caminho
    if f.I.get('tipo')!='bonus':
        tot=f.ac[-1]; marcos=[8]+[f.pos(x,y)[0]+7 for y in range(f.H) for x in range(f.W) if f.G[y][x]=='F']; bons=[]
        for x,y in chaos:
            if f.agua:
                if f.vazio(x,y-1): bons.append((f.pos(x,y),x,y))
            elif f.chao_bom(x,y,2,5) and all(f.vazio(x+a,y-4) and f.livre(x+a,y-6) for a in (-1,0,1)): bons.append((f.pos(x,y),x,y))
        def poe(de,ate,q):
            b=[z for z in bons if de<=z[0][0]<=ate and z[0][1]<=6 and not (f.agua and f.cruza(z[1],z[2]))]
            if not b: return False
            p,x,y=min(b,key=lambda z:abs(z[0][0]-q)+z[0][1])
            if f.agua: f.poe_ped(x,y,'submarino')
            else: f.G[y-4][x]='P'; f.novo.append(('P',x,y-4))
            bons[:]=[z for z in bons if abs(z[1]-x)>6 or abs(z[2]-y)>6]; return True
        for m in sorted(marcos):
            if m>tot-15: continue
            fo=[p for p,ds in f.fontes() if ds<14]
            if not any(m-10<=p<=m+28 for p in fo): poe(m-4,m+34,m+4)
        for _ in range(8):
            fo=sorted([0]+[p for p,ds in f.fontes() if ds<14]+[tot]); v=max(((b-a,a,b) for a,b in zip(fo,fo[1:])),default=(0,0,0)); 
            if v[0]<95 or not poe(v[1]+25,v[2]-25,(v[1]+v[2])/2): break
    f.grava(); return f,al
if __name__=='__main__':
    if not os.path.exists(O): os.makedirs(O); os.system(f'cp {J}*.txt {O}')
    ids=sys.argv[1:] or [z[:-5] for z in os.listdir('/tmp/altos')]; ids.sort(key=lambda z:[int(q) for q in z.split('-')]); T=collections.Counter()
    for i in ids:
        f,al=faz(i); fo=sorted(round(p) for p,_ in f.fontes()) if f.cam else 'SEM CAMINHO'
        print(i,'altos',al,'SEM LUGAR' if f.sem else '',f.sem or '','| novos',f.novo,'| caixas',{f'{x},{y}':v for (x,y),v in getattr(f,'dentro',{}).items()},'| poderes em',fo,'de',round(f.ac[-1]) if f.ac else '')
        for z in f.novo: T[z[0]]+=1
        T['altos']+=len(al); T['fases']+=1; T['sem']+=len(f.sem)
    print(T); print(USO)

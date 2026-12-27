"""Redistribui os inimigos das fases: nenhuma familia domina, cada mundo tem o seu elenco e os ligados a um poder aparecem onde o poder existe."""
import glob,random,re,collections,sys,os
CH={1:'cogumelo sapo ourico arbusto besouro maoleve bode planta lesma',2:"escorpiao cacto mumia tornado maoleve escaravelho camaleao elefante ventilador toupeira",3:'lobo boneco iglu foca pinguim pingente slime ventilador',4:'esqueleto abobora mumia sapo mimico camaleao lesma planta',5:'caranguejo vulcao chama brasa panela ourico rochedo escaravelho',6:'cogumelo bode ventilador planta sapo besouro garcom slime',7:'slime tatu geodo clone camaleao rochedo quartzo mimico',8:'patrulha ima bateria camera impressora panela torre ventilador',9:'moranguinho garcom sorvete moderador camera elefante cavaleiro clone'}
AR={1:'abelha corvo balao',2:'corvo areia pipa',3:'morcego balao raio',4:'olho fantasma coruja morcego',5:'morcego foguete olho',6:'abelha cegonha pipa coruja raio balao',7:'morcristal olho coruja',8:'drone foguete vigia',9:'morangovoa cegonha foguete vigia'}
PODER=dict(arbusto='cabeludo',mumia='cabeludo',iglu='cabeludo',sorvete='cabeludo',chama='gelo',fantasma='eletrico',bateria='eletrico',rochedo='blindado',geodo='mineiro',coruja='ninja',tornado='capa',pipa='ninja',aguaviva='submarino',elefante='mini')
DURO='ourico bode pingente cacto moderador vulcao torre quartzo rochedo chama tornado impressora elefante cavaleiro fantasma bateria escaravelho besouro arbusto'.split()
LARGO=dict(bode=9,elefante=9,ourico=7,foca=6,escaravelho=7,rochedo=5,tatu=5,moderador=5)
AEREO={x for v in AR.values() for x in v.split()}|{'lanterna','aranha','peixe'}
if not os.path.isdir('fases_antes'): import shutil; shutil.copytree('../jogo/fases','fases_antes')
SO=set(sys.argv[1].split(',')) if len(sys.argv)>1 else None; T=collections.Counter()
for p in sorted(glob.glob('fases_antes/*-*.txt')):
    n=os.path.basename(p)[:-4]; w,k=map(int,n.split('-')); L=open(p).read().split('\n'); i0=L.index('---')+1; M=[l for l in L[i0:] if l]; info=dict(l.split('=',1) for l in L[:i0-1] if '=' in l and not l.startswith('inimigo='))
    rn=random.Random(n+'v3'); po=set(re.split('[,; ]',info.get('poder','')+','+info.get('ped','')+','+info.get('habilidades_necessarias','')))
    def em(x,y): return M[y][x] if 0<=y<len(M) and 0<=x<len(M[0]) else '.'
    def larg(x,y):
        a=0
        while a<12 and em(x+a+1,y)=='.' and em(x+a+1,y+1)=='#': a+=1
        b=0
        while b<12 and em(x-b-1,y)=='.' and em(x-b-1,y+1)=='#': b+=1
        return a+b+1
    ordem=CH[w].split(); q=min(len(ordem),4+(k if k<=10 else 6)//2); base=ordem[:q]; prefer=[f for f in ordem if PODER.get(f) in po]; el=list(dict.fromkeys(rn.sample(base,min(len(base),4 if k<4 else 5))+prefer)); novo=ordem[min(q-1,len(ordem)-1)]; el=list(dict.fromkeys(el+[novo])); ar=AR[w].split(); ar=ar[:max(1,min(len(ar),1+k//2 if k<=10 else 3))]; ar+= [f for f in AR[w].split() if PODER.get(f) in po and f not in ar]
    dom=ordem[0]; out=[]; ult=[]; C=collections.Counter(); qt=0; fr=1 if k<=3 else 2
    for l in L[:i0-1]:
        if not l.startswith('inimigo='): out.append(l); continue
        a=l[8:].split(); f,x,y=a[0],int(float(a[1])),int(float(a[2])); g=a[3:] ; novof=f
        if x<14: pass
        elif f in ('peixe','polvo') and em(x,y) in 'Aa~wW' and qt%2==0: novof='aguaviva'
        elif f in AEREO and f not in('lanterna','aranha','peixe'):
            op=[z for z in ar if ult[-1:]!=[z]] or ar; novof=rn.choice(op)
        elif f not in AEREO and f not in ('polvo','mimico','quartzo','torre'):
            lg=larg(x,y); op=[]
            for z in el:
                if z in ult[-2:] and len(el)>3 or lg<LARGO.get(z,3): continue
                if z in DURO and ult and ult[-1] in DURO: continue
                op+= [z]*(3 if PODER.get(z) in po else 2 if C[z]<2 else 1)
            novof=rn.choice(op) if op else dom
        qt+=1
        if g and novof in('elefante','rochedo','impressora','moderador','tornado','cacto','panela'): g=[]
        out.append('inimigo='+' '.join([novof,a[1],a[2]]+g)); ult.append(novof); C[novof]+=1; T[(w,novof)]+=1
    if SO is None or n in SO: open(f'../jogo/fases/{n}.txt','w').write('\n'.join(out+L[i0-1:]))
if SO is None:
    for w in range(1,10): c={f:v for (a,f),v in T.items() if a==w}; s=sum(c.values()); print(w,s,'familias',len(c),'maior %d%%'%(100*max(c.values())/s),sorted(c.items(),key=lambda t:-t[1]))
    print('familias no jogo:',len({f for _,f in T}))

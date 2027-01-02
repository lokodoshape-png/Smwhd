"""aplica o que a régua achou: ponto de retorno no meio dos trechos longos (antes do pico, em lugar calmo) e respiro no começo. python3 respiro154.py [--grava]"""
import sys,os,json,glob,re; from engen154 import le,em,chao,livre,objs; import engen154 as E0; from ritmo154 import janelas
P='/home/claude/rw/jogo/fases/'; G='--grava' in sys.argv; n=0; r=0; FE=[]
for f in sorted(glob.glob(P+'*-*.txt')):
    id=os.path.basename(f)[:-4]
    if id.startswith('0'): continue
    H,I,M=le(id); tx=open(f).read(); h,m=tx.split('\n---\n',1); W=len(M[0]); J=janelas(H,I,M); mud=False; L=[list(l) for l in m.split('\n')]
    if H.get('tipo') in('chefe',): continue
    B=sorted({(x,y) for y,l in enumerate(M) for x,c in enumerate(l) if c in 'F@'}|{(c,d) for c,d in objs({k:H[k] for k in H if k=='bandeiras'})}); S=[x for l in M for x,c in enumerate(l) if c=='G']; fim=S[0] if S else W; ar=list(map(int,H['arena'].split())) if 'arena' in H else None
    xs=[b[0] for b in B]; eng=[(int(float(z.split(':')[1])),z.split(':')[0]) for z in H.get('engenhos','').split(';') if ':' in z]
    Q=objs(H)+[(x,y) for y,l in enumerate(M) for x,c in enumerate(l) if c in 'GDET!KLr123']
    for a,b in zip(xs,xs[1:]+[ar[0] if ar else fim]):
        if b-a<=100: continue
        pt=1 if b-a<=190 else 2
        for k in range(pt):
            alvo=a+(b-a)*(k+1)/(pt+1); melhor=None
            for x in range(int(alvo-(b-a)*.17),int(alvo+(b-a)*.17)):
                if x<4 or x>W-5: continue
                for y in range(4,len(M)-2):
                    if not all(chao(M,x+d,y+1) for d in(-1,0,1)) or not livre(M,x-1,x+1,y-3,y,'. o'): continue
                    if any(abs(q-x)<4 and abs(w-y)<5 for q,w in Q) or any(-3<=x-e<=(13 if t in('notas','troca','cipo','dente') else 7) for e,t in eng): continue
                    ini=sum(1 for _,p,q in I if abs(p-x)<6 and abs(q-y)<6); perto=min([abs(p-x)+abs(q-y)*1.5 for _,p,q in I if abs(p-x)<24] or [30]); moeda=sum(1 for d in range(-7,8) for e in range(-4,2) if em(M,x+d,y+e)=='o'); j=min(len(J)-1,x//14); adi=J[min(len(J)-1,j+1)]['v']; larg=sum(1 for d in range(-5,6) if chao(M,x+d,y+1)); cu=ini*6+abs(x-alvo)/14-min(moeda,5)*.5-adi*3+J[j]['v']*3-larg*.35+(4 if perto>20 else 0)
                    if melhor is None or cu<melhor[0]: melhor=(cu,x,y)
            if melhor: _,x,y=melhor; L[y][x]='F'; mud=True; n+=1; FE.append(f'{id}:{x}:{y}'); Q.append((x,y))
            else: print('sem lugar calmo',id,a,b)
    if mud and G: open(f+'.novo','w').write(h+'\n---\n'+'\n'.join(''.join(l) for l in L)); os.replace(f+'.novo',f)
print(n,'pontos de retorno novos'); json.dump(FE,open('/tmp/retornos.json','w')); print(' '.join(FE))

# ajustes de ensino e de respiro: o primeiro contato de cada mecânica no jogo fica sem inimigo em cima; e o pico da 8-9 ganha descanso depois do retorno
FORA={'5-1':[(80,26)],'8-1':[(71,23)],'9-1':[(94,16),(100,16)]}
def troca(id,muda,tira=(),poe=()):
    f=P+id+'.txt'; tx=open(f).read(); h,m=tx.split('\n---\n',1); H,I,M=le(id); R=[]
    for l in h.split('\n'):
        a=l[8:].split() if l.startswith('inimigo=') else None
        if a and (int(float(a[1])),int(float(a[2]))) in tira: print(id,'sai',a); continue
        if a and (int(float(a[1])),int(float(a[2]))) in muda:
            x0,y0=int(float(a[1])),int(float(a[2])); ob=objs(H)+[(x,y) for y,z in enumerate(M) for x,c in enumerate(z) if c in 'F@GDET!KLr123']+[(int(p),int(q)) for _,p,q in I]; alvo=None
            for d in [s*k for k in range(15,46) for s in(1,-1)]:
                for dy in (0,1,-1,2,-2,3,-3,4,-4):
                    x,y=x0+d,y0+dy
                    if 6<x<len(M[0])-6 and 2<y<len(M)-2 and all(chao(M,x+e,y+1) for e in(-2,-1,0,1,2)) and livre(M,x-1,x+1,y-2,y,'. o') and all(abs(q-x)>6 or abs(w-y)>4 for q,w in ob): alvo=(x,y); break
                if alvo: break
            if alvo: print(id,a[0],(x0,y0),'->',alvo); l='inimigo='+' '.join([a[0],str(alvo[0]),str(alvo[1]),*a[3:]])
            else: print(id,a[0],'sem outro lugar')
        R.append(l)
    L=[list(l) for l in m.split('\n')]
    for x,y in poe: L[y][x]='F'; print(id,'retorno',x,y)
    if G: open(f+'.novo','w').write('\n'.join(R)+'\n---\n'+'\n'.join(''.join(l) for l in L)); os.replace(f+'.novo',f)
for id,L in FORA.items(): troca(id,set(L))
troca('8-9',set(),{(208,13)},[(141,13)])

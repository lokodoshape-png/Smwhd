"""escreve as mecânicas nas fases escolhidas, com a trilha de moedas que mostra o caminho. python3 poe154.py [--grava]"""
import sys,json; from engen154 import *
ESC=json.load(open('/home/claude/rw/tools/esc154.json'))['ESC'] # escolhidos pela função em fichas154.py
def ponte(M,x,y): # mesma busca do acha
    best=None; Hh=len(M)
    for lado in(1,-1):
        for d in range(5,14):
            for h in (-2,-3):
                xs=[x+lado*(d+k) for k in range(7)]
                if all(livre(M,a,a,y+h-3,y+h+1) for a in xs):
                    b=sum(1 for a in xs if not any(chao(M,a,k) for k in range(y,min(Hh,y+5))) or any(em(M,a,k) in '^~' for k in range(y,min(Hh,y+4)))); v=b*2+(4-abs(h+2)*3)
                    if best is None or v>best[0]: best=(v,min(xs),y+h)
    return best
def faz(tipo,id,x,y,M,i=0,ult=False):
    E=[]; C=[]; T=[]; v=(i+sum(map(ord,id)))%3 # cada lugar com o seu arranjo
    if tipo=='dente': E=[f'dente:{x}:{y}']; bb=lambda d:y-5+int(d*.33); C=[[(x+d,bb(d)) for d in range(3,15,2)],[(x+d,bb(d)) for d in (4,5,8,9,12,13)],[(x+d,bb(d)+k) for d in (3,6,9,12) for k in (0,-1)]][v]
    elif tipo=='ampulheta': E=[f'ampulheta:{x}:{y}']
    elif tipo=='bolona': E=[f'bolona:{x}:{y}']
    elif tipo=='cipo':
        rc=x+(4 if int(id.split('-')[0]) in (5,7,8,10) else 3); topo=y-8; E=[f'cipo:{rc}:{topo}:6']; C=[(rc-1+k,y-9) for k in range(3)] # em cima do braço: prêmio de quem sobe a corda
        C+=[[(rc+6,y-5),(rc+7,y-5)],[(rc+7,y-3),(rc+8,y-4),(rc+8,y-2)],[(rc+6,y-6),(rc+7,y-5),(rc+8,y-4)]][v]
    elif tipo=='balanca': sp,D=[(5,2),(6,2),(5,2)][v]; E=[f'balanca:{x}:{y-2}:{x+sp}:{y-8}:{D}']; C=[[(x+sp-1,y-7),(x+sp,y-7),(x+sp+1,y-7)],[(x+sp,y-6),(x+sp,y-7)],[(x+sp-1,y-6),(x+sp,y-7),(x+sp+1,y-6),(x-1,y-6),(x+1,y-6)]][v]
    elif tipo=='concha': E=[f'concha:{x}:{y}']; C=[[(x,y-9),(x,y-10),(x-3,y-9),(x+3,y-9),(x-5,y-8),(x+5,y-8)],[(x+d,y-7-d//2) for d in range(2,8)],[(x+a,y-10+b) for a,b in((0,0),(-1,1),(1,1),(0,2))]+[(x-6,y-7),(x+6,y-7)]][v]
    elif tipo=='roda':
        b=ponte(M,x,y); ks=[range(7),[0,1,2,5,6],[0,1,3,4,6]][v]; E=[f'roda:{x}:{y}:'+' '.join(f'{b[1]+k},{b[2]}' for k in ks)]; C=[(b[1]+k,b[2]-2-(k%2 if v==1 else 0)) for k in ks]
    elif tipo=='notas': cs=[[(x+2,y-2),(x+5,y-3),(x+8,y-4),(x+11,y-5),(x+14,y-5)],[(x+2,y-2),(x+6,y-4),(x+3,y-6),(x+8,y-6),(x+12,y-5),(x+15,y-7)],[(x+3,y-2),(x+7,y-3),(x+10,y-5),(x+14,y-3),(x+17,y-5),(x+13,y-7)]][v]; E=['notas:0:0:'+' '.join(f'{a},{b}' for a,b in cs)]; C=[(a,b-2) for a,b in cs[1:]]
    elif tipo=='troca': cs=[[(x+2,y-2),(x+5,y-3),(x+8,y-4),(x+11,y-4),(x+14,y-5)],[(x+3,y-2),(x+6,y-4),(x+3,y-6),(x+7,y-7),(x+11,y-6),(x+14,y-4)],[(x+2,y-2),(x+6,y-2),(x+9,y-4),(x+13,y-4),(x+16,y-6),(x+12,y-7)]][v]; E=['troca:0:0:'+' '.join(f'{a},{b},{"ba"[i%2]}' for i,(a,b) in enumerate(cs))]; C=[(a,b-2) for a,b in cs]
    return E,C,T
PAR={'7-6':[((41,26),(52,16)),((247,24),(265,12))],'7-9':[((73,27),(100,21)),((186,18),(205,10))],'7-14':[((77,24),(96,12)),((203,15),(228,7))]}
def espelhos(G):
    import os
    for id,L in PAR.items():
        tx=open(P+id+'.txt').read(); h,m=tx.split('\n---\n',1)
        if 'engenhos=' in h: print('já tem',id); continue
        H,I,M=le(id); W=len(M[0]); ls=[list(l.ljust(W,'.')) if l else l for l in m.split('\n')]; E=[]
        for i,(a,b) in enumerate(L):
            E.append(f'espelho:{a[0]}:{a[1]}:{b[0]}:{b[1]}')
            for d in ((2,3,4),(-4,-3,-2))[i]:
                if ls[b[1]-2][b[0]+d] in '. ': ls[b[1]-2][b[0]+d]='o'
        print(id,E)
        if G: open(P+id+'.txt.novo','w').write(h+'\nengenhos='+';'.join(E)+'\n---\n'+'\n'.join(''.join(l) for l in ls)); os.replace(P+id+'.txt.novo',P+id+'.txt')
if __name__=='__main__':
    G='--grava' in sys.argv; tot=0
    for tipo,F in ESC.items():
        for id,xs in F.items():
            tx=open(P+id+'.txt').read(); h,m=tx.split('\n---\n',1)
            if 'engenhos=' in h: print('já tem',id); continue
            H,I,M=le(id); A={r[1]:r for r in acha(tipo,id)}; L=[l for l in m.split('\n')]; W=len(M[0]); L=[list(l.ljust(W,'.')) if l else l for l in L]; E=[]
            vaz=max('. ',key=lambda c:m.count(c))
            for i,x in enumerate(xs):
                if x not in A: print('sem lugar',tipo,id,x,list(A)[:6]); continue
                e,c,t=faz(tipo,id,x,A[x][2],M,i,i==len(xs)-1 and i>0); E+=e; tot+=1
                for a,b in c:
                    if 0<=b<len(M) and 0<=a<W and L[b][a] in '. ': L[b][a]='o'
                for a,b,q in t: assert L[b][a] in '. o',(id,a,b); L[b][a]=q
            h2=h+'\nengenhos='+';'.join(E); print(id,tipo,E)
            if G: open(P+id+'.txt.novo','w').write(h2+'\n---\n'+'\n'.join(''.join(l) for l in L)); import os; os.replace(P+id+'.txt.novo',P+id+'.txt')
    print(tot)
    espelhos(G)

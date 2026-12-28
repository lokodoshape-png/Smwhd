"""Esconde orbe (K) e portal (D) das fases X-4 e X-7 em salas dentro do terreno. f = parede falsa, h = chao rachado (abre com a bundada).
Mundo 1: dicas claras; a cada mundo as dicas ficam mais fracas; do 4 em diante ha fases em que o portal vem antes do orbe; do 6 em diante, salas-isca."""
import json,os,random,sys
A='/home/claude/rw/velho/fases_091/'; J='/home/claude/rw/jogo/fases/'
def faz(w,n):
    i=f'{w}-{n}'; R=random.Random(w*100+n); cab,corpo=open(A+i+'.txt').read().split('---\n'); L=[list(l) for l in corpo.split('\n') if l]; W,H=len(L[0]),len(L)
    em=lambda x,y:L[y][x] if 0<=x<W and 0<=y<H else '#'
    vis=None; p=f'/home/claude/rw/tools/celas/{i}.json'
    if os.path.exists(p): vis={(int(a.split()[-2]),int(a.split()[-1])//2) for a in json.load(open(p))}
    ok=lambda x,y: vis is None or (x,y+1) in vis or (x,y) in vis
    for y in range(H): # tira o orbe e o portal antigos; a plataforminha do orbe fica como isca, com moedas
        for x in range(W):
            if L[y][x]=='K': L[y][x]='o'; L[y][x-1]='o'; L[y][x+1]='o'
            elif L[y][x]=='D': L[y][x]='.'
    ents=[(x,y) for y in range(H) for x in range(W) if L[y][x] in 'TFE@G']; longe=lambda x,y,d=5: all(abs(a-x)>d or abs(b-y)>6 for a,b in ents)
    cand=[]
    for y in range(4,H-2):
        for x in range(8,W-10):
            if em(x,y)!='.' or em(x,y-1)!='.' or em(x,y+1)!='#' or not ok(x,y) or not longe(x,y,3): continue
            for s in (1,-1): # parede: corredor de 2 de altura dentro do macico
                k=0
                while k<8 and all(em(x+s*(k+1),yy)=='#' for yy in range(y-2,y+2)): k+=1
                if k>=5: cand.append(('p',x,y,s,min(k-1,6)))
    for gy in range(6,H-4):
        for x in range(8,W-10):
            if not all(em(x+a,gy-1)=='.' and em(x+a,gy-2)=='.' and em(x+a,gy)=='#' and ok(x+a,gy-1) for a in (-1,0,1,2)) or not longe(x,gy-1,4): continue
            for s in (1,-1):
                a,b=(x-1,x+8) if s>0 else (x-7,x+2)
                if a<2 or b>W-3: continue
                if all(em(xx,yy)=='#' for xx in range(a,b+1) for yy in range(gy,gy+5) if yy<H): cand.append(('c',x,gy,s,5))
    antes=w>=4 and (w+n)%2==1 and i not in ('5-4','7-4','8-7','9-4') # portal primeiro, menos onde nao ha caminho de volta (provado pelo teste de alcance)
    fa={'K':(.14,.46),'D':(.52,.86)} if not antes else {'D':(.12,.42),'K':(.52,.86)}
    def usa(c,oque,moeda=False):
        t,x,y,s,k=c
        if t=='p':
            for q in range(1,k+1):
                for yy in (y-1,y): L[yy][x+s*q]='.' if q>1 else 'f'
            fx,fy=x+s*k,y
        else:
            for a in (0,1): L[y][x+a]='h'; [L[y+b].__setitem__(x+a,'.') for b in (1,2,3)]
            lad=x if s>0 else x+1
            for b in (1,2,3): L[y+b][lad]='H'
            for q in range(1,k+1):
                xx=(x+1+q) if s>0 else (x-q)
                for b in (2,3): L[y+b][xx]='.'
            fx,fy=(x+1+k if s>0 else x-k),y+3
        L[fy][fx]=oque
        if moeda:
            for q in (1,2,3): 
                if L[fy][fx-s*q]=='.': L[fy][fx-s*q]='o'
    pos={}; usados=[]
    pref={'K':'p' if (w+n)%2==0 and i!='8-4' else 'c'}; pref['D']='c' if pref['K']=='p' else 'p'
    for q in ('K','D'):
        a,b=fa[q]
        def nota(c):
            fr=c[1]/W; d=0 if a<=fr<=b else min(abs(fr-a),abs(fr-b))*6
            if i=='8-4' and c[0]=='p': d+=5
            return d+(0 if c[0]==pref[q] else .35)+(0 if (c[3]<0)==(w>=3) else .12)+R.random()*.2 # do mundo 3 em diante, de preferencia virada para tras
        livres=[c for c in cand if all(abs(c[1]-u)>26 for u in usados)]; c=min(livres,key=nota); usados.append(c[1]); usa(c,q); pos[q]=c
        t,x,y,s,k=c
        if w<=2 and t=='p': # dica: duas moedas coladas na parede
            for z in (0,1):
                if L[y-1][x-s*z]=='.': L[y-1][x-s*z]='o'
        if w<=2 and t=='c':
            for z in (0,1):
                if L[y-2][x+z]=='.': L[y-2][x+z]='o'
    if w>=6:
        livres=[c for c in cand if all(abs(c[1]-u)>22 for u in usados)]
        for c in R.sample(livres,min(1 if w<8 else 2,len(livres))):
            if all(abs(c[1]-u)>22 for u in usados): usados.append(c[1]); usa(c,'o',True)
    cab='\n'.join(l for l in cab.split('\n') if not l.startswith('dica='))+f'dica={max(.05,[1,.85,.65,.5,.38,.28,.2,.12,.06][w-1])}\n'
    open(J+i+'.txt','w').write(cab+'---\n'+'\n'.join(''.join(l) for l in L)+'\n'); return i,pos,len(cand)
if __name__=='__main__':
    for w in range(1,10):
        for n in (4,7): print(*faz(w,n))

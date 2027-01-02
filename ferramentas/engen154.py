"""acha lugares para as mecânicas novas: céu livre, chão certo e nada por perto. python3 engen154.py tipo fase [n]"""
import sys,re,glob
P='/home/claude/rw/jogo/fases/'
def le(id):
    h,m=open(P+id+'.txt').read().split('\n---\n',1); H={}; I=[]
    for l in h.split('\n'):
        if '=' in l:
            k,v=l.split('=',1)
            if k=='inimigo': a=v.split(); I.append((a[0],float(a[1]),float(a[2])))
            else: H[k]=v
    M=m.rstrip('\n').split('\n'); W=max(map(len,M)); return H,I,[l.ljust(W,'.') for l in M]
LIV='. '
def em(M,x,y): return M[y][x] if 0<=y<len(M) and 0<=x<len(M[0]) else '#'
SOL='#BS=CP'
def chao(M,x,y): return em(M,x,y) in '#=S' # dá para pisar
def livre(M,x0,x1,y0,y1,ok=LIV+'o'): return all(em(M,x,y) in ok for y in range(y0,y1+1) for x in range(x0,x1+1))
def proibido(H,M):
    L=[]
    if 'arena' in H: a,b=map(int,H['arena'].split()); L.append((a-16,b+3))
    return L
def objs(H): # coisas do cabeçalho com coordenada
    o=[]
    for k in('caixas','flores','lampadas','bandeiras','surpresa'):
        if k in H:
            for z in re.split('[;]',H[k]):
                u=re.split('[:,]',z)
                try: o.append((int(float(u[0])),int(float(u[1]))))
                except Exception: pass
    return o
def quem(H,I,M):
    X=[]
    for y,l in enumerate(M):
        for x,c in enumerate(l):
            if c in 'F@GDET!123KLr': X.append((x,y))
    return X+objs(H)
def longe(Q,x,y,d=4,dy=5): return all(abs(a-x)>d or abs(b-y)>dy for a,b in Q)
def chega(M,x,y): return True
def acha(tipo,id):
    H,I,M=le(id); Q=quem(H,I,M); R=[]; A=proibido(H,M); W,Hh=len(M[0]),len(M)
    for x in range(8,W-20):
        if any(a<=x<=b for a,b in A): continue
        for y in range(6,Hh-2):
            if not chao(M,x,y+1) or em(M,x,y) not in LIV: continue # y: casa de cima do chão
            if not longe(Q,x,y,3,4): continue
            s=0
            if tipo=='dente':
                if not(chao(M,x-1,y+1) and chao(M,x+1,y+1) and livre(M,x-2,x+2,y-7,y)): continue
                # voo: 13 colunas para a frente caindo devagar
                n=0
                for d in range(1,18):
                    yy=y-5+int(d*.28); 
                    if not livre(M,x+d,x+d,yy-3,yy): break
                    n=d
                bur=sum(1 for d in range(3,15) if not any(chao(M,x+d,k) for k in range(y-1,min(Hh,y+5))) or any(em(M,x+d,k) in '^~' for k in range(y-1,min(Hh,y+5)))); s=n+bur*1.4
                if n<11: continue
            elif tipo=='ampulheta':
                if not(chao(M,x-1,y+1) and chao(M,x+1,y+1) and livre(M,x-2,x+2,y-3,y)): continue
                s=sum(3 for f,a,b in I if 3<a-x<20 and abs(b-y)<7)+sum(4 for d in range(3,18) for k in range(max(0,y-8),min(Hh,y+4)) if em(M,x+d,k) in 'MVQWRLr')
                if s<6: continue
            elif tipo=='bolona':
                n=0; yy=y
                for d in range(0,24):
                    if em(M,x+d,yy) in '/\\': yy+=(1 if em(M,x+d,yy)=='\\' else -1); n=d; continue
                    if em(M,x+d,yy+1) in '\\' : yy+=1
                    if not chao(M,x+d,yy+1) or not livre(M,x+d,x+d,yy-2,yy): break
                    n=d
                if n<11 or not livre(M,x-2,x,y-1,y): continue
                s=n+sum(5 for f,a,b in I if 2<a-x<n+2 and abs(b-y)<3)
                if s<n+5: continue
            elif tipo=='concha':
                if not(chao(M,x-1,y+1) and chao(M,x+1,y+1) and livre(M,x-3,x+3,y-11,y)): continue
                k=0
                while y-11-k>1 and livre(M,x-2,x+2,y-12-k,y-12-k): k+=1
                s=8+min(k,4)+sum(1 for d in range(-9,10) if livre(M,x+d,x+d,y-9,y-5))
            elif tipo=='roda':
                if not(all(chao(M,x+d,y+1) for d in range(-3,4)) and livre(M,x-3,x+3,y-3,y)): continue
                # ponte: 6 casas à direita ou à esquerda, sobre buraco ou alta
                best=None
                for lado in(1,-1):
                    for d in range(5,14):
                        for h in range(-4,-1):
                            xs=[x+lado*(d+k) for k in range(7)]
                            if all(livre(M,a,a,y+h-3,y+h+1) for a in xs):
                                b=sum(1 for a in xs if not any(chao(M,a,k) for k in range(y,min(Hh,y+5))) or any(em(M,a,k) in '^~' for k in range(y,min(Hh,y+4))))
                                v=b*2+(4-abs(h+3))
                                if best is None or v>best[0]: best=(v,min(xs),y+h)
                if not best: continue
                s=best[0]
            elif tipo in('notas','troca'):
                if not(chao(M,x-1,y+1) and chao(M,x+1,y+1)): continue
                if not livre(M,x-1,x+17,y-8,y-1): continue
                s=10+sum(1 for d in range(2,17) if not any(chao(M,x+d,k) for k in range(y-1,min(Hh,y+5))) or any(em(M,x+d,k) in '^~' for k in range(y-1,min(Hh,y+5))))
            elif tipo=='balanca':
                if not livre(M,x-2,x+10,y-9,y-1): continue
                if not(chao(M,x-2,y+1) and chao(M,x-1,y+1) and chao(M,x+1,y+1)): continue
                s=10+sum(1 for d in range(0,10) if not any(chao(M,x+d,k) for k in range(y-1,min(Hh,y+5))) or any(em(M,x+d,k) in '^~' for k in range(y-1,min(Hh,y+5))))
            elif tipo=='cipo': # gancho preso numa laje nova ou num teto
                if not livre(M,x-1,x+12,y-8,y-1): continue
                if y-8<2 or not(chao(M,x-1,y+1) and chao(M,x+1,y+1)): continue
                s=10+sum(1 for d in range(1,11) if not any(chao(M,x+d,k) for k in range(y-1,min(Hh,y+5))) or any(em(M,x+d,k) in '^~' for k in range(y-1,min(Hh,y+5))))
            elif tipo=='espelho':
                if not(chao(M,x-1,y+1) and chao(M,x+1,y+1) and livre(M,x-2,x+2,y-3,y)): continue
                s=1
            R.append((round(s,1),x,y))
    R.sort(reverse=True); O=[]
    for r in R:
        if all(abs(r[1]-o[1])>14 or abs(r[2]-o[2])>10 for o in O): O.append(r)
    return O
if __name__=='__main__':
    for id in sys.argv[2].split(','): print(sys.argv[1],id,acha(sys.argv[1],id)[:int(sys.argv[3]) if len(sys.argv)>3 else 7])

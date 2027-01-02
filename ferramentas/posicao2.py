"""posição dos inimigos, com critério de level design, e conserto: empurra cada caso ruim para o lugar bom mais perto do mesmo trecho. --arruma grava"""
import sys,re,glob,os,collections; sys.path.insert(0,'/home/claude/rw/tools'); from posicao import *
T={}
for s in (g1,g2):
    for m in re.finditer(r'"(\w+)": \[(\d+), (\d+), (\d+), (true|false), (true|false), "([^"]+)"',s): T[m[1]]=(int(m[2]),int(m[3]),m[5]=='true')
AG={'peixe','polvo','aguaviva','piranha','enguia','tubarao','baiacu','medusa'}
class Fa:
    def __init__(s,p):
        s.p=p; s.L,s.cab,s.M=le(p); s.M=[l for l in s.M if l]; s.H=len(s.M); s.id=os.path.basename(p)[:-4]; s.E=[]
        for i,l in enumerate(s.cab):
            if l.startswith('inimigo='): q=l[8:].split(); s.E.append([i,q[0],int(float(q[1])),int(float(q[2])),q[3:]])
        P=lambda cs:[(x,y) for y in range(s.H) for x in range(len(s.M[y])) if s.M[y][x] in cs]
        s.ini=(P('@') or [(5,0)])[0]; s.ban=P('FT'); s.porta=P('GDK'); s.can=P('Lr'); s.jat=P('!'); ar=[l for l in s.cab if l.startswith('arena=')]; s.ar=tuple(int(z) for z in ar[0][6:].split()[:2]) if ar else None
    def em(s,x,y): return s.M[y][x] if 0<=y<s.H and 0<=x<len(s.M[y]) else ('#' if y>=0 else '.')
    def duro(s,x,y): return s.em(x,y) in DURO
    def piso(s,x,y): return s.duro(x,y) or s.em(x,y) in PLAT or s.em(x,y) in '/\\'
    def voa(s,f): return f in VOA or IA.get(f,f) in VOA
    def trecho(s,x,y,n=30):
        a=x
        while x-a<n and s.piso(a-1,y+1) and not s.duro(a-1,y) and s.em(a-1,y) not in '^~!': a-=1
        b=x
        while b-x<n and s.piso(b+1,y+1) and not s.duro(b+1,y) and s.em(b+1,y) not in '^~!': b+=1
        return a,b
    def teto(s,x,y):
        k=1
        while k<8 and not s.duro(x,y-k): k+=1
        return k-1 # blocos livres acima da linha do corpo (1 = corredor de 2)
    def ruim(s,f,x,y,eu=None,leve=False):
        pr=[]; molh=s.em(x,y) in 'wc'; va=s.voa(f)
        if s.duro(x,y) or (not va and s.duro(x,y-1)): return ['dentro']
        if va:
            if s.em(x,y) in '^~': pr.append('no_perigo')
            if sum(s.duro(x+a,y+b) for a in(-1,0,1) for b in(-1,0,1))>3: pr.append('apertado')
        else:
            if not s.piso(x,y+1): pr.append('no_ar'); d=next((k for k in range(0,40) if s.piso(x,y+1+k)),None); y=y+(d or 0)
            if s.em(x,y) in '^~!': pr.append('no_perigo')
            a,b=s.trecho(x,y)
            if b-a+1<3: pr.append('sem_espaco')
            # queda logo antes: quem pula o buraco cai em cima dele
            vao=0
            while vao<6 and not any(s.piso(a-1-vao,y+1+k) for k in range(-1,4)) and not s.duro(a-1-vao,y): vao+=1
            if vao>=3 and x-a<2 and b-a>=4: pr.append('pouso')
            for dx in(-1,0,1):
                if s.em(x+dx,y+1)=='H' and s.em(x+dx,y) in '.Ho': pr.append('topo_da_escada'); break
            if any(s.em(x+dx,y) in '^' for dx in(-1,1)) : pr.append('no_espinho')
            if any(abs(x-a_)<2 and abs(y-b_)<2 for a_,b_ in s.jat): pr.append('no_jato')
            if f in T and not T[f][2] and not molh and min(s.teto(x+dx,y) for dx in(-2,0,2))<3 and b-a>=5: pr.append('corredor_baixo')
        if abs(x-s.ini[0])<8 and abs(y-s.ini[1])<5: pr.append('no_comeco')
        if any(abs(x-a)<4 and abs(y-b)<3 for a,b in s.ban): pr.append('na_bandeira')
        if any(abs(x-a)<3 and abs(y-b)<3 for a,b in s.porta): pr.append('na_porta')
        if s.ar and s.ar[0]-3<=x<=s.ar[1]+2: pr.append('na_arena')
        for e in s.E:
            if e is eu: continue
            if abs(e[2]-x)<3 and abs(e[3]-y)<3: pr.append('colado_'+e[1]); break
        perto=[e for e in s.E if e is not eu and abs(e[2]-x)<7 and abs(e[3]-y)<5]
        if len(perto)>=4: pr.append('amontoado')
        return pr
    def lugar(s,e):
        _,f,x,y,_r=e; va=s.voa(f); w=s.em(x,y) in 'wc'; B=[]
        for dx in range(-14,15):
            for dy in range(-6,7):
                a,b=x+dx,y+dy
                if not(1<a<len(s.M[0])-2 and 2<b<s.H-1) or (s.em(a,b) in 'wc')!=w or s.em(a,b) not in '.owc': continue
                if not va and not s.piso(a,b+1): continue
                if s.ruim(f,a,b,e): continue
                # mesmo trecho: nada de parede no meio
                if any(s.duro(x+(1 if dx>0 else -1)*k,min(y,b)) for k in range(1,abs(dx)+1)): pen=12
                else: pen=0
                B.append((abs(dx)+abs(dy)*2.5+pen,a,b))
        return min(B) if B else None
def main(arr):
    C=collections.Counter(); D=collections.Counter(); tot=mud=0; rest=[]
    for p in sorted(glob.glob(J+'fases/*-*.txt'),key=lambda q:[int(z) for z in os.path.basename(q)[:-4].split('-')]):
        s=Fa(p); m=0
        for e in s.E:
            tot+=1; pr=s.ruim(e[1],e[2],e[3],e)
            if not pr: continue
            for z in pr: C[re.sub('colado_.*','colado',z)]+=1
            l=s.lugar(e)
            if l:
                if '-v' in sys.argv: print(s.id,e[1],e[2],e[3],pr,'->',l[1],l[2])
                e[2],e[3]=l[1],l[2]; s.L[e[0]]='inimigo='+' '.join([e[1],str(l[1]),str(l[2])]+e[4]); m+=1
            else: rest.append((s.id,*e[1:4],pr))
        for e in s.E:
            for z in s.ruim(e[1],e[2],e[3],e): D[re.sub('colado_.*','colado',z)]+=1
        mud+=m
        if arr and m: open(p,'w').write('\n'.join(s.L))
    print('inimigos',tot,'antes',dict(C),'mexidos',mud,'depois',dict(D)); print(len(rest),'sem lugar'); [print(*r) for r in rest[:40]]
main('--arruma' in sys.argv)

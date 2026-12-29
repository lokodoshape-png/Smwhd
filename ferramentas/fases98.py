"""Gerador das fases da 0.9.8: 19 estruturas diferentes de fase e mais de 50 desafios. Distâncias saem da física medida do Ricky:
parado sobe 3 blocos, andando cruza 3,5, correndo 6,5. Cada fase tem uma estrutura, um grupo próprio de desafios, uma surpresa e três joias difíceis.
python3 fases98.py [ids|todas]   ->  jogo/fases/*.txt"""
import random,re,sys,os,json,glob,importlib.util
R0='/home/claude/rw/'; J=R0+'jogo/fases/'; VELHO=R0+'tools/fases_097/'
_s=open(R0+'tools/povoar.py').read(); _g={}; exec('\n'.join(_s.split('\n')[2:4]),_g); CH={k:v.split() for k,v in _g['CH'].items()}; AR={k:v.split() for k,v in _g['AR'].items()}
CH[10]='cbrato cbtv cbcao cbninja cbtanque cbbomba'.split(); AR[10]='cbdrone cbcaveira'.split()
LARGO=dict(bode=9,elefante=9,ourico=7,foca=6,escaravelho=7,rochedo=5,tatu=5,moderador=5,cbtanque=6,cbninja=5)
FORA={'coruja','aranha','polvo','lanterna','mimico'}
# estrutura de cada fase, escolhida para combinar com o nome dela
PLANO={1:dict(zip(range(1,15),'J M L R C A V D I K N T B P'.split())),2:dict(zip(range(1,15),'P A Q I F D L X R C M E B N'.split())),3:dict(zip(range(1,15),'D P E R C J V N G T Q S B X'.split())),
4:dict(zip(range(1,15),'A M L J T D K E N V G Q B I'.split())),5:dict(zip(range(1,15),'N R Q F S M L K I C D G B X'.split())),6:dict(zip(range(1,15),'M T E N V G K J P R D S B C'.split())),
7:dict(zip(range(1,15),'L A F M K I D S G T Q X B P'.split())),8:dict(zip(range(1,15),'J D L F X N T K R V G S B A'.split())),9:dict(zip(range(1,15),'K G Q S L I V M X C R P B D'.split())),10:dict(zip(range(1,9),'P K F V X S L Z'.split()))}
NOME_E=dict(J='jornada',M='molas e vento',L='labirinto de salas',R='rodas e plataformas móveis',C='castelo',A='submersa',V='vai e volta',D='dois caminhos',I='ilhas',K='blocos que piscam',N='pilares de precisão',T='torre',B='bônus',P='velocidade',Q='descida',F='fábrica',X='perseguição',E='caverna escura',G='pouca gravidade',S='perigo que sobe',Z='torre final')
class T:
    """tela sem tamanho fixo; y cresce para baixo; g é a linha do primeiro bloco de chão"""
    def __s(self): pass
    def __init__(s,R,w,n,esp=None,liq='calha'):
        s.c={}; s.x=0; s.g=0; s.R=R; s.w=w; s.n=n; s.d=min(1,(w-1)/8*.8+(n%14)/14*.2) if w<10 else 1.15; s.esp=esp; s.liq=liq; s.fund={}; s.in_=[]; s.gem=[]; s.seg=[]; s.surp=[]; s.band=[]; s.usou=[]; s.ped=0; s.sec2=None
        i=min(len(CH[w]),4+(n if n<=10 else 6)//2); s.el=[f for f in CH[w][:i] if f not in FORA] or CH[w]; s.ae=[f for f in AR[w][:max(1,1+n//3)] if f not in FORA] or ['corvo']; s.ult=[]
    def put(s,x,y,ch): s.c[(x,y)]=ch
    def livre(s,x,y,ch):
        if s.c.get((x,y),'.')=='.': s.c[(x,y)]=ch
    def p(s,x,y,t):
        for i,ch in enumerate(t):
            if ch!=' ': s.c[(x+i,y)]=ch
    def bl(s,x,y,w,h,ch='#'):
        for i in range(w):
            for j in range(h): s.c[(x+i,y+j)]=ch
    def piso(s,w,dg=0):
        s.g+=dg; x=s.x
        for i in range(w): s.fund[x+i]=s.g
        for i in range(w): s.bl(x+i,s.g,1,s.esp or 4)
        s.x+=w; return x
    def vao(s,w,k=None):
        x=s.x; k=k or s.liq
        if k=='calha': s.bl(x,s.g+3,w,1,'~'); s.bl(x,s.g+4,w,1 if s.esp else 2); [s.fund.__setitem__(x+i,s.g+4) for i in range(w)]
        elif k=='raso': s.bl(x,s.g+2,w,1); s.bl(x,s.g+1,w,1,'^'); [s.fund.__setitem__(x+i,s.g+2) for i in range(w)]
        s.x+=w; return x
    def rampa(s,n):
        for _ in range(abs(n)):
            if n>0: s.put(s.x,s.g-1,'/'); s.bl(s.x,s.g,1,s.esp or 4); s.fund[s.x]=s.g; s.x+=1; s.g-=1
            else: s.put(s.x,s.g,'\\'); s.bl(s.x,s.g+1,1,s.esp or 4); s.fund[s.x]=s.g+1; s.x+=1; s.g+=1
    def ini(s,x,y,k='c',lg=9):
        L=s.el if k=='c' else s.ae if k=='a' else [k]; op=[f for f in L if f not in s.ult[-2:] and LARGO.get(f,3)<=lg] or [f for f in L if LARGO.get(f,3)<=lg] or L; f=s.R.choice(op); s.ult.append(f); s.in_.append((f,x,y-(1 if k=='a' else 0)))
    def moe(s,x,y,n,passo=1):
        for i in range(0,n,passo): s.livre(x+i,y,'o')
    def arco(s,x,y,w,h=3):
        for i in range(w): t=(i+.5)/w*2-1; s.livre(x+i,round(y-h*(1-t*t)),'o')
    def joia(s,x,y,tipo): s.gem.append((x,y,tipo))
    def gap(s,a=0): return max(2,min(6,round(2.6+s.d*2.6+a+s.R.choice([0,0,.5]))))
# ------------------------------------------------------------------ desafios em linha
def campo(s):
    R=s.R; w=R.randint(11,16); x=s.piso(w); k=R.randint(0,2)
    if k==0: s.bl(x+3,s.g-2,2,2); s.bl(x+8,s.g-3,2,3); s.moe(x+8,s.g-5,2); s.ini(x+6,s.g-1,'c',3)
    elif k==1: s.p(x+3,s.g-4,'CPC'); s.moe(x+7,s.g-1,4); s.ini(x+w-3,s.g-1)
    else: s.p(x+2,s.g-3,'==='); s.p(x+6,s.g-6,'==='); s.moe(x+6,s.g-7,3); s.ini(x+5,s.g-1); s.ini(x+9,s.g-5,'a'); s.joia(x+7,s.g-7,'alto')
    if s.d>.4: s.ini(x+w-5,s.g-1,'c',4)
def colinas(s):
    R=s.R; s.piso(2)
    for k in range(R.randint(2,3)):
        h=R.randint(2,4); s.rampa(h); x=s.piso(R.randint(4,7)); s.moe(x,s.g-1,4); s.ini(x+3,s.g-1,'c',5); s.rampa(-R.randint(2,4)); s.piso(R.randint(3,5))
def ladeirao(s):
    x=s.piso(3); s.rampa(-s.R.randint(6,9)); y=s.piso(9); s.ini(y+2,s.g-1,'c',5); s.ini(y+6,s.g-1,'c',5); s.moe(y,s.g-1,8)
def subidao(s): s.piso(2); s.rampa(4); x=s.piso(4); s.ini(x+2,s.g-1,'c',4); s.rampa(4); s.piso(3); s.moe(s.x-3,s.g-1,3)
def degraus(s):
    s.piso(2)
    for k in range(s.R.randint(3,4)):
        s.vao(2); x=s.piso(4,-2-(k%2)); s.moe(x+1,s.g-1,2)
        if k%2: s.ini(x+2,s.g-1,'c',4)
def vaos(s):
    s.piso(3); h=s.g
    for k in range(s.R.randint(3,4)):
        w=s.gap(); x=s.vao(w); s.arco(x,s.g-2,w,2); x=s.piso(s.R.randint(4,6),s.R.choice([-1,0,1])); 
        if k: s.ini(x+2,s.g-1,'c',4)
def ponte(s):
    s.piso(2); n=s.R.randint(3,4)
    for k in range(n):
        x=s.vao(6); s.p(x,s.g,'====' if k%2 else '=====')
        s.ini(x+2,s.g-1,'c',4) if k%2 else s.moe(x,s.g-1,4)
    s.ini(s.x-10,s.g-4,'a'); s.piso(3)
def pontealta(s): # ponte longa com um caminho perigoso de moedas por baixo
    s.piso(3); x=s.vao(18); s.p(x+4,s.g,'='*14);  s.ini(x+5,s.g-1,'c',4); s.ini(x+12,s.g-1,'c',4); s.ini(x+9,s.g-5,'a'); [s.bl(x+a,s.g+3,2,1) for a in (1,4,8,12,15)]; s.moe(x+4,s.g+2,10,2); s.joia(x+9,s.g+2,'embaixo'); s.piso(3)
def movel(s):
    s.piso(3); n=s.R.randint(1,2)+(s.d>.5)
    for k in range(n): x=s.vao(8 if k else 9); s.put(x+4,s.g,'M'); s.moe(x+3,s.g-3,3)
    s.piso(4)
    if s.d>.3: s.ini(s.x-8,s.g-4,'a')
def elevador(s):
    s.piso(3); x=s.vao(6); s.put(x+3,s.g-2,'V'); s.moe(x+3,s.g-6,1); x=s.piso(5,-5); s.ini(x+3,s.g-1,'c',4); x=s.vao(6); s.put(x+3,s.g-1,'V'); s.joia(x+3,s.g-7,'elevador'); s.piso(4,s.R.choice([-4,-3]))
def cai(s):
    s.piso(3); n=s.R.randint(3,5); x=s.vao(4*n+1); [s.put(x+2+4*k,s.g+[0,-1,0,1,0][k],'Q') for k in range(n)]; [s.livre(x+2+4*k,s.g-3,'o') for k in range(n)]; s.piso(3)
def mola(s):
    x=s.piso(7); s.put(x+4,s.g-1,'E'); [s.livre(x+4,s.g-3-k,'o') for k in range(5)]; x=s.piso(7,-7); s.moe(x+1,s.g-1,3); s.ini(x+5,s.g-1,'c',4)
def molas(s): # de mola em mola por cima do abismo
    s.piso(4)
    for k in range(s.R.randint(3,4)): s.put(s.x-2,s.g-1,'E'); x=s.vao(4 if s.w>3 else 3+k%2); s.arco(x,s.g-5,4,3); s.piso(4,s.R.choice([-2,-1,1,0])); 
    s.joia(s.x-9,s.g-9,'mola'); s.piso(3)
def escada(s):
    h=s.R.randint(7,10); x=s.piso(6); s.ini(x+3,s.g-1,'c',4); [s.put(s.x,s.g-k,'H') for k in range(1,h+1)]; g=s.g; s.piso(1); s.g=g-h; s.moe(s.x-3,s.g+3,2); x=s.piso(6); s.ini(x+4,s.g-1,'c',4)
def poco(s): # poço de saliências para subir pulando
    x=s.piso(3); a=s.x; n=s.R.randint(3,4); s.piso(9); g=s.g; s.bl(a+9,g-n*3,1,n*3+2)
    s.bl(a-1,g-n*3-6,1,n*3+1)
    for k in range(n): s.p(a+(1 if k%2 else 5),g-3*(k+1)+0,'===' if k<n-1 else '===='); s.livre(a+(2 if k%2 else 6),g-3*(k+1)-1,'o')
    s.ini(a+4,g-n*3+2,'a'); s.g=g-n*3; s.piso(5)
def queda(s): # descida com saliências
    x=s.piso(3); h=s.R.randint(7,11); g=s.g; s.g+=h; x=s.piso(10); s.bl(x+4,g+h-4,3,1); s.bl(x+8,g+h-7,2,1) if h>8 else None; s.moe(x+1,g+2,1); [s.livre(x+1,g+k,'o') for k in range(2,h-1,2)]; s.ini(x+7,s.g-1,'c',4)
def dupla(s): # por baixo, espinhos; por cima, plataformas com moedas
    x=s.piso(20); s.p(x+2,s.g-3,'=='); 
    for k in range(3): s.p(x+5+5*k,s.g-5-(k%2),'==='); s.moe(x+5+5*k,s.g-6-(k%2),3)
    for k in range(3): s.p(x+5+5*k,s.g-1,'^^' if s.d<.5 else '^^^')
    s.ini(x+16,s.g-1,'c',3); s.ini(x+11,s.g-8,'a'); s.joia(x+11,s.g-9,'alto')
def jatos(s):
    n=s.R.randint(3,4); x=s.piso(5*n+3)
    for k in range(n): s.put(x+4+5*k,s.g-1,'!'); s.livre(x+4+5*k,s.g-4,'o')
    if s.d>.5: s.ini(x+7,s.g-4,'a')
    s.joia(x+4+5*(n-1),s.g-5,'jato')
def esteiras(s):
    x=s.piso(6); s.p(x+1,s.g,'>>>>>'); x=s.vao(4); s.arco(x,s.g-2,4,2); x=s.piso(9); s.p(x,s.g,'<<<<<<<<'); s.p(x+4,s.g-1,'^'); s.ini(x+7,s.g-1,'c',3); x=s.vao(4); x=s.piso(7); s.p(x,s.g,'>>>>'); s.put(x+6,s.g-1,'^') if s.d>.6 else None; s.piso(2)
def canhao(s):
    n=s.R.randint(2,3); x=s.piso(7*n+4)
    for k in range(n): s.bl(x+3+7*k,s.g-2,1,2); s.moe(x+5+7*k,s.g-1,3)
    s.put(s.x-1,s.g-2,'L'); s.put(s.x-1,s.g-1,'#'); s.ini(x+7,s.g-1,'c',3); 
def bateria(s): # canhões dos dois lados numa escadinha
    x=s.piso(4)
    for k in range(3): x=s.piso(5,-2); s.moe(x+1,s.g-1,3)
    s.put(s.x-1,s.g-2,'L'); s.put(s.x-1,s.g-1,'#'); s.p(s.x-3,s.g-3,'=='); s.piso(4)
def pisca(s):
    s.piso(3); n=s.R.randint(3,4)+(s.d>.8); y=s.g; x=s.vao(4*n+1)
    for k in range(n): yy=y-[0,1,2,1,0][k%5]; s.p(x+1+4*k,yy,('aaa' if k%2==0 else 'eee')); s.livre(x+2+4*k,yy-2,'o')
    s.joia(x+2+4*(n//2),y-6,'pisca'); s.piso(4)
def pisca_sobe(s):
    s.piso(3); y=s.g; x=s.vao(9)
    for k in range(3): s.p(x+[2,6,3][k],y-2-3*k,'aaa' if k%2==0 else 'eee')
    s.livre(x+2,y-10,'o'); s.g=y-9; s.piso(5); s.ini(s.x-2,s.g-1,'c',4)
def pisca_muro(s):
    x=s.piso(18)
    for k in range(3): [s.put(x+4+5*k,s.g-1-j,'a' if k%2 else 'e') for j in range(5)]; s.moe(x+5+5*k,s.g-1,3)
    s.bl(x+3,s.g-9,13,3); s.ini(x+7,s.g-1,'c',4)
def roda(s):
    s.piso(3); n=1+(s.d>.25)+(s.d>.75); [ (lambda x: (s.put(x+4,s.g-1,'W'),s.livre(x+4,s.g-6,'o')))(s.vao(9 if k==0 else 8)) for k in range(n)]; s.joia(s.x-5,s.g-8,'roda'); s.piso(4)
def roda_sobe(s): s.piso(3); y=s.g; x=s.vao(8); s.put(x+4,y-3,'W'); s.g=y-7; x=s.piso(5); s.moe(x,s.g-1,3); s.ini(x+3,s.g-1,'c',4)
def piscina(s):
    x=s.piso(3); w=s.R.randint(12,16); g=s.g; x=s.x; s.bl(x,g+6,w,2); s.bl(x,g+1,w,5,'w'); [s.fund.__setitem__(x+i,g+6) for i in range(w)]; m=x+w//2; s.bl(m,g-6,2,9); s.moe(m-2,g+4,6); s.in_.append(('peixe',x+3,g+4)); s.joia(x+w-3,g+5,'fundo'); s.x+=w; s.piso(4)
def pilares(s):
    s.piso(3); y=s.g
    for k in range(s.R.randint(4,6)): s.vao(max(2,s.gap()-1)); x=s.piso(1 if s.d>.55 and k%2 else 2,s.R.choice([-2,-1,1,0]) if s.g>y-6 else 1); s.livre(x,s.g-2,'o')
    s.ini(s.x-6,s.g-4,'a'); s.vao(3); s.piso(3)
def espinhos(s):
    n=s.R.randint(3,4); x=s.piso(6*n+3)
    for k in range(n): q=2 if s.d<.4 else 3; s.p(x+3+6*k,s.g-1,'^'*q); s.arco(x+3+6*k,s.g-2,q,2)
    s.ini(x+7,s.g-1,'c',3) 
def vento(s):
    x=s.piso(4); g=s.g; h=s.R.randint(8,11); a=s.piso(3); s.bl(a,g-h,3,h,'u'); [s.livre(a-1,g-k,'o') for k in range(4,h,2)]; s.g=g-h+1; x=s.piso(6); s.ini(x+4,s.g-1,'c',4); s.joia(a+1,g-h-4,'vento')
def vento_vao(s): # colunas de vento sobre o abismo
    s.piso(3); n=2+(s.d>.6); x=s.vao(6*n); [s.bl(x+2+6*k,s.g-7,3,10,'u') for k in range(n)]; [s.arco(x+6*k,s.g-8,6,2) for k in range(n)]; s.piso(4)
def tijolos(s):
    x=s.piso(14); s.bl(x+4,s.g-4,6,1,'B'); s.p(x+6,s.g-4,'P'); s.bl(x+4,s.g-7,6,1,'B'); s.moe(x+4,s.g-5,6); s.moe(x+4,s.g-8,6); s.p(x+2,s.g-2,'=='); s.ini(x+7,s.g-1,'c',5); s.joia(x+7,s.g-9,'alto')
def muralha(s):
    s.piso(2); s.piso(3,-2); s.piso(3,-2); x=s.piso(14,-1)
    for k in range(5): s.put(x+1+3*k,s.g-1,'#')
    s.ini(x+5,s.g-1,'c',2); s.ini(x+8,s.g-5,'a'); s.moe(x+2,s.g-1,11,3); s.piso(3,3); s.piso(3,2)
def casa(s): # sobrado: dá para passar por dentro ou pelo telhado
    x=s.piso(18); g=s.g; s.bl(x+3,g-9,13,1); s.bl(x+3,g-8,1,5); s.bl(x+15,g-8,1,5); s.bl(x+4,g-5,8,1); s.bl(x+13,g-5,2,1); s.p(x+12,g-5,'H'); [s.put(x+12,g-k,'H') for k in range(1,5)]; s.moe(x+5,g-6,5); s.ini(x+8,g-1,'c',4); s.ini(x+7,g-6,'c',4); s.joia(x+4,g-6,'sobrado')
def piramide(s):
    h=s.R.randint(5,7)
    for k in range(h): x=s.piso(2,-1)
    x=s.piso(4); s.p(x+1,s.g-4,'CP'); s.ini(x+2,s.g-1,'c',4); s.moe(x,s.g-1,1)
    for k in range(h): x=s.piso(2,1); s.livre(x,s.g-1,'o') if k%2 else None
def combate(s):
    x=s.piso(18); s.p(x+4,s.g-3,'===='); s.p(x+10,s.g-3,'===='); s.p(x+7,s.g-6,'===='); s.p(x+8,s.g-7,'oo'); s.ini(x+5,s.g-1,'c',5); s.ini(x+11,s.g-1,'c',5); s.ini(x+11,s.g-4,'c',4); s.ini(x+8,s.g-9,'a'); s.ini(x+15,s.g-1,'c',5) if s.d>.35 else None; s.moe(x+4,s.g-4,4)
def ilhotas(s):
    s.piso(3); e=s.esp; y=s.g; s.esp=2; l=s.liq; s.liq='nada'
    for k in range(s.R.randint(4,5)): w=s.gap(); x=s.vao(w); s.arco(x,s.g-2,w,2); x=s.piso(s.R.randint(3,5),s.R.choice([-2,-1,1,2]) if y-6<s.g<y+3 else (1 if s.g<=y-6 else -1)); s.ini(x+1,s.g-1,'c',3) if k%2 else None
    s.vao(3); s.esp=e; s.liq=l; s.piso(3)
def ilhas_dif(s): # ilhas em dois andares: em cima as moedas, embaixo a segurança
    s.piso(3); x=s.vao(22,'nada'); g=s.g
    for k in range(4): s.p(x+1+5*k,g+[0,1,0,1][k],'###')
    for k in range(3): s.p(x+3+6*k,g-4-(k%2),'==='); s.moe(x+3+6*k,g-5-(k%2),3)
    s.ini(x+7,g,'c',3); s.ini(x+15,g-8,'a'); s.joia(x+16,g-9,'alto'); s.piso(3)
def teto_baixo(s):
    s.piso(3); g=s.g; a=s.x
    for k in range(3): x=s.vao(3); s.piso(4)
    s.bl(a-1,g-9,s.x-a+1,5); s.ini(a+5,g-1,'c',3); s.ini(a+12,g-1,'c',3); s.moe(a+3,g-1,4); s.piso(2)
def duplo_piso(s): # corredor de cima com buracos que levam ao de baixo
    x=s.piso(3); g=s.g; s.g+=6; x=s.piso(20); s.p(x,g,'####..#####..#####'); [s.put(x+18,g+k,'H') for k in range(0,6)]; s.moe(x+7,g-1,4); s.ini(x+8,g-1,'c',4); s.ini(x+9,g+5,'c',5); s.moe(x+3,g+5,10,2); s.p(x+19,g,'#'); s.joia(x+1,g+5,'embaixo'); [s.bl(x+20,g,1,6)]; s.g=g; s.x=x+20; s.piso(4)
def balsa(s): # plataforma que cruza com inimigos voando
    s.piso(3); x=s.vao(17); s.put(x+4,s.g,'M'); s.put(x+12,s.g-1,'M'); s.p(x+8,s.g-4,'=='); s.ini(x+8,s.g-6,'a'); s.ini(x+13,s.g-6,'a') if s.d>.5 else None; s.moe(x+8,s.g-5,2); s.piso(4)
def serra(s): # sobe e desce em dentes, com espinho no fundo
    s.piso(2)
    for k in range(3): s.piso(2,-2); s.piso(2,-1); x=s.piso(4,3); s.p(x+1,s.g-1,'^^'); s.arco(x,s.g-3,4,1)
    s.piso(3)
def vagoes(s): # vagões parados: pula de teto em teto
    x=s.piso(3); n=s.R.randint(3,4)
    for k in range(n): x=s.piso(9); h=2+k%2; s.bl(x+1,s.g-h,6,h); s.ini(x+4,s.g-h-1,'c',5) if k%2 else s.moe(x+2,s.g-h-1,4); s.p(x+7,s.g-1,'^^')
    s.piso(3)
def escadinha_canhao(s):
    x=s.piso(3); g=s.g; x=s.piso(8); s.bl(x+7,g-9,1,9); [s.p(x+(1 if k%2 else 4),g-3-3*k,'==') for k in range(2)]; s.put(x+7,g-2,'L'); s.put(x+7,g-5,'L'); s.p(x+5,g-8,'=='); s.g=g-9; s.livre(x+2,g-7,'o'); s.piso(4)
def corredor_moedas(s): x=s.piso(12); s.bl(x+1,s.g-8,10,2); s.moe(x+1,s.g-1,10); s.moe(x+1,s.g-3,10); s.ini(x+9,s.g-1,'c',5)
def mola_teto(s):
    x=s.piso(12); s.put(x+3,s.g-1,'E'); s.bl(x+5,s.g-8,6,1); s.moe(x+5,s.g-9,6); s.p(x+7,s.g-9,'P') if s.R.random()<.4 else None; s.ini(x+8,s.g-1,'c',5); s.ini(x+9,s.g-9,'c',4); s.joia(x+10,s.g-9,'mola'); s.moe(x+3,s.g-6,1)
def gangorra(s): # elevadores em sequência
    s.piso(3); x=s.vao(16); [s.put(x+3+5*k,s.g-[0,1,0][k],'V') for k in range(3)]; [s.livre(x+3+5*k,s.g-4,'o') for k in range(3)]; s.piso(3)
def salto_fe(s): # corrida longa e um salto grande
    x=s.piso(12); s.moe(x+3,s.g-1,8); w=min(8,6+(s.d>.45)); x=s.vao(w); s.arco(x,s.g-3,w,2); s.piso(5,1)
def espinho_ponte(s):
    s.piso(3); x=s.vao(15); s.p(x,s.g,'===#===#===#==='); [s.put(x+3+4*k,s.g-1,'^') for k in range(3)]; s.arco(x+3,s.g-3,1,0); s.ini(x+9,s.g-4,'a'); s.piso(3)
def chuva_blocos(s): x=s.piso(13); [s.p(x+2+3*k,s.g-4-(k%2)*2,'CC' if k!=1 else 'CP') for k in range(4)]; s.p(x+1,s.g-2,'='); s.ini(x+7,s.g-1); s.ini(x+11,s.g-1,'c',4)
def descanso(s):
    x=s.piso(s.R.randint(8,10)); s.surp.append((x+4,s.g-1)); return x
POOL=dict(
 J=[campo,colinas,degraus,vaos,casa,tijolos,ponte,queda,mola,serra,escada,chuva_blocos,combate,vagoes,subidao],
 P=[ladeirao,salto_fe,subidao,vaos,colinas,esteiras,vagoes,corredor_moedas,espinhos,salto_fe,ponte,serra],
 M=[mola,molas,mola_teto,vento,vento_vao,queda,molas,campo,ilhas_dif,queda,pilares],
 I=[ilhotas,ilhas_dif,ponte,cai,movel,pontealta,espinho_ponte,ilhotas,balsa,molas,pisca,vento_vao,elevador],
 R=[roda,movel,roda_sobe,elevador,cai,gangorra,balsa,queda,roda,movel],
 K=[pisca,pisca_sobe,pisca_muro,campo,pisca,queda,casa,combate,pisca_sobe,espinhos,teto_baixo],
 F=[esteiras,canhao,jatos,bateria,escadinha_canhao,elevador,espinhos,queda,esteiras,vagoes,canhao],
 N=[pilares,degraus,serra,cai,pilares,espinho_ponte,vaos,ilhotas,queda,gangorra,roda,vento_vao,mola,escada],
 C=[muralha,duplo_piso,poco,combate,queda,jatos,canhao,casa,escada,espinhos,piramide,teto_baixo,elevador,escadinha_canhao,pisca_muro,bateria,mola],
 E=[teto_baixo,duplo_piso,queda,poco,espinhos,vaos,piscina,escada,movel,combate,serra],
 G=[ilhotas,pilares,molas,ilhas_dif,degraus,queda,cai,vaos,pisca,vento_vao,roda,pontealta,elevador],
 A=[campo,queda,degraus],
 X=[vaos,espinhos,vagoes,degraus,ponte,colinas,salto_fe,serra,campo,tijolos,corredor_moedas])
DIFI={f.__name__:v for v,l in ((1,(campo,corredor_moedas,queda,mola,tijolos,chuva_blocos,colinas,ladeirao,subidao)),(2,(degraus,casa,escada,espinhos,vaos,ponte,vagoes,dupla,duplo_piso,piramide,mola_teto,vento,muralha,poco)),(3,(serra,movel,elevador,jatos,esteiras,teto_baixo,ilhas_dif,pisca,roda_sobe,combate,molas,vento_vao,pontealta,piscina)),(4,(canhao,cai,pilares,roda,pisca_sobe,gangorra,ilhotas,balsa,espinho_ponte,salto_fe,pisca_muro,bateria,escadinha_canhao))) for f in l}
# ------------------------------------------------------------------ salas secretas e cofres de poder
def sala(s,oque,k):
    """k 0: porão com chão rachado; 1: parede falsa num degrau alto; 2: bloco suspenso oco; oque K ou D"""
    if k==0:
        x=s.piso(14); g=s.g; e=s.esp; s.bl(x+1,g+1,12,6); [s.fund.__setitem__(x+i,g+6) for i in range(14)]; s.p(x+3,g,'hh'); s.bl(x+3,g+1,9,4,'.'); s.bl(x+5,g+1,7,2); [s.put(x+3,g+j,'H') for j in range(1,5)]; s.put(x+11,g+4,oque); s.moe(x+7,g+4,3); [s.put(x+q,g+j,'#') for q in(2,12) for j in range(1,5)]; s.livre(x+3,g-2,'o'); s.livre(x+4,g-2,'o')
    elif k==1:
        x=s.piso(6); g=s.g; s.p(x+3,g-3,'=='); x=s.piso(11,-6); s.bl(x,g-6,11,7); s.bl(x+1,g-2,8,2,'.'); s.bl(x,g-2,1,2,'f'); s.put(x+8,g-1,oque); s.moe(x+3,g-1,3); s.moe(x+3,s.g-1,4)
    else:
        x=s.piso(17); g=s.g; s.p(x+1,g-3,'=='); s.bl(x+5,g-8,10,5); s.bl(x+6,g-6,8,2,'.'); s.bl(x+5,g-6,1,2,'f'); s.put(x+13,g-5,oque); s.moe(x+8,g-5,3); s.p(x+3,g-4,'='); s.put(x+4,g-4,'='); s.ini(x+10,g-1,'c',5); s.moe(x+7,g-9,4)
def cofre(s):
    """pedestal com um poder e um cofre que só ele abre, com uma joia dentro"""
    w=s.w; x=s.piso(17); g=s.g; L={1:'x',2:'R',3:'g',4:'Y',5:'R',7:'J',8:'Y',9:'Z',10:'Y'}.get(w); s.put(x+2,g-1,'T'); s.ped=1
    if L is None: s.p(x+9,g-8,'====='); s.gem.insert(0,(x+11,g-9,'poder')); s.moe(x+9,g-9,2); s.ini(x+12,g-1); return
    h=5 if L=='Z' else 3; s.bl(x+7,g-h-1,8,h+1); s.bl(x+8,g-h+(0),6,h,'.'); s.bl(x+7,g-h,1,h,L); s.gem.insert(0,(x+12,g-1,'poder')); s.p(x+5,g-3,'=='); s.moe(x+8,g-h-2,5); s.put(x+4,g-1,'y') if L=='Y' and False else None
# ------------------------------------------------------------------ estruturas
def linha(s,ltr,n,fim=True,semr=None,teto=False,sec=(),cof=False,bands=2):
    """encadeia desafios sem repetir: ensina, desenvolve, respira, aperta, clímax"""
    R=s.R; pool=list(dict.fromkeys(POOL[ltr])); R.shuffle(pool); esc=[]
    if s.sec2 and n>3: # dois grupos: o da estrutura e um segundo, diferente em cada mundo
        p2=[f for f in dict.fromkeys(POOL[s.sec2]) if f not in pool]; R.shuffle(p2); k=max(2,round(n*.42)); a_=pool[:n-k]; b_=p2[:k]; esc=[]
        while a_ or b_:
            if a_: esc.append(a_.pop(0))
            if b_: esc.append(b_.pop(0))
    while len(esc)<n:
        for f in pool:
            if len(esc)<n and (not esc or esc[-1] is not f) and esc.count(f)<(1 if len(pool)>=n else 2): esc.append(f)
    esc.sort(key=lambda f:DIFI.get(f.__name__,2.5)+R.random()*1.3) # ensina, desenvolve, aperta; o penúltimo é um respiro antes do clímax
    if len(esc)>5: esc.insert(-1,esc.pop(1))
    ord_=['calmo','joga','joga','clim']; marc={max(1,round(n*(k+1)/(bands+1))):k for k in range(bands)}; ss={}; sl=list(sec)
    for i,(o,q) in enumerate(sl): ss[max(1,round(n*(i*2+1.2)/(len(sl)*2+.6)))]=(o,q)
    for i,f in enumerate(esc):
        if i in marc: x=descanso(s); s.put(x+2,s.g-1,'F'); s.band.append((x+2,s.g-1))
        if i in ss: sala(s,*ss[i])
        if cof and i==n//2: cofre(s)
        f(s); s.usou.append(f.__name__)
def _espelha(c,x0,x1):
    M={'/':'\\','\\':'/','>':'<','<':'>','L':'r','r':'L'}; return {(x0+x1-x,y):M.get(ch,ch) for (x,y),ch in c.items()}
def serpentina(s,ltr,andares,larg,sobe,secs):
    """vai e volta: cada andar corre para um lado; escadas (subindo) ou quedas (descendo) ligam os andares"""
    H=14; pools='J K F N R M P'.split(); s.R.shuffle(pools); tot=None; ANT=None
    for a in range(andares):
        t=T(s.R,s.w,s.n,esp=3,liq='calha'); t.ult=s.ult; t.piso(6)
        OKS=(campo,vaos,cai,movel,pisca,esteiras,jatos,espinhos,espinho_ponte,vento_vao,roda,canhao,corredor_moedas,tijolos,balsa,ponte,vagoes,pilares,casa,pisca_muro,mola_teto,dupla,gangorra,serra,teto_baixo,pontealta,chuva_blocos,combate)
        ps=[f for f in OKS if f.__name__ not in s.usou]; s.R.shuffle(ps); k=0
        while t.x<larg-14:
            if k<len(ps): f=ps[k]
            else: f=s.R.choice([campo,vaos,espinhos,movel,corredor_moedas])
            y=t.g; f(t); s.usou.append(f.__name__); k+=1
            if k==2: xx=descanso(t); 
            if t.g!=0: d=-t.g; (t.piso(3,max(-3,min(3,d))) if d else None); (t.piso(2,-t.g) if abs(t.g)<=3 and t.g else None)
        t.piso(max(4,larg-t.x)); L=t.x
        if a==0: tot=L
        # iguala o comprimento
        if L<tot: t.piso(tot-L)
        elif L>tot: tot=L
        s.__dict__.setdefault('and_',[]).append(t)
    tot=max(t.x for t in s.and_)
    liga=[]
    for a,t in enumerate(s.and_):
        if t.x<tot: t.piso(tot-t.x)
        oy=-(H*a) if sobe else H*a; c=t.c; inv=a%2==1; m=lambda x:(tot-1-x) if inv else x
        if inv: c=_espelha(c,0,tot-1)
        for (x,y),ch in c.items(): s.c[(x,y+oy)]=ch
        s.in_+=[(f,m(x),y+oy) for f,x,y in t.in_]; s.gem+=[(m(x),y+oy,k) for x,y,k in t.gem]; s.surp+=[(m(x),y+oy) for x,y in t.surp]
        if t.surp and a: x,y=t.surp[0]; s.put(m(x-2),y+oy,'F'); s.band.append((m(x-2),y+oy))
        fimx=tot-3 if not inv else 2 # lado da ligação com o andar seguinte
        liga.append((fimx,oy,a))
    for fimx,oy,a in liga:
        if a<andares-1:
            if sobe:
                for y in range(oy-H,oy): s.c[(fimx,y)]='H'
                for y in range(oy-H+1,oy-1): 
                    for dx in (-1,1): s.c.pop((fimx+dx,y),None) if s.c.get((fimx+dx,y)) in ('o',) else None
            else:
                for q in range(3):
                    for y in range(oy,oy+5): s.c.pop((fimx-1+q,y),None)
    # paredes laterais
    ys=[y for _,y in s.c]; y0,y1=min(ys)-2,max(ys)+3
    for y in range(y0,y1+1): 
        for k in range(1,4): s.c[(-k,y)]='#'; s.c[(tot-1+k,y)]='#'
    # esconderijos nas paredes laterais, do lado oposto ao da ligação entre andares
    for i,(o,_) in enumerate(secs):
        an=[1,andares-1][i] if andares>2 else i; oy=-(H*an) if sobe else H*an; sd=1 if an%2==0 else -1 # começo do andar
        sd=-1 if an%2==0 else 1; base=-1 if sd<0 else tot
        for k in range(11):
            for y in range(oy-5,oy+3): s.c[(base+sd*k,y)]='#'
        for k in range(9):
            for y in (oy-2,oy-1): s.c[(base+sd*k,y)]='f' if k==0 else '.'
        s.c[(base+sd*8,oy-1)]=o; [s.c.__setitem__((base+sd*k,oy-1),'o') for k in(3,4,5)]
    s.x=tot; fim=andares-1; oy=-(H*fim) if sobe else H*fim; gx=tot-5 if fim%2==0 else 4
    s.fim=(gx,oy-1); s.ini_=(3,-1); s.lado_fim=1 if fim%2==0 else -1
def torre(s,nand,secs,cof,dentro=22):
    """sobe por dentro de uma torre; cada andar pede uma coisa diferente. Chão inteiro a cada andar: quem cai não perde tudo."""
    R=s.R; W=dentro; y=0; s.bl(-4,0,W+8,4); lado=0; tipos='zigue ponte escada mola moveis pisca vento roda canhao jatos quebra ilhas'.split()
    if s.d<.35: tipos=[t for t in tipos if t not in('canhao','roda')]
    R.shuffle(tipos); tipos=(tipos*3)[:nand]; topo=[]
    for a,t in enumerate(tipos):
        s.usou.append('torre_'+t); abre=None; e=lambda x,w=4:s.p(x,yy,'='*w)
        if t=='zigue':
            h=10; ls=[(1 if (k+lado)%2 else W-7) for k in range(2)]; s.bl(ls[0],y-3,6,1); s.p(W//2-2,y-5,'===='); s.bl(ls[1],y-7,6,1); s.ini(ls[1]+2,y-8,'c',4); s.moe(W//2-1,y-6,2); abre=ls[1]+(6 if ls[1]<W/2 else -3); s.ini(ls[0]+2,y-4,'c',4) if s.d>.4 else None
        elif t=='ponte': h=6; s.p(2,y-3,'==='); s.p(W-5,y-3,'==='); abre=W//2-2; s.p(W//2-2,y-4,'===='); s.ini(6,y-1,'c',4); s.ini(W-7,y-1,'c',4); s.moe(W//2-2,y-5,4)
        elif t=='escada': h=8; abre=W-5 if lado else 3; [s.put(abre+1,y-k,'H') for k in range(1,h+1)]; s.ini(W//2,y-1); s.ini(W//2,y-5,'a'); s.bl(W//2-3,y-4,6,1); s.moe(W//2-3,y-5,6); s.p(W//2-5,y-2,'==')
        elif t=='mola': h=9; abre=W//2-2; s.put(W//2,y-1,'E'); s.ini(5,y-1,'c',5); s.ini(W-6,y-1,'c',5); [s.livre(W//2,y-3-k,'o') for k in range(4)]; s.p(1,y-6,'===='); s.p(5,y-3,'=='); s.joia(2,y-7,'mola')
        elif t=='moveis': h=9; s.put(5,y-2,'M'); s.put(W-6,y-4,'M'); s.put(9,y-6,'M'); abre=10; s.moe(W//2-1,y-6,2); s.p(W//2-1,y-1,'^^^'); 
        elif t=='pisca': h=12; s.p(3,y-3,'aaaa'); s.p(9,y-5,'eeee'); s.p(15,y-7,'aaaa'); s.p(10,y-9,'eeee'); abre=11; s.moe(16,y-8,2); s.ini(12,y-1,'c',5)
        elif t=='vento': h=10; abre=W//2-1; s.bl(W//2-1,y-h-1,3,h+1,'u'); s.ini(4,y-1,'c',4); s.p(2,y-5,'==='); s.moe(2,y-6,3); s.ini(W-5,y-6,'a'); s.joia(W-3,y-7,'vento'); s.p(W-5,y-6,'==='); s.p(W-8,y-3,'==')
        elif t=='roda': h=11; s.put(W//2,y-4,'W'); abre=W//2-3; s.moe(2,y-1,3); s.ini(W-5,y-1,'c',4); s.p(W//2-5,y-7,'==')
        elif t=='canhao': h=10; s.bl(3,y-3,5,1); s.bl(10,y-5,4,1); s.bl(15,y-7,5,1); s.put(-1,y-4,'r'); s.put(W,y-6,'L'); abre=12; s.p(11,y-1,'^^'); s.moe(10,y-6,4)
        elif t=='jatos': h=8; [s.put(4+5*k,y-1,'!') for k in range(4)]; abre=W-5 if lado else 2; s.p(abre-1 if lado else 3,y-3,'==='); s.p(abre-3 if lado else 6,y-5,'==='); s.moe(6,y-4,4)
        elif t=='quebra': h=7; abre=W//2-3; s.p(5,y-3,'BBB'); s.p(W-8,y-3,'BPB'); s.p(W//2-2,y-4,'===='); s.ini(8,y-1); s.ini(W-6,y-1,'c',4)
        else: h=10; s.p(2,y-3,'##'); s.p(7,y-4,'##'); s.p(12,y-5,'##'); s.p(17,y-7,'##'); s.p(12,y-8,'=='); abre=11; s.ini(9,y-8,'a'); s.joia(18,y-8,'ilha'); s.p(8,y-1,'^^^^') if a and tipos[a-1]!='vento' else None
        ny=y-h
        for x in range(W):
            if t in('escada','vento'):
                if s.c.get((x,ny)) in('H','u'): continue
                s.put(x,ny,'#')
            else: s.put(x,ny,'=' if abre<=x<abre+4 else '#')
        for x in range(W):
            if s.c.get((x,ny))=='#': s.put(x,ny,'#')
        # paredes
        for yy in range(ny,y+1):
            for k in range(1,5):
                for xx in(-k,W-1+k):
                    if s.c.get((xx,yy)) not in('r','L'): s.put(xx,yy,'#')
        topo.append(ny); y=ny; lado^=1
        if a in secs: # esconderijo na parede da torre
            o,sd=secs[a]; x0=-1 if sd<0 else W; 
            for k in range(1,11):
                for yy in range(y-4,y+1): s.put(-k if sd<0 else W-1+k,yy,'#')
            for k in range(1,9):
                for yy in(y-2,y-1): s.put(-k if sd<0 else W-1+k,yy,'f' if k==1 else '.')
            s.put(-8 if sd<0 else W+7,y-1,o); [s.put(-k if sd<0 else W-1+k,y-1,'o') for k in(3,4,5)]; s.nicho=s.__dict__.get('nicho',[])+[(y,sd)]
        if a in(nand//3,2*nand//3): fx=2 if abre>W//2 else W-3; s.put(fx,y-1,'F'); s.band.append((fx,y-1))
        elif a==nand//2: s.surp.append((W//2,y-1))
    # refaz os esconderijos que a parede do andar seguinte cobriu
    for (yy,sd) in s.__dict__.get('nicho',[]):
        for k in range(1,9):
            for q in(yy-2,yy-1):
                c=(-k if sd<0 else W-1+k,q)
                if s.c.get(c)=='#': s.put(c[0],c[1],'f' if k==1 else ('.' if s.c.get(c)!='o' else 'o'))
    s.ini_=(3 if s.c.get((3,-1),'.')=='.' else 1,-1); s.x=W; s.g=y; s.topo=y
def descida(s,nand,secs):
    """poço que desce: buracos trocam de lado, com espinhos esperando quem não olha"""
    R=s.R; W=24; y=0; s.bl(0,0,W,1); tipos='degrau espinho moveis canhao vento lagoa ilhas corredor jatos roda pisca'.split(); R.shuffle(tipos)
    if s.d<.35: tipos=[t for t in tipos if t not in('canhao','roda')]
    tipos=(tipos*3)[:nand]; lado=1; s.ini_=(3,-1); y0=0
    for a,t in enumerate(tipos):
        s.usou.append('descida_'+t); bx=W-6 if lado else 2 # buraco no chão atual
        for q in range(4): s.put(bx+q,y,'.')
        h={'degrau':10,'espinho':13,'moveis':12,'canhao':10,'vento':14,'lagoa':11,'ilhas':13,'corredor':8,'jatos':9,'roda':12,'pisca':11}[t]; ny=y+h; s.bl(0,ny,W,1); m=W//2; ab=bx+1
        if t=='degrau': s.bl(ab-3 if lado else ab-1,y+4,5,1); s.bl(m-3,y+7,6,1); s.ini(m,y+6,'c',5); s.ini(m-6,ny-1); s.moe(m-2,y+6,4)
        elif t=='espinho': s.bl(bx-1,y+7,6,1); s.p(bx if lado else bx+2,y+6,'^^^'); s.p(m-4,ny-1,'^^^^^'); s.moe(m-2,y+8,3); s.ini(m,y+6,'a')
        elif t=='moveis': s.put(m+4 if lado else m-5,y+5,'M'); s.put(m-4 if lado else m+4,y+8,'M'); s.p(m-5,ny-1,'^^^^^^^^^'); s.joia(m,y+5,'movel')
        elif t=='canhao': s.bl(bx-1,y+4,6,1); s.put(-1 if lado else W,y+3,'r' if lado else 'L'); s.put(-1 if lado else W,ny-2,'r' if lado else 'L'); s.bl(m-1,ny-2,2,2); s.ini(m+4,ny-1,'c',4); s.moe(m-3,ny-4,6)
        elif t=='vento': s.bl(m-2,ny-7,4,7,'u'); s.moe(m-2,ny-9,4); s.joia(m,ny-9,'vento'); s.ini(4 if lado else W-5,ny-1,'c',4); s.bl(bx-1,y+5,6,1)
        elif t=='lagoa': s.bl(0,ny,W,5); s.bl(3,ny,W-6,4,'w'); s.in_.append(('peixe',m,ny+3)); s.moe(m-3,ny+3,6); s.joia(5 if lado else W-6,ny+3,'fundo'); s.surp.append((m,ny-1)) if False else None
        elif t=='ilhas': [s.bl(x,y+q,3,1) for x,q in((bx,4),(m-1,6),(m-8 if lado else m+6,8))]; s.p(m-3,ny-1,'^^^^^^'); s.ini(m,y+3,'a'); s.moe(m-1,y+5,3)
        elif t=='corredor': s.moe(4,ny-1,W-8,2); s.ini(m-4,ny-1,'c',5); s.ini(m+4,ny-1,'c',5); s.bl(m-1,ny-3,2,3)
        elif t=='jatos': [s.put(m-6+4*k,ny-1,'!') for k in range(4)]; s.moe(m-5,ny-4,10,2)
        elif t=='roda': s.put(m,y+6,'W'); s.p(m-5,ny-1,'^^^^^^^^^^'); s.livre(m,y+3,'o')
        else: s.p(m+2,y+5,'aaaa'); s.p(m-5,y+7,'eeee'); s.p(m-4,ny-1,'^^^^^^^^'); s.moe(m-4,y+6,3)
        for yy in range(y,ny+6 if t=='lagoa' else ny+1):
            for k in range(1,5):
                for xx in(-k,W-1+k):
                    if s.c.get((xx,yy)) not in('r','L'): s.put(xx,yy,'#')
        if t=='lagoa': ny2=ny # sai pela borda; o buraco seguinte fica na margem
        if a in secs:
            o,sd=secs[a]; q=-1 if lado else 1 # lado oposto ao próximo buraco
            for k in range(1,11):
                for yy in range(ny-4,ny+1): s.put(-k if q>0 else W-1+k,yy,'#')
            s.__dict__.setdefault('nicho',[]).append((ny,q,o))
        if a in(nand//3,2*nand//3): fx=m+7 if not lado else m-8; s.put(fx,ny-1,'F'); s.band.append((fx,ny-1))
        elif a==nand//2: s.surp.append((m+6 if not lado else m-7,ny-1))
        if t=='lagoa' : # descer pela margem: corredor lateral
            lx=0 if lado else W-3
            for yy in range(ny,ny+5):
                for q in range(3): s.put(lx+q,yy,'.')
            s.bl(0,ny+5,W,1); [s.put(lx+(3 if lado else -1),yy,'#') for yy in range(ny+1,ny+5)]; ny+=5; s.bl(0,ny,W,1); s.bl(0 if not lado else 4,ny-0,1,1)
            # recomeça com o buraco do mesmo lado do corredor
            for yy in range(ny,ny+5): s.bl(0,yy,W,1)
            for yy in range(ny,ny+5):
                for q in range(3): s.put(lx+q,yy,'.')
            for yy in range(ny-6,ny+6):
                for k in range(1,5):
                    for xx in(-k,W-1+k): s.c.setdefault((xx,yy),'#')
            y=ny+4; lado^=1; 
            continue
        y=ny; lado^=1
    for (yy,q,o) in s.__dict__.get('nicho',[]):
        for k in range(1,9):
            for z in(yy-2,yy-1): s.put(-k if q>0 else W-1+k,z,'f' if k==1 else '.')
        s.put(-8 if q>0 else W+7,yy-1,o); [s.put(-k if q>0 else W-1+k,yy-1,'o') for k in(3,4,5)]
    s.g=y; s.x=W; s.lado=lado
    for x in range(-4,W+4): s.put(x,-9,'#')
    for yy in range(-9,1):
        for k in range(1,5): s.put(-k,yy,'#'); s.put(W-1+k,yy,'#')
def labirinto(s,nx,ny,secs,cof):
    """salas ligadas por portas e escadas; becos sem saída guardam joias"""
    R=s.R; A,B=18,10; 
    while True:
        viz={}; vis={(0,ny-1)}; pil=[(0,ny-1)]; ordem=[(0,ny-1)]
        while pil:
            a=pil[-1]; op=[(a[0]+dx,a[1]+dy) for dx,dy in((1,0),(-1,0),(0,-1),(0,1)) if 0<=a[0]+dx<nx and 0<=a[1]+dy<ny and (a[0]+dx,a[1]+dy) not in vis]
            if not op: pil.pop(); continue
            b=R.choice(op); vis.add(b); viz.setdefault(a,[]).append(b); viz.setdefault(b,[]).append(a); pil.append(b); ordem.append(b)
        dist={(0,ny-1):0}; f=[(0,ny-1)]
        for a in f:
            for b in viz[a]:
                if b not in dist: dist[b]=dist[a]+1; f.append(b)
        fim=max((q for q in dist if q[0]==nx-1),key=lambda q:dist[q]); 
        if dist[fim]>=nx+ny-1: break
    s.bl(-3,-3,nx*A+7,ny*B+7)
    for i in range(nx):
        for j in range(ny): s.bl(i*A+1,j*B+1,A-1,B-1,'.')
    cont='inimigos espinhos jatos lago moedas canhao caixas pisca sobrado molas'.split(); R.shuffle(cont); k=0; pai={}; becos=[]
    for a in dist:
        for b in viz[a]:
            if dist[b]!=dist[a]+1: continue
            i,j=a; i2,j2=b
            if j==j2: x=max(i,i2)*A; [s.put(x,j*B+B-q,'.') for q in(1,2,3,4)]
            else:
                jj=max(j,j2); x=i*A+(4 if (i+jj)%2 else A-4); s.put(x,jj*B,'H'); [s.put(x,jj*B+q,'H') for q in range(0,B)]; [s.put(x+q,jj*B,'#') for q in(-1,1)]
    for a in sorted(dist,key=dist.get):
        i,j=a; x=i*A; y=j*B+B; 
        if a==(0,ny-1) or a==fim: continue
        t=cont[k%len(cont)]; k+=1; s.usou.append('sala_'+t); esc={q for q in range(x,x+A+1) if s.c.get((q,y-1))=='H' or s.c.get((q,y))=='H'}
        def z(q,yy,t_):
            for o,ch in enumerate(t_):
                if ch!=' ' and s.c.get((q+o,yy),'.')=='.' and not any(abs(q+o-e)<2 for e in esc): s.put(q+o,yy,ch)
        if t=='inimigos': s.ini(x+7,y-1,'c',5); s.ini(x+11,y-1,'c',4); z(x+6,y-3,'===='); z(x+7,y-4,'oo')
        elif t=='espinhos': z(x+6,y-1,'^^^'); z(x+11,y-1,'^^'); z(x+7,y-4,'==='); z(x+7,y-5,'ooo')
        elif t=='jatos': z(x+6,y-1,'!'); z(x+9,y-1,'!'); z(x+12,y-1,'!') if s.d>.4 else None; z(x+7,y-4,'ooo')
        elif t=='lago': s.ini(x+9,y-4,'a'); z(x+5,y-3,'==='); z(x+10,y-3,'==='); z(x+7,y-6,'====') ; z(x+7,y-7,'oooo')
        elif t=='moedas': [z(x+5,y-1-q,'oooooooo') for q in range(0,3)]; s.ini(x+9,y-1,'c',5)
        elif t=='canhao':
            fech=s.c.get((x+A,y-1))=='#'; 
            if fech: s.put(x+A,y-2,'L')
            elif s.c.get((x,y-1))=='#': s.put(x,y-2,'r')
            z(x+8,y-2,'#'); z(x+8,y-1,'#'); s.ini(x+11,y-1,'c',4)
        elif t=='caixas': z(x+6,y-4,'CPC'); z(x+10,y-4,'BB'); s.ini(x+8,y-1); 
        elif t=='pisca': z(x+5,y-3,'aaa'); z(x+9,y-5,'eee'); z(x+9,y-7,'oo'); z(x+6,y-1,'^'); s.ini(x+12,y-1,'c',3)
        elif t=='sobrado': z(x+4,y-3,'##'); z(x+7,y-5,'#####'); z(x+7,y-6,'ooooo'); s.ini(x+9,y-6,'c',4); s.ini(x+9,y-1,'c',4)
        else: z(x+8,y-1,'E'); z(x+5,y-7,'==='); z(x+10,y-7,'==='); z(x+5,y-8,'ooo'); z(x+10,y-8,'ooo')
        if len(viz[a])==1: becos.append(a)
    R.shuffle(becos)
    for a in becos: s.joia(a[0]*A+(9 if s.c.get((a[0]*A+9,a[1]*B+B-1),'.')=='.' else 14),a[1]*B+B-1,'beco')
    for a in dist:
        if a not in becos and a!=(0,ny-1) and a!=fim: s.joia(a[0]*A+9,a[1]*B+(3 if s.c.get((a[0]*A+7,a[1]*B+4)) in('o','=') or s.c.get((a[0]*A+10,a[1]*B+3)) in('=','o') else 6),'alto da sala')
    lon=sorted(dist,key=dist.get); mid=[a for a in lon if a!=fim and a!=(0,ny-1)]
    for q in (len(mid)//3,2*len(mid)//3): a=mid[q]; xx=next(v for v in (3,2,5,14,15,1) if s.c.get((a[0]*A+v,a[1]*B+B-1),'.') in'.o' and s.c.get((a[0]*A+v,a[1]*B+B))=='#'); s.put(a[0]*A+xx,a[1]*B+B-1,'F'); s.band.append((a[0]*A+xx,a[1]*B+B-1))
    s.surp.append((mid[len(mid)//2][0]*A+9,mid[len(mid)//2][1]*B+B-1)); s.ini_=(3,ny*B-1); s.fim=(fim[0]*A+12,fim[1]*B+B-1); s.sala_fim=fim; s.A=A; s.B=B; s.usou.append('labirinto')
    # esconderijos: atrás de parede falsa para fora do labirinto ou entre salas sem porta
    li=[(i,j,lado) for i,j in mid for lado in(-1,1) if (lado<0 and i==0 or lado>0 and i==nx-1)]; R.shuffle(li); feitos=0
    for (i,j,lado) in li:
        if feitos>=len(secs): break
        y=j*B+B; bx=0 if lado<0 else nx*A
        if s.c.get((bx,y-1))!='#' or s.c.get((bx-lado,y-1),'.')=='H' or s.c.get((bx-lado*2,y-1),'.')=='^': continue
        for q in range(0,11):
            for yy in range(y-5,y+3): s.put(bx+lado*q,yy,'#')
        for q in range(0,9):
            for yy in(y-2,y-1): s.put(bx+lado*q,yy,'f' if q==0 else '.')
        s.put(bx+lado*8,y-1,secs[feitos][0]); [s.put(bx+lado*q,y-1,'o') for q in(3,4,5)]; feitos+=1
    s.falt=len(secs)-feitos
def junta(s,t,dx,dy):
    """cola uma parte pronta (torre, poço) na fase"""
    for (x,y),ch in t.c.items(): s.c[(x+dx,y+dy)]=ch
    s.in_+=[(f,x+dx,y+dy) for f,x,y in t.in_]; s.gem+=[(x+dx,y+dy,k) for x,y,k in t.gem]; s.surp+=[(x+dx,y+dy) for x,y in t.surp]; s.band+=[(x+dx,y+dy) for x,y in t.band]; s.usou+=t.usou
def bloco_torre(s,na,sc=None,W=22):
    """torre no meio do caminho: entra pela esquerda embaixo, sai pela direita em cima"""
    s.piso(3); g=s.g; t=T(s.R,s.w,s.n); t.ult=s.ult; torre(t,na,sc or {},False,W); dx=s.x+4; H=-t.topo
    for y in range(-H-9,-H): 
        for k in range(1,5): t.put(-k,y,'#')
    for y in range(-4,0):
        for k in range(1,5): t.c.pop((-k,y),None)
    junta(s,t,dx,g); [s.fund.__setitem__(dx+x,g+1) for x in range(-4,W+4)]; [s.bl(dx+x,g,1,4) for x in range(-4,W+4)]
    s.x=dx+W; s.g=g-H; [s.put(s.x+k,s.g,'#') for k in range(4)]; e=s.esp; s.esp=3; s.piso(5); 
    for k in range(4): s.fund[dx+W+k]=g+1
    s.fund[dx+W+4]=g+1; s.bl(dx+W+4,s.g,1,H+2); s.esp=e
def bloco_poco(s,na,sc=None):
    """poço no meio do caminho: entra em cima pela esquerda, sai embaixo pela direita"""
    s.piso(3); g=s.g; t=T(s.R,s.w,s.n); t.ult=s.ult; descida(t,na,sc or {}); W=24; y=t.g; bx=W-6 if t.lado else 2
    for q in range(4): t.put(bx+q,y,'.')
    t.bl(-4,y+9,W+8,4)
    for yy in range(y,y+9):
        for k in range(1,5): t.put(-k,yy,'#')
        for k in range(0,4): t.put(W+k,yy,'#' if yy<y+4 else '.')
    t.moe(4,y+8,14,2); t.ini(W//2,y+8)
    for yy in range(-4,0):
        for k in range(1,5): t.c.pop((-k,yy),None)
    dx=s.x+4; junta(s,t,dx,g)
    for x in range(-4,W+4): s.fund[dx+x]=g+y+9
    s.x=dx+W+4; s.g=g+y+9; s.piso(4)
def lago(s,L):
    """lago fundo com colunas, bolsas de ar e correntes de peixes"""
    s.piso(4); g=s.g; P=s.R.randint(9,12); x=s.x; s.bl(x,g+P,L,3); s.bl(x,g+1,L,P-1,'w'); [s.fund.__setitem__(x+i,g+P) for i in range(L)]; k=0; q=x+6
    while q<x+L-8:
        if k%3==0: h=s.R.randint(3,P-5); s.bl(q,g-5,3,h+6); s.moe(q-1,g+h+3,5)
        elif k%3==1: h=s.R.randint(3,P-4); s.bl(q,g+P-h,3,h); s.moe(q,g+P-h-1,3)
        else: s.bl(q,g+4,5,2); s.p(q+1,g+3,'...'); s.moe(q,g+7,5); s.joia(q+2,g+P-1,'fundo')
        s.in_.append(('peixe',q+5,g+s.R.randint(4,P-2)))
        if k%2: s.in_.append(('aguaviva' if s.w>1 else 'peixe',q+4,g+s.R.randint(3,P-3)))
        q+=s.R.randint(8,10); k+=1
    s.x+=L; s.usou.append('lago'); s.piso(5)
def dois(s,secs,cof):
    """dois caminhos completos: por cima, saltos; por baixo, caverna. Dá para trocar no meio."""
    R=s.R; s.piso(8); H=15; g0=0; a=T(R,s.w,s.n,esp=2,liq='nada'); b=T(R,s.w,s.n,esp=None,liq='calha')
    pa=[ilhotas,ilhas_dif,ponte,cai,movel,pilares,espinho_ponte,pisca,vento_vao,molas]; pb=[campo,espinhos,jatos,tijolos,canhao,combate,vaos,piscina,colinas,corredor_moedas,serra,vagoes]; R.shuffle(pa); R.shuffle(pb)
    a.piso(4); b.piso(9); L=s.L
    def volta(t):
        while t.g>2: t.piso(2,-2)
        while t.g<-2: t.piso(3,2)
        if t.g: t.piso(2,-t.g)
    for i,f in enumerate(pa):
        if a.x>L: break
        f(a); a.usou.append(f.__name__); volta(a)
        if i==1: x=descanso(a); a.put(x+2,-1,'F'); a.band.append((x+2,-1))
    for i,f in enumerate(pb):
        if b.x>L: break
        f(b); b.usou.append(f.__name__); volta(b)
        if i==1: x=descanso(b); b.put(x+2,-1,'F'); b.band.append((x+2,-1))
        if i==2 and secs: sala(b,secs[0][0],0); volta(b)
        if i==0 and cof: cofre(b)
        if i==3 and len(secs)>1: sala(b,secs[1][0],2)
    m=max(a.x,b.x)+2; a.piso(m-a.x); b.piso(m-b.x); x0=s.x
    for t,oy in((a,0),(b,H)):
        for (x,y),ch in t.c.items(): s.c[(x0+x+3,y+oy)]=ch
        for x,y in t.fund.items():
            if t is b: s.fund[x0+x+3]=y+oy
        s.in_+=[(f,x0+x+3,y+oy) for f,x,y in t.in_]; s.gem+=[(x0+x+3,y+oy,k) for x,y,k in t.gem]; s.surp+=[(x0+x+3,y+oy) for x,y in t.surp]; s.band+=[(x0+x+3,y+oy) for x,y in t.band]; s.usou+=t.usou; s.ped|=t.ped
    # entrada: um vão de 3 leva para baixo, o pulo leva para cima; saída: escada
    for x in range(x0,x0+3): s.fund[x]=H
    s.bl(x0,H,3,4); s.x=x0+m+3; [s.put(s.x,y,'H') for y in range(0,H)]; s.fund[s.x]=H; s.bl(s.x,H,1,4); s.x+=1; s.g=0; s.piso(8)
def bonus(s,w):
    """nove brincadeiras diferentes, uma por mundo"""
    R=s.R; k=w; s.usou.append('bonus_%d'%w)
    if k==1:
        s.piso(6)
        for i in range(5): x=s.piso(7,-1 if i else 0); s.put(x+6,s.g-1,'E'); s.p(x+1,s.g-9,'CCCCC'); s.moe(x+1,s.g-7,5); s.arco(x+5,s.g-7,5,2); (s.joia(x+6,s.g-10,'mola') if i in(0,2,4) else None)
    elif k==2:
        for i in range(9): x=s.piso(2,-1); s.moe(x,s.g-1,2)
        x=s.piso(5); s.p(x+1,s.g-4,'CPC'); s.joia(x+4,s.g-4,'topo'); g=s.g
        for i in range(9): x=s.piso(2,1); s.moe(x,s.g-1,2)
        a=x-34; s.bl(a+10,g+4,14,4,'.'); [s.moe(a+11,g+4+q,12) for q in(1,2,3)]; s.joia(a+16,g+7,'câmara'); s.bl(a+24,g+6,12,2,'.'); s.joia(a+22,g+7,'câmara')
    elif k==3:
        s.piso(4)
        for i in range(3): s.rampa(-7); x=s.piso(8); s.moe(x,s.g-1,8); s.arco(x+8,s.g-3,5,2); s.vao(5,'nada'); s.piso(3,1); s.joia(s.x-6,s.g-6,'salto')
    elif k==4:
        x=s.piso(26); 
        for i in range(5): s.p(x+3+(i%2)*2,s.g-4-4*i,'CCCCCCCCCC' if i<4 else 'CCPPCC'); s.p(x+15+(i%2)*3,s.g-3-4*i,'==='); s.p(x+13,s.g-4*i-5,'=='); s.moe(x+15,s.g-4-4*i,5); (s.joia(x+4,s.g-5-4*i,'fantasma') if i in(1,3,4) else None)
    elif k==5:
        s.piso(4)
        for i in range(4): x=s.vao(9,'calha'); s.put(x+4,s.g-1,'W'); [s.livre(x+4+a,s.g-1+b,'o') for a in(-2,-1,0,1,2) for b in(-5,-4) if abs(a)+abs(b+4)<3]; s.piso(5); (s.joia(x+4,s.g-7,'roda') if i<3 else None)
    elif k==6:
        s.grav='.5'; s.piso(6)
        for i in range(6): x=s.vao(7,'nada'); [s.livre(x+a,s.g-4-b,'o') for a in range(7) for b in range(5) if (a-3)**2/9+(b-2)**2/5<1.1]; e=s.esp; s.esp=2; s.piso(5,R.choice([-3,-2,2,3])); s.esp=e; (s.joia(x+3,s.g-9,'nuvem') if i%2==0 else None)
        s.vao(4,'nada')
    elif k==7:
        s.piso(4); x=s.x; g=s.g; L=44; s.bl(x,g+14,L,3); s.bl(x,g+1,L,13,'w'); [s.fund.__setitem__(x+i,g+14) for i in range(L)]
        for i in range(4): [s.livre(x+4+10*i+a,g+7+b,'o') if False else s.put(x+4+10*i+a,g+7+b,'o') for a in range(7) for b in range(-4,5) if abs(abs(a-3)+abs(b)-4)<1]; s.joia(x+7+10*i,g+7,'coral') if i<3 else None
        s.x+=L
    elif k==8:
        s.piso(4)
        for i in range(4): x=s.piso(12,-1 if i%2 else 1); s.p(x,s.g,'>'*12 if i%2==0 else '<'*12); s.p(x+2,s.g-4,'CCCCCCCC' if i!=2 else 'CCCPPCCC'); s.moe(x,s.g-1,12); s.p(x+5,s.g-7,'===='); s.moe(x+5,s.g-8,4); s.joia(x+7,s.g-9,'esteira') if i<3 else None; s.piso(2)
    else:
        x=s.piso(40); g=s.g; cor=["..oooo...oooo..",".oooooo.oooooo.","ooooooooooooooo","ooooooooooooooo",".ooooooooooooo.","..ooooooooooo..","....ooooooo....","......ooo......",".......o......."]
        for r in range(2): [s.p(x+4+18*r,g-11+q,l.replace('.',' ')) for q,l in enumerate(cor)]
        for a,b in((3,3),(8,6),(13,3),(21,3),(26,6),(31,3)): s.p(x+a,g-b,'===')
        s.put(x+19,g-1,'E'); s.joia(x+19,g-10,'coração'); s.joia(x+9,g-9,'coração'); s.joia(x+27,g-9,'coração'); s.p(x+18,g-9,'===')
    s.piso(3)
# ------------------------------------------------------------------ montagem
def cola_arena(s,w,n):
    """a arena do chefe e do minichefe continua a mesma do jogo"""
    h,g=open(f'{VELHO}{w}-{n}.txt').read().split('---\n'); L=[l for l in g.split('\n') if l]; a,b=map(int,re.search(r'arena=(\d+) (\d+)',h).groups()); a0=a-3; W=len(L[0]); gy=next(y for y in range(len(L)) if L[y][a+3] in '#')
    for x in range(a0,W):
        for y in range(len(L)):
            ch=L[y][x]
            if ch in 'F' : ch='.'
            if y<gy: s.put(s.x+x-a0,s.g-gy+y,ch)
        for y in range(4): s.put(s.x+x-a0,s.g+y,'#')
        s.fund[s.x+x-a0]=s.g
    muro=[x for x in range(b-1,W) if L[2][x]=='#']
    s.muros=[s.x+x-a0 for x in muro]; s.ar=(s.x+a-a0,s.x+b-a0); s.ar_y=s.g; s.x+=W-a0
    for x0,y0,ch in[(x,y,ch) for (x,y),ch in s.c.items() if ch=='G']: s.tem_g=1
ESTILO={(1,12):'tN',(3,10):'It',(4,5):'tKt',(6,2):'Mt',(7,10):'pRt',(8,7):'FtP',(2,3):'Jp',(3,11):'pEp',(4,12):'pNt',(7,11):'Kp',(9,3):'pXp'}
def monta(w,n,sem=0):
    R=random.Random(f'{w}-{n}/{sem}'); e=PLANO[w][n]; ar=e in 'INRGM' and n==9 or e in 'IG'; s=T(R,w,n,None,'nada' if ar else R.choice(['calha','calha','raso'] if w<3 else ['calha'])); s.grav=None; ex={}; s.muros=[]; LS='KFRNMCIEJP'; q0=(w*3+n)%10; s.sec2=next(LS[(q0+k)%10] for k in range(10) if LS[(q0+k)%10]!=e and not(e in'IGN' and LS[(q0+k)%10] in'P')) if e in 'JPMIRKFNCEGX' else None
    tem=n in(4,7) and w<10 or w==10 and n<8; o=['K','D'] if (w+n)%3 else ['D','K']; secs=[]
    if tem: ks=[0,1,2]; R.shuffle(ks); secs=[(o[0],ks[0]),(o[1],ks[1])]
    cof=e not in 'BZ' and n in(2,3,5,6,8,12,14,4) and R.random()<.75; dur=1+(.25 if w==10 else 0); arena=n in(5,10) and w<10
    if e=='B': s.piso(6); bonus(s,w); s.ini_=(2,-1)
    elif e in 'TSQ' and ESTILO.get((w,n)):
        # formas mistas: trecho aberto + torre, torre + telhado, duas torres, torre + poço
        es=ESTILO[(w,n)]; s.piso(8); s.ini_=(3,-1); sg=[(o_,k_) for o_,k_ in secs]; mais=(w>5)+(2 if w==10 else 0); nl=2+(w>4)
        for z,c in enumerate(es):
            if c in 'tp':
                q_=es.count('t')+es.count('p'); na=(6 if q_==1 else 4)+mais//2-(1 if arena else 0); sc={}
                if sg and z>=len(es)-2-(q_>1): 
                    lv=sorted(R.sample(range(1,na),min(len(sg),2 if q_==1 else 1))); sc={v:(sg.pop(0)[0],1 if c=='p' else (-1 if i_==0 else 1)) for i_,v in enumerate(lv)}
                (bloco_torre(s,na,sc,[22,24,26][(w+z)%3]) if c=='t' else bloco_poco(s,na,sc))
            else:
                sv=s.sec2; s.sec2=None; linha(s,c,nl if es.count('t')+es.count('p')<2 else 2,bands=0); s.sec2=sv; x=descanso(s); s.put(x+2,s.g-1,'F'); s.band.append((x+2,s.g-1))
        for o_,k_ in sg: sala(s,o_,k_)
        ex['ordem']='vai'
    elif e=='T' or e=='S':
        na=(7 if arena else 8)+(w>4)+(2 if w==10 else 0); sc={}
        if tem: q=sorted(R.sample(range(1,na-1),2)); sc={q[0]:(secs[0][0],-1),q[1]:(secs[1][0],1)}
        torre(s,na,sc,cof,[22,26,24][(w//2)%3]); y=s.topo
        # último andar: sai para a direita
        W=s.x
        for yy in range(y-9,y):
            for k in range(1,5): s.put(-k,yy,'#')
        s.x=W; s.g=y; [s.fund.__setitem__(W+k,y+4) for k in range(0)]; s.esp=3; s.piso(5)
        if e=='S': ex['sobe']=f'{int(34+w*2.2)} {y+3}'
        ex['ordem']='sobe'
    elif e=='Q':
        na=(6 if arena else 7)+(w>5); sc={}
        if tem: q=sorted(R.sample(range(1,na-1),2)); sc={q[0]:(secs[0][0],1),q[1]:(secs[1][0],1)}
        descida(s,na,sc); W=24; y=s.g
        # sala final: abre a parede da direita
        bx=W-6 if s.lado else 2
        for q in range(4): s.put(bx+q,y,'.')
        s.bl(-4,y+9,W+8,4); s.g=y+9
        for yy in range(y,y+9):
            for k in range(1,5): s.put(-k,yy,'#')
            for k in range(0,4): s.put(W+k,yy,'#' if yy<y+4 else '.')
        s.moe(4,y+8,14,2); s.ini(W//2,y+8); s.x=W+4; s.esp=4; ex['ordem']='desce'; [s.fund.__setitem__(x,y+9) for x in range(-4,W+4)]
    elif e=='V':
        an=(3 if arena or w<3 else 4)+(w==10); s.R=R; g_=serpentina(s,e,an,44+3*R.randint(0,4),(w+n)%2==0,secs); list(g_) if g_ is not None else None
        an_v=an
    elif e=='L': labirinto(s,3 if w<4 else 4,3 if w!=10 else 4,secs,cof)
    elif e=='D': s.L=88+w*3; dois(s,secs,cof); s.ini_=(2,-1)
    elif e=='A':
        ent={1:'JM',2:'PC',4:'EN',7:'KR',8:'FK'}.get(w,'JF'); s.piso(8); linha(s,ent[0],2,bands=0); lago(s,R.randint(26,38)); x=descanso(s); s.put(x+2,s.g-1,'F'); s.band.append((x+2,s.g-1)); linha(s,ent[1],2,bands=0)
        if tem: sala(s,*secs[0])
        lago(s,R.randint(38,50)); x=descanso(s); s.put(x+2,s.g-1,'F'); s.band.append((x+2,s.g-1)); linha(s,ent[0],2,bands=0)
        if tem: sala(s,*secs[1])
        lago(s,28); ex['agua']='1'; s.ini_=(3,-1)
    elif e=='Z':
        s.piso(8); linha(s,'K',2,bands=0); x=descanso(s); s.put(x+2,s.g-1,'F'); s.band.append((x+2,s.g-1)); linha(s,'F',2,bands=0); linha(s,'R',2,bands=0); x=descanso(s); s.put(x+2,s.g-1,'F'); s.band.append((x+2,s.g-1)); s.ini_=(3,-1)
    else:
        n_=dict(J=9,P=9,M=9,I=9,R=9,K=9,F=9,N=9,C=9,E=9,G=9,X=10)[e]-(2 if arena else 0)+(1 if w>6 else 0)+(2 if w==10 else 0); s.piso(8 if e!='X' else 16)
        if e=='G': s.grav='.62'
        s.escuro=e=='E'; linha(s,e,n_,sec=secs,cof=cof); s.ini_=(3,-1) if e!='X' else (11,-1)
        if e=='X': ex['caca']=f'{int(112+w*5.5)} {s.x+2}'
        if e=='E': ex['escuro']='1'
    # fim
    L_=e=='L'
    if e=='V' or L_:
        fx,fy=s.fim
        if arena:
            if L_:
                i,j=s.sala_fim; [s.put(s.x_f+0,0,'#') for _ in()]; bx=(i+1)*s.A; s.x=bx+4; s.g=fy+1
                for k in range(0,4): [s.put(bx+k,fy-q,'.') for q in range(0,4)]
            else:
                if s.lado_fim<0: return None
                for k in range(0,4): [s.put(s.x-1+k,fy-q,'.') for q in range(0,5)]
                s.x+=3; s.g=fy+1
            s.esp=4; s.piso(3); cola_arena(s,w,n)
        else: s.put(fx,fy,'G')
    elif arena or e=='Z':
        x=s.piso(8); s.put(x+3,s.g-1,'F'); s.band.append((x+3,s.g-1)); cola_arena(s,w,n) if e!='Z' else cola_final(s)
    else:
        x=s.piso(14); s.moe(x+1,s.g-1,5); s.put(x+9,s.g-1,'G')
        if e in'TS' and not ESTILO.get((w,n)):
            for yy in range(s.g-9,s.g-8): s.bl(-4,yy,8,1)
    if ex.get('caca'): ex['caca']=ex['caca'].split()[0]+' %d'%(s.x-22)
    s.put(s.ini_[0],s.ini_[1] if e not in'TSQ' or ESTILO.get((w,n)) else -1,'@')
    if e in 'LV' : pass
    return s,ex,e
def cola_final(s):
    """arena do Senhor TIKTRETA"""
    x=s.piso(30); g=s.g; s.ar=(x+1,x+27); s.ar_y=g
    for y in(g-4,): s.p(x+5,y,'===='); s.p(x+19,y,'====')
    s.bl(x+27,g-26,3,26); s.muros=[x+27,x+28,x+29]; s.p(x+12,g-7,'====')
def grava(w,n,sem=0,pasta=J):
    r=monta(w,n,sem)
    if r is None: return None
    s,ex,e=r; c=s.c
    # joias: três lugares diferentes, espalhados
    vl=[(x,y,k) for x,y,k in s.gem if c.get((x,y),'.') in'.ow']; pw=[v for v in vl if v[2]=='poder'][:1]; esc=pw[:]; tent=sorted((v for v in vl if v[2]!='poder'),key=lambda v:s.R.random())
    for v in tent:
        if len(esc)<3 and all(abs(v[0]-q[0])+abs(v[1]-q[1])>16 for q in esc) and v[2] not in[q[2] for q in esc]: esc.append(v)
    for v in tent:
        if len(esc)<3 and v not in esc and all(abs(v[0]-q[0])+abs(v[1]-q[1])>9 for q in esc): esc.append(v)
    vz=sorted({(x,y) for (x,y),ch in c.items() if ch=='o'},key=lambda q:s.R.random())
    for q in vz:
        if len(esc)<3 and all(abs(q[0]-z[0])+abs(q[1]-z[1])>14 for z in esc): esc.append((q[0],q[1],'moedas'))
    esc.sort(key=lambda v:v[0] if ESTILO.get((w,n)) else (v[1] if e in'Q' else -v[1] if e in 'TS' else v[0]))
    if len(esc)<3: return None
    for k,v in enumerate(esc): c[(v[0],v[1])]=str(k+1)
    # base: preenche o chão até o fundo
    ys=[y for (x,y),ch in c.items() if ch!='.']; xs=[x for (x,y),ch in c.items() if ch!='.']; x0,x1=min(xs),max(xs); base=max(ys)+2; topo=min(ys)
    ar=s.liq=='nada'
    if e not in 'LV' and not (e in 'TS' and not ESTILO.get((w,n))):
        for x,g in s.fund.items():
            if ar and e in'IGNRM' and not(getattr(s,'ar',None) and x>=s.ar[0]-3): 
                for y in range(g,g+3+(x*7%5)//2): c.setdefault((x,y),'#')
            else:
                y=g+1
                while y<=base:
                    if c.get((x,y)) is None: c[(x,y)]='#'
                    y+=1
    if s.w and getattr(s,'escuro',0): # teto de caverna que acompanha o caminho
        gx={}; 
        for (x,y),ch in c.items():
            if ch not in'.': gx[x]=min(gx.get(x,999),y)
        for x in range(x0,x1+1): m=min(gx.get(x+k,999) for k in range(-3,4)); m=m if m<900 else 0; lim=min(m-4,min(gx.get(x+k,999) for k in range(-1,2))-4); [c.__setitem__((x,y),'#') for y in range(min(gx.values())-12,lim-(x*13%7==0)) if c.get((x,y),'.')=='.']
    for x in s.muros: [c.__setitem__((x,y),'#') for y in range(min(topo,s.ar_y-24)-9,s.ar_y)]
    ys=[y for (x,y),ch in c.items() if ch!='.']; xs=[x for (x,y) in c]; x0,x1=min(xs),max(xs); y0=min(ys)-(8 if e not in'L' else 0); y1=max(ys); 
    while y1-y0<23: y0-=1
    G=[[c.get((x,y),'.') for x in range(x0,x1+1)] for y in range(y0,y1+1)]
    if e not in 'LV' and s.ini_[0]-x0<4 and e not in 'TSQ': pass
    # inimigos: só onde cabem, longe do começo
    out=[]; ix,iy=s.ini_; q=0
    em=lambda x,y:G[y][x] if 0<=y<len(G) and 0<=x<len(G[0]) else '#'
    for f,x,y in s.in_:
        X,Y=x-x0,y-y0
        if abs(x-ix)+abs(y-iy)<9 or em(X,Y) not in '.ow' or em(X,Y) in'KD123FT': continue
        if f in ('peixe','aguaviva') and em(X,Y)!='w' : continue
        out.append(f'inimigo={f} {X} {Y}')
    h=open(f'{VELHO}{w}-{n}.txt').read().split('---')[0] if w<10 else ''; inf=dict(l.split('=',1) for l in h.strip().split('\n') if l and not l.startswith('inimigo'))
    if w==10: inf=cab10(n)
    for k in 'escuro agua dica arena obstaculos habilidades_necessarias habilidades_opcionais ped regra grav'.split(): inf.pop(k,None)
    if not s.ped: pass
    elif w<10: inf['ped']={1:'cabeludo',2:'blindado',3:'cabeludo',4:'eletrico',5:'blindado',6:'nuvem',7:'mineiro',8:'eletrico',9:'gigante'}[w]
    else: inf['ped']='eletrico'
    if s.grav: inf['grav']=s.grav
    if hasattr(s,'ar'): inf['arena']=f'{s.ar[0]-x0} {s.ar[1]-x0}'
    if any(ch in'fh' for l in G for ch in l): inf['dica']=str([0,1,.95,.9,.85,.75,.7,.62,.56,.5,.5][w])
    for k,v in ex.items():
        if k=='caca': a,b=v.split(); v=f'{a} {int(b)-x0}'
        if k=='sobe': a,b=v.split(); v=f'{a} {int(b)-y0}'
        inf[k]=v
    if e=='V': inf['ordem']='vai'; inf['bandeiras']=';'.join(f'{x-x0},{y-y0}' for x,y in s.band)
    if ex.get('ordem')=='vai': inf['bandeiras']=';'.join(f'{x-x0},{y-y0}' for x,y in s.band)
    if e=='L': inf['ordem']='vai'; inf['bandeiras']=';'.join(f'{x-x0},{y-y0}' for x,y in s.band)
    if e=='D': pass
    if s.surp and e!='B':
        tp=['moedas','emboscada','tremor','apagao','presente'][(w*3+n)%5]; x,y=s.surp[len(s.surp)//2]; inf['surpresa']=f'{x-x0}:{y-y0}:{tp}'
    inf['estrutura']=NOME_E[e]; inf['id']=f'{w}-{n}'
    open(f'{pasta}{w}-{n}.txt','w').write('\n'.join(f'{k}={v}' for k,v in inf.items())+'\n'+'\n'.join(out)+('\n' if out else '')+'---\n'+'\n'.join(''.join(l) for l in G)+'\n')
    return dict(id=f'{w}-{n}',estr=e,usou=list(dict.fromkeys(s.usou)),larg=len(G[0]),alt=len(G),ini=len(out),joias=[v[2] for v in esc],surp=inf.get('surpresa','').split(':')[-1],sem=sem)
N10=['Avenida dos Letreiros','Prédio que Pisca','Fábrica de Seguidores','Metrô Vai e Volta','A Live Que Persegue','Torre do Servidor','Labirinto de Cabos','A Cobertura do Senhor TIKTRETA']
def cab10(n): return dict(tema='cyber',tipo='castelo' if n==8 else 'fase',nome=N10[n-1],fundo='10_'+'abcdbcad'[n-1],vista='abcdbcad'[n-1],marcos='',poder='eletrico,ninja',**({'chefe':'tiktreta'} if n==8 else {}))
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else 'todas'; sem=json.load(open(R0+'tools/sementes98.json')) if os.path.exists(R0+'tools/sementes98.json') else {}
    ids=[f'{w}-{n}' for w in PLANO for n in PLANO[w]] if a=='todas' else a.split(','); D=json.load(open('/tmp/f98.json')) if os.path.exists('/tmp/f98.json') else {}
    for i in ids:
        w,n=map(int,i.split('-')); z=sem.get(i,0)
        while True:
            r=grava(w,n,z)
            if r: break
            z+=1
        sem[i]=z; D[i]=r; print(i,r['estr'],r['larg'],'x',r['alt'],'ini',r['ini'],r['joias'],r['surp'],'z',z)
    json.dump(sem,open(R0+'tools/sementes98.json','w')); json.dump(D,open('/tmp/f98.json','w'))

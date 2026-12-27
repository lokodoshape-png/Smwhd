"""Trechos das fases. Cada mecânica tem 4 estágios: 1 ensina sem risco, 2 pede de verdade, 3 combina, 4 cobra domínio.
Distâncias vêm da física real do Ricky (medida com --fisica): andando 3,7 blocos e 3,6 de altura; correndo 6,7 e 4,1; em disparada 9,2."""
from fases import A,parede,PAR
VOA=("abelha","morcego","lanterna","corvo","peixe","aranha","olho","morcristal","drone","raio","vigia","areia","morangovoa")
# papéis dos inimigos por mundo: anda, voa, duro, atira
PAPEL=[dict(a='cogumelo',v='abelha',d='besouro',s='planta'),dict(a='escorpiao',v='corvo',d='escaravelho',s='areia'),dict(a='lobo',v='morcego',d='besouro',s='pinguim'),dict(a='esqueleto',v='olho',d='aranha',s='lanterna'),dict(a='caranguejo',v='morcego',d='caranguejo',s='brasa'),dict(a='cogumelo',v='abelha',d='planta',s='raio'),dict(a='slime',v='morcristal',d='quartzo',s='lesma'),dict(a='patrulha',v='drone',d='patrulha',s='torre'),dict(a='moranguinho',v='morangovoa',d='cavaleiro',s='vigia')]
CAVE=dict(a='slime',v='morcego',d='toupeira',s='lesma'); CASA=dict(a='esqueleto',v='lanterna',d='mimico',s='olho')
def P_(m,k): return m.papel[k]
def ini(m,x,k='a',y=None,g=False):
    """k: papel ou nome; y: linha em que o pé fica"""
    f=m.papel.get(k,k); y=m.g-1 if y is None else y
    if f=='aranha': y-=4
    elif f in VOA: y-=2
    m.ini(f,x,y,g)
def L(m,e): return min(5,[2,3,3,4][e-1]+(m.d>.42 and e>1)+(m.d>.8 and e>3))
def pulo(m,x,y,larg,sobe=0,corre=True):
    """moedas na curva real de um pulo que sai da coluna x-1 (linha y do chão) e pousa em x+larg"""
    vx=350/48 if corre else 195/48; v0=(768+.19*vx*48)/48; g=1780/48; ap=v0/g
    for k in range(-1,larg+1):
        t=ap+(k+.5-larg/2)/vx; h=v0*t-g*t*t/2; Y=round(y-1-h+.4)
        if 1<Y<A and h>.4: livre(m,x+k,Y)
def livre(m,x,y,ch='o'):
    if 0<=x<m.x and 0<=y<A and m.c[x][y]=='.': m.c[x][y]=ch
def fundo(m,x,w,liq,k=2):
    if liq=='w': k=1 # da agua sempre se sai com um pulo
    if liq: m.bl(x,m.g+k,w,A-m.g-k,liq)
def raso(m,x,w,d=2): m.bl(x,m.g+d,w,A-m.g-d,'#') # cair aqui não mata: volta com um pulo
def bloco(m,x,h,w=2): m.bl(x,m.g-h,w,h,'#')
# ------------------------------------------------------------- mecânicas
def plano(m,e):
    if e==1: x=m.piso(14); m.moedas(x+1,m.g-1,4); m.p(x+6,m.g-4,'CPC'); ini(m,x+11)
    elif e==2: x=m.piso(16); m.p(x+2,m.g-3,'===='); m.p(x+7,m.g-6,'BCB'); m.p(x+10,m.g-3,'===='); m.moedas(x+2,m.g-4,4); ini(m,x+6); ini(m,x+11,'a',m.g-4); ini(m,x+14)
    elif e==3: x=m.piso(18); bloco(m,x+3,2); bloco(m,x+10,3); ini(m,x+6); ini(m,x+8); m.moedas(x+10,m.g-4,2); ini(m,x+15,'v'); m.p(x+14,m.g-4,'CPC')
    else: x=m.piso(22); [bloco(m,x+2+k*5,1+k) for k in range(3)]; bloco(m,x+17,2); ini(m,x+5); ini(m,x+10,'d'); ini(m,x+15); ini(m,x+16,'v'); m.moedas(x+7,m.g-4,2); m.moedas(x+12,m.g-5,2); m.p(x+13,m.g-7,'P')
def ladeira(m,e):
    if e==1: m.piso(2); m.rampa(-2); x=m.piso(6); m.moedas(x,m.g-1,6); ini(m,x+5); m.rampa(2); m.piso(4)
    elif e==2: # no alto, abaixe e escorregue por cima deles
        m.rampa(-3); x=m.piso(4); m.p(x+1,m.g-4,'C'); x=m.x; m.rampa(3); [livre(m,x+k,m.g-4+k) for k in range(3)]; x=m.piso(12); [ini(m,x+3+k*3) for k in range(3)]; m.moedas(x+2,m.g-1,9)
    elif e==3: m.rampa(-2); x=m.piso(3); ini(m,x+2); m.rampa(-2); x=m.piso(5); m.p(x+1,m.g-4,'CPC'); m.rampa(3); x=m.piso(6); ini(m,x+3,'d'); m.moedas(x+1,m.g-4,4); m.rampa(-2); m.piso(3); m.rampa(3); m.piso(2)
    else:
        m.rampa(-4 if m.g>14 else -2); x=m.piso(4); m.moedas(x,m.g-1,4); m.rampa(5 if m.g<15 else 2); x=m.piso(10); [ini(m,x+2+k*2) for k in range(4)]; x=m.vazio(L(m,3)); pulo(m,x,m.g,m.x-x); x=m.piso(6); ini(m,x+4,'v')
def degraus(m,e):
    g=m.g; n=3 if e<4 else 4; m.piso(2)
    for k in range(n):
        if e>=3 and k: m.vazio(2)
        m.g=max(9,m.g-2); x=m.piso(3 if e<3 else 4); 
        if e==2 and k==1 or e>=3 and k%2: ini(m,x+2,'a' if k<2 else 'd')
        m.moedas(x+1,m.g-1,2)
    m.p(x+1,m.g-4,'C'); 
    if e in(2,4): ini(m,x+3,'v')
    if e==4: x=m.vazio(L(m,4)); pulo(m,x,m.g,m.x-x)
    while m.g<g: m.g=min(g,m.g+3); x=m.piso(3)
    m.piso(2)
def buracos(m,e,liq=None):
    m.piso(3); w=L(m,e)
    if e==1:
        for k in range(2): x=m.vazio(w); raso(m,x,w); pulo(m,x,m.g,w,0,False); x=m.piso(5)
        ini(m,x+3)
    else:
        n={2:3,3:4,4:5}[e]
        for k in range(n):
            x=m.vazio(w if k%2==0 or e==4 else 2); fundo(m,x,m.x-x,liq); 
            if k in(0,n-1): pulo(m,x,m.g,m.x-x)
            dg=[-2,1,-1,2,0][k%5]; dg=max(dg,-1) if w>=5 else dg; m.g=max(11,min(20,m.g+dg)) if k<n-1 else m.g; x=m.piso(5 if e<4 else 4)
            if e==3 and k==1: ini(m,x+3)
            if e>=3 and k==2: ini(m,x+m.r.choice([-2,-1]),'v',m.g-3)
            if k==1: m.p(x+1,m.g-4,'CC')
    m.piso(3)
def moveis(m,e,liq=None):
    m.piso(4); g=m.g
    if e==1: x=m.vazio(8); raso(m,x,8,3); m.p(x+7,m.g+2,'#'); m.p(x+7,m.g+1,'#') ; m.p(x+3,g-1,'M'); m.moedas(x+1,g-4,6)
    elif e==2: x=m.vazio(10); fundo(m,x,10,liq); m.p(x+4,g-1,'M'); m.moedas(x+2,g-4,6,True)
    elif e==3: x=m.vazio(16); fundo(m,x,16,liq); m.p(x+3,g-1,'M'); m.p(x+7,g-2,'==='); m.p(x+12,g-2,'V'); m.moedas(x+7,g-4,3); m.moedas(x+12,g-6,1); 
    else: x=m.vazio(24); fundo(m,x,24,liq); m.p(x+3,g-1,'M'); m.p(x+8,g-3,'V'); m.p(x+11,g-3,'==='); m.p(x+16,g-2,'M'); m.p(x+20,g-1,'=='); m.moedas(x+11,g-4,3); m.moedas(x+14,g-6,5,True); ini(m,x+13,'v',g-5)
    x=m.piso(5); ini(m,x+3) if e in(2,3) else None
def quedas(m,e,liq=None):
    m.piso(4); g=m.g
    if e==1: x=m.vazio(8); raso(m,x,8,3); m.p(x+7,g+2,'#'); m.p(x+7,g+1,'#'); m.p(x+2,g-1,'Q'); m.p(x+5,g-1,'Q'); m.moedas(x+1,g-4,6)
    else:
        n={2:3,3:5,4:7}[e]; w=n*3+1+(3 if e==4 else 0); x=m.vazio(w); fundo(m,x,w,liq); y=g-1; X=x+1
        for k in range(n):
            if e==4 and k==3: m.p(X,y,'==='); m.moedas(X,y-3,3); X+=3
            m.p(X,y,'Q'); livre(m,X,y-3); X+=3; y=max(9,min(g,y+[-1,-1,1,1,-1,0,1][k%7]))
        if e==4: ini(m,x+12,'v',g-6)
    x=m.piso(5); ini(m,x+3) if e==3 else None
def ponte(m,e,liq=None):
    m.piso(3); g=m.g; w={1:11,2:14,3:18,4:22}[e]; x=m.vazio(w); fundo(m,x,w,liq,1 if liq=='w' else 3)
    if e==1: m.p(x,g,'='*w); m.moedas(x+2,g-1,7); ini(m,x+9,'v',g-3)
    elif e==2: m.p(x,g,'='*5); m.p(x+7,g,'='*7); ini(m,x+11); m.moedas(x+4,g-3,4,True)
    elif e==3: m.p(x,g,'='*5); m.p(x+7,g-2,'='*4); m.p(x+13,g,'='*5); ini(m,x+10,'a',g-3); ini(m,x+15); m.moedas(x+7,g-6,4); m.p(x+8,g-5,'')
    else: m.p(x,g,'='*4); m.p(x+7,g-1,'Q'); m.p(x+10,g-2,'='*4); m.p(x+16,g-1,'Q'); m.p(x+19,g,'==='); ini(m,x+12,'a',g-3); ini(m,x+16,'v',g-4); m.moedas(x+5,g-5,4,True); m.moedas(x+14,g-5,4,True)
    m.piso(4)
def molas(m,e):
    g=m.g
    if e==1: x=m.piso(14); m.p(x+3,g-1,'E'); m.p(x+6,g-7,'#####'); m.moedas(x+6,g-8,5); [livre(m,x+3,g-3-k) for k in range(5)]; ini(m,x+10)
    elif e==2: x=m.piso(5); m.p(x+3,g-1,'E'); x=m.vazio(5); m.p(x+1,g-6,'===='); m.moedas(x+1,g-7,4); x=m.piso(4); bloco(m,x,4,4); m.moedas(x,g-5,4); x=m.piso(5); ini(m,x+3)
    elif e==3: # salto de mola sobre o muro
        x=m.piso(6); m.p(x+3,g-1,'E'); bloco(m,x+5,6,1); x=m.piso(3); bloco(m,x,6,3); m.moedas(x,g-10,3,True); ini(m,x+2,'a',g-7); x=m.piso(7); ini(m,x+4); m.p(x+2,g-4,'CPC')
    else: # corrente de molas sobre o vazio
        x=m.piso(4); m.p(x+3,g-1,'E')
        for k in range(2+(m.d>.5)): x=m.vazio(4); m.moedas(x,g-9,4,True); x=m.piso(3); m.p(x+1,g-1,'E')
        ini(m,x-2,'v',g-8); m.vazio(4); m.piso(5)
def sobe(m,e):
    g=m.g; m.piso(4)
    if e==1: x=m.piso(12); m.bl(x+2,g-8,2,8,'u'); m.p(x+5,g-7,'====='); m.moedas(x+5,g-8,5); [livre(m,x+2+k%2,g-2-k) for k in range(0,8,2)]; ini(m,x+9)
    elif e==2: x=m.vazio(9); m.bl(x+3,3,3,A-3,'u'); m.moedas(x+3,g-6,3); m.p(x+7,g-3,'=='); m.moedas(x+7,g-4,2)
    elif e==3: x=m.vazio(15); m.bl(x+2,3,3,A-3,'u'); m.p(x+6,g-4,'==='); m.bl(x+10,3,3,A-3,'u'); m.moedas(x+6,g-5,3); m.moedas(x+10,g-7,3); ini(m,x+8,'v',g-6)
    else: x=m.vazio(22); [m.bl(x+2+k*7,3,3,A-3,'u') for k in range(3)]; [(m.p(x+6+k*7,g-5+k,'=='),m.moedas(x+6+k*7,g-6+k,2)) for k in range(2)]; ini(m,x+7,'v',g-8); ini(m,x+14,'v',g-3)
    x=m.piso(5); ini(m,x+3) if e>1 else None
def tunel(m,e):
    g=m.g; m.piso(2); w={1:12,2:16,3:18,4:22}[e]; x=m.piso(w); m.bl(x,0,w,g-5,'#'); m.moedas(x+2,g-1,4)
    if e==1: ini(m,x+9)
    elif e==2: bloco(m,x+5,1,3); m.p(x+9,g-5,'###'); ini(m,x+7,'a',g-2); ini(m,x+12); m.moedas(x+5,g-3,3)
    elif e==3: bloco(m,x+4,2,2); m.p(x+7,g-5,'###'); bloco(m,x+12,2,2); ini(m,x+8); ini(m,x+10); ini(m,x+16,'v'); m.moedas(x+7,g-1,4)
    else: bloco(m,x+3,1,2); x2=x+7; [m.c[x2+k].__setitem__(slice(g,A),['.']*(A-g)) for k in range(3)]; bloco(m,x+13,2,2); ini(m,x+11,'d'); ini(m,x+17); ini(m,x+19,'v'); m.moedas(x+7,g-3,3,True)
    m.piso(2)
def espinhos(m,e):
    g=m.g; m.piso(4)
    if e==1: x=m.piso(2); m.p(x,g-1,'^^'); pulo(m,x,g,2,0,False); m.piso(6)
    elif e==2: 
        for w in(2,3,2): x=m.piso(w); m.p(x,g-1,'^'*w); pulo(m,x,g,w); m.piso(4)
        ini(m,m.x-2)
    elif e==3: x=m.piso(16); m.p(x+1,g-1,'^^'); m.p(x+7,g-1,'^^^'); m.p(x+13,g-1,'^^'); ini(m,x+5); ini(m,x+11); m.p(x+3,g-4,'==='); m.p(x+8,g-5,'===='); m.moedas(x+3,g-5,3); m.moedas(x+8,g-6,4); m.piso(4)
    else: x=m.piso(16); m.p(x,g-1,'^'*16); [(m.p(x+a,g-b,'='*c),livre(m,x+a,g-b-1)) for a,b,c in((2,3,2),(6,4,3),(11,3,3))]; ini(m,x+8,'v',g-6); m.moedas(x+6,g-7,3); m.piso(4)
def fase_jato(x): return (x*37)%180
def jatos(m,e):
    """as chamas acendem em onda, da esquerda para a direita: dá para correr junto"""
    g=m.g; m.piso(4); n={1:1,2:3,3:4,4:6}[e]; ant=None
    for k in range(n):
        x=m.piso(5 if e<4 else 4); c=min((x+1,x+2),key=lambda q:0 if ant is None else abs((ant-fase_jato(q))%180-60)); ant=fase_jato(c); m.p(c,g-1,'!'); livre(m,x+4 if e<4 else x+3,g-1); livre(m,x,g-1)
        if e>=3 and k%2: m.p(x,g-4,'==='); m.moedas(x,g-5,3)
    x=m.piso(4); ini(m,x+2,'a' if e<4 else 'd') if e>1 else None
def esteira(m,e,liq=None):
    g=m.g; m.piso(3)
    if e==1: x=m.piso(9); m.p(x,g,'>'*9); m.moedas(x+1,g-1,7); m.piso(5); ini(m,m.x-2)
    elif e==2: x=m.piso(8); m.p(x,g,'<'*8); m.p(x+3,g-4,'CPC'); ini(m,x+6); v=m.vazio(3); fundo(m,v,3,liq); pulo(m,v,g,3); m.piso(4)
    elif e==3:
        x=m.piso(6); m.p(x,g,'>'*6); v=m.vazio(L(m,3)); fundo(m,v,m.x-v,liq); pulo(m,v,g,m.x-v); x=m.piso(7); m.p(x,g,'<'*7); ini(m,x+5); v=m.vazio(3); fundo(m,v,3,liq); m.piso(4)
    else:
        for k in range(3): x=m.piso(6); m.p(x,g,('<' if k%2==0 else '>')*6); m.p(x+3,g-1,'^') if k==1 else ini(m,x+4); m.moedas(x+1,g-4,4,True); v=m.vazio(3); fundo(m,v,3,liq)
        m.piso(4)
def lago(m,e):
    g=m.g; m.piso(3); w={1:11,2:15,3:18,4:22}[e]; x=m.x; m.col(w,A-2); m.bl(x,g+1,w,A-3-g,'w'); f=min(A-3,g+4); m.moedas(x+3,min(A-3,g+3),4 if e<3 else 6)
    if e==2: m.p(x+7,g,'==='); ini(m,x+11,'peixe',f+1)
    elif e==3: m.p(x+4,g,'=='); m.p(x+9,g-1,'=='); m.p(x+14,g,'=='); ini(m,x+7,'peixe',f+1); ini(m,x+13,'polvo',f+1)
    elif e==4: m.p(x+4,g,'Q'); m.p(x+8,g-1,'==='); m.p(x+13,g-1,'Q'); m.p(x+17,g,'=='); [ini(m,x+k,'peixe',f+1) for k in(6,16)]; ini(m,x+11,'polvo',f+1); m.moedas(x+8,g-4,3)
    m.piso(4)
def pedras(m,e,liq='w'):
    g=m.g; m.piso(3); n={1:3,2:4,3:5,4:6}[e]; k0=1 if liq=='w' else 2
    for k in range(n):
        v=m.vazio(2 if e<3 or k%2 else L(m,3)); fundo(m,v,m.x-v,liq,k0); 
        if e==1: pulo(m,v,g,m.x-v,0,False)
        if e>=3: m.g=max(12,min(20,m.g+[-1,-1,1,1,-1,1][k%6]))
        s=m.piso(3 if e<4 else 2); 
        if k%2 and e>1: m.moedas(s,m.g-3,2)
        if e>=3 and k==2: ini(m,s-2,'v',m.g-3)
    v=m.vazio(2); fundo(m,v,2,liq,k0); m.g=g; x=m.piso(5); ini(m,x+3) if e>1 else None
def torre(m,e):
    """subida em zigue-zague; no alto, a escolha: descer pela escada ou saltar para as moedas"""
    g=m.g; m.piso(3); w=13; x=m.piso(w); n={1:2,2:3,3:4,4:4}[e]; y=g-3
    for k in range(n):
        if y<4: break
        l='=====' if e<3 else '===='; X=x+(1 if k%2==0 else 6); m.p(X,y,l); m.moedas(X+1,y-1,2)
        if e>=2 and k==1: ini(m,X+3,'a',y-1)
        if e>=3 and k==2: ini(m,X+2,'v',y-2)
        y-=3
    y+=3; m.p(x+12,y,'H'); [m.p(x+12,k,'H') for k in range(y,g)]; m.p(x+11,y,'=') ; ini(m,x+9) if e>1 else None; m.piso(3)
def grutas(m,e):
    """dois caminhos: por cima, quem salta bem; por baixo, quem enfrenta"""
    g=m.g; m.piso(3); w=14 if e<3 else 18; x=m.piso(w); m.bl(x+3,g-5,w-6,1,'#'); m.p(x,g-3,'==='); m.moedas(x+4,g-6,w-8); ini(m,x+7); 
    if e>=2: ini(m,x+w-7,'a',g-6); ini(m,x+w-5,'v' if e<4 else 'd'); m.p(x+6,g-8,'CPC') if e==2 else None
    if e>=3: bloco(m,x+9,1,2); m.p(x+11,g-6,'^')
    if e==4: m.p(x+6,g-1,'^')
    m.moedas(x+4,g-1,3); m.piso(3)
def caixas(m,e):
    g=m.g; x=m.piso(14 if e<3 else 18); 
    if e==1: m.p(x+3,g-4,'BCB'); m.p(x+9,g-4,'CPC'); m.moedas(x+9,g-5,3); ini(m,x+12)
    elif e==2: m.p(x+2,g-1,'S'); m.p(x+3,g-2,'S'); m.p(x+3,g-1,'SS'); m.p(x+6,g-5,'BCPCB'); m.moedas(x+6,g-6,5); ini(m,x+8); ini(m,x+11)
    elif e==3: m.p(x+2,g-4,'BBCBB'); m.p(x+4,g-8,'CPC'); m.p(x+10,g-3,'SSS'); m.p(x+11,g-4,'S'); ini(m,x+5); ini(m,x+3,'a',g-5); ini(m,x+15,'d'); m.moedas(x+2,g-5,2)
    else: [m.p(x+2+k,g-1-j,'S') for k in range(4) for j in range(k+1)]; m.p(x+8,g-4,'CBPBC'); ini(m,x+8); ini(m,x+11,'d'); ini(m,x+10,'v',g-6); m.p(x+15,g-3,'SS'); m.moedas(x+15,g-4,2)
def ilhas(m,e):
    g=m.g; m.piso(4); n=3+e; y=g; 
    for k in range(n):
        m.vazio(min(3,L(m,min(3,e)))); w=5 if e<3 else 4; x=m.vazio(w); y=max(8,min(g+1,y+[-1,-2,1,2,-2,1,1][k%7])); m.p(x,y,'#'*w); m.p(x+1,y+1,'#'*(w-2)); 
        if k%3==0: m.moedas(x,y-1,w)
        elif k%3==1 and e>1: ini(m,x+w-1,'a',y-1)
        elif e>2: ini(m,x-2,'v',y-2)
        else: m.p(x+1,y-4,'CC')
    m.vazio(2); m.piso(5)
def nuvens(m,e):
    g=m.g; m.piso(3); n=4+e; y=g-1; w=n*3+1; x=m.vazio(w)
    for k in range(n):
        X=x+1+k*3; m.p(X,y,'==' if k%2==0 or e==1 else 'Q'); livre(m,X,y-(1 if k%2 else 3)); 
        if e>2 and k%4==2: ini(m,X+1,'v',y-3)
        y=max(8,min(g,y+[-1,-2,-1,1,2,1,-2][k%7]))
    m.piso(5)
def rio(m,e,liq='~'):
    g=m.g; m.piso(3); n=1+e; w=n*4+1; x=m.vazio(w); m.bl(x,g+1,w,A-g-1,liq)
    for k in range(n): m.p(x+2+k*4,g-(k%2 if e>2 else 0),'==' if e<4 or k%2==0 else 'Q')
    m.moedas(x+1,g-4,w-2,True); x=m.piso(5); ini(m,x+3) if e>1 else None; ini(m,x-5,'v',g-3) if e>2 else None
def muralha(m,e):
    g=m.g; h={1:3,2:5,3:6,4:6}[e]; x=m.piso(6); 
    if h>3: m.p(x+2,g-3,'===')
    w=3 if e<3 else 6; s=m.piso(w); bloco(m,s,h,w); m.moedas(s,g-h-1,w)
    if e==2: ini(m,s+2,'a',g-h-1)
    if e==3: m.p(s+2,g-h-4,'CPC'); ini(m,s+4,'a',g-h-1)
    if e==4: m.p(s+2,g-h-1,'^^'); ini(m,s+5,'a',g-h-1); m.c[s+2][g-h-1]='^'
    x=m.piso(7); ini(m,x+4); 
    if e>=3: bloco(m,x+5,2,2); ini(m,x+3,'v')
def combate(m,e):
    g=m.g; x=m.piso(17); m.p(x+3,g-3,'===='); m.p(x+10,g-3,'===='); m.p(x+7,g-6,'CPC'); L_=[('a',6),('a',13)]+([('v',9)] if e>1 else [])+([('d',11)] if e>2 else [])+([('s',15)] if e>3 else [])
    for k,a in L_: ini(m,x+a,k)
    if e>2: ini(m,x+12,'a',g-4)
    m.moedas(x+3,g-4,4); m.moedas(x+10,g-4,4)
T=dict(plano=plano,ladeira=ladeira,degraus=degraus,buracos=buracos,moveis=moveis,quedas=quedas,ponte=ponte,molas=molas,tunel=tunel,espinhos=espinhos,jatos=jatos,esteira=esteira,sobe=sobe,lago=lago,pedras=pedras,torre=torre,grutas=grutas,caixas=caixas,ilhas=ilhas,nuvens=nuvens,rio_lava=rio,muralha=muralha,combate=combate,
 ponte_agua=lambda m,e:ponte(m,e,'w'),ponte_lava=lambda m,e:ponte(m,e,'~'),pedras_lava=lambda m,e:pedras(m,e,'~'),moveis_lava=lambda m,e:moveis(m,e,'~'),quedas_lava=lambda m,e:quedas(m,e,'~'),esteira_lava=lambda m,e:esteira(m,e,'~'),pedras_nada=lambda m,e:pedras(m,e,None))
# ------------------------------------------------------------- segredos: cada um guarda uma joia
def s_alto(m,j):
    """a escada de blocos some no alto da tela; as moedas apontam para cima"""
    g=m.g; x=m.piso(14); m.p(x+2,g-3,'==='); m.p(x+6,g-6,'==='); m.p(x+10,g-9,'===') if g>12 else None; y=g-10 if g>12 else g-7; X=x+(11 if g>12 else 7); [livre(m,x+4+k,g-5-k) for k in range(3)]; j(X,y); ini(m,x+9)
def s_porao(m,j):
    """o buraco com moedas descendo não mata: leva a uma sala escondida"""
    m.rampa(-(m.g-14)) if m.g>14 else None; g=m.g; F_=g+6; m.piso(3); x=m.vazio(3); m.bl(x,F_,3,A-F_,'#'); [livre(m,x+1,g-2+k) for k in range(6)]; w=12; s=m.piso(w); m.bl(s,F_-3,w,3,'.'); m.moedas(s+2,F_-1,5); ini(m,s+6,'a',F_-1); j(s+w-4,F_-2); m.bl(s+w-1,g,1,F_-g,'H'); ini(m,s+5); m.piso(3)
def s_mola(m,j):
    """a mola lança até o esconderijo acima da tela"""
    g=m.g; x=m.piso(13); m.p(x+3,g-1,'E'); m.p(x+6,g-8,'####'); j(x+8,g-9); m.p(x+5,g-10,''); [livre(m,x+3,g-4-k*2) for k in range(3)]; ini(m,x+10)
def s_muro(m,j):
    """alcova atrás do muro: só vê quem olha para trás depois de passar por cima"""
    g=m.g; m.piso(2); m.p(m.x-1,g-2,'='); s=m.piso(2); bloco(m,s,4,2); x=m.piso(8); m.bl(x,g-6,6,1,'#'); j(x+1,g-2); m.moedas(x+2,g-7,3); ini(m,x+6); m.piso(2)
def s_vao(m,j):
    """a joia flutua no meio do vão, na curva exata de um pulo correndo"""
    g=m.g; m.piso(5); w=5; x=m.vazio(w); raso(m,x,w,3); m.p(x+w-1,g+1,'='); j(x+2,g-4); livre(m,x,g-3); livre(m,x+4,g-3); x=m.piso(5); ini(m,x+3)
def s_ilha(m,j):
    """ilha afastada, alcançada por plataformas que caem"""
    g=m.g; x=m.piso(15); m.p(x+1,g-3,'=='); m.p(x+4,g-5,'Q'); m.p(x+7,g-7,'Q'); m.p(x+10,g-8,'###'); j(x+11,g-9); livre(m,x+4,g-7); livre(m,x+7,g-9); ini(m,x+8)
def s_tijolo(m,j):
    """sala fechada por cima: entre pela lateral, subindo nos blocos"""
    g=m.g; x=m.piso(14); m.p(x+1,g-3,'BB'); m.p(x+4,g-5,'########'); m.p(x+6,g-9,'######'); j(x+10,g-6); m.moedas(x+6,g-6,3); ini(m,x+7); ini(m,x+12)
def s_corda(m,j):
    """a plataforma móvel passa perto da joia no alto do percurso"""
    g=m.g; x=m.piso(14); m.p(x+2,g-3,'=='); m.p(x+6,g-5,'V'); j(x+9,g-9); m.p(x+8,g-8,'==='); livre(m,x+6,g-8); ini(m,x+5); ini(m,x+11)
SEG=[s_alto,s_porao,s_mola,s_vao,s_muro,s_ilha,s_tijolo,s_corda]
# ------------------------------------------------------------- momentos marcantes: um por fase
def x_disparada(m):
    """pista longa: quem não solta a corrida cruza o vão gigante; quem erra cai na rota de baixo e volta"""
    g=m.g=min(m.g,17) if m.g<=17 else m.g; m.rampa(-(m.g-16)) if m.g>16 else None; g=m.g; x=m.piso(22); m.moedas(x+2,g-1,18); w=8; v=m.vazio(w); pulo(m,v,g,w); m.bl(v,g+4,w,A-g-4,'#'); m.p(v+w-2,g+3,'##'); m.p(v+w-1,g+2,'#'); m.moedas(v+1,g+3,4); m.p(v+5,g+1,'==') ; x=m.piso(9); m.p(x+3,g-4,'CCC'); ini(m,x+6)
def x_piramide(m):
    """pirâmide enorme com vigias nos degraus e prêmio no topo"""
    g=m.g; n=3; m.piso(2)
    for k in range(n): m.g-=2; x=m.piso(4); ini(m,x+2) if k!=1 else m.moedas(x,m.g-1,4)
    m.g-=1; x=m.piso(6); m.p(x+1,m.g-4,'CPPC'); m.moedas(x,m.g-1,6)
    for k in range(n): m.g+=2; x=m.piso(4); ini(m,x+2,'v') if k==1 else m.moedas(x,m.g-1,3)
    m.g=g; m.piso(4)
def x_ponte_cai(m):
    """a ponte desaba atrás de você"""
    g=m.g; m.piso(4); n=8; x=m.vazio(n*3+1); fundo(m,x,n*3+1,m.liq,2)
    for k in range(n): m.p(x+1+k*3,g-[1,1,2,2,3,2,1,1][k],'Q'); livre(m,x+1+k*3,g-[1,1,2,2,3,2,1,1][k]-2)
    m.piso(7); m.moedas(m.x-6,g-1,5)
def x_carrossel(m):
    """elevadores em fila, cada um num ritmo"""
    g=m.g; m.piso(4); x=m.vazio(20); fundo(m,x,20,m.liq,2); m.p(x+2,g-1,'V'); m.p(x+6,g-3,'==') ; m.p(x+10,g-2,'V'); m.p(x+13,g-4,'=='); m.p(x+17,g-1,'V'); m.moedas(x+6,g-4,2); m.moedas(x+13,g-5,2); [livre(m,x+k,g-7) for k in(2,10,17)]; m.piso(6); ini(m,m.x-2)
def x_molas_ceu(m):
    """trampolins até o céu de moedas"""
    g=m.g; x=m.piso(24); [m.p(x+3+k*7,g-1,'E') for k in range(3)]; [m.moedas(x+2+k*7,g-9,5,True) for k in range(3)]; m.p(x+6,g-7,'==='); m.p(x+13,g-7,'==='); m.p(x+20,g-6,'==='); m.moedas(x+20,g-7,3); ini(m,x+7,'a',g-8); ini(m,x+15); ini(m,x+21)
def x_queda(m):
    """mergulho num poço de moedas e saída pela gruta"""
    m.rampa(-(m.g-11)) if m.g>14 else None; g=m.g=min(m.g,14); m.piso(5); b=min(20,g+7); x=m.vazio(4); m.bl(x,b,4,A-b,'#'); [m.moedas(x+1,g+k,2) for k in range(0,b-g,1)]; w=9; s=m.piso(w); m.bl(s,b-4,w,4,'.'); m.g=b; ini(m,s+5); m.moedas(s+1,b-1,3); m.piso(5); x=m.x; ini(m,x-2)
def x_corredor(m):
    """corredor de jatos e plataformas: por baixo no tempo certo, por cima no salto"""
    g=m.g; m.piso(4); x=m.piso(22); ant=None
    for k in range(4): c=min((x+3+k*5,x+4+k*5),key=lambda q:0 if ant is None else abs((ant-fase_jato(q))%180-60)); ant=fase_jato(c); m.p(c,g-1,'!'); livre(m,c+2,g-1)
    m.p(x+1,g-3,'=='); m.p(x+5,g-6,'===='); m.p(x+11,g-6,'===='); m.p(x+17,g-5,'==='); m.moedas(x+5,g-7,4); m.moedas(x+11,g-7,4); ini(m,x+13,'a',g-7); m.piso(5)
def x_emboscada(m):
    """roda de inimigos com prêmio no centro"""
    g=m.g; x=m.piso(24); bloco(m,x+3,2,2); bloco(m,x+19,2,2); m.p(x+7,g-3,'==='); m.p(x+14,g-3,'==='); m.p(x+10,g-6,'===='); m.p(x+11,g-10,'PC') if g>12 else m.p(x+11,g-9,'PC'); [ini(m,x+k,q) for k,q in((7,'a'),(11,'a'),(15,'d'),(17,'a'))]; ini(m,x+12,'v',g-7); m.moedas(x+10,g-7,4)
def x_andares(m):
    """três andares, três jeitos de passar"""
    g=m.g; m.piso(3); x=m.piso(24); m.p(x,g-3,'=='); m.p(x+3,g-5,'#'*8); m.p(x+13,g-5,'#'*8); m.p(x+8,g-8,'=='); m.p(x+5,g-11 if g>13 else 3,'') ; m.p(x+11,g-9,'='*8); m.moedas(x+11,g-10,8); m.moedas(x+4,g-6,4); m.moedas(x+14,g-6,5); ini(m,x+6); ini(m,x+15); ini(m,x+9,'a',g-6); ini(m,x+19,'a',g-6); ini(m,x+16,'v',g-10); m.piso(3)
def x_abismo(m):
    """ilhas minúsculas sobre o abismo, no ritmo certo"""
    g=m.g; m.piso(5)
    for k in range(5): v=m.vazio(3); fundo(m,v,3,m.liq,3); pulo(m,v,m.g,3) if k in(0,4) else None; m.g=max(11,min(20,m.g+[-1,-1,0,1,1][k])); x=m.piso(3); ini(m,x,'v',m.g-4) if k==2 else m.moedas(x,m.g-1,3)
    v=m.vazio(2); fundo(m,v,2,m.liq,3); m.g=g; m.piso(5)
def x_caixotes(m):
    """depósito: empilhado em escada, cheio de caixas"""
    g=m.g; x=m.piso(22); [m.p(x+2+k,g-1-j,'S') for k in range(4) for j in range(k+1)]; m.p(x+6,g-4,'BBCPCBB'); [m.p(x+13+k,g-1-j,'S') for k in range(4) for j in range(4-k)]; ini(m,x+8); ini(m,x+11); ini(m,x+9,'a',g-5); m.moedas(x+7,g-7,5); m.p(x+18,g-5,'CC')
def x_vales(m):
    """montanha-russa: escorregue e derrube a fila"""
    for k in range(2):
        d=3 if m.g>13 else 2; m.rampa(-d); x=m.piso(4); m.moedas(x,m.g-1,4); X=m.x; m.rampa(d); [livre(m,X+q,m.g-d-1+q) for q in range(d)]; x=m.piso(8); [ini(m,x+2+q*2) for q in range(2+k)]; m.p(x+3,m.g-5,'CPC') if k==0 else None
    m.piso(3)
def x_torres(m):
    """duas torres e um salto de fé que é seguro"""
    g=m.g; x=m.piso(8); m.p(x+1,g-3,'==='); m.p(x+5,g-6,'==='); s=m.piso(3); bloco(m,s,7,3); m.moedas(s,g-8,3); x=m.piso(6); m.moedas(x+1,g-9,4,True); ini(m,x+3); s=m.piso(3); bloco(m,s,4,3); ini(m,s+1,'a',g-5); m.p(x+1,g-3,'=='); m.piso(5); m.moedas(m.x-5,g-1,4)
def x_escalada(m):
    """parede viva: suba pelas prateleiras com inimigos"""
    g=m.g; x=m.piso(11); m.p(x+1,g-3,'===='); m.p(x+6,g-5,'===='); ini(m,x+8,'a',g-6); m.moedas(x+1,g-4,3); s=m.piso(5); bloco(m,s,6,5); m.p(s+1,g-10,'CPC'); m.moedas(s,g-7,5); x=m.piso(6); ini(m,x+4); m.p(x+1,g-3,'==')
MOM=[x_disparada,x_piramide,x_ponte_cai,x_carrossel,x_molas_ceu,x_queda,x_corredor,x_emboscada,x_andares,x_abismo,x_caixotes,x_vales,x_torres,x_escalada]
MODELO=None
def respiro(m,k=0):
    """pausa entre desafios: caixa de poder, moedas, vista"""
    g=m.g; x=m.piso(9); [lambda:(m.p(x+3,g-4,'CPC'),m.moedas(x+3,g-5,3)),lambda:(m.p(x+3,g-3,'==='),m.moedas(x+3,g-4,3),m.p(x+4,g-7,'P')),lambda:(m.moedas(x+1,g-2,7,True),m.p(x+4,g-6,'C'))][k%3]()

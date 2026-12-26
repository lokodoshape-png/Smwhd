"""Montador de fases. Cada trecho é desenhado à mão e recebe variações; a saída é um arquivo de texto editável."""
import random,json
A=24
class M:
    def __init__(s,sem,tema='colinas',tipo='fase',nome='',difi=0,chao=19):
        s.r=random.Random(sem); s.c=[]; s.g=chao; s.i=[]; s.h=dict(tema=tema,tipo=tipo,nome=nome); s.d=difi; s.ped=[]; s.req=set(); s.opc=set(); s.jo=0; s.obs=[]; s.vivos=[]
    @property
    def x(s): return len(s.c)
    def col(s,n=1,g=None,oco=None):
        """n colunas de chão na altura g (None = buraco)"""
        for _ in range(n): c=['.']*A; [c.__setitem__(y,'#') for y in range(g,A)] if g is not None else None; s.c.append(c)
    def piso(s,n): s.col(n,s.g); return s.x-n
    def vazio(s,n): s.col(n,None); return s.x-n
    def p(s,x,y,t):
        for k,ch in enumerate(t):
            if 0<=y<A and 0<=x+k<s.x: s.c[x+k][y]=ch
    def bl(s,x,y,w,h,ch): [s.p(x,y+k,ch*w) for k in range(h)]
    def ini(s,f,x,y=None,g=False): s.i.append((f,x,s.g-1 if y is None else y,g))
    def moedas(s,x,y,n,arco=False): [s.p(x+k,y-(0 if not arco else min(k,n-1-k,2)),'o') for k in range(n)]
    def joia(s,x,y):
        if s.jo<3: s.jo+=1; s.p(x,y,str(s.jo)); return True
    def pedestal(s,k,x=None): x=s.piso(5)+2 if x is None else x; s.p(x,s.g-1,'T'); s.ped.append((x,k)); return x
    def muda(s,lim=(11,20)):
        d=s.r.choice([-2,-1,1,2]); 
        if not lim[0]<=s.g+d<=lim[1]: d=-d
        s.rampa(d)
    def rampa(s,d):
        """d>0 desce, d<0 sobe, com rampas de 45 graus"""
        for _ in range(abs(d)):
            if d<0: s.g-=1; s.col(1,s.g+1); s.c[-1][s.g]='/'
            else: s.col(1,s.g+1); s.c[-1][s.g]='\\'; s.g+=1
    def grava(s,id,extra={}):
        s.h.update(extra); s.h['id']=id; ls=[f'{k}={v}' for k,v in s.h.items()]
        if s.ped: ls.append('ped='+','.join(k for _,k in sorted(s.ped)))
        t=[''.join(s.c[x][y] for x in range(s.x)) for y in range(A)]
        if any('w' in l or 'c' in l for l in t): ls.append('agua=1')
        ls.append('habilidades_necessarias='+','.join(sorted(s.req))); ls.append('habilidades_opcionais='+','.join(sorted(s.opc)))
        ls.append('obstaculos='+','.join(sorted(set(s.obs)))); 
        for f,x,y,g in sorted(s.i,key=lambda e:e[1]): ls.append(f'inimigo={f} {x} {y}'+(' G' if g else ''))
        open(f'../jogo/fases/{id}.txt','w').write('\n'.join(ls+['---']+t)+'\n')
    def inicio(s): x=s.piso(9); s.p(x+3,s.g-1,'@')
    def fim(s): x=s.piso(12); s.p(x+6,s.g-1,'G')
    def bandeira(s): x=s.piso(5); s.p(x+2,s.g-1,'F')
# --- paredes por habilidade: (símbolo, nome, habilidade, altura)
PAR={'cabeludo':[('g','GELO_ESPECIAL'),('x','MATO_SECO')],'eletrico':[('Y','PORTA_ELETRICA')],'blindado':[('R','ROCHA_RACHADA')],'mineiro':[('J','TERRA_FOFA')],'mini':[('m','FRESTA')],'gigante':[('Z','ESTRUTURA_FRAGIL')]}
def parede(m,k,v=0,larg=2,alto=0):
    """parede até o teto com a passagem que só a habilidade abre"""
    ch,ob=PAR[k][v%len(PAR[k])]; m.obs.append(ob); m.piso(3); x=m.piso(larg); m.bl(x,alto,larg,m.g-alto,'#'); h={'mini':1,'gigante':3}.get(k,2); m.bl(x,m.g-h,larg,h,ch)
    if k=='eletrico' and v%2==0: m.p(x-2,m.g-1,'y'); m.obs.append('TERMINAL')
    m.piso(3); return x
if __name__=='__main__':
    m=M(1,'colinas','fase','Fase de Testes'); m.inicio(); m.piso(8); m.p(12,m.g-4,'BCPCB'); m.ini('cogumelo',15); m.moedas(11,m.g-6,7,True)
    m.rampa(-3); m.piso(5); m.ini('besouro',m.x-2); m.rampa(3); m.piso(3); m.vazio(3); m.piso(5); m.joia(m.x-3,m.g-5)
    m.pedestal('cabeludo'); m.ini('besouro',m.piso(6)+4); parede(m,'cabeludo',0); parede(m,'cabeludo',1); m.bandeira()
    m.pedestal('capa'); x=m.piso(26); m.moedas(x+4,m.g-2,14); m.vazio(7); 
    x=m.x-4; [m.moedas(x+k*3,7-k%2,2) for k in range(8)]; m.piso(26); m.p(m.x-14,8,'====='); m.joia(m.x-12,7); m.ini('abelha',m.x-6,m.g-4); m.bandeira()
    m.pedestal('eletrico'); m.ini('caranguejo',m.piso(9)+7); parede(m,'eletrico',0); parede(m,'eletrico',1); m.bandeira()
    m.pedestal('gelo'); m.ini('toupeira',m.piso(8)+6); x=m.vazio(8); m.bl(x,m.g+1,8,A-m.g-1,'~'); m.obs.append('LAVA'); m.bandeira()
    m.pedestal('blindado'); m.ini('caranguejo',m.piso(8)+6); parede(m,'blindado'); parede(m,'blindado'); m.bandeira()
    m.pedestal('ninja'); m.piso(3); x=m.piso(3); m.bl(x,m.g-5,3,5,'#'); m.moedas(x,m.g-7,3); m.ini('lanterna',m.piso(9)+6); m.bandeira()
    m.pedestal('mineiro'); parede(m,'mineiro',0,4); m.bandeira(); m.pedestal('submarino'); m.piso(2); x=m.x; m.col(26,A-1); m.bl(x,m.g,26,A-1-m.g,'w'); m.bl(x+9,0,9,m.g+1,'#'); m.bl(x+10,m.g+1,7,3,'c'); m.moedas(x+3,m.g+2,4); m.obs.append('CORRENTEZA'); m.ini('drone',x+22,m.g+2); m.bandeira()
    m.pedestal('mini'); parede(m,'mini',0,3); m.bandeira(); m.pedestal('gigante'); m.ini('besouro',m.piso(8)+4); m.ini('cogumelo',m.x-2,None,True); parede(m,'gigante'); m.p(m.x-1,m.g-5,'S'); m.joia(m.piso(4)+2,m.g-4)
    for f in ('cogumelo','toupeira','drone','vigia'): x=m.piso(7); m.ini(f,x+4,m.g-(5 if f in('drone','vigia') else 1))
    m.fim(); m.req=set(k for _,k in m.ped); m.grava('teste'); print(m.x)

"""As 126 fases: 14 por mundo. Cada uma tem lugar, hora do dia, mecânica própria, inimigos e marcos. Uso: mundos.py [id=semente ...]"""
import sys,random,json,os
sys.path.insert(0,'/home/claude/gera')
from fases import M,A,PAR,parede
from lugares import L as LUG
# ---------------------------------------------------------------- trechos
def ini(m,x,y=None,fam=None,g=False):
    f=fam or m.r.choice(m.pool); 
    if f in VOA: y=(m.g-1 if y is None else y)-(3 if f!='aranha' else 4)
    m.ini(f,x,y,g)
VOA=("abelha","morcego","lanterna","corvo","peixe","aranha","olho","morcristal","drone","raio","vigia","areia","morangovoa")
def D(m,a,b): return a+(b-a)*m.d
def plano(m,n=None):
    n=n or m.r.randint(9,13); x=m.piso(n); k=m.r.random()
    if k<.4: m.p(x+3,m.g-4,m.r.choice(['BCB','CPC','BCPCB','CBC','BBC'])); m.moedas(x+3,m.g-6,3)
    elif k<.7: m.moedas(x+2,m.g-m.r.choice([1,4]),6,True)
    else: m.p(x+3,m.g-3,'==='); m.p(x+6,m.g-5,'==='); m.moedas(x+6,m.g-6,3)
    ini(m,x+n-3); 
    if m.r.random()<D(m,.3,.95): ini(m,x+n-1)
def ladeira(m):
    d=m.r.choice([2,3]); s=-1 if m.g>15 else 1; m.piso(3); m.rampa(s*d); x=m.piso(6); ini(m,x+4); m.moedas(x+1,m.g-3,4); m.rampa(-s*d if m.r.random()<.6 else 0); m.piso(3)
def degraus(m):
    m.piso(2); n=m.r.randint(3,4); g=m.g
    for k in range(n): m.g=g-2*(k+1) if g-2*(k+1)>9 else m.g; x=m.piso(3); 
    m.moedas(x,m.g-2,3); ini(m,x+2)
    for k in range(n-1): m.g=min(g,m.g+2); m.piso(3)
    m.g=g; m.piso(3)
def buracos(m):
    m.piso(3); n=m.r.randint(3,5)
    for k in range(n):
        m.vazio(m.r.randint(2,3+(m.d>.5))); g=m.g; m.g=max(11,min(20,g+m.r.choice([-2,-1,0,1,2]))); x=m.piso(m.r.randint(3,5)); m.moedas(x,m.g-3,2)
        if k%2: ini(m,x+2)
    m.piso(3)
def moveis(m,lava=False):
    m.piso(4); x=m.vazio(9 if m.d<.4 else 14); w=m.x-x
    if lava: m.bl(x,m.g+2,w,A-m.g-2,'~')
    m.p(x+3,m.g-1,'M'); 
    if w>9: m.p(x+8,m.g-2,m.r.choice('VM')); m.p(x+11,m.g-1,'===')
    m.moedas(x+2,m.g-5,min(w-3,8)); m.piso(4); 
def quedas(m,lava=False):
    m.piso(4); w=m.r.choice([10,13]); x=m.vazio(w)
    if lava: m.bl(x,m.g+2,w,A-m.g-2,'~')
    for k in range(x+1,x+w-1,3): m.p(k,m.g-1-(m.r.randint(0,1)),'Q')
    m.moedas(x+1,m.g-4,w-3); m.piso(4)
def ponte(m,liq=None):
    m.piso(3); w=m.r.randint(10,14); x=m.vazio(w)
    if liq: k=1 if liq=='w' else 3; m.bl(x,m.g+k,w,A-m.g-k,liq)
    m.p(x,m.g,'='*(w//2-1)); m.p(x+w//2+1,m.g-(1 if m.d>.3 else 0),'='*(w-w//2-1)); ini(m,x+w//2-3); ini(m,x+w-3,m.g-2); m.moedas(x+2,m.g-4,5,True); m.piso(3)
def molas(m):
    x=m.piso(13); m.p(x+3,m.g-1,'E'); m.p(x+5,m.g-7,'#####'); m.moedas(x+5,m.g-8,5); m.joia(x+7,m.g-10); ini(m,x+10)
def tunel(m,ch='#'):
    m.piso(2); w=m.r.randint(13,18); x=m.piso(w); m.bl(x,0,w,m.g-4,ch); 
    for k in range(x+3,x+w-2,m.r.randint(4,6)): m.p(k,m.g-4,'##' if m.r.random()<.5 else '#') if m.d>.2 else None
    m.moedas(x+3,m.g-2,5); ini(m,x+7); ini(m,x+w-2); m.piso(2)
def espinhos(m):
    x=m.piso(4); n=2+int(m.d*2.5)
    for k in range(n): w=m.r.choice([2,2,3]); s=m.piso(w); m.p(s,m.g-1,'^'*w); s=m.piso(m.r.randint(3,5)); 
    m.moedas(x+4,m.g-4,6,True); ini(m,m.x-2)
def jatos(m):
    m.piso(4); n=2+int(m.d*2.5)
    for k in range(n): s=m.piso(5); m.p(s+1,m.g-1,'!'); m.moedas(s,m.g-1,1); m.moedas(s+3,m.g-1,1)
    m.piso(3); 
    if m.d>.5: ini(m,m.x-2)
def esteira(m,liq=None):
    m.piso(3); 
    for k in range(2+int(m.d*2)):
        w=m.r.randint(5,7); x=m.piso(w); c=m.r.choice('><') if k else '>'; m.p(x,m.g,c*w); m.moedas(x+1,m.g-3,3); 
        if k%2: ini(m,x+w-2)
        v=m.vazio(2 if m.d<.5 else 3); 
        if liq: m.bl(v,m.g+2,m.x-v,A-m.g-2,liq)
    m.piso(4)
def sobe(m):
    m.piso(4); x=m.vazio(8); m.bl(x+1,4,2,A-4,'u'); m.p(x+4,m.g-6,'====' ); m.moedas(x+4,m.g-7,4); m.bl(x+1,m.g+2,2,A-m.g-2,'u'); m.joia(x+5,m.g-9); m.p(x+6,m.g,'=='); m.p(x+3,m.g,'='); m.piso(5); ini(m,m.x-2)
def lago(m):
    m.piso(3); w=m.r.randint(14,18); x=m.x; m.col(w,A-2); m.bl(x,m.g+1,w,A-2-m.g-1,'w'); f=min(A-3,m.g+4)
    m.moedas(x+3,min(A-3,m.g+3),4); m.p(x+w//2,m.g+1,'=='); m.p(x+5,m.g,'=='); m.p(x+w-5,m.g,'=='); m.ini(m.r.choice(['peixe','polvo']),x+w-4,min(A-3,m.g+3)); 
    if m.d>.4: m.ini('peixe',x+6,min(A-3,m.g+3))
    m.piso(3)
def pedras(m,liq='w'):
    """travessia por pedras pequenas"""
    m.piso(3); w=0; x=m.x
    for k in range(4+int(m.d*2)):
        v=m.vazio(2+(m.r.random()<m.d)); k0=1 if liq=='w' else 2; m.bl(v,m.g+k0,m.x-v,A-m.g-k0,liq) if liq else None; s=m.piso(2); 
        if k%2: m.moedas(s,m.g-3,2)
    v=m.vazio(2); k0=1 if liq=='w' else 2; m.bl(v,m.g+k0,2,A-m.g-k0,liq) if liq else None; m.piso(3); ini(m,m.x-1)
def torre(m):
    """subida em zigue-zague e descida por escada"""
    m.piso(3); x=m.piso(13); t=m.g-13 if m.g>16 else 3; y=m.g-3; k=0
    while y>t+2: m.p(x+(1 if k%2==0 else 6),y,'=====' if m.d<.6 else '===='); m.moedas(x+(2 if k%2==0 else 7),y-1,2); y-=3; k+=1
    m.joia(x+(3 if k%2 else 8),y+1); m.p(x+12,y+4,'H'); [m.p(x+12,yy,'H') for yy in range(max(1,y+4),m.g)]; ini(m,x+9); m.piso(3)
def grutas(m):
    """dois caminhos: por cima, moedas; por baixo, inimigos"""
    m.piso(3); w=16; x=m.piso(w); m.bl(x+2,m.g-5,w-5,2,'#'); m.p(x,m.g-3,'=='); m.moedas(x+3,m.g-7,8); m.joia(x+w-5,m.g-7); ini(m,x+6); ini(m,x+11); m.p(x+7,m.g-6,'^') if m.d>.5 else None; m.piso(3)
def caixas(m):
    x=m.piso(12); m.p(x+2,m.g-1,'S'); m.p(x+3,m.g-2,'S'); m.p(x+3,m.g-1,'S'); m.p(x+4,m.g-1,'SSS'); m.p(x+4,m.g-2,'S'); m.p(x+5,m.g-5,'CPC'); m.moedas(x+5,m.g-7,3); ini(m,x+9); m.p(x+9,m.g-4,'BCB')
def ilhota(m,x,y):
    f=m.r.choice(m.pool)
    if f in('planta','torre','patrulha','raio'): f=next((k for k in m.pool if k in VOA and k!='raio'),'cogumelo') # atirador em ilha pequena trava o caminho
    ini(m,x,y,f)
def ilhas(m):
    m.piso(4); y=m.g-1
    for k in range(4+int(m.d*3)):
        m.vazio(m.r.randint(2,3)); w=m.r.randint(3,5); x=m.vazio(w); y=max(8,min(m.g+1,y+m.r.choice([-2,-1,1,2]))); m.p(x,y,'#'*w); m.p(x+1,y+1,'#'*(w-2)); m.moedas(x,y-2,w) if k%2==0 else ilhota(m,x+w-2,y-1)
        if k%3==2: m.joia(x+1,y-4)
    m.vazio(2); m.piso(4)
def nuvens(m):
    m.piso(3); x=m.vazio(16); y=m.g-1
    m.moedas(x+2,m.g-7,10)
    for k in range(x+1,x+15,3): m.p(k,y,m.r.choice(['Q','==','Q'])); y=max(9,min(m.g,y+m.r.choice([-2,-1,1])))
    m.piso(4)
def rio_lava(m):
    m.piso(3); w=m.r.choice([8,11]); x=m.vazio(w); m.bl(x,m.g+1,w,A-m.g-1,'~'); [m.p(k,m.g-(0 if m.d<.5 else m.r.randint(0,1)),'==') for k in range(x+2,x+w-1,4)]; m.moedas(x+1,m.g-4,w-2,True); m.piso(3); ini(m,m.x-1)
def muralha(m):
    x=m.piso(5); w=m.piso(3); h=m.r.choice([3,4]); m.bl(w,m.g-h,3,h,'#'); m.p(w-2,m.g-2,'=='); m.p(w,m.g-h-1,'^') if m.d>.7 else None; m.moedas(w,m.g-h-3,3); m.piso(4); ini(m,m.x-2); ini(m,m.x-1) if m.d>.4 else None
def combate(m):
    x=m.piso(15); m.p(x+3,m.g-4,'==='); m.p(x+9,m.g-4,'==='); [ini(m,x+k) for k in ((5,9,13) if m.d>.3 else (6,12))]; m.p(x+6,m.g-6,'CPC'); m.ini(m.r.choice([f for f in m.pool if f not in VOA] or ['cogumelo']),x+12,None,True) if m.d>.45 else None
def poder(m,k=None,passa=2):
    """apresenta uma forma e pede que ela seja usada na hora"""
    k=k or m.r.choice(m.pod)
    m.pedestal(k); m.req.add(k)
    if k in PAR: ini(m,m.piso(6)+4); [parede(m,k,i,3 if k=='mineiro' else 2) for i in range(passa)]
    elif k=='ninja': m.piso(3); x=m.piso(3); m.bl(x,m.g-5,3,5,'#'); m.moedas(x,m.g-7,3); m.piso(4); m.vazio(5); ini(m,m.piso(5)+3)
    elif k=='nuvem': m.piso(3); m.vazio(7); x=m.piso(5); m.moedas(x-5,m.g-5,5,True); m.vazio(7); ini(m,m.piso(5)+3)
    elif k=='gelo': ini(m,m.piso(5)+3); x=m.vazio(7); m.bl(x,m.g+1,7,A-m.g-1,'~'); m.moedas(x+1,m.g-3,5); m.piso(4)
    elif k=='capa': x=m.piso(24); m.moedas(x+4,m.g-2,14); m.vazio(6); x=m.x-5; [m.moedas(x+j*3,8-j%2,2) for j in range(5)]; m.piso(18); m.p(m.x-12,8,'====='); m.joia(m.x-10,7)
    elif k=='submarino': m.piso(2); x=m.x; m.col(22,A-1); m.bl(x,m.g,22,A-1-m.g,'w'); m.bl(x+8,0,7,m.g+1,'#'); m.bl(x+9,m.g+1,5,min(3,A-2-m.g),'c'); m.moedas(x+3,m.g+2,4); m.ini('peixe',x+18,m.g+2)
def chave(m):
    """chave do portal secreto, no alto"""
    x=m.piso(14); m.p(x+5,m.g-1,'E'); m.p(x+7,m.g-7,'###'); m.p(x+8,m.g-8,'K'); ini(m,x+10)
def portal(m): x=m.piso(9); m.p(x+3,m.g-3,'==='); m.p(x+4,m.g-4,'D'); 
T=dict(plano=plano,ladeira=ladeira,degraus=degraus,buracos=buracos,moveis=moveis,quedas=quedas,ponte=ponte,molas=molas,tunel=tunel,espinhos=espinhos,jatos=jatos,esteira=esteira,sobe=sobe,lago=lago,pedras=pedras,torre=torre,grutas=grutas,caixas=caixas,ilhas=ilhas,nuvens=nuvens,rio_lava=rio_lava,muralha=muralha,combate=combate,
 ponte_agua=lambda m:ponte(m,'w'),ponte_lava=lambda m:ponte(m,'~'),pedras_lava=lambda m:pedras(m,'~'),moveis_lava=lambda m:moveis(m,True),quedas_lava=lambda m:quedas(m,True),esteira_lava=lambda m:esteira(m,'~'),pedras_nada=lambda m:pedras(m,None))
# ---------------------------------------------------------------- mundos
INI=[['cogumelo','cogumelo','besouro','abelha','lesma','planta'],['escaravelho','escorpiao','areia','toupeira','corvo','escorpiao'],['pinguim','lobo','morcego','besouro','lobo'],['lanterna','esqueleto','aranha','corvo','esqueleto','olho'],['caranguejo','brasa','morcego','esqueleto','caranguejo'],['abelha','raio','corvo','vigia','cogumelo','planta'],['quartzo','morcristal','slime','lesma','slime'],['drone','patrulha','torre','vigia','patrulha'],['cavaleiro','olho','moranguinho','morangovoa','moranguinho','mimico']]
CAV=['morcego','toupeira','slime','lesma']
POD=[['cabeludo','capa'],['mineiro','mini'],['gelo','cabeludo'],['ninja','eletrico'],['blindado','gelo'],['nuvem','capa'],['gigante','eletrico'],['eletrico','blindado','mini'],['cabeludo','gelo','eletrico','blindado','ninja','mineiro','gigante']]
CHF=['trollzito','moneycoach','climatico','teorico','ragegamer','guruzinha','haterzinho','botnet','rainha']; MIN=['cogumelo','escaravelho','pinguim','lanterna','caranguejo','abelha','quartzo','vigia','cavaleiro']
SOLO=['pedra','pedra','cristal','pedra','pedra','ceu','pedra','pedra','cristal']
# n -> (lugar 1..9, nome próprio ou None, mecânicas, hora ou None, marcas extras)
F=[
{1:(1,None,'ladeira plano molas'),2:(2,None,'molas degraus buracos'),3:(5,'Porões do Carvalho','tunel grutas espinhos',None,'escuro solo=pedra'),4:(4,None,'moveis molas sobe',None,'vento=.9'),5:(5,'Forte da Raiz Velha','muralha espinhos moveis','noite'),6:(3,None,'pedras lago ponte_agua'),7:(6,'Cabana dos Cipós Sussurrantes','torre quedas grutas','noite'),8:(7,None,'molas nuvens plano','manha'),9:(4,'Acima do Moinho','ilhas nuvens moveis','manha'),11:(2,'Clareira dos Vaga-Lumes','quedas molas torre','noite'),12:(6,'Copa das Árvores','ilhas torre quedas','tarde'),13:(1,'Piquenique das Moedas','',''),14:(8,None,'ponte ladeira quedas')},
{1:(1,None,'ladeira degraus plano',None,'vento=.8'),2:(2,None,'lago pedras ponte_agua'),3:(6,None,'tunel grutas esteira',None,'escuro solo=pedra'),4:(3,None,'ponte moveis quedas'),5:(5,'Forte dos Hieróglifos','muralha jatos espinhos','noite'),6:(4,None,'degraus torre caixas'),7:(5,'Tumba das Portas Tortas','torre quedas espinhos','noite','escuro'),8:(7,None,'moveis plano ponte'),9:(3,'Tapetes ao Vento','ilhas moveis sobe','tarde','vento=1'),11:(2,'Oásis Escondido','lago torre molas','noite'),12:(6,'Veio de Âmbar','grutas esteira jatos','','escuro solo=deserto'),13:(4,'Feira das Moedas','','tarde'),14:(8,None,'buracos quedas ladeira',None,'vento=1.1')},
{1:(1,None,'degraus plano caixas'),2:(2,None,'plano espinhos ponte_agua',None,'gelo'),3:(4,None,'tunel grutas jatos',None,'escuro solo=cristal gelo'),4:(5,None,'moveis ilhas ponte'),5:(8,None,'muralha espinhos esteira'),6:(3,None,'ladeira buracos plano',None,'vento=1'),7:(1,'Chalé da Última Vela','torre quedas grutas','noite','escuro'),8:(6,None,'quedas buracos muralha',None,'gelo'),9:(7,None,'ilhas nuvens moveis'),11:(2,'Sob o Gelo','lago jatos lago','noite'),12:(6,'Fenda sem Fundo','buracos quedas torre','noite','gelo'),13:(3,'Guerra de Neve','','manha'),14:(7,'Trilha da Aurora','sobe ponte ladeira','noite')},
{1:(1,None,'ponte_agua pedras lago'),2:(2,None,'degraus molas plano'),3:(7,None,'tunel grutas espinhos',None,'escuro solo=pedra'),4:(3,None,'muralha plano caixas'),5:(8,None,'torre moveis espinhos'),6:(5,None,'torre degraus grutas'),7:(4,None,'quedas torre grutas',None,'escuro'),8:(6,None,'quedas nuvens buracos'),9:(8,'Telhados da Meia-Noite','ilhas moveis ponte','noite'),11:(2,'Bosque Virado','sobe quedas molas','noite'),12:(5,'Seção Proibida','torre jatos quedas','noite','escuro'),13:(3,'Festa dos Fantasmas','','noite'),14:(1,'Pântano ao Amanhecer','pedras lago moveis','manha')},
{1:(1,None,'plano ladeira jatos'),2:(4,None,'ponte_lava pedras_lava moveis_lava'),3:(2,None,'tunel grutas jatos',None,'escuro solo=pedra'),4:(3,None,'esteira_lava moveis_lava caixas'),5:(7,None,'muralha moveis_lava espinhos'),6:(5,None,'jatos quedas_lava rio_lava'),7:(6,'Barraca do Mineiro Perdido','torre quedas grutas','noite','escuro'),8:(6,None,'esteira grutas espinhos'),9:(5,'Sobre a Fumaça','ilhas sobe quedas_lava','tarde'),11:(8,None,'jatos rio_lava pedras_lava'),12:(2,'Espelho Negro','quedas_lava torre esteira_lava','noite'),13:(1,'Moedas de Brasa','','tarde'),14:(4,'Correnteza de Fogo','pedras_lava ponte_lava jatos','noite')},
{1:(1,None,'ilhas molas plano'),2:(2,None,'ponte_agua lago sobe'),3:(5,'Cripta do Meio-Dia','tunel grutas moveis','noite','escuro solo=pedra'),4:(4,None,'sobe ilhas degraus',None,'vento=.8'),5:(3,None,'muralha sobe moveis',None,'vento=1'),6:(6,None,'moveis nuvens ilhas'),7:(8,'Salão dos Ventos Mudos','torre quedas nuvens','noite','escuro'),8:(5,None,'moveis buracos caixas'),9:(7,None,'nuvens ponte quedas'),11:(1,'Jardim sob a Lua','molas ilhas sobe','noite'),12:(3,'Olho do Furacão','ilhas sobe nuvens','tarde','vento=1.2'),13:(6,'Chuva de Moedas','','manha'),14:(8,None,'ilhas torre nuvens')},
{1:(1,None,'degraus plano espinhos'),2:(2,None,'lago ponte_agua pedras'),3:(3,None,'tunel esteira grutas',None,'escuro solo=pedra'),4:(5,None,'molas sobe plano'),5:(4,None,'muralha torre espinhos'),6:(8,None,'ponte quedas moveis'),7:(6,'Casa dos Reflexos','quedas torre grutas','noite','escuro'),8:(7,None,'jatos caixas degraus'),9:(8,'Cristais à Deriva','ilhas moveis nuvens','noite'),11:(6,None,'buracos quedas sobe'),12:(2,'Nascente de Quartzo','lago jatos torre','noite','escuro'),13:(5,'Coral das Moedas','',''),14:(1,'Prismas da Alvorada','ladeira grutas molas','manha')},
{1:(1,None,'degraus plano caixas'),2:(2,None,'lago ponte_agua jatos'),3:(6,None,'tunel esteira grutas',None,'escuro solo=pedra'),4:(3,None,'esteira combate moveis'),5:(7,None,'muralha moveis ponte'),6:(4,None,'jatos espinhos esteira'),7:(5,None,'torre moveis quedas',None,'escuro'),8:(8,None,'esteira_lava jatos caixas'),9:(7,'Zepelins de Ferro','ilhas moveis sobe','tarde'),11:(1,'Oficina Secreta','torre esteira molas','noite'),12:(8,'Reator Aberto','jatos esteira_lava quedas_lava','noite'),13:(3,'Linha de Moedas','',''),14:(2,'Comportas de Cobre','pedras lago esteira','tarde')},
{1:(1,None,'ilhas plano moveis'),2:(2,None,'sobe molas nuvens'),3:(3,'Porão das Memórias','tunel jatos grutas','noite','escuro solo=pedra'),4:(4,None,'torre quedas moveis'),5:(6,None,'muralha espinhos combate'),6:(5,None,'ponte buracos ilhas',None,'vento=.9'),7:(3,None,'torre quedas grutas',None,'escuro'),8:(7,None,'pedras molas espinhos'),9:(5,'Cometas de Geleia','ilhas nuvens sobe','noite'),11:(2,'Raiz do Infinito','quedas ilhas torre','noite'),12:(4,'O Último Minuto','jatos quedas esteira','noite','vento=1'),13:(7,'Sobremesa Real','','tarde'),14:(8,None,'muralha combate rio_lava')}]
CAST=['Estúdio do Grito','Pirâmide do Curso','Observatório das Quatro Estações','Arquivo das Raízes Ocultas','Coliseu da Caldeira','Santuário do Brilho Celeste','Catedral dos Ecos','Fundição dos Autômatos','Trono da Rainha']
MARCO=[['g_colinas_arvore1','g_colinas_arvore2','g_colinas_cerca'],['g_deserto_palmeira','g_deserto_templo','g_deserto_pilar','g_deserto_coluna','g_deserto_iglu'],['g_gelo_pinheiro','g_gelo_cogumelo','g_gelo_pedras','g_gelo_arvore'],['g_sombra_arvore','g_sombra_cipo','g_sombra_arco','g_sombra_pinheiro'],['g_lava_dolmen','g_lava_rocha','g_lava_corrente','g_lava_coluna'],['g_colinas_arvore2','g_deserto_coluna','g_ceu_ilha1'],['g_cristal_c4','g_cristal_c2','g_cristal_torre','g_cristal_c1'],['g_metal_eng','g_metal_forno','g_metal_cano','g_metal_mesa'],['g_final_casa1','g_final_torre','g_final_portal','g_final_casa2']]
def arena_(m,w,chefe,mini):
    """arena própria de cada chefe"""
    m.bandeira(); m.p(m.piso(4)+1,m.g-4,'P'); n=26; x=m.piso(n); a=x+1; b=x+n-1; g=m.g; q=lambda dx,dy,s:m.p(x+dx,g-dy,s)
    if mini: q(5,4,'===='); q(17,4,'====')
    elif w==0: q(4,4,'===='); q(18,4,'===='); q(11,7,'====')
    elif w==1: m.bl(x+1,g-1,3,1,'#'); m.bl(x+n-4,g-1,3,1,'#'); q(7,4,'==='); q(16,4,'===')
    elif w==2: q(4,4,'====='); q(17,4,'====='); m.h['gelo']=1
    elif w==3: q(3,3,'===='); q(11,5,'===='); q(19,3,'====')
    elif w==4: q(6,4,'==='); q(17,4,'===')
    elif w==5: q(3,4,'==='); q(9,6,'==='); q(15,6,'==='); q(20,4,'===')
    elif w==6: q(5,4,'======'); q(15,4,'======')
    elif w==7: q(9,4,'========'); m.p(x+4,g,'>>>>'); m.p(x+18,g,'<<<<')
    elif w==8: q(4,4,'===='); q(18,4,'====')
    m.h['arena']=f'{a} {b}'; m.h['chefe']=chefe; m.piso(5); m.bl(m.x-3,g-14,3,14,'#')
def faz(w,n,sem):
    r=random.Random(sem*977+w*100+n); b=LUG[w][0]; id=f'{w+1}-{n}'; dif=min(1,w*.095+{1:0,2:.03,3:.06,4:.09,5:.14,6:.13,7:.16,8:.18,9:.2,10:.22,11:.26,12:.3,13:0,14:.1}[n])
    if n==10: lug,nome,mec,hora,ex=9,CAST[w],'muralha '+['espinhos moveis','jatos espinhos','quedas espinhos','torre quedas','moveis_lava jatos','sobe ilhas','torre espinhos','esteira_lava jatos','rio_lava jatos'][w],None,''
    else: t=F[w][n]+(None,''); lug,nome,mec=t[:3]; hora=t[3]; ex=t[4] if len(t)>4 else ''; ex=ex or ''
    ln,lh,_=LUG[w][1][lug-1]; nome=nome or ln; hora=lh if hora is None else hora
    tipo={3:'caverna',5:'forte',7:'casa',9:'ar',10:'castelo',11:'secreta',12:'secreta',13:'bonus'}.get(n,'fase')
    m=M(sem*31+w*100+n,b,tipo,nome,dif); m.pool=list(INI[w]); m.pod=POD[w]; m.h['fundo']=f'{w+1}_{lug}'
    if tipo=='caverna': m.pool=CAV+[f for f in INI[w] if f not in VOA][:2]
    if tipo=='casa': m.pool=['lanterna','esqueleto','lanterna','mimico']+INI[w][:1]
    if hora: m.h['hora']=hora
    for e in ex.split(): k,_,v=e.partition('='); m.h[k]=v or 1
    if tipo in('forte','castelo') and 'solo' not in m.h: m.h['solo']=SOLO[w]
    m.h['marcos']=','.join(r.sample(MARCO[w],3)); m.h['poder']=','.join(POD[w][:3]); mec=mec.split(); base=['plano','caixas','ladeira','degraus','buracos','combate','grutas','molas']
    if tipo in('ar',): base=['ilhas','nuvens','buracos','molas','plano']
    if tipo in('caverna','casa','forte','castelo'): base=['tunel','caixas','degraus','combate','espinhos','grutas']
    m.inicio()
    if tipo=='bonus':
        for k in range(4):
            x=m.piso(12); m.p(x+1,m.g-4,'CCCCC'); m.moedas(x,m.g-1,11); m.moedas(x+1,m.g-6,9,True); m.p(x+8,m.g-1,'E'); m.p(x+8,m.g-9,'===='); m.moedas(x+8,m.g-10,4); m.joia(x+9,m.g-11); m.vazio(2); m.muda()
        m.fim(); return m,id
    d0=m.d; seq=[]
    def usa(nome,k): m.d=max(0,min(1,d0+k)); seq.append(nome); T[nome](m); m.d=d0
    resto=[t for t in base if t not in mec]; r.shuffle(resto); pk=n in(2,4,6,8,11,14) or n in(5,10) and w>1
    # ato 1: apresenta a mecânica; ato 2: varia; ato 3: combina e aperta
    usa(resto[0],-.1); usa(mec[0],-.15); m.muda(); usa(mec[1],-.05); m.bandeira()
    if pk: poder(m,POD[w][(n+w)%len(POD[w])]); m.bandeira()
    usa(mec[2],0); usa(resto[1],0); m.muda()
    if n in(4,7): chave(m)
    usa(mec[0],.1)
    if tipo not in('forte','castelo') or w>3: m.bandeira(); usa(mec[1],.15); m.muda(); usa(resto[2],.1); usa(mec[2],.2)
    if w>=5 and tipo=='fase': usa(mec[0],.25)
    while m.jo<3: x=m.piso(7); m.p(x+2,m.g-4,'==='); m.joia(x+3,m.g-6)
    if n in(4,7): portal(m)
    if tipo in('forte','castelo'): arena_(m,w,CHF[w] if tipo=='castelo' else MIN[w],tipo=='forte')
    m.fim(); m.seq=seq; return m,id
if __name__=='__main__':
    S=json.load(open('sementes.json')) if os.path.exists('sementes.json') else {}
    for a in sys.argv[1:]: k,v=a.split('='); S[k]=int(v)
    ids=[]; mat=[]
    for w in range(9):
        for n in range(1,15): m,id=faz(w,n,S.get(f'{w+1}-{n}',1)); m.grava(id); ids.append(id); mat.append(dict(id=id,nome=m.h['nome'],lugar=m.h['fundo'],hora=m.h.get('hora','dia'),tipo=m.h['tipo'],trechos=getattr(m,'seq',[]),colunas=m.x,inimigos=len(m.i),poderes=sorted(m.req)))
    json.dump(S,open('sementes.json','w')); json.dump(ids,open('../jogo/fases/lista.json','w')); json.dump(mat,open('../jogo/fases/matriz.json','w'),ensure_ascii=False,indent=0)
    print(len(ids),'fases',sum(q['colunas'] for q in mat),'colunas',len(set(tuple(q['trechos']) for q in mat)),'sequências diferentes')

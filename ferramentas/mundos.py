"""As 126 fases: 14 por mundo. Cada uma tem lugar, hora do dia, mecânica própria, inimigos e marcos. Uso: mundos.py [id=semente ...]"""
import sys,random,json,os
sys.path.insert(0,'/home/claude/gera')
from fases import M,A,PAR,parede
from lugares import L as LUG
from trechos import *
def poder(m,k=None,passa=2):
    """apresenta uma forma e pede que ela seja usada na hora"""
    
    m.pedestal(k); m.req.add(k)
    if k in PAR: ini(m,m.piso(6)+4); [parede(m,k,i,3 if k=='mineiro' else 2) for i in range(passa)]
    elif k=='ninja': m.piso(3); x=m.piso(3); m.bl(x,m.g-5,3,5,'#'); m.moedas(x,m.g-7,3); m.piso(4); m.vazio(5); ini(m,m.piso(5)+3)
    elif k=='nuvem': m.piso(3); m.vazio(7); x=m.piso(5); m.moedas(x-5,m.g-5,5,True); m.vazio(7); ini(m,m.piso(5)+3)
    elif k=='gelo': ini(m,m.piso(5)+3); x=m.vazio(7); m.bl(x,m.g+1,7,A-m.g-1,'~'); m.moedas(x+1,m.g-3,5); m.piso(4)
    elif k=='capa': x=m.piso(24); m.moedas(x+4,m.g-2,14); m.vazio(6); x=m.x-5; [m.moedas(x+j*3,8-j%2,2) for j in range(5)]; m.piso(18); m.p(m.x-12,8,'====='); m.moedas(m.x-12,7,5)
    elif k=='submarino': m.piso(2); x=m.x; m.col(22,A-1); m.bl(x,m.g,22,A-1-m.g,'w'); m.bl(x+8,0,7,m.g+1,'#'); m.bl(x+9,m.g+1,5,min(3,A-2-m.g),'c'); m.moedas(x+3,m.g+2,4); m.ini('peixe',x+18,m.g+2)
def chave(m):
    """chave do portal secreto, no alto"""
    x=m.piso(14); m.p(x+5,m.g-1,'E'); m.p(x+7,m.g-7,'###'); m.p(x+8,m.g-8,'K'); ini(m,x+10)
def portal(m): x=m.piso(9); m.p(x+3,m.g-3,'==='); m.p(x+4,m.g-4,'D'); 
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
# roteiro de cada uma das 14 fases do mundo. a/b/c = as três mecânicas da fase; número = estágio (1 ensina, 2 pede, 3 combina, 4 cobra)
# S segredo com joia, F retorno, P poder, R respiro, X momento marcante, K chave, D portal, q combate, g grutas
ROT={1:'a1 R b1 S a2 q1 F b2 S c1 a3 S X',2:'a1 S a2 b1 F P b2 S c1 R F a3 S X',3:'a1 b1 S a2 F c1 b2 S R c2 F a3 S X',4:'c1 a1 S b1 K F P a2 S c2 F b3 D S X',5:'q1 a1 S b1 a2 F P b2 S c2 S',
 6:'b1 a1 S b2 F P c1 S a2 F X S b3',7:'a1 g1 S b1 F a2 K S c1 R F b3 D S X',8:'q1 a2 S b1 F P c1 S R a3 F X S c3',9:'a1 b1 S a2 F R c2 S F b3 F X S a4',10:'q2 a1 b1 F P a2 S c2 S F b3 S',
 11:'a2 S b1 b2 F P c2 S X F a4 S b3',12:'b2 a2 S c2 F b3 S R F X S c4',14:'g1 a1 S b1 F P c2 S X F a3 S b3'}
# relevo da fase: alturas-alvo do chão, em sequência
RELEVO=dict(serra=[19,16,18,14,17,13,17,19],sobe=[20,19,18,16,15,14,13,13],desce=[13,14,15,16,17,18,19,20],vale=[14,16,19,20,20,18,16,14],morro=[20,18,15,13,13,15,18,20],onda=[18,16,18,16,18,16,18,16],plato=[19,19,15,15,15,19,19,16])
# moedas que o verificador de alcance (--alcance) mostrou fora do caminho possivel
FORA=json.load(open('moedas_fora.json')) if os.path.exists('moedas_fora.json') else {}
def liga(m,alvo):
    """emenda dois trechos: rampa ou degraus, sempre com altura que o pulo parado alcança"""
    d=alvo-m.g
    if d==0: m.piso(1); return
    d=max(-3,min(3,d))
    if m.r.random()<.6: m.rampa(d)
    else:
        while m.g!=alvo and d: s=max(-2,min(2,d)); m.g+=s; d-=s; m.piso(2)
def teto(m,folga=7):
    """cavernas, casas e fortes ganham teto que acompanha o relevo"""
    hi=[]
    for x in range(m.x):
        c=m.c[x]; hi.append(next((y for y in range(A) if c[y]!='.'),m.g))
    lim=[min(hi[max(0,x-5):x+6]) for x in range(m.x)]
    esp=[any('E' in m.c[k] or 'u' in m.c[k] or 'V' in m.c[k] for k in range(max(0,x-8),min(m.x,x+9))) for x in range(m.x)]; ant=None
    for x in range(m.x):
        t=max(0,lim[x]-folga); t=0 if esp[x] else t; t=t-(t%2)+(1 if (x//7)%3==1 and t>2 else 0); t=min(t,max(0,hi[x]-5)) if hi[x]>0 else 0
        for y in range(t):
            if m.c[x][y]=='.': m.c[x][y]='#'
def limpa_inimigos(m):
    """ninguém nasce em cima do retorno, da largada nem na beira onde o pulo cai às cegas"""
    ban=[x for x in range(m.x) if any(ch in 'F@T' for ch in m.c[x])]; k=[]
    for f,x,y,g in m.i:
        if x>=m.x or any(abs(x-b)<5 for b in ban): continue
        if f not in VOA and 0<=y<A and x>1 and '#' not in ''.join(m.c[x][y+1:]) and '=' not in ''.join(m.c[x][y+1:]): continue
        if f not in VOA and m.c[x][y] not in '.o': y=next((q for q in range(y,0,-1) if m.c[x][q] in '.o'),y)
        if any(f==p[0] and abs(x-p[1])<2 and abs(y-p[2])<2 for p in k): continue
        k.append((f,x,y,g))
    m.i=k
def faz(w,n,sem):
    r=random.Random(sem*977+w*100+n); b=LUG[w][0]; id=f'{w+1}-{n}'; dif=min(1,w*.095+{1:0,2:.03,3:.06,4:.09,5:.14,6:.13,7:.16,8:.18,9:.2,10:.22,11:.26,12:.3,13:0,14:.1}[n])
    if n==10: lug,nome,mec,hora,ex=9,CAST[w],'muralha '+['espinhos moveis','jatos espinhos','quedas espinhos','torre quedas','moveis_lava jatos','sobe ilhas','torre espinhos','esteira_lava jatos','rio_lava jatos'][w],None,''
    else: t=F[w][n]+(None,''); lug,nome,mec=t[:3]; hora=t[3]; ex=t[4] if len(t)>4 else ''; ex=ex or ''
    ln,lh,_=LUG[w][1][lug-1]; nome=nome or ln; hora=lh if hora is None else hora
    tipo={3:'caverna',5:'forte',7:'casa',9:'ar',10:'castelo',11:'secreta',12:'secreta',13:'bonus'}.get(n,'fase')
    m=M(sem*31+w*100+n,b,tipo,nome,dif); m.pool=list(INI[w]); m.pod=POD[w]; m.h['fundo']=f'{w+1}_{lug}'; m.papel=dict(PAPEL[w]); m.liq='~' if 'lava' in mec or w==4 else ('w' if 'agua' in mec else None)
    if tipo=='caverna': m.papel=dict(CAVE,a=PAPEL[w]['a'] if w%2 else 'slime')
    if tipo=='casa': m.papel=dict(CASA)
    if hora: m.h['hora']=hora
    for e in ex.split(): k,_,v=e.partition('='); m.h[k]=v or 1
    if tipo in('forte','castelo') and 'solo' not in m.h: m.h['solo']=SOLO[w]
    m.h['marcos']=','.join(r.sample(MARCO[w],3)); m.h['poder']=','.join(POD[w][:3]); mec=mec.split()
    if tipo=='bonus':
        m.inicio()
        for k in range(4):
            x=m.piso(12); m.p(x+1,m.g-4,'CCCCC'); m.moedas(x,m.g-1,11); m.moedas(x+1,m.g-6,9,True); m.p(x+8,m.g-1,'E'); m.p(x+8,m.g-9,'===='); m.moedas(x+8,m.g-10,4); m.joia(x+9,m.g-11); m.vazio(2); m.muda()
        m.fim(); return m,id
    rel=RELEVO[list(RELEVO)[(w*2+n)%7]]; m.g=rel[0]; m.inicio(); seq=[]; sg=0; rot=ROT[n].split(); pd=POD[w][(n+w)%len(POD[w])]; ex_=(w>=3)+(w>=7)
    if n in(5,10) and w<2: rot.remove('P')
    for i,t in enumerate(rot):
        alvo=rel[min(7,i*8//len(rot))]
        if t not in('F','R'): liga(m,alvo)
        if t[0] in 'abc':
            e=min(4,int(t[1])+(1 if ex_ and int(t[1])>1 and i%2==0 else 0)); nm=mec['abc'.index(t[0])]; T[nm](m,e); seq.append(f'{nm}{e}')
        elif t[0]=='q': combate(m,min(4,int(t[1])+ex_)); seq.append('combate')
        elif t[0]=='g': grutas(m,min(3,int(t[1])+ex_)); seq.append('grutas')
        elif t=='S':
            if sg<3:
                op=[0,1,3,4,6,7,5,2]; f=SEG[op[(w*3+n*5+sg*3)%8]]
                if tipo in('caverna','casa','forte') and f in(s_mola,s_ilha): f=s_tijolo if sg%2 else s_muro
                n0=m.jo; f(m,lambda x,y:m.joia(x,y)); assert m.jo==n0+1,(id,f.__name__,m.jo,n0); sg+=1; seq.append(f.__name__)
        elif t=='F': m.bandeira()
        elif t=='P': poder(m,pd); m.bandeira(); seq.append('poder '+pd)
        elif t=='R': respiro(m,w+n+i); seq.append('respiro')
        elif t=='X': f=MOM[(n*5+w*3)%14]; f(m); seq.append(f.__name__)
        elif t=='K': chave(m)
        elif t=='D': portal(m)
    if tipo in('forte','castelo'): arena_(m,w,CHF[w] if tipo=='castelo' else MIN[w],tipo=='forte')
    m.fim(); limpa_inimigos(m)
    if tipo in('caverna','casa'): teto(m)
    for x,y in FORA.get(id,[]): m.c[x][y]='.' if m.c[x][y]=='o' else m.c[x][y]
    m.seq=seq; return m,id
if __name__=='__main__':
    S=json.load(open('sementes.json')) if os.path.exists('sementes.json') else {}
    for a in sys.argv[1:]: k,v=a.split('='); S[k]=int(v)
    ids=[]; mat=[]
    for w in range(9):
        for n in range(1,15): m,id=faz(w,n,S.get(f'{w+1}-{n}',1)); m.grava(id); ids.append(id); mat.append(dict(id=id,nome=m.h['nome'],lugar=m.h['fundo'],hora=m.h.get('hora','dia'),tipo=m.h['tipo'],trechos=getattr(m,'seq',[]),colunas=m.x,inimigos=len(m.i),poderes=sorted(m.req)))
    json.dump(S,open('sementes.json','w')); json.dump(ids,open('../jogo/fases/lista.json','w')); json.dump(mat,open('../jogo/fases/matriz.json','w'),ensure_ascii=False,indent=0)
    print(len(ids),'fases',sum(q['colunas'] for q in mat),'colunas',len(set(tuple(q['trechos']) for q in mat)),'sequências diferentes')

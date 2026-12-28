"""Fase tutorial (so na primeira jogatina, ou por Opcoes): o basico e uma sala para cada um dos 11 poderes. Gera fases/tutorial.txt e fases/tutorial.json"""
import sys,json,os
sys.path.insert(0,'/home/claude/rw/tools'); os.chdir('/home/claude/rw/tools')
from fases import M,parede,A
m=M(94,'colinas','fase','Aquecimento da Live',0,16); L=[]
def li(t,k=[],tq='',p=''): L.append(dict(x=m.x+(2 if p else 1),t=t,k=k,tq=tq,p=p))
DIR=['dir','Andar']; PU=lambda s:['pular',s]; AC=lambda s:['acao',s]
li('Bora aprender! Anda pra direita e pula o degrau.',[DIR,PU('Pular')],'Direcional: andar   •   PULAR: pular'); m.inicio(); m.piso(4); m.moedas(9,m.g-2,3); m.g-=2; m.piso(8); m.g+=2; m.piso(5)
li('Corre e pula! Com velocidade, o pulo vai bem mais longe.',[AC('Segure para correr'),PU('Pular')],'Empurre o direcional até o fim: correr'); m.piso(12); m.moedas(m.x,m.g-4,5,True); m.vazio(5); m.piso(6); m.bandeira()
li('Pula em cima deles! Ou senta o soco: são três golpes seguidos.',[AC('Soco'),PU('Pular em cima')],'AÇÃO: soco   •   PULAR: pisar em cima'); m.piso(5); m.ini('cogumelo',m.x+3); m.ini('cogumelo',m.x+8); m.piso(12)
li('Bate a cabeça nos blocos! Tem moeda aí dentro.',[PU('Pular')],'PULAR: bater a cabeça'); m.piso(4); m.p(m.x,m.g-4,'') ; x=m.piso(9); m.p(x+1,m.g-4,'BCBCB')
li('Parede alta? Eu me seguro na beirada. É só pular de novo!',[PU('Pular e subir')],'PULAR: segurar na beirada e subir'); m.piso(8); m.g-=4; x=m.piso(7); m.moedas(x+2,m.g-1,4); m.g+=4
li('No ar, aperta pra baixo: é a famosa bundada!',[['dir','Baixo, no ar']],'No ar, direcional para baixo'); m.piso(8); m.ini('cogumelo',m.x-2); m.piso(5); m.bandeira()
def sala(k,t,ks,tq): 
    li(t,ks,tq,k); m.piso(2); m.pedestal(k); m.piso(4)
sala('cabeludo','Cabeludo! Bola de fogo derrete gelo e queima mato.',[AC('Bola de fogo')],'AÇÃO: bola de fogo'); m.ini('cogumelo',m.piso(6)+4); parede(m,'cabeludo',0); parede(m,'cabeludo',1); m.bandeira()
sala('capa','Capa! Corre, pula e segura o pulo pra voar.',[AC('Segure para correr'),PU('Segure para voar')],'Corra, pule e segure PULAR: voar'); x=m.piso(18); m.moedas(x+6,m.g-6,6); x=m.vazio(8); m.moedas(x+1,m.g-6,6); m.piso(8); m.bandeira()
sala('eletrico','Elétrico! Um choque no aparelho e a porta abre.',[AC('Raio')],'AÇÃO: raio'); parede(m,'eletrico',0); m.bandeira()
sala('gelo','Gelo! Congela a lava e faz a própria ponte.',[AC('Bola de gelo')],'AÇÃO: bola de gelo'); m.piso(3); x=m.vazio(7); m.bl(x,m.g+1,7,A-m.g-1,'~'); m.obs.append('LAVA'); m.piso(4); m.bandeira()
sala('blindado','De Pedra! Um soco e a rocha vira farelo.',[AC('Soco de pedra')],'AÇÃO: soco de pedra'); parede(m,'blindado'); m.bandeira()
sala('ninja','Ninja! Pula de novo no ar e corta tudo na frente.',[PU('Pule duas vezes'),AC('Cortar')],'PULAR duas vezes   •   AÇÃO: cortar'); m.piso(4); m.g-=6; x=m.piso(5); m.moedas(x,m.g-1,5); m.g+=6; m.piso(4); parede(m,'cabeludo',1); m.bandeira()
sala('submarino','Submarino! Nada pra qualquer lado e vence a correnteza.',[['dir','Nadar'],AC('Jato d\'água')],'Direcional: nadar   •   AÇÃO: jato d\'água'); x=m.piso(16); m.bl(x,m.g,16,6,'w'); m.bl(x+6,0,4,m.g+3,'#'); m.bl(x+6,m.g+3,4,3,'c'); m.moedas(x+6,m.g+4,4); m.req.add('nado'); m.obs+=['AGUA','CORRENTEZA']; m.piso(4); m.bandeira()
sala('mineiro','Mineiro! Com a picareta, terra fofa não é problema.',[AC('Picareta'),['dir','Baixo + ação: cavar o chão']],'AÇÃO: picareta'); parede(m,'mineiro',0,3); m.bandeira()
sala('mini','Mini! Pequenininho, passa por qualquer fresta.',[DIR,PU('Pular')],'Entre pela fresta'); parede(m,'mini',0,4); m.bandeira()
sala('nuvem','Nuvem! Pula de novo no ar e cria uma nuvem pra pisar.',[PU('No ar: pule de novo')],'No ar, PULAR de novo: cria uma nuvem'); m.piso(7); x=m.vazio(9); m.moedas(x+1,m.g-5,7); m.piso(8); m.bandeira()
sala('gigante','Gigante! Quinze segundos pra derrubar tudo. Corre!',[DIR,AC('Soco')],'Corra e derrube tudo'); parede(m,'gigante'); parede(m,'gigante'); m.bandeira()
li('O poder antigo fica na reserva. É só apertar pra trocar!',[['troca','Trocar de poder']],'Toque no poder da reserva para trocar'); m.piso(16)
li('É isso! Agora é pra valer. Partiu, live!',[],''); m.fim()
m.grava('tutorial',{'fundo':'1_1','hora':'manha','marcos':'g_colinas_cerca,g_colinas_arvore1,g_colinas_arvore2'})
json.dump(L,open('/home/claude/rw/jogo/fases/tutorial.json','w'),ensure_ascii=False); json.dump([l['t'] for l in L],open('/home/claude/rw/voz/tutorial.json','w'),ensure_ascii=False); print(m.x,'colunas',len(L),'lições')

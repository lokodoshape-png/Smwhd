"""vozes dos nove subchefes (Estúdio de Vozes do Rafael, Drama 3): junta as respostas, iguala o volume e grava com o nome que o jogo procura"""
import json,glob,base64,subprocess,os,tempfile
T='/tmp/claude-tool-results/a599e9eb-7da4-5d85-bb52-58e0d90239e1/'; J='/home/claude/rw/jogo/'; O=J+'som/voz/'; G='/home/claude/rw/voz/subs/'
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
D={}
for f in sorted(glob.glob(T+'*.txt'),key=os.path.getmtime):
    try: d=json.load(open(f))
    except Exception: continue
    if isinstance(d,list) and d and isinstance(d[0],dict) and 'audio' in d[0] and 'fidelidade' in d[0]:
        for a in d: D[(a['nome'].lower(),a['fala'])]=a
F={
'cogumelo':(['Ô, menino... eu tava quase dormindo. Agora você vai ver só.','Acabou a paciência! No meu tempo, visita batia na porta!','Até que enfim... um pouco de sossego pra dormir.'],['Só um minutinho... vou descansar a vista.','Respira fundo! Esporo faz bem pra saúde!','Sai do meu canteiro, moleque!','Ai, minhas costas... essa mocidade não para quieta.']),
'escaravelho':(['Olha o tamanho desse braço! Olha! Tá olhando?','Agora eu vou usar os dois braços!','Meu treino... eu pulei... o dia de perna.'],['Segura essa bola! Ela tá numa dieta de areia!','Mais uma série! Bora!','Isso aqui é só o aquecimento!','Tá com inveja do meu casco, né?']),
'pinguim':(['Sentido! Invasor no meu gelo sem crachá!','Pelotão! Dobrar a formação! Isso é uma ordem!','Tropa... o comandante... vai tirar uma folga.'],['Pelotão! Deslizar!','Marcha direito, recruta! Que vergonha!','Sardinha em dobro pra quem pegar o invasor!']),
'lanterna':(['Boa noite... a sua cova já tá arrumadinha.','Quem acendeu essa coragem? Eu apago.','Não... apaga... a minha luz...'],['Vamos brincar no escuro?','Não corre... o chão daqui puxa o pé.','Mais um passo... e eu fecho a tampa.']),
'caranguejo':(['Chegou na hora do ensaio! Aguenta esse batuque?','Sobe o som, bateria! Agora é fogo no tambor!','Ai... desafinei... para a bateria...'],['Olha o ritmo! Pula, pula, pula!','Tá fora do compasso, menino!','Segura o repique, moleque!','Aqui é nota dez, do começo ao fim!']),
'abelha':(['Zzz... você pisou no meu tapete. Ajoelhe-se.','Guardas! Tirem esse menino do meu palácio! Agora!','A coroa... a minha coroa... que vexame!'],['Guardas! Ataquem!','A plebe não senta na minha mesa.','Que ferroada elegante, não acha?']),
'quartzo':(['No canto roxo... pesando duas toneladas... euuu!','Agora eu lapidei a minha raiva!','Eu rachei... mas rachei bonito.'],['Aplaude o músculo, plateia!','Você é cascalho, garoto!','Um! Dois! Três! Lona!']),
'vigia':(['Tique-taque, tique-taque... Você chegou três segundos atrasado!','Alerta! Hora extra! Ninguém sai sem bater o ponto!','Meu turno... acabou...'],['Meio-dia em ponto! Abaixa a cabeça!','Eu vejo tudo... até o que você vai fazer amanhã.','Eu faço ronda até no teto!','Sem barulho depois das dez!']),
'cavaleiro':(['Ajoelhe-se, pequeno. O vácuo já me levou o nome. Vai levar o seu.','Que a fenda se abra... e engula a luz!','Enfim... silêncio. Obrigado... pequeno herói.'],['Nenhuma sombra escapa da minha lâmina.','Atravesse a fenda, se tiver coragem!','A minha espada não erra duas vezes.'])}
fx={'lanterna':'aecho=0.8:0.7:90|170:0.22|0.12','cavaleiro':'aecho=0.8:0.75:60|130:0.28|0.14','quartzo':'bass=g=3:f=110','vigia':'acrusher=bits=11:mix=0.18:mode=log,highpass=f=170'} # a sala e o corpo de cada um, de leve
X=json.load(open(J+'fases/falas.json')); falta=[]; tot=0
for k,(m,l) in F.items():
    X[k]={'marcos':[m[0],m[1],m[1],m[2]],'luta':l}
    for t in m+l:
        a=D.get((k,t))
        if not a: falta.append((k,t)); continue
        b=G+f'{k}_{h(t)}.{a["formato"]}'; open(b,'wb').write(base64.b64decode(a['audio'])); s=O+f'{k}_{h(t)}.ogg'
        af='silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,highpass=f=55,'+(fx[k]+',' if k in fx else '')+'acompressor=threshold=-21dB:ratio=2.2:attack=8:release=140,loudnorm=I=-16:TP=-1.5:LRA=11,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.12,areverse'
        subprocess.run(['ffmpeg','-v','error','-y','-i',b,'-af',af,'-ar','44100','-ac','1','-c:a','libvorbis','-q:a','3',s],check=True); tot+=os.path.getsize(s)
        d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',s],capture_output=True,text=True).stdout); print(k,round(a['fidelidade'],2),round(d,1),'s (bruto',a['segundos'],')',t[:50])
json.dump(X,open(J+'fases/falas.json','w'),ensure_ascii=False,indent=1); print('FALTA',falta,'total',tot//1024,'KB')

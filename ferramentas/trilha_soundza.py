"""Trilha nova (Soundza, IA, uso livre): troca as musicas do jogo por loops no mesmo volume das antigas"""
import subprocess as sp,re,os,shutil
S='/home/claude/rw/sza/mus/'; D='/home/claude/rw/jogo/som/'; V='/home/claude/rw/velho/som_092/'; os.makedirs(V,exist_ok=True)
T={k:(k,1) for k in ('colinas','deserto','gelo','sombra','lava','ceu','cristal','metal','final','mapa','castelo','agua')}
T.update(noite=('colinas',.8909),caverna=('cristal',.9439),secreta=('agua',1.0595),casa=('mapa',.9439),bonus=('colinas',1.1225),forte=('castelo',1.0595),chefe=('chefeA',.9439),chefe_trollzito=('chefeA',1),chefe_ragegamer=('chefeA',1.0595),chefe_moneycoach=('chefeA',.8909),chefe_guruzinha=('chefeB',1.1225),chefe_climatico=('chefeB',1.0595),chefe_haterzinho=('chefeB',.9439),chefe_teorico=('chefeB',.8909),chefe_botnet=('chefeB',1),chefe_rainha=('chefeC',1))
def lufs(f): e=sp.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
for n,(o,f) in T.items():
    a=D+f'm_{n}.ogg'
    for x in ('','_a'):
        p=D+f'm_{n}{x}.ogg'
        if os.path.exists(p) and not os.path.exists(V+os.path.basename(p)): shutil.copy(p,V)
    alvo=lufs(V+f'm_{n}.ogg') if os.path.exists(V+f'm_{n}.ogg') else -18; alvo=-15 if n.startswith('chefe') else alvo; g=alvo-lufs(S+o+'.wav')
    sp.run(['ffmpeg','-v','error','-y','-i',S+o+'.wav','-af',f'asetrate={int(44100*f)},aresample=44100,volume={g:.2f}dB,alimiter=limit=0.95:level=0','-c:a','libvorbis','-q:a','5',a],check=True)
    for z in (D+f'm_{n}_a.ogg',D+f'm_{n}_a.ogg.import'):
        if os.path.exists(z): os.remove(z)
    print(n,round(alvo,1),round(g,1),end=' | ')

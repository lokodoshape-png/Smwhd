# corta os vídeos falados do Labs em um filme por fala: filmes/fl_<quem>_<hash>.ogv
import sys,json,subprocess,os
T=json.load(open('/home/claude/rwgit/ferramentas/falas/tempos.json')); H='/home/claude/rw/tools/hf13/'; F='/home/claude/rw/jogo/filmes/'
h=json.load(open('/home/claude/rw/jogo/fases/historia.json')); q1=next(a for a in h['abertura'] if a[0]=='fala' and a[2].startswith('Que gracinha')); T['a1']=[['rainha',q1[2],0,7.3]]
def dj(s):
    x=5381
    for c in s: x=(x*33+ord(c))&0xffffffff
    return x
for k,L in sorted(T.items()):
    if k=='b10' or (len(sys.argv)>1 and k[0]!=sys.argv[1]): continue
    v=H+('fala' if k[0]=='a' else 'falb')+k[1]+('n' if k=='b8' else '')+'.mp4'
    if not os.path.exists(v): print('falta',v); continue
    for i,(q,s,t,d) in enumerate(L):
        if s.startswith('Isso é um ROT'): continue # a cena do roteador ainda não é filmada
        o=F+f'fl_{q}_{dj(s)}.ogv'; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',v,'-t',str(round(d+.32,3)),'-vf',('scale=1280:720:flags=lanczos,crop=1024:576:40:144' if k=='b7' else 'scale=1024:576:force_original_aspect_ratio=increase:flags=lanczos,crop=1024:576')+',format=yuv420p','-r','24','-an','-c:v','libtheora','-q:v','5' if k=='b5' else '6','-g','48',o]); print(k,os.path.getsize(o)//1024,'KB',s[:40])

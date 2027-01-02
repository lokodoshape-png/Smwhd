"""mostra a fase em texto com as posições alcançadas (*)"""
import subprocess,sys
i=sys.argv[1]; o=subprocess.run(f'cd /home/claude/rwv/jogo; /home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64 --headless -- --alcance {i} --ver --tudo 2>&1',shell=True,capture_output=True,text=True).stdout
G=[list(l) for l in open(f'/home/claude/rw/jogo/fases/{i}.txt').read().split('---\n')[1].split('\n') if l]
for l in o.split('\n'):
    if l.startswith('VISTO'):
        for k in l[6:].split(';'):
            a=k.split(); x=int(a[-2]); y=(int(a[-1])-1)//2
            if 0<=y<len(G) and 0<=x<len(G[0]) and G[y][x] in '.owH': G[y][x]='*' if G[y][x]!='H' else '%'
    if l.startswith('ALCANCE'): print(l[:400])
a=int(sys.argv[2]) if len(sys.argv)>2 else 0; b=int(sys.argv[3]) if len(sys.argv)>3 else 200
for r in G: print(''.join(r[a:b]))

import subprocess,re
G='/home/claude/dl/godot/Godot_v4.4.1-stable_linux.x86_64'; J='/home/claude/rw/jogo'
for it in range(60):
    o=subprocess.run([G,'--headless','--path',J,'--quit-after','2','--','--robo'],capture_output=True,text=True,timeout=90); t=o.stdout+o.stderr
    hits=set(re.findall(r'Cannot infer the type of "(\w+)" variable.*?\n\s+at: GDScript::reload \(res://(src/\w+\.gd):(\d+)\)',t))
    if not hits: print(it,'\n'.join(l for l in t.split('\n') if 'ERROR' in l or 'reload (res' in l or '   at:' in l)[:1800]); break
    for v,f,l in hits:
        L=open(f'{J}/{f}').read().split('\n'); L[int(l)-1]=re.sub(r'var '+v+r' := ','var '+v+' = ',L[int(l)-1]); open(f'{J}/{f}','w').write('\n'.join(L))

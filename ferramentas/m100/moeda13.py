"""moeda que ficou onde ninguém alcança desce para a mesma coluna, perto do chão por onde se passa (em arco leve)"""
import json,os,re
J='/home/claude/rw/jogo/fases/'; n=s=0
for f in sorted(os.listdir('/tmp/altos2')):
    i=f[:-5]; b=json.load(open('/tmp/altos2/'+f)); a=json.load(open('/tmp/altos/'+f)); L=[tuple(map(int,z.split()[1].split(','))) for z in b['falta'] if z.startswith('moeda') and z not in a['falta']]
    if not L: continue
    h,g=open(J+i+'.txt').read().split('---\n',1); G=[list(l) for l in g.split('\n')]; pe={}
    for _,x,y in b['hoje']: pe.setdefault(int(x)//48,set()).add(int(y+2)//48)
    for k,(x,y) in enumerate(L):
        if G[y][x]!='o': print('?',i,x,y,G[y][x]); continue
        G[y][x]='.'; ok=False
        for fy in sorted(pe.get(x,[]),key=lambda v:abs(v-y)):
            for alt in ((2,3,1) if k%5 in(1,2,3) else (1,2,3)):
                if 0<=fy-alt<len(G) and G[fy-alt][x]=='.': G[fy-alt][x]='o'; ok=True; break
            if ok: break
        n+=ok; s+=not ok
    open(J+i+'.txt','w').write(h+'---\n'+'\n'.join(''.join(l) for l in G))
print('movidas',n,'tiradas',s)

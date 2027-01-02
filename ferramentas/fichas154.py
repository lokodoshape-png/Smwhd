"""level design das mecânicas: escolhe os lugares pela função (aprender, usar, virar), pelo ritmo e pelo ponto de retorno, não só pelo espaço livre. python3 fichas154.py > escreve esc154.json e a ficha de cada fase
Regras: fase-profissional (nossa) + level-design do awesome-gamedev-agent-skills (Apache-2.0): a mecânica aparece primeiro onde errar é barato, depois sob pressão; descanso antes de cada pico."""
import json,itertools,re,sys; from engen154 import *; import engen154 as E0
TIPOS={'dente':['1-1','1-4','1-9'],'ampulheta':['2-4','2-6','2-9','2-14'],'bolona':['3-1','3-2','3-4','3-6','3-8'],'cipo':['1-2','1-12','2-8','3-9','5-8','6-9','7-3','8-6','9-8','10-5','4-2','4-4','4-6'],'balanca':['5-1','5-2','5-9'],'concha':['6-1','6-8','6-11'],'roda':['8-1','8-2','8-9'],'notas':['9-1','9-6','9-14'],'troca':['10-1','10-2','10-3']}
BAN={('8-2',99)} # reprovados no teste dentro do jogo
ALC={'dente':16,'ampulheta':18,'bolona':20,'cipo':13,'balanca':11,'concha':8,'roda':14,'notas':17,'troca':18}
def mede(tipo,id,x,y,H,I,M):
    W,Hh=len(M[0]),len(M); a=ALC[tipo]; bur=0
    for d in range(1,a):
        if x+d>=W: break
        f=next((k for k in range(max(0,y-1),min(Hh,y+6)) if chao(M,x+d,k)),None); bur+=1 if f is None or any(em(M,x+d,k) in '^~' for k in range(y-1,f)) else 0
    ini=sum(1 for f,p,q in I if x-4<=p<=x+a and abs(q-y)<8)+sum(1 for d in range(-4,a) for k in range(max(0,y-7),min(Hh,y+3)) if 0<=x+d<W and em(M,x+d,k) in 'Lr!')
    ant=sum(1 for f,p,q in I if x-16<=p<x-4 and abs(q-y)<8); B=[c for l in M for c,k in enumerate(l) if k in '@F']+[c for c,_ in objs({k:H[k] for k in H if k=='bandeiras'})]; ck=min([x-b for b in B if b<=x] or [999]); return dict(x=x,y=y,p=x/W,bur=bur,ini=ini,ant=ant,ck=ck)
def custo(c,papel):
    if papel=='aprender': return c['ini']*3+min(c['bur'],8)*1.1+abs(c['p']-.2)*14+(6 if c['p']<.04 else 0)+c['ant']*.5
    if papel=='usar': return -min(c['bur'],8)*.9+abs(c['ini']-1)*1.2+abs(c['p']-.5)*12+(2 if c['ck']>70 else 0)+max(0,c['ant']-2)*1.5
    return -min(c['bur'],9)*1.0-min(c['ini'],3)*1.3+abs(c['p']-.78)*12+(3 if c['ck']>60 else 0)+max(0,c['ant']-2)*1.5
if __name__=='__main__':
    E0.P='/home/claude/rw/fases_antes154/'; ESC={}; FI={}; 
    for tipo,ids in TIPOS.items():
        ESC[tipo]={}
        for id in ids:
            H,I,M=E0.le(id); C=[mede(tipo,id,r[1],r[2],H,I,M) for r in E0.acha(tipo,id) if (id,r[1]) not in BAN and (tipo!='cipo' or r[2]-8>=2)]; C.sort(key=lambda c:c['x']); melhor=None
            for papeis in (('aprender','usar','virada'),('aprender','virada'),('aprender',)):
                for t in itertools.combinations(C,len(papeis)):
                    if any(t[i+1]['x']-t[i]['x']<max(28,ALC[tipo]+8) for i in range(len(t)-1)): continue
                    v=sum(custo(c,p) for c,p in zip(t,papeis))/len(papeis)+(3-len(papeis))*1.6
                    if melhor is None or v<melhor[0]: melhor=(v,papeis,t)
            if not melhor: print(tipo,id,'SEM LUGAR',len(C)); continue
            v,pp,t=melhor; ESC[tipo][id]=[c['x'] for c in t]; FI[id]=[dict(c,papel=p,tipo=tipo) for p,c in zip(pp,t)]
            print(f'{tipo:9} {id:5} nota {v:5.1f} de {len(C):2} lugares | '+' | '.join(f"{p} col {c['x']} ({c['p']:.0%}) buraco {c['bur']} inim {c['ini']} antes {c['ant']} retorno {c['ck']}" for p,c in zip(pp,t)))
    json.dump(dict(ESC=ESC,FI=FI),open('/home/claude/rw/tools/esc154.json','w'))

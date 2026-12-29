"""Segunda auditoria: compara todas as fases entre si e dá nota de 0 a 10 em oito critérios, sempre medidos no arquivo da fase."""
import sys,json,re,numpy as np
from collections import Counter
sys.path.insert(0,'/home/claude/rw/tools'); import audita98 as A, fases98 as F
P=sys.argv[1] if len(sys.argv)>1 else F.J[:-1]; A.P=P; D=json.load(open('/tmp/f98.json')) if __import__('os').path.exists('/tmp/f98.json') else {}
ids=[f'{w}-{n}' for w in range(1,10) for n in range(1,15)]+([f'10-{n}' for n in range(1,9)] if len(sys.argv)<2 else []); L=[A.le(i) for i in ids]; N=len(L); S=np.array([[A.sim(a,b) if a is not b else 0 for b in L] for a in L])
df=Counter(k for f in L for k in f['pecas']); G={'subir escada':'H','nadar':'w','molas':'E','plataforma móvel':'MV','queda':'Q','roda':'W','vento':'u','pisca':'ae','canhão':'Lr','jato':'!','esteira':'><','espinho':'^','lava':'~','rampa':'/\\','quebrar':'BC','poder':'xRgYJZm','segredo':'fh'}
R=[]
def nt(v,a,b): return float(np.clip(10*(v-a)/(b-a),0,10))
for k,f in enumerate(L):
    d=D.get(f['id'],{}); us=d.get('usou',[]); pe=set(f['pecas'])-set('.#o@G=123F'); W,H=f['W'],f['H']; grade=f['L']; vert=H>70
    ver=[g for g,c in G.items() if any(q in f['pecas'] for q in c)]; mx=S[k].max(); ini=[(int(a),int(b)) for a,b in re.findall(r'inimigo=\S+ (\d+) (\d+)',open(f"{P}/{f['id']}.txt").read())]
    eixo=H if vert else W; dens=np.zeros(3); com='^~!LrMVQWaeu'
    for y,l in enumerate(grade):
        for x,c in enumerate(l):
            if c in com: dens[min(2,int(3*(((H-y) if d.get('estr')!='Q' else y) if vert else x)/eixo))]+= .35 if c in'~u' else 1
    for x,y in ini: dens[min(2,int(3*(((H-y) if d.get('estr')!='Q' else y) if vert else x)/eixo))]+=1.5
    col=[any(l[x] not in '.#' for l in grade) or any(abs(x-a)<2 for a,_ in ini) for x in range(W)]; vaz=mvz=0
    for c in col: vaz=0 if c else vaz+1; mvz=max(mvz,vaz)
    bon=f['info']['tipo']=='bonus'
    n=dict(originalidade=nt(1-mx,.12,.50),obstaculos=nt(len(set(us))*.8+len(pe),4,14) if not bon else nt(len(pe),0,4),fluidez=float(np.clip(10-max(0,mvz-9)*.45,0,10)),criatividade=nt(sum(np.log(N/df[c]) for c in pe),2,12) if not bon else 9.0,progressao=8.0 if bon else float(np.clip(6.5+(dens[1:].mean()-dens[0])/max(1,dens.mean())*4,0,10)),exploracao=nt(len(set(d.get('joias',[])))*1.2+('f' in pe or 'h' in pe)*3+('T' in pe)*2+(H>30)*1.5+(f['info'].get('surpresa','')!=''),0,8),variedade=nt(len(ver),2,9) if not bon else nt(len(ver)+4,2,7),identidade=0.0)
    m=sum(1 for g in L if g is not f and g['info'].get('tema')==f['info'].get('tema') and (g['info'].get('fundo'),g['info'].get('hora'))==(f['info'].get('fundo'),f['info'].get('hora'))); r=sum(1 for g in L if g is not f and g['info'].get('estrutura')==f['info'].get('estrutura') and g['info'].get('tema')==f['info'].get('tema')); n['identidade']=max(0,10-m*2-r*1.5)
    R.append(dict(id=f['id'],nome=f['info']['nome'],estrutura=f['info'].get('estrutura','corredor'),parecida=ids[int(S[k].argmax())],sem=round(float(mx),2),W=W,H=H,**{a:round(b,1) for a,b in n.items()}))
T=np.tril(S,-1); print('fases',N,'maior semelhança média %.3f'%S.max(1).mean(),'pares>.70:',(T>.7).sum(),'>.60:',(T>.6).sum(),'>.50:',(T>.5).sum())
C=['originalidade','obstaculos','fluidez','criatividade','progressao','exploracao','variedade','identidade']
print({c:(round(float(np.mean([r[c] for r in R])),1),min(r[c] for r in R)) for c in C})
b=[r for r in R if r['originalidade']<8 or r['obstaculos']<8 and r['estrutura']!='bônus']; print('abaixo de 8:',len(b)); [print(r["id"],r['estrutura'],'orig',r['originalidade'],'obst',r['obstaculos'],'parecida com',r['parecida'],r['sem']) for r in b]
json.dump(R,open('/tmp/notas_%s.json'%('novo' if len(sys.argv)<2 else 'velho'),'w'),ensure_ascii=False)

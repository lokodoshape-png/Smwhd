"""O jogo passa a se chamar Riky World: troca o nome em todo texto visível e renomeia as vozes (o arquivo de cada fala leva o hash do texto)."""
import re,glob,os,json
J='/home/claude/rw/jogo/'; V=J+'som/voz/'
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
TR=[('Rickanjo','Rikanjo'),('RICKANJO','RIKANJO'),('Rickão','Rikão'),('RICKY','RIKY'),('Ricky','Riky')]
def tr(s):
    for a,b in TR: s=s.replace(a,b)
    return s
mud=set()
def lit(m):
    s=m[1]; n=tr(s)
    if n!=s: mud.add((s.replace('\\"','"'),n.replace('\\"','"')))
    return '"'+n+'"'
R=r'"((?:[^"\\\n]|\\.)*)"'; k=0
for f in glob.glob(J+'src/**/*.gd',recursive=True)+glob.glob(J+'fases/*.json')+glob.glob(J+'fases/*-*.txt')+[J+'fases/tutorial.txt',J+'project.godot']:
    if not os.path.exists(f): continue
    s=open(f).read(); n=tr(s) if f.endswith('.txt') else re.sub(R,lit,s)
    if n!=s: open(f,'w').write(n); k+=1
for f in glob.glob(J+'cenas/**/*.tscn',recursive=True):
    s=open(f).read(); n=re.sub(r'(text = )"([^"]*)"',lambda m:m[1]+'"'+tr(m[2])+'"',s)
    if n!=s: open(f,'w').write(n); k+=1
ren=0
for a,b in mud:
    for o in glob.glob(f'{V}*_{h(a)}.ogg'): os.rename(o,o.replace(str(h(a)),str(h(b)))); ren+=1; os.path.exists(o+'.import') and os.remove(o+'.import')
print('arquivos',k,'textos',len(mud),'vozes renomeadas',ren)

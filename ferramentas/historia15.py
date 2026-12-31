"""cena do novo jogo e da virada com os vídeos (uma vez só; parte do historia.json da 0.14.0)"""
import json,subprocess
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
V="UM MILHÃO?! MÃE!"; subprocess.run(['ffmpeg','-v','error','-y','-i','som/voz/ricky_497518650.ogg','-t','1.66','-af','afade=t=out:st=1.5:d=0.14','-c:a','libvorbis','-q:a','5',f'som/voz/ricky_{h(V)}.ogg'],check=True); print(h(V))
p='fases/historia.json'; H=json.load(open(p)); A=H['abertura']; R="ricky"; assert not any(x==["cine","milhao"] for x in A); ch=[x for x in A if x[0]=='chat']
f=lambda t:next(x for x in A if x[0]=='fala' and x[2].startswith(t))
N=A[:3]+[A[4],["cine","quarto"]]+A[6:14]+[["live",1000000],["som","poder"],["flash","ffe070"],["cine","milhao"],["treme",.5]]+ch[2:6]+[["espera",1.1],["fala",R,V],
["musica","chefe_rainha"],["flash","ff4070"],["cine","susto"],["som","some"],["treme",.8],["espera",1.7],["flash","ff4070"],["cine","rainha"],["espera",.9],f("Que gracinha"),f("Moça"),f("Eu SOU"),f("Anos em"),
f("ENXAME"),["flash","ffffff"],["cine","enxame"],["treme",.6]]
for c in ch[6:14]: N+=[["som","cospe"],c,["espera",.36]]
N+=[f("Calma"),["flash","ff4070"],["cine","rainha"],f("Você queria tanto"),["flash","ffffff"],["cine","portal"],["som","voo"],["treme",1.6],["espera",3.2],["som","voo"],["treme",1.6],["espera",3.6],["flash","ffffff"],["apaga",1,.3],["limpa"],["live",-1],["musica","colinas"],["espera",.35],["cine","queda"],["apaga",0,.3],["som","voo"],["espera",1.6],f("AAAA"),["flash","ffffff"],["cine","caiu"],["som","impacto"],["treme",.4],["espera",1.4],f("...Eu caí"),f("Nove mundos"),f("Beleza"),
["flash","ffffff"],["fimcine"],["fundo","1_1","colinas"],["ator",R,"ricky_festa",-60,1],["som","poder"],["espera",.3],f("ENTÃO TOMA"),["vai",R,900,1.6],["anim",R,"ricky_corre"],["espera",1.0],["apaga",1,.4]]
H['abertura']=N; v=H['virada']
i=v.index(["cine","viral"]); e=next(k for k in range(i,len(v)) if v[k][0]=='espera'); v[e][1]=3.4
i=v.index(["cine","anjo"]); e=next(k for k in range(i,len(v)) if v[k][0]=='espera'); v[e][1]=3.2; s=next(k for k in range(i,len(v)) if v[k][0]=='sobe'); v[s][3]=3.2
json.dump(H,open(p,'w'),ensure_ascii=False,indent=1)

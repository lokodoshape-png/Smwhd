"""Pontos novos dos mapas: vendedor (21), caverna das joias (22) e o mapa do mundo 10."""
import json,math
P='/home/claude/rw/jogo/fases/mapas.json'; M=json.load(open(P))
L={0:((150,522),2,(1280,640),9),1:((1100,618),3,(255,738),8),2:((1145,832),4,(250,690),1),3:((1345,312),5,(335,652),9),4:((375,575),3,(250,710),3),5:((870,250),6,(230,650),1),6:((165,712),4,(1070,630),1),7:((1410,385),2,(1280,770),1),8:((1320,398),3,(925,745),5)}
def reta(p):
    o=[]
    for (a,b),(c,d) in zip(p,p[1:]):
        n=max(1,int(math.hypot(c-a,d-b)/9)); o+=[[round(a+(c-a)*i/n),round(b+(d-b)*i/n)] for i in range(n)]
    return o+[list(p[-1])]
for w,(s,sn,c,cn) in L.items():
    m=M[str(w)]; m['trilhas']=[t for t in m['trilhas'] if t['b']<21]; m['nos']['21']=list(s); m['nos']['22']=list(c); m['extra']=[[sn,21],[cn,22]]
    for a,b in m['extra']: m['trilhas'].append(dict(a=a,b=b,j=1,p=reta([m['nos'][str(a)],m['nos'][str(b)]])))
R=[[(1440,780),(1270,695),(1180,650)],[(1180,650),(1090,605),(1000,555),(960,540)],[(960,540),(900,535),(690,535)],[(690,535),(600,520),(530,480),(440,420)],[(440,420),(600,297)],[(600,297),(700,352),(800,405),(880,418)],[(880,418),(960,400),(992,360),(1010,330),(1050,325),(1110,372),(1150,440),(1235,488)]]
M['9']=dict(nos={str(i+1):list(p) for i,p in enumerate([(1440,780),(1180,650),(960,540),(690,535),(440,420),(600,297),(880,418),(1235,488)])},trilhas=[dict(a=i+1,b=i+2,j=int(i==4),p=reta(r)) for i,r in enumerate(R)],agua=[],quedas=[],luz=[],esp=0,extra=[])
json.dump(M,open(P,'w'),separators=(',',':'))

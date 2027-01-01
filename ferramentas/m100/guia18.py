"""guias da 0.15 para o Labs"""
import sys; sys.path.insert(0,'/tmp'); from fol import m,A,C; from PIL import Image
OUT='/home/claude/rwgit/ferramentas/falas/'; MG=(255,0,255,255); GR=(0,200,0,255)
def fr(n,i,s=1.0):
    z=m[n]; f=z['folha']; C.setdefault(f,Image.open(A+f+'.png').convert('RGBA')); q=z['q'][i%len(z['q'])]; im=C[f].crop((q[0],q[1],q[0]+q[2],q[1]+q[3])); return im.resize((round(im.width*s),round(im.height*s)),0)
F=['ricky','cabeludo','capa','eletrico','gelo','blindado','ninja','submarino','mineiro','nuvem','gigante','mini']
# A: 12 formas paradas, grade 4x3
G=Image.new('RGBA',(1536,1152),MG)
for k,f in enumerate(F):
    im=fr(f'r13_{f}_parado',0,1); s=300/im.height; s=min(s,330/im.width); im=im.resize((round(im.width*s),round(im.height*s)),0); x=k%4*384+192-im.width//2; y=k//4*384+350-im.height; G.paste(im,(x,y),im)
G.convert('RGB').save(OUT+'g18_formas.png')
# B: Riky grande + dano/morte/agacha
I=Image.new('RGBA',(1500,420),MG); x=20
for n,i in [('parado',0),('susto',4),('dano',0),('morte',5)]: im=fr('r13_ricky_'+n,i,4.4); I.paste(im,(x,400-im.height),im); x+=im.width+24
I.convert('RGB').save(OUT+'g18_ricky.png')
# C: ninja
I=Image.new('RGBA',(1500,420),MG); x=20
for n,i in [('parado',0),('golpe',2),('golpe',5),('corre',1)]: im=fr('r13_ninja_'+n,i,4.4); I.paste(im,(x,400-im.height),im); x+=im.width+24
I.convert('RGB').save(OUT+'g18_ninja.png')
# D/E: seis formas lado a lado, para frente/costas do mapa
for t,L in [('m1',F[:6]),('m2',F[6:11]+['mini'])]:
    I=Image.new('RGBA',(1800,420),MG)
    for k,f in enumerate(L):
        im=fr(f'r13_{f}_festa' if f!='mini' else 'r13_mini_parado',0,1); s=min(360/im.height,285/im.width); im=im.resize((round(im.width*s),round(im.height*s)),0); I.paste(im,(k*300+150-im.width//2,400-im.height),im)
    I.convert('RGB').save(OUT+f'g18_{t}.png')
# F: canhões dos 10 mundos
I=Image.new('RGBA',(1750,700),MG)
for k in range(10): im=fr(f'can_{k+1}',0,5.5); I.paste(im,(k%5*350+175-im.width//2,k//5*350+330-im.height),im)
I.convert('RGB').save(OUT+'g18_can.png')

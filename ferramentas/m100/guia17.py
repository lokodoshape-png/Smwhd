"""guias para o Labs: nado do Submarino (poses antigas, com pe de pato, + desenho novo) e escada/transformacao das 6 formas"""
import sys; sys.path.insert(0,'/tmp'); from fol import m,A,C; from PIL import Image
def fr(n,i,h=None,s=1.0,wmax=None):
    z=m[n]; f=z['folha']; C.setdefault(f,Image.open(A+f+'.png').convert('RGBA')); q=z['q'][i%len(z['q'])]; im=C[f].crop((q[0],q[1],q[0]+q[2],q[1]+q[3])); return im.resize((round(im.width*s),round(im.height*s)),0)
MG=(255,0,255,255)
G=Image.new('RGBA',(2048,1152),MG)
for r,n in enumerate(['nada','boia','sobe_n','desce_n']):
    for c in range(8): im=fr('submarino_'+n,c,s=1.12); G.paste(im,(c*256+128-im.width//2,r*288+144-im.height//2),im)
G.convert('RGB').save('/home/claude/rwgit/ferramentas/falas/g17_sub.png')
R=Image.new('RGBA',(1200,420),MG); x=20
for n,i in [('parado',1),('lanca',1),('anda',0),('escada',0)]: im=fr('r13_submarino_'+n,i,s=4.4); R.paste(im,(x,400-im.height),im); x+=im.width+20
R.convert('RGB').save('/home/claude/rwgit/ferramentas/falas/g17_subref.png')
# formas: linha de cima = poses do Riky (3 de escada + 4 de transformacao); embaixo = a forma como ela e
for F in ['gelo','eletrico','ninja','capa','gigante','mineiro']:
    I=Image.new('RGBA',(1536,800),MG); x=20
    for n,i in [('r13_%s_festa'%F,0),('r13_%s_parado'%F,0),('r13_%s_festa'%F,1),('r13_%s_agacha'%F,0),(F+'_escada',0)]:
        im=fr(n,i,s=4.2 if n.startswith('r13') else 2.2); im=im.resize((round(im.width*.9),round(im.height*.9)),0) if im.height>380 else im; I.paste(im,(x,390-im.height),im); x+=im.width+14
    x=20
    for n,i in [('escada',0),('escada',1),('escada',2),('transf',0),('transf',1),('transf',2),('transf',3)]:
        im=fr('r13_ricky_'+n,i,s=4); I.paste(im,(x,790-im.height),im); x+=im.width+14
    I.convert('RGB').save(f'/home/claude/rwgit/ferramentas/falas/g17_{F}.png')

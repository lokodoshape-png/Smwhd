"""guia dos blocos: 10 mundos x (caixa, tijolo, pedra) + obstaculos de poder + caixa de poder e usada"""
import sys; sys.path.insert(0,'/home/claude/m100'); sys.path.insert(0,'/tmp'); from fol import m; from guia17 import fr; from PIL import Image
W=['colinas','deserto','gelo','sombra','lava','ceu','cristal','metal','final','cyber']; MG=(0,255,0,255); I=Image.new('RGBA',(2048,1152),MG); cw=204.8; ch=230.4
def poe(n,i,c,r):
    im=fr(n,i); im=im.resize((150,150),Image.LANCZOS); a=im.getchannel('A').point(lambda v:255 if v>127 else 0); I.paste(im,(round(c*cw+cw/2-75),round(r*ch+ch/2-75)),a)
for c,w in enumerate(W):
    for r,i in enumerate([0,3,4]): poe('bloco_'+w,i,c,r)
for c,n in enumerate(['gelo_esp','mato','porta_el','terminal','rachada','terra','fresta','fragil','portao']): poe(n,0,c,3)
poe('bloco_colinas',1,9,3); poe('bloco_colinas',2,0,4)
I.convert('RGB').save('/home/claude/rwgit/ferramentas/falas/g17_blocos.png')

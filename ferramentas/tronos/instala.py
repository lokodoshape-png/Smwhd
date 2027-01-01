import sys; sys.path.insert(0,'/home/claude/rw/tronos'); sys.path.insert(0,'/home/claude/m100')
import pickle; from arte18 import *; import tronos as t; from motor import *
O,AJ,OX,OY=pickle.load(open('/home/claude/rw/tronos/sentados.pkl','rb')); it=[]; K=1.24
# polegar gigante do Haterzinho
I3=np.eye(3,dtype=np.float32); C=Cena(); c=V(0,70,0); C.caixa(c+V(0,16,0),(9,24,26),np.eye(3,dtype=np.float32),'verm','m'); C.caps(c+V(0,0,-12),c+V(2,-46,-16),12,11,'verm','m'); C.caixa(c+V(0,16,38),(9,27,9),I3,'ciano')
for i in range(4): C.caps(c+V(5,33-i*12,-30),c+V(5,33-i*12,-12),6.6,6.6,'verm','d%d'%i)
pg=Image.fromarray(desenha(C,t.M,110,130,(56,118),yaw=np.pi/2+.35,cima=.05,S=2))
def q(n,i,im,ax,ay):
    b=im.getbbox(); it.append((n,i,im.crop(b),ax-b[0],ay-b[1]))
for n,(F_,tr,fr,h,pe) in O.items():
    q('trono_'+n,0,tr,*pe); q('trono_'+n+'_f',0,fr,*pe); dx,dy=AJ.get(n,(0,0))
    for i,f in enumerate(F_): q(n+'_senta',i,f,OX+(h[0]-pe[0])+dx,OY-(h[1]-pe[1])-dy)
q('polegar',0,pg,56,118)
for n in {x[0] for x in it}: M[n]={'folha':'tronos','k':K,'q':[None]*sum(1 for x in it if x[0]==n)}
x=y=1; hl=0; L=2048; F=Image.new('RGBA',(L,4096))
for n,i,im,ax,ay in sorted(it,key=lambda v:-v[2].height):
    if x+im.width+1>L: x=1; y+=hl+1; hl=0
    F.paste(im,(x,y)); M[n]['q'][i]=[x,y,im.width,im.height,round(ax,1),round(ay,1)]; x+=im.width+1; hl=max(hl,im.height)
F=F.crop((0,0,L,y+hl+1)); F.save(J+'tronos.png'); json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':')); print(F.size); pg.resize((440,520),0).save('/tmp/pg.png')

"""guias para desenhar o Riky de frente, de costas e na diagonal de costas, em todas as formas"""
import json,os
from PIL import Image
J='/home/claude/rw/jogo/arte/'; d=json.load(open(J+'sprites.json')); C={}
F=('ricky','cabeludo','capa','gelo','eletrico','blindado','ninja','submarino','mineiro','mini','gigante')
def fr(n,i=0):
    m=d[n]; f=m.get('folha','heroi')
    if f not in C: C[f]=Image.open(f'{J}{f}.png').convert('RGBA')
    q=m['q'][i]; return C[f].crop((q[0],q[1],q[0]+q[2],q[1]+q[3])).resize((q[2]//2,q[3]//2),0)
if __name__=='__main__':
    O='/home/claude/rwgit/tools/guias_dir/'; os.makedirs(O,exist_ok=True)
    for f in F:
        for n in ('escada','festa','parado'):
            s=fr(f'{f}_{n}'); z=min(820//s.width,860//s.height); s=s.resize((s.width*z,s.height*z),0); o=Image.new('RGB',(1024,1024),(150,150,150)); o.paste(s,((1024-s.width)//2,960-s.height),s); o.quantize(64).save(f'{O}{f}_{n}.png')

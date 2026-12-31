"""leva a ponte da casa do Riky até dentro da grama da ilha"""
from PIL import Image,ImageFilter; import numpy as np
p='/home/claude/rw/jogo/fundos/vale_11.fundo'; im=Image.open('/home/claude/rw/tools/hf13/m11.jpeg').convert('RGB').resize((3072,1728),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,60,2)); o=im.copy(); X,Y=60,800
im.paste(o.crop((X+520,Y+80,X+568,Y+184)),(X+424,Y+82)); im.paste(o.crop((X+598,Y+80,X+622,Y+184)),(X+418,Y+82)); im.paste(o.crop((X+598,Y+80,X+622,Y+184)),(X+460,Y+81))
def verde(a): a=np.array(a).astype(int); return Image.fromarray(((a[...,1]>a[...,0]+12)&(a[...,1]>a[...,2]+30)).astype('u1')*255)
g=o.crop((X+400,Y+152,X+476,Y+200)); im.paste(g,(X+400,Y+152),verde(g)) # a grama da ilha passa na frente do pé da ponte
im.save(p,'WEBP',quality=90,method=6); im.crop((60,800,900,1100)).resize((1260,450)).save('/tmp/p.png')

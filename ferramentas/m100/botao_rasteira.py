"""botão de toque da rasteira: disco verde da família dos botões com o Riky escorregando"""
import json
from PIL import Image,ImageDraw
A='/home/claude/rw/jogo/arte/'; b=Image.open(A+'ui/b_corre.png').convert('RGBA').resize((60,60),0); c=b.getpixel((30,12)); d=ImageDraw.Draw(b)
for y in range(60):
    for x in range(60):
        if (x-29.5)**2+(y-29.5)**2<21.5**2: b.putpixel((x,y),c)
q=json.load(open(A+'sprites.json'))['ricky_bunda']['q'][0]; r=Image.open(A+'heroi.png').convert('RGBA').crop((q[0],q[1],q[0]+q[2],q[1]+q[3])); h=136; r=r.resize((round(r.width*h/r.height),h),Image.LANCZOS)
r=r.rotate(14,expand=True,resample=Image.BICUBIC); r=r.crop(r.getbbox()); b=b.resize((180,180),0); d=ImageDraw.Draw(b)
for y,x0,x1 in ((105,24,48),(120,33,60),(135,45,69)): d.rectangle((x0,y,x1,y+5),fill=(214,255,190,255))
b.alpha_composite(r,(96-r.width//2,92-r.height//2)); b.save(A+'ui/b_rasteira.png')

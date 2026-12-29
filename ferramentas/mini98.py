"""miniatura de cada fase, para comparar as formas lado a lado"""
import sys
from PIL import Image,ImageDraw
J=sys.argv[1]; out=sys.argv[2]; ids=sys.argv[3].split(','); K=3
C={'#':(110,80,60),'/':(110,80,60),'\\':(110,80,60),'=':(230,190,110),'~':(255,90,20),'w':(50,120,220),'^':(230,60,60),'H':(190,140,60),'o':(255,220,40),'1':(80,255,120),'2':(80,255,120),'3':(80,255,120),'E':(255,80,200),'M':(255,255,255),'V':(255,255,255),'Q':(200,200,200),'W':(255,160,255),'u':(130,220,255),'a':(255,70,170),'e':(60,150,255),'!':(255,150,0),'>':(180,180,220),'<':(180,180,220),'L':(200,0,0),'r':(200,0,0),'F':(0,255,0),'G':(255,255,255),'K':(200,100,255),'D':(200,100,255),'f':(140,60,160),'h':(140,60,160),'C':(240,180,60),'P':(255,255,120),'B':(200,110,60),'T':(0,255,255)}
R=[]
for i in ids:
    h,g=open(f'{J}/{i}.txt').read().split('---\n'); G=[l for l in g.split('\n') if l]; im=Image.new('RGB',(len(G[0])*K+4,len(G)*K+14),(24,28,44)); d=ImageDraw.Draw(im); d.text((2,0),i+' '+next((l[10:] for l in h.split('\n') if l.startswith('estrutura=')),''),fill=(255,255,255))
    for y,l in enumerate(G):
        for x,c in enumerate(l):
            if c in C: d.rectangle([x*K,y*K+12,x*K+K-1,y*K+12+K-1],fill=C[c])
    for l in h.split('\n'):
        if l.startswith('inimigo='): a=l.split(); d.rectangle([int(a[1])*K,int(a[2])*K+12,int(a[1])*K+K,int(a[2])*K+12+K],fill=(255,0,0))
    R.append(im)
W=2000; x=y=0; lin=0; P=[]
for im in R:
    if x+im.width>W: x=0; y+=lin+6; lin=0
    P.append((im,x,y)); x+=im.width+8; lin=max(lin,im.height)
O=Image.new('RGB',(W,y+lin),(60,64,84)); [O.paste(a,(b,c)) for a,b,c in P]; O.save(out)

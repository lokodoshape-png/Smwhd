"""instala os 11 mapas repintados e recolore as peças soltas com as MESMAS máscaras e lugares"""
import json,numpy as np
from PIL import Image,ImageFilter
J='/home/claude/rw/jogo/'; B='/home/claude/rw/tools/mapas_antes17/'; O=json.load(open(B+'objetos.json')); V={}
for w in range(1,12):
    im=Image.open(f'/home/claude/rw/tools/hf13/m{w}.jpeg').convert('RGB').resize((3072,1728),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,60,2)); V[w]=im
    im.save(J+f'fundos/vale_{w}.fundo','WEBP',quality=90,method=6)
def troca(old,rects,w):
    A=np.array(Image.open(old).convert('RGBA')); N=A.copy()
    for (qx,qy,qw,qh),(x,y) in rects:
        c=np.array(V[w].crop((x,y,x+qw,y+qh))); a0=np.array(Image.open(f'/tmp/va/v{w}.png').convert('RGB').crop((x,y,x+qw,y+qh))).astype(int); o=A[qy:qy+qh,qx:qx+qw].astype(int); m=o[...,3]>200
        print(w,(x,y,qw,qh),'dif com o mapa antigo',round(np.abs(a0-o[...,:3])[m].mean(),1)); N[qy:qy+qh,qx:qx+qw,:3]=c
    N[N[...,3]==0]=0; return Image.fromarray(N)
for w,L in O.items(): troca(B+f'obj_{w}.png',[(p['q'],(round(p['x']*1.5),round(p['y']*1.5))) for p in L],int(w)).save(J+f'arte/mapa/obj_{w}.png')
t=Image.open(B+'torre.png'); troca(B+'torre.png',[((0,0,t.width,t.height),(1371,538))],11).save(J+'arte/mapa/torre.png')

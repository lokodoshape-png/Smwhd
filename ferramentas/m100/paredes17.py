"""paredes ligadas de cada mundo (Labs): 128x128 por textura, espelhada para repetir sem emenda"""
import json,numpy as np
from PIL import Image,ImageEnhance,ImageOps
J='/home/claude/rw/jogo/arte/'; im=Image.open('/home/claude/rw/tools/hf13/s17_paredes.jpeg').convert('RGB'); a=np.array(im).astype(int); mg=(a[...,0]>190)&(a[...,1]<90)&(a[...,2]>190)
def faixas(v):
    o=[];i=None
    for k,x in enumerate(list(v)+[True]):
        if not x and i is None: i=k
        if x and i is not None:
            if k-i>100: o.append((i,k))
            i=None
    return o
X=faixas(mg.mean(0)>.8); Y=faixas(mg.mean(1)>.8); print(len(X),len(Y)); W=Image.new('RGB',(1024,768))
for r,(y0,y1) in enumerate(Y):
    for c,(x0,x1) in enumerate(X):
        t=im.crop((x0+7,y0+7,x1-7,y1-7)).resize((128,128),Image.BOX); t=ImageEnhance.Contrast(t).enhance(1.12)
        if (r,c) in ((0,0),(0,3),(2,0)): t=ImageEnhance.Brightness(t).enhance(1.35)
        t=t.quantize(40).convert('RGB'); q=Image.new('RGB',(256,256)); m=ImageOps.mirror(t); q.paste(t,(0,0)); q.paste(m,(128,0)); q.paste(ImageOps.flip(t),(0,128)); q.paste(ImageOps.flip(m),(128,128)); W.paste(q,(c*256,r*256))
W.save(J+'paredes17.png')
S=json.load(open(J+'sprites.json')); M=S.get('meta',S)
for k in [k for k in M if k.startswith('elo_')]: del M[k]
json.dump(S,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':'))
import os
for f in ('elos17.png','elos17.png.import'):
    if os.path.exists(J+f): os.remove(J+f)

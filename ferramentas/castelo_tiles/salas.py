"""Saloes de castelo: mesma receita dos interiores (pixel de 2, 160 cores, espelho)"""
from PIL import Image,ImageOps,ImageEnhance
import cv2,numpy as np,os
F='/home/claude/rw/jogo/fundos/%s.fundo'; W=Image.new('RGB',(1560,1060))
for n,k in enumerate(['c_1','c_3','c_5','c_7','c_10','f_1','f_3','f_5','i_5','i_77']):
    a=cv2.imread(f'sala/{k}.webp')
    def some(x0,y0,x1,y1):
        m=np.zeros(a.shape[:2],np.uint8); m[y0:y1,x0:x1]=255; return cv2.inpaint(a,m,7,cv2.INPAINT_TELEA)
    if k=='c_7': a=some(484,856,586,1030)
    if k=='f_3': a=some(722,838,890,1004)
    if k=='i_77': a=some(1138,892,1300,1030)
    if k=='i_5': a=some(215,725,372,955)
    im=Image.fromarray(a[...,::-1]); w,h=im.size; nh=w//2; im=im.crop((0,(h-nh),w,h)).resize((540,270),Image.LANCZOS)
    im=im.quantize(160,method=Image.MEDIANCUT,dither=0).convert('RGB').resize((1080,540),0); im=ImageEnhance.Brightness(im).enhance({'c_3':.86,'f_3':.84,'c_5':1.12,'c_7':1.16,'c_1':1.10,'f_5':.80}.get(k,1.0)); im=ImageEnhance.Contrast(im).enhance(.86)
    o=Image.new('RGB',(2160,540)); o.paste(im,(0,0)); o.paste(ImageOps.mirror(im),(1080,0)); o.save(F%k,'WEBP',quality=84,method=6); print(k,os.path.getsize(F%k)//1024,'KB'); W.paste(im.resize((520,260)),(n%3*520,n//3*264))
W.save('/tmp/sal.jpg')

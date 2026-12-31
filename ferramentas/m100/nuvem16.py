# nuvens pintadas no Labs: mapa (vermelho = claridade, para o shader) e versão clara para as viagens
from PIL import Image
import numpy as np
im=Image.open('/home/claude/rw/tools/hf13/nuvem01').convert('RGB'); W,H=im.size; a=np.array(im).astype(float)
k=np.clip((a[...,1]-np.maximum(a[...,0],a[...,2])-14)/150,0,1); al=1-k; c=a.copy(); c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2])*1.02)
# média com alfa, 1600x900
def red(x,w,h): return np.array(Image.fromarray(x.astype('float32')).resize((w,h),Image.BOX))
A=red(al,1600,900); C=np.stack([red(c[...,i]*al,1600,900)/np.maximum(A,1e-3) for i in range(3)],-1); al=(A>.5)
L=C.mean(-1); cel=[]
o=np.zeros((728,1600,4),'uint8'); src=slice(86,86+728); l=L[src]; m=al[src]
v=np.clip((l-70)/(250-70),0,1); v=np.round(v*11)/11; o[...,0]=(28+(v**1.9)*205).astype('uint8'); o[...,3]=m*255; Image.fromarray(o).save('/home/claude/rw/jogo/arte/mapa/nuvens14.png')
w=np.zeros((728,1600,4),'uint8'); p=np.array([[118,140,196],[150,174,222],[186,206,240],[216,230,250],[240,247,255],[255,255,255]]); q=np.clip((v*5.99).astype(int),0,5); w[...,:3]=p[q]; w[...,3]=m*255; Image.fromarray(w).save('/home/claude/rw/jogo/arte/mapa/nuvens_claras.png')
b=Image.new('RGBA',(1600,728),(80,120,190,255)); b.alpha_composite(Image.fromarray(w)); b.convert('RGB').save('/tmp/a.png')

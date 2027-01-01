import sys; sys.path.insert(0,'/tmp')
import mk,zlib,io
import numpy as np
from PIL import Image
from scipy import ndimage as nd
g=np.frombuffer(zlib.decompress(open('fundos/vale_3_g.fundo','rb').read()),np.uint8).reshape(288,512).copy()
im=np.array(Image.open(io.BytesIO(open('fundos/vale_3.fundo','rb').read())).convert('RGB').resize((1024,576),Image.BOX)).astype(int)
R,G,B=im[...,0],im[...,1],im[...,2]
ob=((R-B>12)|(R+G+B<330))
z=np.zeros_like(ob); z[440:572,612:990]=True
ob&=z; ob=nd.binary_closing(ob,iterations=7); ob=nd.binary_fill_holes(ob); ob=nd.binary_opening(ob,iterations=3); ob=nd.binary_dilation(ob,iterations=2)
o2=ob[::2,::2]
area=np.zeros_like(g,bool); area[222:283,306:508]=True
livre=(g&127)>0; idx=nd.distance_transform_edt(~livre,return_indices=True)[1]; prox=g[idx[0],idx[1]]
abre=area&~livre&~o2; 
# beirada do lago congelado: também é gelo, pode pisar
lago=np.zeros_like(g,bool); lago[88:222,194:462]=True; abre|=lago&~livre
g[abre]=prox[abre]
# abaixo da linha das casas a borda de baixo continua fechada
g[283:,:]=g[283:,:]&128
open('fundos/vale_3_g.fundo','wb').write(zlib.compress(g.tobytes(),9)); mk.faz(3,'/tmp/m3.jpg',(1000,760,2048,1152))

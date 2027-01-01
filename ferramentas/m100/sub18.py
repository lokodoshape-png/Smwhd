import sys; sys.path.insert(0,'/home/claude/m100'); from arte18 import *
import cv2
im=chave('s18_sub.jpeg'); W0=np.array(Image.open(S+'s18_sub.jpeg').convert('RGB')); c=celas(im,4,4); print(len(c)); s=.2
T=W0[150:290,262:440] # capacete do quadro 1
def helm(r,k):
    im_,x0,y0=c[(r,k)]; a=np.array(im_); rgb=a[...,:3].copy(); rgb[a[...,3]==0]=(255,0,255); best=None
    for ang in (0,-8,8,16,24):
        h,w=T.shape[:2]; R=cv2.getRotationMatrix2D((w/2,h/2),-ang,1); t=cv2.warpAffine(T,R,(w,h),borderValue=(255,0,255)); q=cv2.matchTemplate(rgb,t,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(q)
        if best is None or v>best[0]: best=(v,p[0]+w/2,p[1]+h/2)
    return best
L=[]; A={}
def quadro(r,k,hx,hy):
    if (r,k) not in A:
        v,cx,cy=helm(r,k); print(r,k,round(v,2)); o,b=reduz(c[(r,k)][0],s); A[(r,k)]=(o.crop(b),cx*s-b[0],cy*s-b[1]); 
    o,cx,cy=A[(r,k)]; return (r,k),cx-hx,cy-hy
Q={'nada':[quadro(k//4,k%4,18,-44) for k in range(8)],'sobe_n':[quadro(2,k//2,0,-72) for k in range(8)],'desce_n':[quadro(3,k//2,24,-35) for k in range(8)],'boia':[quadro(2,k,0,-72) for k in (1,1,2,2,3,3,2,2)]}
pos={}; x=y=2; F=Image.new('RGBA',(512,512)); hl=0
for k,(o,_,_) in A.items():
    if x+o.width+2>512: x=2; y+=hl+2; hl=0
    F.paste(o,(x,y)); pos[k]=(x,y,o.width,o.height); x+=o.width+2; hl=max(hl,o.height)
# blocos que piscam: 20 de 56 px
p=celas(chave('s18_pis.jpeg',True),5,4); y+=hl+4; x=2; print(len(p))
for z in range(20):
    b=p[(z//5,z%5)][0].resize((56,56),Image.BOX)
    if z==14: # placa lisa com a gota do mar no lugar do desenho antigo
        a=np.array(b); g=np.array(p[(3,1)][0].resize((56,56),Image.BOX)); a[17:40,17:40]=(30,28,44,255); pc=g[16:41,16:41].copy(); b=Image.fromarray(a); zz=Image.fromarray(pc).resize((21,21),Image.BOX); b.paste(zz,(18,18))
    a=np.array(b); a[...,3]=np.where(a[...,3]>120,255,0); b=Image.fromarray(a)
    if x+58>512: x=2; y+=58
    F.paste(b,(x,y)); M[('pis_a%d' if z<10 else 'pis_e%d')%(z%10+1)]={'folha':'sub18','q':[[x,y,56,56,0,0]],'k':48/56}; x+=58
F=F.crop((0,0,512,y+60)); F.save(J+'sub18.png'); print(F.size)
bi={'nada':[-46,-32,90],'sobe_n':[-4,0,0],'desce_n':[-30,-72,180],'boia':[-8,-4,0]}
for n,v in Q.items(): M['r13_submarino_'+n]={'folha':'sub18','k':1.1,'bico':[bi[n]],'q':[[*pos[k],round(ax,1),round(ay,1)] for k,ax,ay in v]}
json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':'))
V=Image.new('RGBA',F.size,(70,90,120,255)); V.alpha_composite(F); V.resize((1024,F.height*2),0).convert('RGB').save('/tmp/sub18.png')

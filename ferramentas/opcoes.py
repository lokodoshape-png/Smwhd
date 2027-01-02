import cv2,numpy as np
from p5 import pecas,painel,P
from nuvens import N as NUV
W,H=640,288
def cola(v,f,x,y,k=1,cy=True):
    f=np.repeat(np.repeat(f,k,0),k,1); h,w=f.shape[:2]; y=y-h if cy else y; x0,y0,x1,y1=max(0,x),max(0,y),min(v.shape[1],x+w),min(v.shape[0],y+h)
    if x1<=x0 or y1<=y0: return
    f=f[y0-y:y1-y,x0-x:x1-x]; a=f[...,3:]/255; v[y0:y1,x0:x1]=v[y0:y1,x0:x1]*(1-a)+f[...,:3]*a
def ceu(a=(236,150,44),b=(255,226,160)): t=np.linspace(0,1,12).repeat(24)[:H,None,None]; return np.broadcast_to(np.array(a)*(1-t)+np.array(b)*t,(H,W,3)).astype(np.uint8).copy()
# ---- C: última prancha
v=ceu(); c=P[121:182,1264:1527].copy(); m=np.zeros(c.shape[:2],np.uint8); 
for x0,x1 in ((83,107),(140,162)): m[28:61,x0:x1]=1
c=cv2.inpaint(c,m,3,cv2.INPAINT_TELEA); fundo=c[14:58]; 
faixa=np.hstack([fundo[:,100:],fundo[:,82:160][:,::-1],fundo[:,100:180]]); faixa=np.repeat(np.repeat(faixa,2,0),2,1)[:,:W]
hs=cv2.cvtColor(faixa,cv2.COLOR_BGR2HSV); al=np.full(faixa.shape[:2],255,np.uint8); al[:30]=np.linspace(0,255,30)[:,None]; faixa=faixa.copy(); cola(v,np.dstack([faixa,al]),0,262); v[258:]=(52,120,40)
for q,x,y in ((NUV[0],30,70),(NUV[1],250,64),(NUV[0],450,86)): cola(v,q,x,y)
gr=P[145:172,740:804]
def chao(v,x0,x1,y):
    t=gr[:, 3:-3]; h=t.shape[0]
    for x in range(x0,x1,t.shape[1]): 
        w=min(t.shape[1],x1-x); v[y:y+h,x:x+w]=t[:,:w][:H-y]
        yy=y+h
        k=0
        while yy<H: d=t[12:h-2]; d=d[::-1] if k%2==0 else d; e=min(d.shape[0],H-yy); v[yy:yy+e,x:x+w]=d[:e,:w]; yy+=e; k+=1
    v[y:,x0:x0+1]=20; v[y:,x1-1:x1]=20; v[y:y+1,x0:x1]=(10,40,10)
chao(v,0,250,236); chao(v,300,W,236)
T=painel(941,119,1154,179,40); big=P[119:182,1264:1352]
def pt(x0,x1,y0=119,y1=180): 
    f=P[y0:y1,x0:x1]; h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); b=((h[...,0]>98)&(h[...,0]<138)&(h[...,2]<85)&(h[...,2]>26)&(h[...,1]>60)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(b,connectivity=4); b=np.isin(l,[i for i in range(1,n) if s[i,4]>10]); d=(~b).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(d,connectivity=8); ok=[i for i in range(1,n) if s[i,4]>14 and (s[i,4]==max(s[1:,4]) or (s[i,0]>1 and s[i,0]+s[i,2]<d.shape[1]-1 and s[i,1]>0))]; d=np.isin(l,ok); ys=np.where(d.any(1))[0]; d[:0]=0; return np.dstack([f,(d*255).astype(np.uint8)])[ys[0]:ys[-1]+1]
fl=pt(942,974,140,176); mg=pt(976,1002,140,176); a1=pt(996,1050,122,176); a2=pt(1050,1096,132,176); ce=pt(1098,1155,145,176)
cola(v,a1,14,238,2); cola(v,ce,150,238); cola(v,fl,310,238); cola(v,mg,218,238); cola(v,a2,520,238,2); cola(v,ce,400,238); cola(v,mg,470,238)
tj=pt(1206,1238,122,180); br=P[125:178,1207:1236]; blk=cv2.imread('v19.png')[0:150,0:150]; b1=cv2.resize(blk,(30,30),interpolation=cv2.INTER_AREA); b2=cv2.resize(cv2.imread('v19.png')[0:150,450:600],(30,30),interpolation=cv2.INTER_AREA)
for i,b in enumerate((b2,b1,b1,b2)): cola(v,np.dstack([b,np.full((30,30),255,np.uint8)]),350+i*30,150)
R=pecas(14,115,714,180,'ric2'); FO=pecas(14,226,714,293,'for'); R=[r for r in R if r[0][3]>30]; FO=[r for r in FO if r[0][3]>30]
nm=lambda i:R[i][1]
idx={ 'idle':0,'andar':1,'correr':2}
print([tuple(int(z) for z in r[0]) for r in R]); print([tuple(int(z) for z in r[0]) for r in FO])
cola(v,[r[1] for r in R if 58<r[0][2]<68 and r[0][3]<56][0],110,239); 
D=[f for (_,_,w,h),f in R]; F_=[f for _,f in FO]
import extrair as E
ini=E.D['cogumelo_anda'][0]; bes=E.D['besouro_anda'][0]
for f,x in ((ini,330),(bes,440)): f=cv2.resize(f,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA); f[...,3]=(f[...,3]>110)*255; cola(v,f,x,238)
C=v
out=np.repeat(np.repeat(C,3,0),3,1); cv2.imwrite('w4.png',out)

from PIL import Image,ImageDraw,ImageFont
ft=lambda t:ImageFont.truetype('/home/claude/rw/jogo/arte/fonte.ttf',t)
def linha(sp,k,alt,cor):
    f=np.full((alt,1920,3),cor,np.uint8); x=24
    for q in sp:
        if x+q.shape[1]*k>1910: break
        cola(f,q,x,alt-14,k); x+=q.shape[1]*k+22
    return f
def tit(t,cor):
    i=Image.new('RGB',(1920,64),cor); ImageDraw.Draw(i).text((24,8),t,font=ft(34),fill=(255,255,255)); return np.array(i)[:,:,::-1]
from prancha import quadros; q=quadros(); B=[q[a][b][1] for a,b in (('normal',0),('normal',4),('normal',8),('normal',12),('cabeludo',0),('cabeludo',7),('capa',12),('eletrico',5),('pedra',0),('ninja',4),('gigante',0))]
from montar_ori import ORI
def orig(f): X0,Y0,X1,Y1,a=E.REC[id(f)]; return np.dstack([ORI[Y0//2:Y0//2+a.shape[0]//2,X0//2:X0//2+a.shape[1]//2],((cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA)>110)*255).astype(np.uint8)])
A=[orig(E.D[a][b]) for a,b in (('ricky_parado',0),('ricky_anda',1),('ricky_corre',1),('ricky_corre',3),('ricky_pula',0),('dourado_corre',0),('nuvem_plana',1),('blindado_parado',0),('blindado_soco',0),('ricky_festa',1))]
al=[r[1] for r in R]+F_[1:]
o=[tit('OPÇÃO 1: última prancha ("Pacote completo de assets")',(150,30,40)),np.repeat(np.repeat(C,3,0),3,1),linha(al[:9],3,220,(74,52,60)),linha(F_[1:],3,230,(74,52,60)),tit('OPÇÃO 2: prancha de transformações (é a que está no jogo hoje)',(40,60,120)),linha(B,3,220,(74,52,60)),tit('OPÇÃO 3: primeiro pacote',(40,90,60)),linha(A,2,200,(74,52,60))]
cv2.imwrite('/home/claude/out/opcoes-de-arte.png',np.vstack(o))

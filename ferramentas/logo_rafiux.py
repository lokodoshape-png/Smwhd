"""Logo RAFIUX: mascote do SpriteCook + letras em pixel, cada letra num quadro (animada no jogo) e a versao inteira"""
import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
FT=sys.argv[1]; f=ImageFont.truetype(FT,64)
try: f.set_variation_by_axes([900])
except Exception: pass
def letra(c):
    im=Image.new('L',(96,84),0); d=ImageDraw.Draw(im); d.text((48,42),c,font=f,fill=255,anchor='mm'); m=np.array(im); M=np.float32([[1,-.16,.16*42],[0,1,0]]); m=cv2.warpAffine(m,M,(96,84),flags=cv2.INTER_NEAREST); m=(m>120).astype(np.uint8)
    o=np.zeros((84,96,4),np.uint8); k3=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)); k2=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)); som=np.zeros_like(m)
    for i in range(1,7): som|=np.roll(m,i,0)
    o[cv2.dilate(m|som,k3)>0]=(48,14,22,255); o[(som>0)]=(120,26,80,255); y=np.arange(84)[:,None,None]; ys=np.where(m.any(1))[0]; a=(y-ys.min())/max(1,np.ptp(ys))
    ouro=np.where(a<.48,np.float32([140,235,255])*(1-a/.48)+np.float32([50,190,255])*(a/.48),np.float32([30,110,255])*(1-(a-.48)/.52)+np.float32([150,40,215])*((a-.48)/.52)); g=np.dstack([np.broadcast_to(ouro,(84,96,3)),np.full((84,96),255)]).astype(np.uint8)
    o[m>0]=g[m>0]; er=cv2.erode(m,np.ones((3,3),np.uint8)); bo=(m>0)&(er==0); up=bo&(np.roll(m,2,0)==0); o[up]=(235,250,255,255); return o
L=[letra(c) for c in 'RAFIUX']; X3=lambda f:np.repeat(np.repeat(f,3,0),3,1); cv2.imwrite('../jogo/arte/ui/raf_letras.png',X3(np.hstack(L)))
m=cv2.imread('sc/logorafiux.png',-1); m[m[...,3]<128]=0; print(m.shape); cv2.imwrite('../jogo/arte/ui/raf_mascote.png',np.repeat(np.repeat(m,4,0),4,1))
def cola(c,p,x,y): h,w=p.shape[:2]; r=c[y:y+h,x:x+w]; a=p[...,3]>0; r[a]=p[a]
C=np.zeros((190,440,4),np.uint8); cola(C,m,220-m.shape[1]//2,2); xs=20
for i,l in enumerate(L):
    u=np.where(l[...,3].any(0))[0]; l=l[:,u.min():u.max()+1]; L[i]=l
tot=sum(l.shape[1]-5 for l in L); x=220-tot//2
for l in L: cola(C,l,x,98); x+=l.shape[1]-5
C=X3(C); cv2.imwrite('../jogo/arte/ui/raf_logo.png',C); a=C[...,3:]/255.; cv2.imwrite('/tmp/l.jpg',(C[...,:3]*a+np.array([50,18,24])*(1-a)).astype(np.uint8)); cv2.imwrite('/home/claude/out/rafiux-logo.png',C)
print([ (int(np.where(z[...,3].any(0))[0].min()),z.shape[1]) for z in L])

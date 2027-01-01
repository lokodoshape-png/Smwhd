"""tronos do Hugging Face: recorte do fundo, mesma escala, lado certo e o braço da frente em camada própria"""
import sys; sys.path.insert(0,'/home/claude/m100'); from arte18 import *; from PIL import ImageDraw; import cv2,pickle
D='/home/claude/rw/tronos/'; E_=.2
# quina interna do braço da frente (do encosto até a ponta), assento, chão
G=dict(trollzito=([(735,590),(690,612),(486,712)],(585,650)),moneycoach=([(730,575),(685,588),(482,694)],(570,625)),climatico=([(720,580),(665,600),(478,690)],(565,640)),teorico=([(752,585),(659,598),(464,694)],(560,655)),ragegamer=([(760,595),(715,606),(528,706)],(605,650)),
 guruzinha=([(700,615),(655,630),(474,734)],(560,690)),haterzinho=([(840,570),(749,596),(609,656),(518,680)],(600,655)),botnet=([(680,640),(637,660),(485,740)],(545,715)),rainha=([(745,595),(700,606),(560,672),(512,700)],(595,655)),tiktreta=([(775,578),(692,586),(493,690)],(565,635)))
def corta(n):
    im=Image.open(D+f'hf_{n}.webp').convert('RGB')
    if n in('teorico','haterzinho'): im=im.transpose(Image.FLIP_LEFT_RIGHT)
    a=np.array(im).astype(int); bg=np.median(np.r_[a[:20].reshape(-1,3),a[-20:].reshape(-1,3)],0); df=np.abs(a-bg); d_=df.sum(2); 
    # sombra lisa no chão: mesma cor do fundo, mais escura
    r=a/np.maximum(bg,1); som=(r.max(2)-r.min(2)<.16)&(r.mean(2)>.38)&(r.mean(2)<1.06) if n not in('haterzinho','tiktreta') else d_<46
    f=(d_<46)|som; L,c=nd.label(f); brd=np.unique(np.r_[L[0],L[-1],L[:,0],L[:,-1]]); k=np.isin(L,brd[brd>0]); s=nd.sum(f,L,range(1,c+1))
    for i,v in enumerate(s,1):
        if v>260 and d_[L==i].mean()<40: k|=L==i
    R_,G_,B_=a[...,0],a[...,1],a[...,2]
    if n=='climatico': k|=(R_>G_+18)&(R_>B_+10)
    elif n not in('haterzinho','tiktreta'): k|=(B_-R_>85)&(B_-G_>45)
    m=~k; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); l,c=nd.label(m); z=nd.sum(m,l,range(1,c+1)); m=np.isin(l,[i+1 for i,v in enumerate(z) if v>900]); m=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
    # franja do fundo na beirada vira contorno escuro
    be=m&~nd.binary_erosion(m,iterations=7); fr=be&(np.abs(a-bg).sum(2)<150); a[fr]=(18,12,24)
    return np.dstack([a,m*255]).astype(np.uint8)
def camadas(n):
    a=corta(n); q,hip=G[n]; ys=np.nonzero(a[...,3].any(1))[0]; fundo=ys.max(); poly=q+[(q[-1][0]+4,q[-1][1]+40),(q[-1][0]+6,fundo+5),(1020,fundo+5),(1020,q[0][1])]; m=Image.new('L',(1024,1024),0); ImageDraw.Draw(m).polygon(poly,fill=255); m=np.array(m)>0; fr=a.copy(); fr[~m,3]=0
    o,b=reduz(Image.fromarray(a),E_); f,_=reduz(Image.fromarray(fr),E_); xs=np.nonzero(a[int(fundo*.8):,:,3].any(0))[0]; return o,f,(hip[0]*E_,hip[1]*E_),((560)*E_,fundo*E_-5)
if __name__=='__main__':
    V=Image.new('RGBA',(5*210,2*210),(84,96,124,255)); W=V.copy()
    for i,n in enumerate(G):
        o,f,h,p=camadas(n); V.alpha_composite(o,(i%5*210,i//5*210)); W.alpha_composite(f,(i%5*210,i//5*210))
    Image.fromarray(np.vstack([np.array(V),np.array(W)])).convert('RGB').resize((1575,1260),0).save('/tmp/hf.png')

"""Deixa tudo na mesma grade de pixel: cenas (cine_*), abertura (ab_*), busto do menu, logo e molduras da interface. Le os originais de velho/borrado (copia feita na primeira vez)."""
import cv2,numpy as np,os,shutil,json,sys
from PIL import Image
J='/home/claude/rw/jogo/'; V='/home/claude/rw/velho/borrado/'; os.makedirs(V,exist_ok=True)
def orig(p):
    d=V+os.path.basename(p)
    if not os.path.exists(d): shutil.copy(J+p,d)
    return d
def le(p,f=-1): return cv2.imdecode(np.fromfile(orig(p),np.uint8),f)
def quant(I,n):
    p=Image.fromarray(I[...,::-1].copy()); a=p.resize((max(8,p.width//3),max(8,p.height//3)),0).quantize(n,method=Image.Quantize.MEDIANCUT,dither=0); return np.asarray(p.quantize(palette=a,dither=0).convert('RGB'))[...,::-1].copy()
def grava(p,I): Image.fromarray((I[...,[2,1,0,3]] if I.shape[2]==4 else I[...,::-1]).copy()).save(J+p,'WEBP',lossless=True,quality=60,method=4)
def cine(n):
    I=le(f'fundos/cine_{n}.fundo',1); O=np.zeros((810,1920,3),np.uint8)
    for k in range(12):
        c=I[k//4*360:k//4*360+360,k%4*640:k%4*640+640]; c=cv2.bilateralFilter(c,5,18,2); c=cv2.addWeighted(c,1.9,cv2.GaussianBlur(c,(0,0),1.4),-.9,0); s=cv2.resize(c,(480,270),interpolation=cv2.INTER_AREA); O[k//4*270:k//4*270+270,k%4*480:k%4*480+480]=cv2.addWeighted(s,1.5,cv2.GaussianBlur(s,(0,0),.8),-.5,0)
    grava(f'fundos/cine_{n}.fundo',quant(O,240))
def pix(I,k,nit=.5,corte=128,n=0):
    h,w=I.shape[0]//k*k,I.shape[1]//k*k; q=I[:h,:w].astype(np.float32); a=q[...,3:]/255; s=cv2.resize(np.dstack([q[...,:3]*a,q[...,3]]),(w//k,h//k),interpolation=cv2.INTER_AREA); al=s[...,3:]; c=s[...,:3]/np.maximum(1,al)*255; c=np.clip(c*(1+nit)-cv2.GaussianBlur(c,(0,0),.9)*nit,0,255).astype(np.uint8)
    if n: c=quant(c,n)
    o=np.dstack([c,((al[...,0]>corte)*255).astype(np.uint8)]); o[o[...,3]==0]=0; o=cv2.resize(o,(w,h),interpolation=cv2.INTER_NEAREST); return cv2.copyMakeBorder(o,0,I.shape[0]-h,0,I.shape[1]-w,cv2.BORDER_CONSTANT)
def quadros(I,fw,fh,k,**z): # cada quadro na propria grade, para os pixels nao andarem
    O=np.zeros_like(I)
    for y in range(0,I.shape[0]-fh+1,fh):
        for x in range(0,I.shape[1]-fw+1,fw): O[y:y+fh,x:x+fw]=pix(I[y:y+fh,x:x+fw],k,**z)
    return O
def ui(n): return cv2.imread(orig(f'arte/ui/{n}.png'),-1)
def artes():
    for n in 'anjo chao continua festa fim jantar portal quarto queda rainha sacada tomada viral'.split(): cine(n)
    ab=json.load(open(J+'fases/abertura.json'))
    for n,a in ab.items():
        if n!='pecas': grava(f'fundos/ab_{n}.fundo',quadros(le(f'fundos/ab_{n}.fundo'),a[2],a[3],3 if n!='selfie' else 2,nit=.45))
    cv2.imwrite(J+'arte/ui/ricky_bracos_vivo.png',quadros(ui('ricky_bracos_vivo'),480,640,4,nit=.6)); cv2.imwrite(J+'arte/ui/ricky_vivo.png',quadros(ui('ricky_vivo'),480,312,4,nit=.6))
    L=ui('logo'); cv2.imwrite(J+'arte/ui/logo.png',pix(L,6,.7,128,40))
    s=pix(cv2.resize(L,(1100,450),interpolation=cv2.INTER_AREA),10,.9,120,32)[::10,::10]; cv2.imwrite(J+'arte/ui/logo_m.png',cv2.resize(s,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST))
def h(c,a=255): return (int(c[4:],16),int(c[2:4],16),int(c[:2],16),a)
def botao(o1,hi,ou,lo,b1,b2,b3,b4):
    """moldura 28x21 pixels; cada pixel vale 2 unidades"""
    w,H=28,21; I=np.zeros((H,w,4),np.uint8)
    def cx(x0,y0,x1,y1,c,corta):
        for y in range(y0,y1):
            for x in range(x0,x1):
                if min(x-x0,x1-1-x)+min(y-y0,y1-1-y)>=corta: I[y,x]=h(c)
    cx(0,0,w,H,o1,2); cx(1,1,w-1,H-1,ou,2); I[1,3:w-3]=h(hi); I[3:H//2,1]=h(hi); I[H-2,3:w-3]=h(lo); I[H//2:H-3,w-2]=h(lo); cx(2,2,w-2,H-2,o1,2); cx(3,3,w-3,H-3,b2,1); I[3,4:w-4]=h(b1); I[4,4:w-4]=h(b1); I[H-5,3:w-3]=h(b3); I[H-4,4:w-4]=h(b4)
    for x in (4,w-5): I[H//2,x]=h(hi); I[H//2+1,x]=h(lo)
    return cv2.resize(I,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
def painel(n,f1,f2,c,fino=False):
    """moldura limpa: contorno escuro, um fio de madeira clara e miolo liso"""
    I=np.zeros((n,n,4),np.uint8); K,A,B,C=h('1a100c'),h('e8b878'),h('b57a42'),h('6f4425')
    def r(a,x,corta=0):
        for y in range(a,n-a):
            for z in range(a,n-a):
                if min(z-a,n-a-1-z)+min(y-a,n-a-1-y)>=corta: I[y,z]=x
    r(0,K,2); r(1,B,2); I[1,3:-3]=A; I[-2,3:-3]=C; I[3:-3,1]=A; I[3:-3,-2]=C; r(2,K,1); r(3,h(f1),0); r(4,h(f2),0)
    return cv2.resize(I,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
def molduras():
    def S(n,I): orig(f'arte/ui/m_{n}.png'); cv2.imwrite(J+f'arte/ui/m_{n}.png',I)
    S('botao',botao('1a100c','d9a066','8a5630','5a351d','a06a3e','83522d','6b4124','532f19')); S('ouro',botao('2a1408','fff6cf','ffd763','b9721c','fff0a0','ffc93c','e89a22','b86a14')); S('aperta',botao('2a1408','ffe39a','d99a35','8a5220','c97a18','e8962a','f0a83c','ffc860')); S('off',botao('1a1614','8d857c','5f5750','443d38','57504a','4a433e','3f3935','332e2a'))
    S('painel',painel(24,'2c201a','241914',0)); S('caixa',painel(20,'2c201a','241914',0)); S('barra',painel(20,'2c201a','241914',0))
    # quadradinho do poder no mesmo estilo
    P_=painel(20,'3a2a20','1c130f',0); S('slot',cv2.resize(P_[::2,::2],(60,60),interpolation=cv2.INTER_NEAREST))
if __name__=='__main__':
    molduras()
    if 'molduras' not in sys.argv: artes()

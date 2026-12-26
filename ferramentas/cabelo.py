"""Ricky Cabeludo: cabelo volumoso desenhado por quadro, preso à posição da cabeça."""
import cv2,numpy as np,cairocffi as C,math,random
def surf(img):
    h,w=img.shape[:2]; a=img[...,3:]/255.; b=np.dstack([(img[...,:3]*a).astype(np.uint8),img[...,3]]).copy(); s=C.ImageSurface(C.FORMAT_ARGB32,w,h,bytearray(b.tobytes()),w*4); s._k=b; return s
def arr(s):
    a=np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),s.get_stride()//4,4).copy(); al=np.maximum(a[...,3:],1)/255.
    a[...,:3]=np.minimum(255,a[...,:3]/al); return a
def cabeca(img):
    al=img[...,3]>120; ys=np.where(al.any(1))[0]; hs=cv2.cvtColor(img[...,:3],cv2.COLOR_BGR2HSV)
    pele=al&(hs[...,0]<20)&(hs[...,1]>70)&(hs[...,2]>150)
    n,l,s,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(pele.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))); i=1+int(np.argmax(s[1:,4])); x,y,w,h,_=s[i]
    col=al[:, max(0,x):x+w]; topo=y
    while topo>max(0,y-24) and al[topo-1,min(al.shape[1]-1,x+w//2-4)]: topo-=1
    return x+max(0,w-74)//2,topo,min(w,74),topo+min(y+h-topo,76)
def cabelo(img,fase=0,cor=(.17,.09,.08),atras=None):
    M=46; h,w=img.shape[:2]; big=np.zeros((h+M+8,w+2*M,4),np.uint8); big[M:M+h,M:M+w]=img
    x,t,cw,b=cabeca(big); cx=x+cw*.44; cy=t+(b-t)*.40; R=(b-t)*.56
    s=C.ImageSurface(C.FORMAT_ARGB32,big.shape[1],big.shape[0]); c=C.Context(s); rng=random.Random(5)
    def bolas(frente):
        L=[]
        for k in range(13):
            a=math.pi*(.80+1.42*k/12); sw=math.sin(fase*2*math.pi+k*.7)*1.8
            L.append((cx+math.cos(a)*R*.86-3,cy+math.sin(a)*R*.84+sw,R*(.36+.05*(k%3))))
        L=[q for q in L]
        for a,bb,r in L: c.arc(a,bb,r+4,0,7); c.set_source_rgb(.06,.03,.03); c.fill()
        c.arc(cx-2,cy,R*.9,0,7); c.set_source_rgb(*cor); c.fill()
        for a,bb,r in L:
            g=C.RadialGradient(a-r*.3,bb-r*.4,1,a,bb,r); g.add_color_stop_rgb(0,*[min(1,v*2.1+.06) for v in cor]); g.add_color_stop_rgb(.55,*[v*1.25 for v in cor]); g.add_color_stop_rgb(1,*[v*.8 for v in cor]); c.set_source(g); c.arc(a,bb,r,0,7); c.fill()
        c.set_line_width(2.2); c.set_line_cap(C.LINE_CAP_ROUND)
        for a,bb,r in L[::1]:
            c.set_source_rgba(1,.55,.16,.6); c.arc(a,bb,r*.6,math.pi*1.05,math.pi*1.6); c.stroke()
    if atras: atras(c,x,t,cw,b,fase)
    bolas(0); c.set_source_surface(surf(big)); c.paint()
    # franja por cima do cabelo curto
    c.save(); 
    for k in range(6):
        px=x-2+cw*(.02+.175*k); py=t+7+abs(k-2.6)*2.6; r=(b-t)*.155
        c.arc(px,py,r+3,0,7); c.set_source_rgb(.06,.03,.03); c.fill()
    for k in range(6):
        px=x-2+cw*(.02+.175*k); py=t+7+abs(k-2.6)*2.6; r=(b-t)*.155
        g=C.RadialGradient(px-3,py-5,1,px,py,r); g.add_color_stop_rgb(0,*[min(1,v*2.1+.06) for v in cor]); g.add_color_stop_rgb(1,*cor); c.set_source(g); c.arc(px,py,r,0,7); c.fill()
    # tapa a emenda no topo
    c.rectangle(x+4,t-R*.35,cw*.82,R*.36); c.set_source_rgba(*cor,0); c.fill(); c.restore()
    return arr(s)
if __name__=='__main__':
    from extrair import D
    F=[]
    for k in ('ricky_parado','ricky_corre','ricky_pula','ricky_cai','ricky_agacha','ricky_dano','ricky_festa','ricky_rasteja','ricky_escada'): F+=[cabelo(D[k][0],.2)]
    W=sum(f.shape[1] for f in F); v=np.full((230,W,3),(240,220,140),np.uint8); x=0
    for f in F:
        h,w=f.shape[:2]; a=f[...,3:]/255.; v[225-h:225,x:x+w]=v[225-h:225,x:x+w]*(1-a)+f[...,:3]*a; x+=w
    cv2.imwrite('v2.png',v)

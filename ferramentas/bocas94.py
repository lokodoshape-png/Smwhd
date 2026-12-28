"""Bocas do Ricky do menu: mesma cabeça do quadro 0, com 6 bocas (0 sorriso, 1 fechada, 2 E/I, 3 A médio, 4 A grande, 5 O/U) e olhos abertos ou piscando."""
import cv2,numpy as np,sys
U='/home/claude/rw/jogo/arte/ui/'; S=cv2.imread(U+'ricky_bracos_vivo.png',-1)[:640,:480].copy(); K=(12,6,10,255); G=(250,250,250,255); E=(34,16,66,255); L=(84,70,226,255); LL=(120,110,240,255)
m=np.zeros(S.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32([(207,184),(224,186),(300,212),(302,226),(284,243),(252,240),(222,226),(209,206)])],255)
lim=cv2.inpaint(S[...,:3],m,5,cv2.INPAINT_TELEA); lim=np.where(m[...,None]>0,cv2.GaussianBlur(lim,(0,0),6),lim); LI=S.copy(); LI[...,:3]=lim
Z=3; c0=np.array([253.,213.]); an=np.deg2rad(17); R=np.array([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]])
def P(a): return np.int32(np.round((np.array(a,float)@R.T+c0)/Z))
def boca(tipo):
    im=LI.copy(); c=np.zeros((214,160,4),np.uint8)
    def f(a,k): cv2.fillPoly(c,[P(a)],k)
    def l(a,k,w): cv2.polylines(c,[P(a)],False,k,w)
    if tipo==1: l([(-38,-8),(-24,2),(-6,7),(12,7),(28,1),(38,-8)],K,2); l([(-14,18),(10,18)],(60,120,215,255),1)
    else:
        w,h,t={2:(38,18,11),3:(36,30,9),4:(38,46,10),5:(17,32,0)}[tipo]
        if tipo==5: o=[(w*np.cos(a),4+h*.62*np.sin(a)) for a in np.linspace(0,6.28,22)[:-1]]; topo=[]
        else: o=[(-w,-11),(-w*.5,-5),(0,-3),(w*.5,-5),(w,-9),(w*.86,h*.35),(w*.55,h*.78),(0,h),(-w*.5,h*.80),(-w*.86,h*.32)]
        big=[(x*(1+6.5/max(w,1)),y+(6 if y>0 else -6)) for x,y in o]; f(big,K); f(o,E if tipo!=2 else G)
        if tipo==2: l([(-30,3),(0,8),(30,3)],(120,110,120,255),1)
        mk=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(mk,[P(o)],255)
        if tipo in(3,4):
            q=c.copy(); cv2.fillPoly(q,[P([(-w,-14),(w,-12),(w*.9,-4+t*.8),(0,t),(-w*.9,-6+t*.8)])],G); cv2.ellipse(q,(tuple(map(float,P([(-2,h*.95)])[0])),(w*1.15/Z,h*.75/Z),17),L,-1); cv2.ellipse(q,(tuple(map(float,P([(-2,h*.80)])[0])),(w*.5/Z,h*.22/Z),17),LL,-1); c=np.where(mk[...,None]>0,q,c)
        if tipo==5: q=c.copy(); cv2.ellipse(q,(tuple(map(float,P([(0,22)])[0])),(24/Z,16/Z),17),L,-1); c=np.where(mk[...,None]>0,q,c)
    g=cv2.resize(c,(480,642),interpolation=0)[:640]; b=g[...,3]>0; im[b]=g[b]; return im
def pisca(im):
    im=im.copy(); pele=S[132,206].copy(); pele[:]=(120,190,248,255)
    for x0,y0,x1,y1 in((210,124,250,162),(306,156,334,192)):
        r=im[y0:y1,x0:x1]; k=np.zeros(r.shape[:2],bool); hsv=r[...,:3].astype(int); k|=(hsv.min(2)>200)|((hsv.max(2)<70)); mm=np.zeros(r.shape[:2],np.uint8); cv2.ellipse(mm,((x1-x0)//2,(y1-y0)//2),((x1-x0)//2-2,(y1-y0)//2-3),0,0,360,255,-1); r[(mm>0)]=pele
        cx,cy=(x0+x1)//2,(y0+y1)//2+3
        for k2 in range(-4,5):
            yy=cy-int(6*(1-(k2/4.)**2)) ; xx=cx+k2*3; w=(x1-x0)/40.
            cv2.rectangle(im,(int(cx+k2*3*w),yy),(int(cx+k2*3*w)+2,yy+3),K,-1)
    return im
O=[S]+[boca(k) for k in range(1,6)]; F=np.vstack([np.hstack(O),np.hstack([pisca(o) for o in O])]); cv2.imwrite(U+'ricky_diz.png',F)
def bg(x): al=x[...,3:]/255.; return (x[...,:3]*al+np.array([200,150,90])*(1-al)).astype('uint8')
cv2.imwrite('/tmp/bz.png',np.vstack([np.hstack([cv2.resize(bg(o)[60:330,60:420],(480,360),interpolation=0) for o in O[:3]]),np.hstack([cv2.resize(bg(o)[60:330,60:420],(480,360),interpolation=0) for o in [O[3],O[4],pisca(O[5])]])]))

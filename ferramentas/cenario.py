"""Terrenos sem emenda (a partir dos blocos do pacote) e fundos em camadas dos mundos."""
import cv2,numpy as np,math,random,cairocffi as C
from desenho import cl
from cabelo import arr
from extrair import D,hue
rng=np.random.default_rng(4)
def quilt(am,N=288,P=48,O=16):
    """textura contínua nas quatro bordas por colagem de retalhos com corte de menor erro"""
    out=np.zeros((N,N,3),np.float32); ok=np.zeros((N,N),bool); st=P-O; n=N//st
    def corte(e):  # e: P x O -> máscara (1=novo)
        c=e.copy()
        for i in range(1,len(c)):
            l=np.pad(c[i-1],1,constant_values=1e9); c[i]+=np.minimum(np.minimum(l[:-2],l[1:-1]),l[2:])
        m=np.zeros(e.shape,np.float32); j=int(c[-1].argmin())
        for i in range(len(c)-1,-1,-1):
            m[i,j:]=1
            if i: a=max(0,j-1); j=a+int(c[i-1][a:j+2].argmin())
        return m
    for gy in range(n):
        for gx in range(n):
            ys=(np.arange(P)+gy*st)%N; xs=(np.arange(P)+gx*st)%N; ix=np.ix_(ys,xs); velho=out[ix]; k=ok[ix].astype(np.float32); best=None
            for _ in range(260):
                a=am[rng.integers(len(am))]; y=rng.integers(0,a.shape[0]-P+1); x=rng.integers(0,a.shape[1]-P+1); c=a[y:y+P,x:x+P].astype(np.float32)
                e=(((c-velho)**2).sum(2)*k).sum()
                if best is None or e<best[0]: best=(e,c)
            c=best[1]; er=((c-velho)**2).sum(2); m=np.ones((P,P),np.float32)
            if k[P//2,:O].all(): m[:,:O]=np.minimum(m[:,:O],corte(er[:,:O]))
            if k[:O,P//2].all(): m[:O]=np.minimum(m[:O],corte(er[:O].T).T)
            if k[P//2,-O:].all(): m[:,-O:]=np.minimum(m[:,-O:],corte(er[:,::-1][:,:O])[:,::-1])
            if k[-O:,P//2].all(): m[-O:]=np.minimum(m[-O:],corte(er[::-1][:O].T).T[::-1])
            m=np.where(k>0,cv2.GaussianBlur(m,(0,0),.8),1)[...,None]; out[ix]=velho*(1-m)+c*m; ok[ix]=True
    return out.clip(0,255).astype(np.uint8)
def recx(t):
    a=t[...,3]>200; ys=np.where(a.sum(1)>t.shape[1]*.6)[0]; xs=np.where(a.sum(0)>len(ys)*.6)[0]; return t[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def faixa(t,h=58):
    """faixa de topo repetível de 192 px, com base esfumada"""
    t=recx(t)[:h,7:-7]; w=t.shape[1]; o=14; s=t[:,:,:3].astype(np.float32); al=t[:,:,3].astype(np.float32); r=s[:,:w-o].copy(); f=np.linspace(0,1,o)[None,:,None]; r[:,:o]=s[:,:o]*f+s[:,w-o:]*(1-f); al=al[:,:w-o]
    b=np.clip((h-np.arange(h))/12,0,1)[:,None]; return cv2.resize(np.dstack([r,np.minimum(al,255)*b]).clip(0,255).astype(np.uint8),(96,h),interpolation=cv2.INTER_AREA)
def tint(im,m,add=(0,0,0)): o=im.astype(np.float32); o[...,:3]=o[...,:3]*np.array(m)[::-1]+np.array(add)[::-1]; return o.clip(0,255).astype(np.uint8)
def metal():
    s=C.ImageSurface(C.FORMAT_ARGB32,288,288); c=C.Context(s); r=random.Random(3)
    for gy in range(3):
        for gx in range(3):
            x,y=gx*96,gy*96; v=r.uniform(-.04,.04); g=C.LinearGradient(x,y,x+60,y+96); g.add_color_stop_rgb(0,.48+v,.53+v,.62+v); g.add_color_stop_rgb(1,.30+v,.33+v,.42+v); c.rectangle(x,y,96,96); c.set_source(g); c.fill(); c.rectangle(x+2,y+2,92,92); c.set_source_rgb(.13,.13,.19); c.set_line_width(4); c.stroke(); c.move_to(x+6,y+90); c.line_to(x+6,y+6); c.line_to(x+90,y+6); c.set_source_rgba(1,1,1,.28); c.set_line_width(3); c.stroke()
            for a,b in ((16,16),(80,16),(16,80),(80,80)): c.arc(x+a,y+b,6,0,7); c.set_source_rgb(.13,.13,.19); c.fill(); c.arc(x+a-1,y+b-1,4,0,7); c.set_source_rgb(.68,.72,.80); c.fill()
            if (gx+gy)%3==1:
                for k in range(4): c.rectangle(x+28,y+30+k*11,40,5); c.set_source_rgb(.13,.13,.19); c.fill()
    return arr(s)[...,:3]
def faixa_metal():
    s=C.ImageSurface(C.FORMAT_ARGB32,96,58); c=C.Context(s); c.rectangle(0,0,96,30); g=C.LinearGradient(0,0,0,30); g.add_color_stop_rgb(0,1,.82,.3); g.add_color_stop_rgb(1,.75,.48,.12); c.set_source(g); c.fill()
    for x in (0,48): c.move_to(x+6,30); c.line_to(x+30,0); c.line_to(x+48,0); c.line_to(x+24,30); c.close_path(); c.set_source_rgb(.14,.13,.2); c.fill()
    c.rectangle(0,0,96,5); c.set_source_rgb(.08,.05,.09); c.fill(); c.rectangle(0,28,96,5); c.set_source_rgb(.08,.05,.09); c.fill(); return arr(s)
def terrenos():
    import montar_ori as MO
    F={};S={}
    for n in ('colinas','floresta','pedra','deserto','gelo','sombra','lava','cristal'):
        ts=[MO.tile(n,i) for i in (0,1)]; y0=.42 if n in('colinas','floresta','deserto','gelo') else .16
        am=[t[int(t.shape[0]*y0):-6,4:-4,:3] for t in ts]; F[n]=quilt(am,N=144,P=20 if y0>.3 else 24,O=8); S[n]=faixa1(ts[0])
    F['ceu']=tint(F['colinas'],(.95,.85,1.0),(28,20,40)); S['ceu']=S['gelo']; F['metal']=cv2.resize(metal(),(144,144),interpolation=cv2.INTER_AREA); S['metal']=cv2.resize(faixa_metal(),(48,29),interpolation=cv2.INTER_AREA); F['final']=tint(hue(np.dstack([F['pedra'],F['pedra'][...,:1]*0+255]),25,1.9,.9)[...,:3],(.95,.75,1.05)); S['final']=hue(S['cristal'],18,1.2,.95)
    return F,S
def faixa1(t,h=29):
    t=t[:h,3:-3]; w=t.shape[1]; k=min(48,w); s=t[:,:k].copy(); s[:,:,3]=255; 
    # base irregular: some onde a grama/neve acaba
    g=cv2.cvtColor(t[...,:3],cv2.COLOR_BGR2HSV); base=np.median(g[-5:],axis=(0,1)); 
    for x in range(k):
        s[max(16,h-3-(x*7%5)):,x,3]=0
    return s if k==48 else cv2.copyMakeBorder(s,0,0,0,48-k,cv2.BORDER_WRAP)
# ---------- fundos
W,H=1024,512; USA_ARV=False
def onda_(x,s,amp): r=random.Random(s); return sum(amp/(k+1)*math.sin(2*math.pi*(k+1)*x/W+r.uniform(0,7)) for k in range(4))
def camada(f): s=C.ImageSurface(C.FORMAT_ARGB32,W,H); c=C.Context(s); f(c); return arr(s)
def grad(c,y0,y1,a,b): g=C.LinearGradient(0,y0,0,y1); g.add_color_stop_rgb(0,*cl(a)); g.add_color_stop_rgb(1,*cl(b)); c.set_source(g)
def morro(c,y,amp,s,a,b,borda=None,pico=0):
    c.new_path(); c.move_to(0,H)
    for x in range(0,W+1,4):
        v=onda_(x,s,amp)
        if pico: k=(x*pico/W+s*.37)%1; v-=(1-abs(k*2-1))*amp*2.2*(1+.35*math.sin(int(x*pico/W+s*.37)%pico*2.1))
        c.line_to(x,y+v)
    c.line_to(W,H); c.close_path(); grad(c,y-amp*2,H,a,b); c.fill_preserve() if borda else c.fill()
    if borda: c.set_source_rgba(*cl(borda),.8); c.set_line_width(7); c.save(); c.clip_preserve(); c.stroke(); c.restore()
def rep(f,x,r):
    for k in (-W,0,W):
        if -r<x+k<W+r: f(x+k)
def arv(c,x,y,h,a,b):
    if USA_ARV:
        from props import P; import cabelo; im=P['arvore1' if int(x)%2 else 'arvore2'][0]; k=h*1.25/im.shape[0]; sf=cabelo.surf(im)
        def e(x): c.save(); c.translate(x-im.shape[1]*k/2,y-im.shape[0]*k+6); c.scale(k,k); c.set_source_surface(sf); c.paint(); c.restore()
        rep(e,x,h); return
    def d(x):
        c.rectangle(x-h*.05,y-h*.4,h*.1,h*.45); c.set_source_rgb(*cl('5c4030')); c.fill()
        for dx,dy,r in ((0,-.72,.3),(-.2,-.5,.24),(.2,-.52,.25)): c.arc(x+dx*h,y+dy*h,r*h,0,7); grad(c,y-h,y-h*.2,a,b); c.fill()
    rep(d,x,h)
def pinho(c,x,y,h,a,b,neve=False):
    def d(x):
        for k in range(3):
            t=y-h+k*h*.26; c.move_to(x,t); c.line_to(x+h*(.16+.07*k),t+h*.42); c.line_to(x-h*(.16+.07*k),t+h*.42); c.close_path(); grad(c,t,t+h*.4,a,b); c.fill()
            if neve: c.move_to(x,t); c.line_to(x+h*.09,t+h*.17); c.line_to(x-h*.09,t+h*.17); c.close_path(); c.set_source_rgb(.95,.98,1); c.fill()
    rep(d,x,h)
def nuv(c,x,y,r,cor='ffffff',a=.9):
    if cor=='ffffff':
        from nuvens import N; import cabelo; im=N[int(x)%len(N)]; k=max(.6,min(1.5,r*3.4/im.shape[1])); sf=cabelo.surf(im)
        def e(x): c.save(); c.translate(round(x-im.shape[1]*k/2),round(y-im.shape[0]*k/2)); c.scale(k,k); c.set_source_surface(sf); c.get_source().set_filter(C.FILTER_NEAREST); c.paint_with_alpha(1); c.restore()
        rep(e,x,r*3); return
    def d(x):
        c.push_group()
        for dx,dy,q in ((-1.3,.15,.62),(-.55,-.25,.85),(.35,-.35,1),(1.15,.05,.75),(0,.3,.8)): c.arc(x+dx*r,y+dy*r,q*r,0,7); c.set_source_rgb(*cl(cor)); c.fill()
        c.pop_group_to_source(); c.paint_with_alpha(a)
    rep(d,x,r*3)
def poli(c,pts,a,b): c.new_path(); [c.line_to(*p) for p in pts]; c.close_path(); ys=[p[1] for p in pts]; grad(c,min(ys),max(ys)+1,a,b); c.fill()
def fundo(n):
    global USA_ARV; USA_ARV=n in('colinas','floresta')
    r=random.Random(n); R=lambda a,b:r.uniform(a,b); long_=lambda c:None; perto=lambda c:None
    if n in('colinas','floresta'):
        f=n=='floresta'; ceu=('2f9ff0','d6f4ff') if not f else ('2c8aa0','d8f0b0')
        def long_(c):
            for k in range(5): nuv(c,k*215+40,R(70,190),R(22,40))
            morro(c,330,34,2,'8fd0e8','b8e6d0',pico=5); morro(c,370,30,7,'7ccf8a' if not f else '5aa878','4fa66a','b6ecb0')
        def perto(c):
            morro(c,410,26,4,'5fbf52' if not f else '3f8a4a','2f8a44','a8ea78' if not f else '7ac070')
            for k in range(9 if not f else 15): (arv if not f or k%2 else pinho)(c,k*W/(9 if not f else 15)+R(-20,20),430+R(-8,16),R(80,130)*(1.35 if f else 1),'7ed45a' if not f else '4f9f50','2f8f48' if not f else '1f6640')
            morro(c,455,16,9,'48a848' if not f else '2c7040','2a7a3c')
    elif n=='deserto':
        ceu=('3aa0e8','ffe6b0')
        def long_(c):
            c.arc(780,120,46,0,7); c.set_source_rgb(1,.96,.75); c.fill()
            for x,h in ((180,150),(330,95),(700,120)): poli(c,[(x-h*1.1,400),(x,400-h),(x+h*1.1,400)],'f2cf90','d8a868'); poli(c,[(x+h*.25,400),(x,400-h),(x+h*1.1,400)],'d9ab6c','bf8f55')
            morro(c,395,22,3,'f0cc88','dcae68','ffe8b8')
        def perto(c):
            for x in (120,520,860):
                for k,(dx,h) in enumerate(((0,150),(46,110),(-40,80))): c.rectangle(x+dx,440-h,30,h+20); grad(c,440-h,450,'d08a50','a4603a'); c.fill(); c.rectangle(x+dx-5,440-h,40,12); c.set_source_rgb(*cl('e8b070')); c.fill()
            morro(c,430,24,8,'e8b866','c88a44','ffdc94')
    elif n=='gelo':
        ceu=('3f7fd0','dff4ff')
        def long_(c): 
            for k in range(3): c.move_to(0,60+k*34); [c.line_to(x,70+k*34+onda_(x,k+5,26)) for x in range(0,W+1,8)]; c.set_source_rgba(.5,1,.85,.22); c.set_line_width(26-k*5); c.stroke()
            morro(c,330,40,5,'eaf8ff','8ab8e8','ffffff',pico=6); morro(c,385,24,11,'c4e4fa','86b4e4','ffffff')
        def perto(c):
            [pinho(c,k*79+R(-14,14),440+R(-8,12),R(80,150),'5fa8b8','2f6f94',True) for k in range(13)]; morro(c,448,16,6,'f2fbff','a4cdf0')
    elif n in('sombra','final'):
        F_=n=='final'; ceu=('1c1440','7a4a9a') if not F_ else ('0c0420','6a1860')
        def long_(c):
            for k in range(60): c.arc(R(0,W),R(0,300),R(.6,2),0,7); c.set_source_rgba(1,1,1,R(.3,.9)); c.fill()
            if not F_: c.arc(760,130,58,0,7); c.set_source_rgb(1,.95,.78); c.fill(); c.arc(738,118,52,0,7); c.set_source_rgba(1,1,1,.25); c.fill()
            else:
                for k in range(9): q=170-k*17; c.arc(512,190,q,0,7); c.set_source_rgba(.95,.25+k*.05,.75,.09); c.fill()
                for k in range(12): x,y,z=R(0,W),R(80,330),R(12,34); rep(lambda x:poli(c,[(x-z,y),(x-z*.2,y-z),(x+z,y-z*.3),(x+z*.5,y+z*.8),(x-z*.5,y+z*.7)],'8a4ac0','3a1a68'),x,z)
            morro(c,380,26,4,'4a3478','2c1c50')
            for x,h in ((250,150),(290,200),(335,130)): c.rectangle(x,390-h,40,h+10); c.set_source_rgb(*cl('33224f')); c.fill(); poli(c,[(x-6,390-h),(x+20,350-h),(x+46,390-h)],'4c3570','33224f'); c.rectangle(x+14,410-h,10,16); c.set_source_rgb(1,.85,.4); c.fill()
        def perto(c):
            for k in range(8):
                x=k*128+R(-20,20); h=R(110,170)
                def d(x):
                    c.set_source_rgb(*cl('1e1436')); c.set_line_width(13); c.move_to(x,460); c.curve_to(x-8,420,x+10,390,x,460-h); c.stroke()
                    for t,s in ((.5,1),(.65,-1),(.85,1)): c.set_line_width(6); c.move_to(x+2,460-h*t); c.curve_to(x+s*20,450-h*t,x+s*34,440-h*t,x+s*44,415-h*t); c.stroke()
                if not F_: rep(d,x,60)
                else: rep(lambda x:poli(c,[(x-16,470),(x-6,460-h),(x+8,450-h),(x+20,470)],'7a2a9a','2a1048'),x,60)
            morro(c,450,14,6,'2c1d4a' if not F_ else '35104f','160e2a')
    elif n=='lava':
        ceu=('3a0e1c','f07030')
        def long_(c):
            morro(c,350,30,3,'6a2030','a03a2a',pico=4)
            for x in (128,640): poli(c,[(x-150,400),(x-34,215),(x+34,215),(x+150,400)],'4a1a26','7a2a26'); poli(c,[(x-34,215),(x+34,215),(x+14,290),(x+22,350),(x-6,300),(x-18,340)],'ffd050','f0501a'); nuv(c,x,175,30,'6a3040',.8)
        def perto(c):
            morro(c,420,30,9,'38141e','1c0a12',pico=9); 
            c.rectangle(0,470,W,42); grad(c,470,512,'ffb030','e8401a'); c.fill(); [ (c.arc(R(0,W),R(470,505),R(3,9),0,7),c.set_source_rgb(1,.9,.4),c.fill()) for _ in range(40)]
    elif n=='ceu':
        ceu=('2a7fe0','f0e4ff')
        def long_(c):
            for k in range(7): nuv(c,k*150+R(-20,20),R(90,330),R(18,34),'ffffff',.75)
            for x,y,z in ((210,220,60),(620,160,80),(880,300,50)): poli(c,[(x-z,y),(x+z,y),(x+z*.4,y+z*.7),(x,y+z*1.1),(x-z*.5,y+z*.6)],'a08ac8','7a68b0'); c.save(); c.translate(x,y); c.scale(1,.25); c.arc(0,0,z,0,7); c.restore(); c.set_source_rgb(*cl('8fdc9a')); c.fill(); arv(c,x,y+4,z*.9,'9ae88a','4fae78')
        def perto(c): 
            for k in range(8): nuv(c,k*128+R(-20,20),455+R(-12,20),R(44,66),'ffffff',1)
            for k in range(8): nuv(c,k*128+60,500,60,'dcecff',1)
    elif n in('cristal','pedra'):
        K=n=='cristal'; ceu=('241048','7a3ab0') if K else ('1a2030','4a566e')
        def long_(c):
            c.save(); c.translate(0,H); c.scale(1,-1); morro(c,420,30,6,'54309a' if K else '3a4456','3a2070' if K else '2a3242',pico=11); c.restore(); morro(c,370,26,3,'4a2a86' if K else '343e50','2c1858' if K else '232a38',pico=7)
            for k in range(9 if K else 5): x=k*W/(9 if K else 5)+R(-20,20); h=R(70,150); y=410; rep(lambda x:(poli(c,[(x-16,y),(x-14,y-h*.8),(x,y-h),(x+16,y-h*.75),(x+14,y)],'c080ff' if K else '62d0e8','5a2ab0' if K else '2a6a8a'),poli(c,[(x-6,y),(x-5,y-h*.8),(x,y-h),(x+2,y)],'f0d0ff' if K else 'b8f0ff','9a60e0' if K else '4a9aba')),x,40)
        def perto(c): 
            morro(c,430,24,8,'3a1e6a' if K else '262e3e','1c0e3a' if K else '141a26',pico=8)
            for k in range(6): x=k*170+R(-20,20); h=R(50,100); rep(lambda x:poli(c,[(x-14,470),(x-26,470-h*.8),(x-14,470-h),(x+4,470)],'ff80e0' if K else '7a88a0','8a30b0' if K else '3a4456'),x,40)
    else:
        ceu=('24304a','c08a5a')
        def eng(c,x,y,q,cor):
            n=10; c.new_path()
            for k in range(n*4): a=2*math.pi*k/(n*4); rr=q*(1.16 if k%4<2 else 1); c.line_to(x+math.cos(a)*rr,y+math.sin(a)*rr)
            c.close_path(); c.new_sub_path(); c.arc_negative(x,y,q*.45,2*math.pi,0); c.set_source_rgb(*cl(cor)); c.fill()
        def long_(c):
            for x,y,q in ((130,230,90),(300,320,70),(560,210,110),(760,320,80),(930,200,64)): rep(lambda x:eng(c,x,y,q,'4e5470'),x,q*1.2)
            for k in range(8): x=k*128; h=R(90,200); c.rectangle(x+10,430-h,70,h+90); grad(c,430-h,440,'5a6080','3c4260'); c.fill(); [ (c.rectangle(x+22+a*18,450-h+b*26,9,13),c.set_source_rgb(1,.8,.4),c.fill()) for a in range(3) for b in range(3)]
        def perto(c):
            for k in range(6): x=k*171; h=R(120,210); c.rectangle(x+20,470-h,34,h+40); grad(c,470-h,480,'3a3f58','22263a'); c.fill(); c.rectangle(x+14,470-h,46,14); c.set_source_rgb(*cl('c8803a')); c.fill(); nuv(c,x+44,440-h,17,'8a90a8',.55)
            c.rectangle(0,440,W,80); grad(c,440,512,'2c3148','181b2a'); c.fill(); [ (c.arc(x,455,5,0,7),c.set_source_rgb(*cl('6a7090')),c.fill()) for x in range(16,W,32)]
    return ceu,camada(long_),camada(perto)

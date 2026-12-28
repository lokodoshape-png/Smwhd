"""Tik e Treta, os irmaos esquilos do gancho: desenho proprio, em pecas articuladas (cauda, corpo, cabeca, piscada). Saida: arte/tik.png, arte/treta.png, fases/esquilos.json"""
import numpy as np,cv2,json
N=300; CX,CY=150,210 # origem local (assento no galho)
rng=np.random.default_rng(94)
def H(s): s=s.lstrip('#'); return np.array([int(s[4:6],16),int(s[2:4],16),int(s[0:2],16)],float)
def curva(P,n=14):
    P=np.array(P,float); M=len(P); o=[]
    for i in range(M):
        a,b,c,d=P[(i-1)%M],P[i],P[(i+1)%M],P[(i+2)%M]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
class T:
    def __init__(s): s.c=np.zeros((N,N,3)); s.a=np.zeros((N,N),bool)
    def masc(s,P,liso=True): m=np.zeros((N,N),np.uint8); q=curva(P) if liso else np.array(P,float); cv2.fillPoly(m,[np.int32(np.round((q+[CX,CY])*16))],1,cv2.LINE_8,4); return m>0
    def pinta(s,m,cor,som=.30,luz=.28,b=5,ol=True,pelo=0):
        cor=H(cor); sh=lambda dx,dy:np.roll(np.roll(m,dx,1),dy,0)
        if ol: k=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8),iterations=1)>0; k=cv2.dilate(k.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))>0; s.c[k&~m]=H('0d0814'); s.a|=k
        s.c[m]=cor; e=m&~sh(-b,-b); s.c[e]=cor*(1-som); e2=m&~sh(-b//2-1,-b//2-1); s.c[e2]=cor*(1-som*1.7); l=m&~sh(b-1,b-1); s.c[l]=np.minimum(255,cor*(1-luz)+255*luz*.9); s.a|=m
        if pelo: # tufos de pelo
            ys,xs=np.where(m)
            for i in rng.choice(len(ys),min(pelo,len(ys)),replace=False):
                y,x=ys[i],xs[i]; f=1.22 if rng.random()<.5 else .74
                for q in range(rng.integers(3,7)):
                    if 0<=y+q<N and m[y+q,x+q//3]: s.c[y+q,x+q//3]=np.clip(s.c[y+q,x+q//3]*f,0,255)
    def p(s,P,cor,liso=True,**k): m=s.masc(P,liso); s.pinta(m,cor,**k); return m
    def el(s,x,y,w,h,cor,an=0,**k): t=np.linspace(0,2*np.pi,40,endpoint=False); c,q=np.cos(an),np.sin(an); X,Y=w*np.cos(t),h*np.sin(t); return s.p(np.stack([x+X*c-Y*q,y+X*q+Y*c],1),cor,False,**k)
    def li(s,P,cor,w=1): m=np.zeros((N,N),np.uint8); cv2.polylines(m,[np.int32(np.round((np.array(P,float)+[CX,CY])))],False,1,w); m=m>0; s.c[m]=H(cor); s.a|=m
def dentes(t,x0,x1,y0,h,n,cor='fff8e4',ouro=-1,curva_=0,quebra=-1):
    for i in range(n):
        a=x0+(x1-x0)*i/n; b=x0+(x1-x0)*(i+1)/n; y=y0+curva_*(((i+.5)/n-.5)**2)*-4; hh=h*(.45 if i==quebra else 1); t.p([(a,y),(b,y),(b-.4,y+hh*.55),((a+b)/2,y+hh),(a+.4,y+hh*.55)],'ffd030' if i==ouro else cor,False,ol=False,som=.18,b=2)
def olho(t,x,y,r,iris,pup,dx=0,dy=0,palp=None):
    t.el(x,y,r,r*1.06,'fffbe8',som=.12,b=3); t.el(x+dx,y+dy,r*.70,r*.74,iris,ol=False,b=3); t.el(x+dx,y+dy,pup,pup*1.5,'08040c',ol=False,luz=0); t.el(x+dx-r*.3,y+dy-r*.35,max(1.5,r*.2),max(1.5,r*.2),'ffffff',ol=False,som=0)
    if palp: t.p(palp[0],palp[1],b=3)
def tik():
    c=T() # cauda em espiral listrada
    th=np.linspace(0,1,70); cx,cy=-66,-112
    def esp(u): a=2.0-u*8.6; r=62*(1-u)**.72+5; return cx+r*np.cos(a)*1.0,cy+r*np.sin(a)
    E=[(-12,-14),(-34,-10),(-56,-22)]+[esp(u) for u in th]; W=[13,17,20]+[21*(1-u)**.55+5 for u in th]; E=np.array(E)
    M=np.zeros((N,N),bool); L=[]
    for i,(p,w) in enumerate(zip(E,W)):
        m=np.zeros((N,N),np.uint8); cv2.circle(m,(int(p[0]+CX),int(p[1]+CY)),int(w),1,-1); L.append(m>0); M|=m>0
    for i in range(len(L)):
        if i%9==0 or i==len(L)-1:
            j=min(len(L),i+9); m=np.any(L[i:j],0); 
            if i>40: pass
            c.pinta(m,['14e0f0','161228'][(i//9)%2],b=5,pelo=40)
    x,y=E[-1]; c.el(x,y,11,11,'eaffff',som=.1); c.el(x,y,6,6,'7df8ff',ol=False)
    b=T() # corpo magro
    for s in (-1,1): b.p([(s*10,-20),(s*30,-26),(s*38,-8),(s*30,6),(s*14,4)],'12a9c4',pelo=20); b.p([(s*24,0),(s*40,-2),(s*50,12),(s*40,20),(s*24,16)],'0f8fa8',b=3); [b.li([(s*(32+k*6),12),(s*(33+k*6),18)],'0d0814') for k in range(3)]
    b.p([(-26,-84),(0,-90),(26,-84),(32,-50),(30,-14),(0,-6),(-30,-14),(-32,-50)],'2b2440',b=6); b.p([(-11,-34),(11,-34),(14,-18),(-14,-18)],'1d1830',False,b=2,ol=False)
    b.el(0,-30,6,5.5,'e8f8ff',ol=False,b=2); b.p([(-3,-26),(3,-26),(3,-21),(-3,-21)],'e8f8ff',False,ol=False,b=1); b.el(-2.4,-30,1.7,1.9,'0d0814',ol=False,luz=0); b.el(2.6,-30,1.7,1.9,'0d0814',ol=False,luz=0)
    b.li([(0,-84),(0,-40)],'9a90c8',2)
    t=np.linspace(.15,2.99,16); P=[(24*np.cos(a),-86+24*np.sin(a)) for a in t]; [b.el(x,y,3.6,3.2,'ffc62a',b=2) for x,y in P]; b.p([(-7,-62),(7,-62),(7,-52),(0,-46),(-7,-52)],'ffd84a',False,b=3); b.li([(-3,-57),(3,-57)],'8a5a00',2)
    for s in (-1,1): b.p([(s*25,-80),(s*38,-68),(s*40,-48),(s*26,-38),(s*18,-46),(s*26,-56),(s*20,-70)],'362d52',b=4)
    b.p([(-26,-50),(-6,-54),(2,-46),(-4,-38),(-24,-38)],'14c8de',b=3); b.p([(26,-48),(6,-52),(-3,-44),(4,-35),(24,-37)],'14c8de',b=3); [b.li([(k*6-8,-49),(k*6-9,-41)],'0d0814') for k in range(4)]
    b.el(-23,-86,9,11,'e8304a',b=4); b.el(23,-86,9,11,'e8304a',b=4); b.el(-23,-86,4,6,'1a1224',ol=False,luz=0); b.el(23,-86,4,6,'1a1224',ol=False,luz=0)
    h=T(); hy=-116 # cabeca
    for s in (-1,1): h.p([(s*16,hy-20),(s*38,hy-60),(s*43,hy-34),(s*38,hy-10)],'12b8d2',pelo=20); h.p([(s*24,hy-22),(s*36,hy-46),(s*37,hy-24)],'ff7ac0',ol=False,b=3)
    h.p([(-14,hy-22),(-26,hy-52),(-14,hy-44),(-14,hy-74),(-3,hy-50),(6,hy-84),(9,hy-50),(24,hy-70),(18,hy-40),(30,hy-46),(17,hy-18)],'30fff0',False,b=5); h.p([(-6,hy-24),(-8,hy-50),(-1,hy-40),(6,hy-66),(8,hy-38),(14,hy-24)],'f040c0',False,ol=False,b=3)
    h.p([(-36,hy-6),(-28,hy-26),(0,hy-32),(28,hy-26),(36,hy-6),(46,hy+8),(34,hy+16),(20,hy+27),(0,hy+31),(-20,hy+27),(-34,hy+16),(-46,hy+8)],'16cfe4',b=7,pelo=70)
    h.p([(-30,hy+8),(-12,hy-2),(0,hy+2),(12,hy-2),(30,hy+8),(22,hy+24),(0,hy+29),(-22,hy+24)],'e6fbf4',ol=False,b=4)
    olho(h,-14,hy-9,16,'ffd21a',2.6,3,2); olho(h,18,hy-8,9,'ff5a2a',1.7,-1,1,([(7,hy-20),(28,hy-20),(29,hy-10),(18,hy-12),(8,hy-9)],'0f9ab0')); h.li([(12,hy-26),(24,hy+3)],'ff7a9a',2); [h.li([(13+k*4,hy-19+k*8),(19+k*4,hy-22+k*8)],'ff7a9a') for k in range(3)]
    h.p([(-33,hy-27),(-18,hy-31),(-3,hy-22),(-5,hy-18),(-18,hy-25),(-31,hy-22)],'0b2a3c',b=2); h.p([(-5,hy+1),(5,hy+1),(0,hy+7)],'ff5a8a',False,b=2)
    h.p([(-27,hy+7),(-12,hy+11),(0,hy+12),(12,hy+11),(29,hy+4),(22,hy+20),(0,hy+26),(-19,hy+20)],'3a0818',b=3); dentes(h,-23,24,hy+10,8,9,ouro=6,curva_=2); 
    p=T(); p.el(-14,hy-9,17,17.5,'14b8cc',b=5); p.li([(-29,hy-5),(-20,hy-1),(-8,hy-1),(1,hy-6)],'0d0814',2); p.el(18,hy-8,10,10,'14b8cc',b=3); p.li([(9,hy-6),(18,hy-3),(27,hy-7)],'0d0814',2)
    return dict(cauda=(c,(-14,-14)),corpo=(b,(0,0)),cabeca=(h,(0,-92)),pisca=(p,(0,-92))),dict(boca=(1,hy+19,30,13),olhos=((-11,hy-7,13),(18,hy-7,7)),brilho=(1,.88,.15),e=1.5)
def treta():
    c=T() # cauda em chama
    c.p([(10,-8),(44,2),(82,-12),(104,-52),(112,-96),(96,-88),(106,-132),(84,-112),(86,-160),(64,-124),(54,-150),(46,-108),(32,-116),(36,-70),(18,-40)],'e8281c',b=9,pelo=60)
    c.p([(24,-14),(56,-10),(80,-28),(92,-62),(82,-66),(88,-104),(72,-90),(70,-126),(56,-96),(46,-60),(32,-36)],'ff7a18',ol=False,b=6,pelo=40); c.p([(34,-18),(58,-20),(72,-42),(66,-52),(70,-80),(58,-70),(50,-46)],'ffd23a',ol=False,b=5); c.p([(44,-24),(58,-30),(58,-50),(50,-38)],'fff8c0',ol=False,b=3)
    b=T()
    for s in (-1,1): b.p([(s*12,-18),(s*42,-30),(s*54,-10),(s*42,8),(s*18,6)],'c02a1e',pelo=20); b.p([(s*30,2),(s*52,0),(s*62,14),(s*50,22),(s*30,18)],'8a3a1a',b=3); [b.li([(s*(42+k*6),14),(s*(43+k*6),20)],'0d0814') for k in range(3)]
    b.p([(-38,-66),(0,-74),(38,-66),(50,-34),(42,-6),(0,4),(-42,-6),(-50,-34)],'d8361f',b=7,pelo=50); b.p([(-18,-62),(0,-64),(18,-62),(24,-32),(16,-6),(0,-2),(-16,-6),(-24,-32)],'ffcf8a',ol=False,b=5,pelo=20)
    for s in (-1,1):
        b.p([(s*18,-70),(s*40,-68),(s*53,-34),(s*46,-8),(s*36,-14),(s*30,-4),(s*24,-14),(s*20,-6),(s*26,-36)],'6a2c9a',False,b=5); [b.li([(s*(32+k*3),-52+k*12),(s*(40+k*3),-50+k*12)],'e8ecff',2) for k in range(3)]
    b.p([(-44,-58),(-62,-46),(-52,-24),(-16,-22),(-12,-34),(-38,-38)],'d8361f',b=5,pelo=10); b.p([(44,-58),(62,-46),(52,-24),(16,-22),(12,-34),(38,-38)],'d8361f',b=5,pelo=10)
    b.p([(-17,-42),(0,-48),(17,-42),(16,-34),(-16,-34)],'7a4218',b=3); b.p([(-14,-36),(14,-36),(11,-20),(0,-10),(-11,-20)],'ff3a2a',b=5); b.li([(-2,-46),(1,-54)],'7a4218',3); b.li([(-6,-34),(0,-26),(-3,-20),(4,-13)],'fff2a0',2)
    for s in (-1,1): b.el(s*15,-28,7,6.5,'ffb070',b=3); [b.li([(s*(12+k*3),-31),(s*(11+k*3),-25)],'0d0814') for k in range(3)]
    b.p([(-30,-76),(0,-70),(30,-76),(30,-66),(0,-60),(-30,-66)],'1c1626',b=3); [b.p([(x-4,-70),(x+4,-70),(x,-80+abs(x)*-.06)],'e0e6f4',False,b=2) for x in (-24,-12,0,12,24)]
    h=T(); hy=-98
    h.p([(-22,hy-20),(-50,hy-48),(-48,hy-26),(-42,hy-8)],'d8361f',pelo=16); h.p([(-30,hy-20),(-45,hy-38),(-42,hy-20)],'ff9a90',ol=False,b=3)
    h.p([(22,hy-20),(38,hy-46),(42,hy-36),(46,hy-44),(49,hy-26),(42,hy-8)],'d8361f',False,pelo=16); h.p([(30,hy-20),(41,hy-32),(42,hy-20)],'ff9a90',False,ol=False,b=3)
    h.p([(-30,hy-22),(-38,hy-44),(-24,hy-36),(-24,hy-60),(-12,hy-40),(-6,hy-66),(4,hy-42),(14,hy-62),(17,hy-38),(32,hy-52),(28,hy-22)],'ff3a20',False,b=5); h.p([(-16,hy-24),(-15,hy-42),(-6,hy-34),(-3,hy-52),(5,hy-34),(12,hy-46),(14,hy-24)],'ffb52a',False,ol=False,b=3)
    h.p([(-46,hy-4),(-36,hy-24),(0,hy-31),(36,hy-24),(46,hy-4),(58,hy+10),(46,hy+20),(28,hy+31),(0,hy+34),(-28,hy+31),(-46,hy+20),(-58,hy+10)],'e83e24',b=8,pelo=80); h.p([(-40,hy+8),(-14,hy-1),(0,hy+3),(14,hy-1),(40,hy+8),(30,hy+26),(0,hy+31),(-30,hy+26)],'ffdca0',ol=False,b=5)
    h.p([(-42,hy-30),(0,hy-37),(42,hy-30),(42,hy-24),(0,hy-30),(-42,hy-24)],'3a2418',False,b=2)
    for s in (-1,1): h.el(s*17,hy-31,14,11,'c08a2a',b=4); h.el(s*17,hy-31,9.5,7.5,'5af0c8',ol=False,b=3); h.li([(s*17-5,hy-34),(s*17-1,hy-36)],'ffffff',2)
    olho(h,-19,hy-4,12.5,'b0ff30',2.4,3,2); olho(h,19,hy-4,12.5,'b0ff30',2.4,-3,2)
    h.p([(-37,hy-17),(-6,hy-7),(-5,hy-12),(-10,hy-20),(-34,hy-25)],'2a0c10',False,b=2); h.p([(37,hy-17),(6,hy-7),(5,hy-12),(10,hy-20),(34,hy-25)],'2a0c10',False,b=2); h.p([(-7,hy+3),(7,hy+3),(0,hy+10)],'3a1018',False,b=2)
    h.p([(-28,hy+17),(-8,hy+13),(14,hy+12),(34,hy+6),(28,hy+22),(4,hy+28),(-20,hy+25)],'3a0818',b=3); dentes(h,-22,30,hy+13,8,7,quebra=2,curva_=1); h.li([(34,hy+6),(39,hy+2)],'0d0814',2)
    p=T(); [p.el(s*19,hy-4,13.5,14,'d23420',b=4) for s in (-1,1)]; [p.li([(s*30,hy-2),(s*19,hy+2),(s*8,hy-1)],'0d0814',2) for s in (-1,1)]
    return dict(cauda=(c,(14,-14)),corpo=(b,(0,0)),cabeca=(h,(0,-72)),pisca=(p,(0,-72))),dict(boca=(4,hy+20,32,13),olhos=((-17,hy-2,9),(17,hy-2,9)),brilho=(.75,1,.2),e=1.5)
D={}; V=[]
for n,f in (('tik',tik),('treta',treta)):
    P,m=f(); S=[]; x=0; pc=[]; tot=np.full((N,N,3),(60,40,40),float); piv={}
    for k,(t,(px,py)) in P.items():
        ys,xs=np.where(t.a); x0,x1,y0,y1=int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1; im=np.dstack([np.clip(t.c,0,255),t.a*255]).astype(np.uint8)[y0:y1,x0:x1]; S.append((im,x)); pc.append([k,x,0,x1-x0,y1-y0,px+CX-x0,py+CY-y0,px,py]); piv[k]=(x0-CX,y0-CY); x+=x1-x0+2
        if k!='pisca': tot[t.a]=t.c[t.a]
    F=np.zeros((max(i.shape[0] for i,_ in S),x,4),np.uint8); [F.__setitem__((slice(0,i.shape[0]),slice(q,q+i.shape[1])),i) for i,q in S]; cv2.imwrite(f'/home/claude/rw/jogo/arte/{n}.png',F)
    ox,oy=piv['cabeca']; b=m['boca']; D[n]=dict(pecas=pc,boca=[b[0]-ox,b[1]-oy-b[3]/2,b[2],b[3]*1.5],olhos=[[a-ox,c-oy,r] for a,c,r in m['olhos']],brilho=m['brilho'],e=m['e']); V.append(np.clip(tot,0,255).astype(np.uint8))
json.dump(D,open('/home/claude/rw/jogo/fases/esquilos.json','w')); cv2.imwrite('/tmp/es.png',cv2.resize(np.hstack(V),None,fx=2.6,fy=2.6,interpolation=0))

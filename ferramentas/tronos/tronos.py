"""10 tronos no gerador próprio: formas em volume viradas em pixel art. Saem em duas camadas: atrás do chefe e o braço da frente"""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(__file__)); from motor import *
from PIL import Image
from multiprocessing import Pool
I3=np.eye(3,dtype=np.float32); rz=lambda a:rot((0,0,1),a); rx=lambda a:rot((1,0,0),a); ry=lambda a:rot((0,1,0),a)
def R(s,**k): return dict(rampa=s,**k)
M=dict(pedra=R('1c1e2a 343a48 565e6e 7c8594 a8b0ba d4dade'),pedra2=R('14161f 262b37 3e4552 5c6472 7f8794'),osso=R('4a3f38 8a7c68 c4b594 ece2c4 fffdf0'),tecla=R('11131c 23283a 3a4258 59637e 8792ac',peso=1.2),
 ouro=R('5a2c18 97541c d48b26 f8c244 ffeb8c fffbe0',metal=1),ouro2=R('3e1c12 6e3a16 a56620 d6962c f6c650'),verde=R('0c3a24 14683a 22a452 6ce08a',luz=0),
 gelo=R('16406e 2a78ac 4fb4dc 8fe0f4 cdf8ff ffffff',metal=1),neve=R('6c8ab4 a4c2de d6e8f6 ffffff'),nuvem=R('2c3a66 4a5f94 7690c0 b0c6e4 e4effa'),ferro=R('10121c 242838 3e455a 626c84 98a4ba',metal=1),
 madeira=R('28120e 4c2416 763c20 a05a30 c88348 e6b070'),papel=R('7c7060 c0b292 ece2c4 fffbea',peso=1.3),linha=R('5c0c14 a81824 e83440 ff7a78',peso=1.6),tent=R('24103e 451c6e 7030a8 a056d8 d494f8'),olho=R('20c46c 7cf4a0 e6ffe8',luz=1),
 rocha=R('120c12 241a20 3c2c32 5a444a 7e646a'),lava=R('c8300c ff6a14 ffb02c ffe878',luz=1,peso=1.5),fogo=R('e03c0c ff8018 ffc838 fff6b0',luz=1),pad=R('1a1c26 343846 585e70 8c94a8'),verm=R('5c0814 a41420 e42c34 ff6c60'),azul=R('142a6c 2450b8 4488f0 90c4ff'),
 rosa=R('5c1444 962464 cc3c8c f068b0 ffa4d4 ffe0f2'),veludo=R('420c34 741a56 a82c7a d84c9c f484c0'),luzinha=R('ffd480 fff2c0 ffffff',luz=1,peso=1.4),
 roxo=R('140a2c 281450 442480 6638b0 9460dc'),roxo2=R('0c061c 1c0e38 32185e 4c2888'),ciano=R('12a0c0 48e4f4 d8ffff',luz=1,peso=1.4),
 metal=R('1a2230 36445a 5c6e88 8a9cb4 c0cede eef6ff',metal=1),tela=R('b0101c f02830 ff6a5c',luz=1,peso=1.2),preto=R('06060c 12121c 20202e 343446'),branco=R('ffe0d8 ffffff',luz=1,peso=1.8),
 ferrop=R('0a080e 1c161e 34282e 54424a 826a72',metal=1),verml=R('3c040c 700a18 a8142a d83444 f87078'),vela=R('b0a080 e8dcb8 fffbe8'),folha=R('123818 246030 489850'),
 neon=R('0c1230 182250 283a7c 3e56ac 6484d8'),tubo=R('f0389c ff8cd0 ffe8f6',luz=1,peso=1.5),telaa=R('1888d8 40d0f8 c8ffff',luz=1,peso=1.2))
F=dict(f=(34,-34)) # 34 = lado longe, -34 = lado perto da câmera
def grade(a,b,passo,eixo=(0,2),vao=.22):
    def f(l,P): u,v=l[:,eixo[0]]/passo,l[:,eixo[1]]/passo; return np.where((np.abs(u-np.round(u))<vao*.5)|(np.abs(v-np.round(v))<vao*.5),b,a)
    return f
def tijolo(a,b):
    def f(l,P): fy=l[:,1]/17; i=np.floor(fy); u=(l[:,2]+l[:,0]+i*13)/26; return np.where((np.abs(fy-np.round(fy))<.06)|(np.abs(u-np.round(u))<.045),b,a)
    return f
def racha(a,b,seed=1):
    r=np.random.RandomState(seed); Q=r.uniform(-60,60,(46,3)).astype(np.float32); Q[:,1]*=1.1
    def f(l,P): d=np.sqrt(((l[:,None]-Q[None])**2).sum(2)); d.sort(1); return np.where(d[:,1]-d[:,0]<2.1,b,a)
    return f
def base(C,corpo,det,assento,N,bola=None,alt=150):
    """C atrás, N braço da frente"""
    C.caixa((2,5,0),(44,5,42),I3,det); C.caixa((2,13,0),(38,4,38),I3,corpo)
    C.caixa((3,30,0),(33,16,31),I3,corpo); C.caixa((7,50,0),(29,4.5,27),I3,assento)
    C.caixa((-29,(46+alt)/2,0),(7,(alt-46)/2+2,33),I3,corpo); C.caixa((-21.5,(58+alt)/2-2,0),(2,(alt-66)/2,24),I3,assento)
    for z in(38,-38): C.caixa((-29,(alt+10)/2,z),(8,(alt+6)/2,6),I3,det)
    for z,X in((36,C),(-36,N)):
        X.caixa((4,72,z),(32,4.5,7),I3,det); X.caixa((31,42,z),(6,28,6),I3,corpo); X.caixa((31,14,z),(8,5,8),I3,det)
        if bola: X.elip((35,73,z),(9,8.5,9),I3,bola)
def coracao(C,c,s,mat,esp=4):
    c=np.array(c,float)
    for z in(-1,1): C.elip(c+V(0,s*.35,z*s*.45),(esp,s*.62,s*.6),I3,mat,'cor')
    C.caixa(c+V(0,-s*.18,0),(esp*.8,s*.56,s*.56),rx(np.pi/4),mat,'cor')
def controle(C,c,A):
    c=np.array(c,float); C.caixa(c,(4,8,15),A,'pad'); 
    for z in(-1,1): C.elip(c+A@V(0,-4,z*13),(5,9,6),A,'pad')
    C.caixa(c+A@V(5,1,-8),(1.2,1.4,4.4),A,'osso'); C.caixa(c+A@V(5,1,-8),(1.2,4.4,1.4),A,'osso')
    for dz,dy,m in((6,2,'verm'),(10,-1,'azul'),(6,-4,'lava')): C.elip(c+A@V(5,dy,dz),(1.8,2.2,2.2),I3,m)
def chama(C,c,h,r):
    c=np.array(c,float); C.caps(c,c+V(0,h*.5,2),r,r*.62,'fogo','fg'+str(c[2])); C.caps(c+V(0,h*.45,2),c+V(-1,h,-2),r*.55,.6,'fogo','fg'+str(c[2])); C.caps(c+V(0,0,-r*.8),c+V(0,h*.55,-r*1.4),r*.55,.5,'fogo','fg'+str(c[2])); C.caps(c+V(0,0,r*.8),c+V(0,h*.62,r*1.3),r*.5,.5,'fogo','fg'+str(c[2]))
def trollzito(C,N):
    t=tijolo('pedra','pedra2'); base(C,t,'pedra',grade('tecla','pedra2',8.5,(0,2)),N,'osso',146)
    for y,z,a in((118,-9,.25),(92,10,-.2)): C.caixa((-18,y,z),(2.5,9,19),rx(a),grade('tecla','preto',6.2,(1,2)))
    C.elip((-22,166,0),(17,17,18),I3,'osso'); C.caixa((-14,151,0),(9,6,10),I3,lambda l,P:np.where((np.abs(l[:,2]/4-np.round(l[:,2]/4))<.16)&(l[:,0]>2),'preto','osso'),'mand')
    for z in(-7,7): C.elip((-7.5,166,z),(4,5,5),I3,'preto'); C.elip((-4.5,166,z),(1.4,1.8,1.8),I3,'tela')
    C.elip((-5,159,0),(2.4,3,2),I3,'preto')
    for z in(38,-38): C.caps((-29,154,z),(-32,176,z*1.25),5.5,1,'osso')
def moneycoach(C,N):
    base(C,'ouro','ouro2','verm',N,'ouro',146); r=np.random.RandomState(4)
    C.caps((-26,166,0),(-18,166,0),21,21,'ouro',chato=1.) if 0 else C.elip((-24,162,0),(6,23,23),I3,'ouro'); C.elip((-19.5,162,0),(3,17,17),I3,'ouro2')
    C.caixa((-16.5,162,0),(1.5,12,2.2),I3,'ouro'); 
    for y,z in((168,0),(162,0),(156,0)): C.caixa((-16.5,y,z),(1.5,2,7),I3,'ouro')
    C.elip((-17,104,0),(4,18,18),I3,'metal'); C.elip((-13,104,0),(2.5,7,7),I3,'ferro')
    for a in range(4): an=a*np.pi/2+.4; C.caps((-11,104,0),(-11,104+11*np.sin(an),11*np.cos(an)),1.6,1.6,'metal')
    for i in range(26): a=r.uniform(0,1); x=r.uniform(22,50); z=r.uniform(-46,46); C.elip((x,11+r.randint(0,3)*3.4,z),(6.2,2,6.2),I3,'ouro')
    for z in(38,-38): C.elip((-29,160,z),(7,7,7),I3,'verde')
def climatico(C,N):
    base(C,'gelo','neve','gelo',N,'gelo',138); r=np.random.RandomState(2)
    for z,h,i in((0,46,0),(13,36,.2),(-13,38,-.2),(26,26,.42),(-26,28,-.42)): C.caps((-28,138,z),(-28,138+h*np.cos(i),z+h*np.sin(i)),9,.8,'gelo')
    for z in np.linspace(-34,34,7): C.caps((38,13,z),(39,1+r.uniform(-1,2),z),4,.6,'gelo')
    for c,s in(((30,8,-44),11),((44,8,-28),10),((46,7,-8),9),((44,8,14),10),((16,7,-48),9),((-8,8,-48),11)): C.elip(c,(s*1.25,s*.9,s),I3,'nuvem','nv')
    C.caps((-28,176,0),(-28,200,0),1.5,1.3,'ferro'); C.caps((-28,193,-17),(-28,193,15),1.4,1.4,'ferro'); C.caps((-28,193,-17),(-28,193,-25),5,.6,'verm'); C.caixa((-28,193,15),(1,5,4),I3,'verm')
def teorico(C,N):
    ve=lambda l,P:np.where(np.abs(l[:,1]/11-np.round(l[:,1]/11))<.07,'preto','madeira')
    base(C,ve,'madeira','tent',N,'madeira',146); C.elip((-27,156,0),(9,15,25),I3,'madeira'); C.elip((-19,156,0),(4,8,12),I3,'papel'); C.elip((-15.5,156,0),(2.5,5.5,5.5),I3,'olho'); C.elip((-13.4,156,0),(1.4,4.2,1.8),I3,'preto')
    P=[(128,-13,.2),(122,13,-.15),(98,-10,-.18),(92,15,.22)]; lin=lambda l,P:np.where((np.abs(l[:,1]/4.2-np.round(l[:,1]/4.2))<.17)&(np.abs(l[:,2])<6.5),'ferro','papel')
    for y,z,a in P: C.caixa((-18,y,z),(1.3,10.5,8.5),rx(a),lin); C.elip((-15.6,y+8,z),(1.8,1.8,1.8),I3,'linha')
    for i,j in((0,1),(1,2),(2,3),(0,3)): C.caps((-15,P[i][0]+8,P[i][1]),(-15,P[j][0]+8,P[j][1]),.9,.9,'linha')
    def te(p,n,fase,z0,alvo):
        q=[]; 
        for i in range(n+1): t=i/n; q.append((alvo[0]*t+p[0]*(1-t)+6*np.sin(t*5+fase),p[1]+alvo[1]*np.sin(t*2.6)*1.0,p[2]+alvo[2]*t+5*np.cos(t*4+fase)))
        for i in range(n): C.caps(q[i],q[i+1],7*(1-i/n)+1.4,7*(1-(i+1)/n)+1.4,'tent','t%s'%fase)
    te((20,6,-44),9,0,0,(56,26,-14)); te((-22,6,-46),9,1.4,0,(-62,30,-8)); te((36,6,30),8,2.6,0,(60,20,10))
def ragegamer(C,N):
    rk=racha('rocha','lava',3); base(C,rk,'rocha',racha('pad','lava',9),N,'lava',142)
    C.elip((-28,146,0),(11,15,26),I3,rk); controle(C,(-20,152,0),rx(0)); 
    for z in(38,-38): chama(C,(-29,150,z),28,6.5)
    chama(C,(-32,158,0),36,9)
    for z in(-20,-4,12): C.caps((37,46,z),(38.5,30-abs(z)*.5,z),3,2.2,'lava')
def guruzinha(C,N):
    cap=lambda l,P:np.where((np.abs((l[:,1]+l[:,2])/13-np.round((l[:,1]+l[:,2])/13))<.05)|(np.abs((l[:,1]-l[:,2])/13-np.round((l[:,1]-l[:,2])/13))<.05),'veludo','rosa')
    base(C,'veludo','rosa',cap,N,'rosa',136); coracao(C,(-26,154,0),32,'rosa',8); coracao(C,(-17,154,0),21,'veludo',3)
    for i in range(20): a=i/20*2*np.pi; s=np.sin(a); z=16*s**3*1.95; y=(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))*1.75; C.elip((-15,158+y,z),(2.3,2.3,2.3),I3,'luzinha')
    for z in(38,-38): C.caps((-29,146,z),(-29,160,z),3,3,'ouro'); coracao(C,(-29,166,z),8,'verm',4)
def haterzinho(C,N):
    base(C,tijolo('roxo','roxo2'),'roxo2','roxo2',N,'ciano',150)
    for z,h in((0,34),(18,24),(-18,24),(33,16),(-33,16)): C.caps((-29,150,z),(-29,150+h,z*1.12),7,.8,'roxo')
    c=V(-16,112,0); C.caixa(c+V(0,7,0),(3.5,9,10.5),I3,'verm','ded'); C.caps(c+V(0,0,-5),c+V(1,-17,-7),4.6,4.2,'verm','ded'); C.caixa(c+V(0,7,15),(3.5,10,3.5),I3,'ciano')
    for i in range(4): C.caps(c+V(2,14-i*4.6,-12),c+V(2,14-i*4.6,-5),2.5,2.5,'verm','d%d'%i)
    for z in np.linspace(-32,32,8): C.caps((36,46,z),(38,24+7*np.sin(z*1.7),z),4.4,.8,'roxo2','pano')
def botnet(C,N):
    base(C,'metal','ferro','ferro',N,'metal',120)
    def tv(c,s,A,bravo=1):
        c=np.array(c,float); C.caixa(c,(s*.8,s*.86,s*1.08),A,'metal'); C.caixa(c+A@V(s*.74,0,-s*.14),(s*.14,s*.62,s*.74),A,'tela'); 
        for z in(-1,1): C.caps(c+A@V(s*.92,s*.24,-s*.14+z*s*.5),c+A@V(s*.92,s*.02,-s*.14+z*s*.14),s*.09,s*.09,'branco')
        C.caps(c+A@V(s*.92,-s*.32,-s*.5),c+A@V(s*.92,-s*.32,s*.2),s*.07,s*.07,'branco')
        for y in(-.3,0,.3): C.elip(c+A@V(s*.84,s*y,s*.84),(1.6,2,2),I3,'ferro')
    tv((-26,104,0),27,I3); tv((-28,146,-20),18,ry(.12)); tv((-28,145,19),17,ry(-.1)); tv((-30,174,-1),13,I3)
    for z in(-1,1): C.caps((-30,184,z*3),(-30,206,z*17),1.3,1.1,'ferro'); C.elip((-30,208,z*18),(3.4,3.4,3.4),I3,'tela')
    for s,(a,b) in enumerate((((-32,90,-40),(20,6,-50)),((-34,120,-36),(-30,5,-54)),((20,10,-48),(50,4,-38)))):
        a,b=V(*a),V(*b); q=[a+(b-a)*t+V(0,-14*np.sin(t*3.14),-7*np.sin(t*3.14)) for t in np.linspace(0,1,7)]; q=[V(p[0],max(p[1],3),p[2]) for p in q]
        for i in range(6): C.caps(q[i],q[i+1],2.6,2.6,'preto','cb%d'%s)
def rainha(C,N):
    cap=lambda l,P:np.where((((l[:,1]/11)%2-1)**2+((l[:,2]/11+np.floor(l[:,1]/22))%2-1)**2)<.045,'ouro','verml')
    base(C,'ferrop','ferrop',cap,N,'ferrop',144); 
    for z,h in((0,40),(14,26),(-14,26)): C.caps((-29,146,z),(-29,146+h,z*1.5),5,.8,'ferrop')
    for z in(-1,1):
        q=[V(-29,146+18*np.sin(t*2.6),z*(8+26*t)) for t in np.linspace(0,1,6)]
        for i in range(5): C.caps(q[i],q[i+1],2.6,2.2,'ferrop','vt%d'%z)
    def rosa(c,s):
        c=np.array(c,float); C.elip(c,(s,s,s),I3,'verml')
        for i in range(5): a=i*1.256; C.elip(c+V(s*.5,s*.62*np.sin(a),s*.62*np.cos(a)),(s*.5,s*.55,s*.55),I3,'verml')
        C.elip(c+V(s*.9,0,0),(s*.3,s*.35,s*.35),I3,'verm')
    rosa((-22,156,0),10); rosa((38,20,-38),7); rosa((-24,62,-44),6)
    for z in(38,-38): C.caps((-29,150,z),(-29,164,z),4,4,'vela'); C.caps((-29,167,z),(-29,176,z),2.8,.6,'fogo')
    C.caps((-24,60,-44),(38,20,-40),1.5,1.5,'folha') if 0 else None
def tiktreta(C,N):
    base(C,'neon','preto','neon',N,'tubo',140)
    def fone(c,s,A,t='telaa'): c=np.array(c,float); C.caixa(c,(2.5,s,s*.56),A,'preto'); C.caixa(c+A@V(2.2,0,0),(1,s*.82,s*.44),A,t); C.caps(c+A@V(3.4,-s*.35,-s*.15),c+A@V(3.4,-s*.35,s*.15),1.4,1.4,'branco')
    fone((-26,160,0),25,I3); fone((-28,150,-26),18,rx(-.38),'tubo'); fone((-28,150,26),18,rx(.38),'tubo'); fone((-17,102,-10),15,rx(.14)); fone((-17,96,12),14,rx(-.2),'tubo')
    for z in(38,-38): C.caps((-20,12,z),(-20,138,z),2,2,'telaa')
    for z,X in((36,C),(-36,N)): X.caps((-20,78,z),(28,78,z),1.8,1.8,'telaa')
    for z in(-44,44): C.caps((46,8,z),(-40,8,z),1.8,1.8,'tubo')
    C.caps((47,8,-44),(47,8,44),1.8,1.8,'tubo')
T=['trollzito','moneycoach','climatico','teorico','ragegamer','guruzinha','haterzinho','botnet','rainha','tiktreta']
W,H,PE=168,232,(84,206); YAW=np.pi-.62
def faz(n):
    C,N=Cena(),Cena(); globals()[n](C,N); k=dict(yaw=YAW,cima=.16,S=2,desenho=False)
    a=desenha(C,M,W,H,PE,**k); b=desenha(N,M,W,H,PE,**k); Image.fromarray(a).save(f'{D}/p_{n}.png'); Image.fromarray(b).save(f'{D}/p_{n}_f.png'); return n
D='/home/claude/rw/tronos/saida'
if __name__=='__main__':
    os.makedirs(D,exist_ok=True); L=sys.argv[1:] or T
    with Pool(2) as p:
        for n in p.imap_unordered(faz,L): print(n,flush=True)
    V_=Image.new('RGBA',(5*170,2*236),(84,96,124,255))
    for i,n in enumerate(T):
        for s in('','_f'):
            f=f'{D}/p_{n}{s}.png'
            if os.path.exists(f): V_.alpha_composite(Image.open(f),(i%5*170,i//5*236))
    V_.resize((1700,944),0).convert('RGB').save('/tmp/tp.png')

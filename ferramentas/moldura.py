"""Árvore de moldura, castelo e ícones da interface (vetor, mesmo traço do jogo)."""
import cairocffi as C,math,random,cv2,numpy as np
from desenho import cl,Q
from cabelo import arr
A='../jogo/arte/ui/'
def folhas(c,x,y,R,r,tons,q=1.0):
    P=[(x+math.cos(a)*R*d,y+math.sin(a)*R*d*.72) for _ in range(int(R*.9*q)) for a,d in [(r.uniform(0,7),r.random()**.5)]]
    P.sort(key=lambda p:p[1])
    for passo in range(2):
        for i,(a,b) in enumerate(P):
            t=r.uniform(15,25) if passo==0 else 0
            if passo==0: c.arc(a,b,24,0,7); c.set_source_rgb(.04,.09,.07); c.fill()
    for i,(a,b) in enumerate(P):
        k=min(2,int((1-(b-(y-R*.72))/(R*1.44))*3*r.uniform(.7,1.25))); g=r.uniform(0,6.28)
        c.save(); c.translate(a,b); c.rotate(g*.25+ (0.6 if a>x else -0.6)); c.move_to(-19,0); c.curve_to(-9,-15,9,-15,20,0); c.curve_to(9,13,-9,13,-19,0); c.close_path(); c.set_source_rgb(*cl(tons[k])); c.fill_preserve(); c.set_source_rgba(.03,.10,.06,.55); c.set_line_width(2.4); c.stroke(); c.move_to(-12,-3); c.curve_to(-4,-9,6,-9,13,-3); c.set_source_rgba(1,1,.7,.35); c.set_line_width(2.5); c.stroke(); c.restore()
def arvore():
    s=C.ImageSurface(C.FORMAT_ARGB32,620,1090); c=C.Context(s); r=random.Random(8)
    c.move_to(-20,1090); c.curve_to(60,800,40,560,-10,300); c.line_to(170,120); c.curve_to(120,360,150,520,130,700); c.curve_to(128,850,170,980,230,1090); c.close_path(); c.set_source_rgb(.06,.03,.04); c.set_line_width(16); c.stroke_preserve(); g=C.LinearGradient(0,0,190,0); g.add_color_stop_rgb(0,.33,.19,.11); g.add_color_stop_rgb(.6,.62,.38,.20); g.add_color_stop_rgb(1,.36,.20,.12); c.set_source(g); c.fill()
    c.set_line_cap(C.LINE_CAP_ROUND)
    for _ in range(46): x=r.uniform(20,125);y=r.uniform(330,1050); c.move_to(x,y); c.rel_curve_to(4,14,-5,28,2,r.uniform(36,70)); c.set_line_width(r.uniform(3,7)); c.set_source_rgba(.16,.08,.05,.6) if _%2 else c.set_source_rgba(.92,.66,.38,.35); c.stroke()
    T=['1c6b38','2f9a3f','74cf3c']; folhas(c,60,150,300,r,T,1.5); folhas(c,340,70,210,r,T,1.4); folhas(c,30,520,120,r,T,1.2); folhas(c,60,1060,170,r,T,1.2); return arr(s)
def castelo():
    s=C.ImageSurface(C.FORMAT_ARGB32,620,520); q=Q.__new__(Q); q.s=s; q.c=C.Context(s); q.c.translate(310,510); q.c.set_line_join(C.LINE_JOIN_ROUND); q.c.set_line_cap(C.LINE_CAP_ROUND)
    def torre(x,w,h,ch=70): q.po([(x-w,0),(x-w,-h),(x+w,-h),(x+w,0)],'e9d9e6',ct=5); [q.po([(x-w+k*w/2.5-6,-h+2),(x-w+k*w/2.5-6,-h-14),(x-w+k*w/2.5+12,-h-14),(x-w+k*w/2.5+12,-h+2)],'f6eaf2',ct=4) for k in range(5)]; q.po([(x-w-8,-h-12),(x,-h-ch-12),(x+w+8,-h-12)],'e23a48',ct=5); q.ln([(x,-h-ch-12),(x,-h-ch-52)],'c8a070',4,3); q.po([(x,-h-ch-52),(x+38,-h-ch-40),(x,-h-ch-26)],'ff4a50',ct=4); q.cu([(x-9,-h+66),(x-10,-h+38),(x+10,-h+38),(x+9,-h+66)],'5a3a6a',ct=3)
    torre(-150,34,210); torre(150,34,210); q.po([(-140,0),(-140,-120),(140,-120),(140,0)],'d8c4d8',ct=5); [q.po([(-136+k*34,-118),(-136+k*34,-140),(-116+k*34,-140),(-116+k*34,-118)],'eedfeb',ct=4) for k in range(9)]; torre(0,50,290,96); torre(-84,28,170,56); torre(84,28,170,56); q.cu([(-34,2),(-36,-58),(0,-92),(36,-58),(34,2)],'5c3a2a',ct=6)
    r=random.Random(2)
    for _ in range(70): x,y=r.uniform(-175,175),r.uniform(-250,-10); q.c.rectangle(x,y,16,7); q.c.set_source_rgba(.45,.30,.45,.0)
    q.c.new_path(); return arr(s)
def icone(n,f): q=Q(96,96); q.c.translate(0,-42); f(q); o=q.fim(); y,x=np.where(o[...,3]>8); a=o[y.min():y.max()+1,x.min():x.max()+1]; k=max(a.shape[:2]); z=np.zeros((k,k,4),np.uint8); z[(k-a.shape[0])//2:(k-a.shape[0])//2+a.shape[0],(k-a.shape[1])//2:(k-a.shape[1])//2+a.shape[1]]=a; cv2.imwrite(A+n+'.png',z)
def play(q): q.po([(-20,-26),(26,0),(-20,26)],'fff6d8',ct=5)
def disq(q): q.po([(-28,-28),(20,-28),(28,-20),(28,28),(-28,28)],'f4f2ff',ct=5); q.po([(-14,-28),(12,-28),(12,-10),(-14,-10)],'5a4ab0',ct=2); q.po([(-18,4),(18,4),(18,28),(-18,28)],'b8b0e8',ct=2)
def relog(q): q.el(0,0,28,28,'f4f2ff',ct=5); q.ln([(0,0),(0,-17)],'3a2f70',4,0); q.ln([(0,0),(12,7)],'3a2f70',4,0)
def xis(q): q.ln([(-18,-18),(18,18)],'fff0f0',11,5); q.ln([(18,-18),(-18,18)],'fff0f0',11,0)
cv2.imwrite(A+'arvore.png',arvore()); cv2.imwrite(A+'castelo.png',castelo())
for n,f in dict(i_play=play,i_disquete=disq,i_relogio=relog,i_x=xis).items(): icone(n,f)
v=np.full((1090,1500,3),(230,160,90),np.uint8); x=0
for n in('arvore','castelo','logo'): o=cv2.imread(A+n+'.png',-1); o=o[:,:1500-x]; h,w=o.shape[:2]; y=0 if n!='logo' else 600; x2=x if n!='logo' else 640; o=o[:,:1500-x2]; w=o.shape[1]; a=o[...,3:]/255.; v[y:y+h,x2:x2+w]=v[y:y+h,x2:x2+w]*(1-a)+o[...,:3]*a; x+=w
cv2.imwrite('v9.png',cv2.resize(v,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))

"""Inimigos, chefes e itens originais desenhados em vetor, no mesmo traço do pacote (contorno escuro, luz em cima)."""
import cairocffi as C,math,numpy as np,random
from cabelo import arr
S_=math.sin; PI=math.pi
def cl(h): return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
class Q:
    def __init__(s,w,h): s.w,s.h=w,h; s.s=C.ImageSurface(C.FORMAT_ARGB32,w,h); s.c=C.Context(s.s); s.c.translate(w/2,h-6); s.c.set_line_join(C.LINE_JOIN_ROUND); s.c.set_line_cap(C.LINE_CAP_ROUND)
    def _f(s,cor,ct=5,luz=.45,alfa=1):
        c=s.c; r=cl(cor); p=c.copy_path()
        if ct: c.set_line_width(ct*2); c.set_source_rgba(.07,.04,.08,alfa); c.stroke_preserve()
        x0,y0,x1,y1=c.fill_extents(); g=C.LinearGradient(x0+(x1-x0)*.3,y0,x0+(x1-x0)*.7,y1)
        g.add_color_stop_rgba(0,*[v+(1-v)*luz for v in r],alfa); g.add_color_stop_rgba(.42,*r,alfa); g.add_color_stop_rgba(1,*[v*.5 for v in r],alfa); c.set_source(g); c.fill_preserve()
        c.save(); c.clip(); m=min(x1-x0,y1-y0); c.new_path(); c.append_path(p); c.translate(0,0); c.set_line_width(max(2,m*.12)); c.set_source_rgba(1,1,1,.16*alfa); c.translate(m*.05,m*.07); c.new_path(); c.append_path(p); c.stroke(); c.restore(); c.new_path()
    def el(s,x,y,a,b,cor,rot=0,**k): c=s.c; c.save(); c.translate(x,y); c.rotate(rot); c.scale(a,b); c.new_path(); c.arc(0,0,1,0,2*PI); c.restore(); s._f(cor,**k)
    def po(s,pts,cor,**k):
        s.c.new_path(); [s.c.line_to(*p) for p in pts]; s.c.close_path(); s._f(cor,**k)
    def cu(s,pts,cor,**k):
        """curva fechada suave pelos pontos"""
        n=len(pts); c=s.c; c.new_path(); m=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2); c.move_to(*m(pts[-1],pts[0]))
        for i in range(n):
            p0=c.get_current_point(); p=pts[i]; q=m(p,pts[(i+1)%n]); c.curve_to(p0[0]+(p[0]-p0[0])*.67,p0[1]+(p[1]-p0[1])*.67,q[0]+(p[0]-q[0])*.67,q[1]+(p[1]-q[1])*.67,*q)
        c.close_path(); s._f(cor,**k)
    def ln(s,pts,cor,l=8,ct=4):
        c=s.c
        for w,k in ((l+ct*2,None),(l,cl(cor)),(l*.35,[v+(1-v)*.4 for v in cl(cor)])):
            if w<1.5 or (k is not None and w==l+ct*2): continue
            c.new_path(); [c.line_to(*p) for p in pts]; c.set_line_width(w); c.set_source_rgb(*(k or (.07,.04,.08))); c.stroke()
    def olho(s,x,y,r=8,dx=2,bravo=True,cor='ffffff',pup='1a1018'):
        s.el(x,y,r,r*1.12,cor,ct=2.5,luz=.2); c=s.c; c.new_path(); c.arc(x+dx,y+1,r*.48,0,7); c.set_source_rgb(*cl(pup)); c.fill(); c.arc(x+dx-r*.15,y-r*.2,r*.17,0,7); c.set_source_rgb(1,1,1); c.fill()
        if bravo: c.new_path(); c.move_to(x-r*1.2,y-r*1.25); c.line_to(x+r*1.1,y-r*.45); c.set_line_width(r*.5); c.set_source_rgb(.07,.04,.08); c.stroke()
    def boca(s,x,y,w,d=3,dentes=0):
        c=s.c; c.new_path(); c.move_to(x-w,y); c.curve_to(x-w*.4,y+d*2,x+w*.4,y+d*2,x+w,y); c.set_line_width(3.5); c.set_source_rgb(.07,.04,.08); c.stroke()
        for k in range(dentes): a=x-w*.6+k*w*1.2/max(1,dentes-1); s.po([(a-4,y+d*.8),(a+4,y+d*.8),(a,y+d*.8+8)],'fff8e8',ct=1.5)
    def brilho(s,x,y,r,cor,a=.6):
        g=C.RadialGradient(x,y,1,x,y,r); g.add_color_stop_rgba(0,*cl(cor),a); g.add_color_stop_rgba(1,*cl(cor),0); s.c.set_source(g); s.c.arc(x,y,r,0,7); s.c.fill()
    def fim(s): return arr(s.s)
def w(p,k=0): return S_(2*PI*(p+k))
# ---- cada função desenha um quadro: p = fase 0..1, at = atacando. Todos olham para a direita.
def morcego(q,p,at):
    a=w(p)*20
    for sx in (-1,1): q.cu([(sx*8,-34),(sx*30,-56-a),(sx*52,-46-a),(sx*46,-30-a*.3),(sx*34,-32),(sx*26,-22-a*.2),(sx*12,-22)],'7a4a9e')
    q.po([(-14,-46),(-12,-66),(-2,-50)],'8d5ab5'); q.po([(14,-46),(14,-66),(3,-50)],'8d5ab5'); q.el(0,-34,19,18,'5b3a7e'); q.olho(-4,-38,6); q.olho(10,-38,6); q.boca(4,-25,8,2,2)
def lesma(q,p,at):
    d=w(p)*4; q.cu([(-38,0),(-34,-14),(0,-16),(24+d,-20),(30+d,-40),(44+d,-42),(48+d,-22),(44+d,0)],'9fb06a'); q.cu([(-40,-10),(-44,-40),(-20,-62),(12,-52),(22,-24),(14,-8)],'8a8f9c')
    for x,y in ((-26,-38),(-6,-46),(-12,-24),(6,-28)): q.po([(x-9,y+5),(x-3,y-9),(x+9,y-4),(x+7,y+7)],'aab0bf',ct=2)
    q.ln([(36+d,-40),(34+d,-54)],'9fb06a',4,3); q.ln([(44+d,-40),(48+d,-54)],'9fb06a',4,3); q.olho(34+d,-55,5,1,False); q.olho(49+d,-55,5,1,False)
def planta(q,p,at):
    d=w(p)*5; q.ln([(0,0),(-6+d,-22),(d,-44)],'3f8f3a',9); q.cu([(-2,-4),(-30,-22),(-38,-6),(-20,0)],'58b04a'); q.cu([(2,-4),(30,-24),(40,-8),(20,0)],'58b04a')
    for k in range(8): a=k*PI/4+.2; q.el(d+math.cos(a)*21,-60+S_(a)*20,12,9,'f08a2c',a,ct=4)
    q.el(d,-60,19,18,'7b4fc0'); q.olho(d-5,-65,5.5); q.olho(d+9,-65,5.5); q.el(d+10,-52,9 if at else 6,9 if at else 4,'3a1030',ct=3)
def corvo(q,p,at):
    a=w(p)*18; q.cu([(-20,-30),(-50,-38),(-46,-28),(-52,-22),(-24,-20)],'2c3350'); q.cu([(-26,-22),(-22,-46),(4,-56),(26,-44),(22,-22),(0,-12)],'3a4470'); q.cu([(-10,-36),(-24,-64-a),(-2,-70-a),(12,-38)],'56639c'); q.po([(24,-46),(50,-38),(24,-32)],'f2b233'); q.olho(14,-44,7); q.po([(-4,-54),(-10,-68),(8,-58)],'c8323c',ct=4)
    q.ln([(-2,-12),(0,0)],'f2b233',4,3); q.ln([(8,-12),(12,0)],'f2b233',4,3)
def peixebomba(q,p,at):
    d=w(p)*6; q.po([(-26,-30),(-50,-46+d),(-44,-28),(-50,-10-d)],'e8803a'); q.po([(-8,-52),(2,-68),(14,-50)],'e8803a'); q.el(0,-30,28,25,'2e6f9e'); q.el(4,-20,18,11,'f4e2b8',ct=0); q.ln([(-6,-54),(-12,-68),(-4,-76)],'8a6a3a',4,3); q.brilho(-4,-78,14,'ffd040',.9); q.el(-4,-78,5,5,'ff8a20',ct=2); q.olho(12,-36,9); q.boca(16,-18,8,-2,2)
def polvo(q,p,at):
    for k in range(5): x=-28+14*k; q.ln([(x*.6,-22),(x+w(p,k*.2)*5,-8),(x*1.25,-2)],'59b6e6',9)
    q.cu([(-28,-20),(-34,-52),(0,-74),(34,-52),(28,-20)],'6fc8f4'); q.po([(-16,-62),(-22,-82),(-6,-68)],'d8f4ff',ct=4); q.po([(0,-68),(4,-90),(12,-66)],'d8f4ff',ct=4); q.olho(-8,-42,8); q.olho(14,-42,8); q.el(4,-26,6,6 if at else 3,'16405e',ct=2)
def aranha(q,p,at):
    for sx in (-1,1):
        for k in range(4): d=w(p,k*.25)*5; q.ln([(sx*14,-26),(sx*(30+k*4),-46+k*7+d),(sx*(38+k*3),-8+k*2)],'4a3558',5,3)
    q.el(-6,-32,24,21,'63457a'); q.po([(-14,-42),(-4,-34),(-14,-24),(-22,-33)],'e83e5a',ct=2); q.el(16,-26,14,13,'7c5a96'); q.olho(12,-30,5); q.olho(23,-30,5); q.po([(14,-16),(18,-16),(15,-8)],'ffffff',ct=2); q.po([(22,-16),(26,-16),(25,-8)],'ffffff',ct=2)
def esqueleto(q,p,at):
    d=w(p)*11; o='f1e6cc'; s='d9c8a4'
    q.ln([(-5,-30),(-7+d*.6,-17),(-9+d,-4)],s,7); q.ln([(5,-30),(8-d*.6,-17),(6-d,-4)],o,7); q.el(-5+d,-3,8,4.5,s); q.el(11-d,-3,8,4.5,o)
    q.el(0,-31,11,6,o); q.ln([(0,-34),(1,-52)],s,6)
    for k in range(3): q.ln([(-13+k,-39-k*6),(0,-37-k*6),(15-k,-39-k*6)],o,4.5,2.5)
    a=26 if at else 0; q.ln([(-13,-54),(-23,-44+d*.3),(-19,-33+d*.3)],s,6); q.ln([(14,-54),(25,-46-d*.3-a*.4),(33,-52-d*.3-a)],o,6)
    q.ln([(33,-46-d*.3-a),(35,-84-d*.3-a)],o,7); q.el(32,-87-d*.3-a,6,5.5,o); q.el(40,-86-d*.3-a,6,5.5,o)
    q.cu([(-22,-74),(-20,-98),(2,-106),(24,-96),(26,-74),(16,-64),(-12,-64)],o); q.po([(-9,-66),(17,-66),(15,-55),(-6,-55)],s,ct=4)
    for x in (-2,5,12): q.ln([(x,-64),(x,-57)],'2a1420',2,0)
    for x in (-5,15): q.el(x,-80,7.5,8.5,'1c0e18',ct=0); q.brilho(x+1,-80,7,'ff6a30',1); q.el(x+1,-80,2.6,2.6,'ffe070',ct=0,luz=0)
    q.po([(4,-73),(7,-73),(5.5,-69)],'1c0e18',ct=0); q.cu([(-24,-92),(-16,-110),(4,-116),(22,-108),(28,-92),(2,-97)],'8a2436'); q.el(-25,-90,5,5,'8a2436'); q.ln([(-26,-88),(-36,-80+d*.3)],'8a2436',5)
def olho_flut(q,p,at):
    d=w(p)*4
    for k in range(4): x=-18+12*k; q.ln([(x*.7,-22),(x+w(p,k*.25)*6,-4)],'c04a5e',5,3)
    q.el(0,-46+d*.3,29,28,'f3ece0'); q.el(10,-46+d*.3,16,17,'3fae6a',ct=3); q.el(13,-46+d*.3,7,11,'14101a',ct=0); q.el(8,-54,4,4,'ffffff',ct=0,luz=0); q.cu([(-31,-48),(-24,-80),(24,-78),(32,-56),(4,-66)],'c04a5e')
def slime(q,p,at):
    e=w(p)*6; q.cu([(-38-e,0),(-36-e*.5,-26),(-12,-50+e),(14,-50+e),(38+e*.5,-24),(40+e,0)],'8edb2e'); q.el(-14,-34+e,7,5,'e6ffb0',-.5,ct=0); q.olho(-4,-26+e*.4,8,2,False); q.olho(16,-26+e*.4,8,2,False); q.boca(8,-13,10,3)
    for x,y in ((-24,-14),(28,-12)): q.el(x,y,4,4,'c8ff70',ct=0)
def escorpiao(q,p,at,c1='c98a2e',c2='e6b04a'):
    f=14 if at else 0; q.ln([(-24,-18),(-46,-30),(-46,-56),(-26+f,-70)],c1,11); q.po([(-28+f,-78),(-6+f,-66),(-26+f,-60)],'b3263a')
    for k in range(3): d=w(p,k*.33)*4; q.ln([(-14+k*14,-14),(-18+k*16+d,0)],c1,5,3)
    q.cu([(-32,-8),(-28,-30),(4,-34),(26,-24),(26,-6)],c2); q.ln([(20,-18),(36,-28)],c1,7); q.cu([(32,-26),(36,-46),(56,-46),(50,-34),(58,-26),(44,-18)],c2); q.olho(12,-24,6); q.olho(23,-22,5)
def escaravelho(q,p,at):
    for k in range(3): d=w(p,k*.33)*4; q.ln([(-18+k*16,-10),(-22+k*18+d,0)],'2b2f4a',5,3)
    q.cu([(20,-8),(20,-34),(40,-32),(46,-12)],'34406e'); q.po([(38,-32),(56,-54),(48,-24)],'f2c14a'); q.cu([(-38,-6),(-38,-40),(-8,-56),(22,-40),(26,-6)],'1fa6a0'); q.ln([(-34,-26),(22,-26)],'f2c14a',4,2); q.el(-8,-36,8,8,'f2c14a',ct=3); q.olho(36,-22,5)
def areia(q,p,at):
    d=w(p)*7
    for k in range(5): q.el(w(p,k*.2)*8,-6-k*10,8+k*6,8,'d9ae62' if k%2 else 'e9c57e',ct=3.5)
    q.cu([(-34,-46),(-26,-76),(0,-88),(28,-74),(34,-48),(0,-38)],'efcf8c'); q.ln([(-28,-54),(-46,-50+d)],'e9c57e',9); q.ln([(28,-54),(48,-58-d)],'e9c57e',9)
    for x in (-4,15): q.el(x,-62,7,6,'4a2410',ct=0); q.brilho(x,-62,9,'ffe060',1)
    q.el(6,-48,9,4 if not at else 8,'4a2410',ct=0)
def lobo(q,p,at):
    d=w(p)*11
    for x,s in ((-22,1),(-12,-1),(16,1),(26,-1)): q.ln([(x,-20),(x+d*s,-2)],'9cc4e4',8)
    q.cu([(-30,-30),(-56,-48+d*.4),(-50,-26),(-32,-20)],'dff2ff'); q.cu([(-36,-16),(-34,-42),(0,-46),(30,-42),(28,-16)],'b4d8f2'); q.po([(-16,-42),(-10,-58),(-2,-43)],'eafaff',ct=4); q.po([(0,-42),(6,-60),(14,-43)],'eafaff',ct=4)
    q.cu([(18,-36),(20,-62),(40,-64),(62,-44),(58,-32),(34,-28)],'cfe9fa'); q.po([(22,-56),(20,-78),(36,-62)],'9cc4e4'); q.olho(36,-50,6); q.el(60,-43,4,4,'1c2a40',ct=0); q.boca(50,-34,8,0,2)
def pinguim(q,p,at):
    d=w(p)*4; q.el(-10+d,-3,11,5,'f39a2b'); q.el(12-d,-3,11,5,'f39a2b'); q.cu([(-26,-8),(-30,-46),(-14,-78),(16,-78),(30,-46),(26,-8)],'2b3c66'); q.cu([(-12,-8),(-14,-42),(4,-60),(24,-42),(22,-8)],'f6f8ff',ct=2); q.olho(2,-62,6); q.olho(17,-62,6); q.po([(8,-56),(30,-50),(8,-44)],'f39a2b',ct=4); q.ln([(-24,-44),(-38,-24+d) if not at else (-36,-66)],'2b3c66',9)
    q.cu([(-18,-70),(-16,-90),(14,-92),(20,-72)],'d8404a'); q.el(0,-93,6,6,'ffffff',ct=3)
    if at: q.el(-38,-76,11,11,'d8f2ff')
def dragaozinho(q,p,at):
    d=w(p)*8; q.cu([(-24,-14),(-54,-20+d*.5),(-58,-34+d*.5),(-26,-28)],'d8452e'); q.cu([(-10,-40),(-34,-72-d),(-6,-66-d),(6,-42)],'ffa63a'); q.el(-10,-2,10,5,'d8452e'); q.el(12,-2,10,5,'d8452e'); q.cu([(-28,-6),(-28,-34),(-4,-46),(20,-36),(22,-6)],'e85a34'); q.cu([(-4,-6),(0,-30),(20,-30),(20,-6)],'ffd88a',ct=0)
    q.cu([(4,-36),(4,-64),(26,-70),(48,-54),(44,-38),(20,-32)],'f0683c'); q.po([(8,-62),(0,-80),(18,-68)],'ffd88a',ct=4); q.olho(22,-56,7); 
    if at: q.brilho(56,-44,20,'ffb020',.9); q.el(52,-44,9,7,'ffe060',ct=3)
    else: q.boca(36,-42,8,1,2)
def morc_cristal(q,p,at):
    a=w(p)*18
    for sx in (-1,1): q.po([(sx*6,-40),(sx*34,-66-a),(sx*58,-40-a),(sx*38,-38-a*.4),(sx*30,-20-a*.2),(sx*18,-30)],'5fd0ff'); q.po([(sx*12,-38),(sx*34,-60-a),(sx*32,-32-a*.3)],'b8f0ff',ct=0)
    q.po([(0,-68),(18,-48),(14,-20),(0,-8),(-14,-20),(-18,-48)],'9a6cf0'); q.po([(0,-64),(8,-46),(0,-14),(-6,-46)],'c8a8ff',ct=0); q.olho(-5,-44,5,1,True,'fff28a'); q.olho(9,-44,5,1,True,'fff28a')
def quartzo(q,p,at,c='e89ac8',c2='f6c8e4'):
    d=w(p)*4; q.po([(-24,-16),(-8,-16),(-6,0),(-30,0)],c); q.po([(10,-16),(26,-16),(32,0),(8,0)],c); q.po([(-34,-18),(-42,-52),(-20,-76),(20,-78),(42,-54),(34,-18)],c); q.po([(-20,-70),(4,-72),(-4,-44),(-30,-48)],c2,ct=0)
    for x,h in ((-24,22),(-4,30),(18,24)): q.po([(x-9,-70),(x,-70-h),(x+9,-70)],c2,ct=4)
    y=-12 if at else 0; q.po([(-40,-54+d),(-58,-44+d),(-60,-20+d+y),(-44,-14+d+y),(-36,-34)],c2); q.po([(40,-54-d),(60,-44-d),(62,-20-d+y*3),(46,-14-d+y*3),(36,-34)],c2)
    for x in (2,20): q.el(x,-50,6,5,'3a1838',ct=0); q.brilho(x,-50,9,'ffffff',1)
    q.boca(12,-32,10,-1)
def patrulha(q,p,at):
    q.po([(-26,-12),(26,-12),(32,0),(-32,0)],'4a5060'); 
    for k in range(4): q.el(-21+k*14,-5,6,6,'9aa4b8',ct=2.5)
    q.po([(-26,-12),(-28,-50),(28,-50),(26,-12)],'d8903a'); q.po([(-22,-50),(-16,-76),(20,-76),(26,-50)],'8c98ae'); q.po([(-10,-70),(22,-70),(24,-58),(-10,-58)],'20283c',ct=2); q.el(8+w(p)*8,-64,5,5,'ff4a4a',ct=0); q.brilho(8+w(p)*8,-64,11,'ff4a4a',.8); q.ln([(-8,-76),(-10,-90)],'8c98ae',3,3); q.el(-10,-92,5,5,'ff4a4a',ct=3); q.ln([(22,-36),(44,-34)],'8c98ae',12); q.el(0,-32,9,9,'f8d040',ct=3)
def torre(q,p,at):
    q.po([(-32,0),(-26,-34),(26,-34),(32,0)],'6a7086'); q.ln([(-26,-12),(26,-12)],'8c94ac',5,2); q.el(0,-44,26,24,'525a72'); r=10 if at else 0; q.ln([(6,-46),(42-r,-52)],'3c4358',22); q.el(45-r,-52,7,14,'1a1c28',ct=4); q.olho(-4,-50,7); q.el(-14,-32,4,4,'f2c14a',ct=2)
def nuvem_raio(q,p,at):
    for x,y,r in ((-26,-34,17),(26,-34,17),(-10,-48,20),(14,-50,18),(0,-30,22)): q.el(x,y,r,r*.9,'5d6a90')
    for x,y,r in ((-24,-34,15),(24,-34,15),(-10,-47,17),(14,-48,15),(0,-32,20)): q.el(x,y,r,r*.9,'8794bd',ct=0)
    q.olho(-6,-38,7,1); q.olho(14,-38,7,1); q.boca(6,-26,9,-1)
    if at or w(p)>.5: q.brilho(0,-10,24,'fff080',.7); q.po([(-2,-22),(12,-22),(4,-12),(12,-12),(-6,4),(-2,-8),(-10,-8)],'ffe040',ct=3)
def cavaleiro(q,p,at):
    d=w(p)*6; q.cu([(-14,-56),(-40,-30+d),(-34,-4),(-8,-8)],'7a1f44'); q.ln([(-8,-20),(-10+d,-3)],'3c3f58',11); q.ln([(8,-20),(12-d,-3)],'3c3f58',11); q.po([(-20,-18),(-24,-54),(22,-54),(20,-18)],'4c5070'); q.po([(-20,-54),(-22,-84),(0,-98),(24,-84),(22,-54)],'5e6488'); q.po([(-6,-76),(24,-76),(24,-66),(-6,-64)],'140c1c',ct=2)
    for x in (4,16): q.brilho(x,-70,8,'c060ff',1)
    q.cu([(-4,-94),(-26,-112),(-34,-86),(-14,-84)],'b0306a'); 
    if at: q.po([(22,-44),(66,-40),(74,-34),(66,-28),(22,-32)],'cfd6ea'); q.ln([(26,-50),(26,-26)],'e8b040',5)
    else: q.po([(24,-40),(34,-92),(40,-100),(44,-90),(36,-36)],'cfd6ea'); q.ln([(18,-38),(42,-32)],'e8b040',5)
    q.po([(-34,-50),(-10,-52),(-10,-26),(-22,-14),(-34,-26)],'6e2a8e')
def mimico(q,p,at):
    a=.75 if at else .35+.12*w(p); q.po([(-34,0),(-36,-32),(36,-32),(34,0)],'9a5a2a'); 
    for x in (-24,24): q.po([(x-5,0),(x-5,-32),(x+5,-32),(x+5,0)],'e8b040',ct=2)
    q.cu([(6,-32),(30,-34),(56,-22),(54,-10),(30,-20)],'e0465e',ct=4); c=q.c; c.save(); c.translate(-36,-34); c.rotate(-a); c.translate(36,34)
    q.cu([(-37,-34),(-38,-62),(0,-70),(38,-62),(37,-34)],'b06a32'); q.po([(-36,-40),(36,-40),(36,-33),(-36,-33)],'e8b040',ct=2)
    for k in range(6): q.po([(-32+k*12,-33),(-22+k*12,-33),(-27+k*12,-21)],'fffbe8',ct=2)
    q.olho(-2,-52,8); q.olho(18,-52,8); c.restore()
    for k in range(6): q.po([(-30+k*12,-31),(-20+k*12,-31),(-25+k*12,-43)],'fffbe8',ct=2)
# ---- chefes
def rei_escorpiao(q,p,at):
    f=26 if at else 0
    q.ln([(-60,-44),(-112,-70),(-108,-136),(-54+f,-168)],'c8871e',30,6)
    for x,y in ((-94,-62),(-112,-100),(-88,-150)): q.el(x,y,19,17,'f0b83a')
    q.po([(-62+f,-190),(-4+f,-160),(-56+f,-148)],'c02a40')
    for k in range(4): d=w(p,k*.25)*6; q.ln([(-46+k*28,-34),(-60+k*34+d,-52),(-64+k*38+d,0)],'a86a16',12,5)
    q.cu([(-80,-24),(-72,-78),(0,-92),(66,-70),(70,-20),(0,-10)],'f0b83a')
    for x in (-46,-16,14): q.cu([(x-16,-34),(x-12,-78),(x+12,-80),(x+18,-32)],'ffd466',ct=3)
    for dx,dy in ((0,0),(-26,26)): q.ln([(54+dx,-40),(92+dx,-58+dy)],'c8871e',16,5); q.cu([(84+dx,-54+dy),(90+dx,-100+dy),(134+dx,-104+dy),(118+dx,-80+dy),(140+dx,-60+dy),(108+dx,-40+dy)],'f0b83a')
    q.po([(24,-84),(30,-118),(42,-96),(52,-122),(60,-94),(74,-108),(70,-74)],'ffe680'); q.po([(44,-88),(50,-80),(44,-72),(38,-80)],'e03050',ct=2); q.olho(38,-58,12,3); q.olho(62,-54,11,3); q.boca(56,-32,14,-2,3)
def rei_fantasma(q,p,at):
    d=w(p)*8; q.brilho(0,-90,120,'9a60ff',.35)
    q.cu([(-64,-60),(-70,-150),(0,-190),(70,-150),(66,-60),(74,-6+d),(44,-22-d),(22,0+d),(0,-20-d),(-24,0+d),(-46,-22-d),(-76,-6+d)],'d9ccff'); q.cu([(-60,-90),(-104,-110+d),(-118,-70+d),(-92,-74+d),(-58,-60)],'c4b2f6'); q.cu([(60,-90),(104,-116-d),(122,-(140 if at else 76)-d),(92,-80-d),(58,-60)],'c4b2f6')
    q.cu([(-58,-96),(0,-70),(62,-96),(56,-66),(0,-44),(-54,-66)],'6a2f9a'); q.po([(-50,-160),(-58,-206),(-28,-184),(0,-216),(28,-184),(60,-206),(52,-158)],'f2c040'); q.el(0,-178,9,10,'e03a6a',ct=3)
    for x in (-10,34): q.el(x,-128,15,18,'2a1048',ct=0); q.brilho(x+3,-128,16,'ff70e0',1)
    q.el(14,-98,20,18 if at else 8,'2a1048',ct=0)
def golem_cristal(q,p,at):
    c=q.c; c.save(); c.scale(1.9,1.9); quartzo(q,p,at,'8a4ee0','c89aff'); c.restore(); q.po([(0,-54),(13,-40),(0,-22),(-13,-40)],'60f0ff',ct=4)
def soberano(q,p,at):
    d=w(p)*8; q.brilho(0,-100,140,'ff40a0',.28)
    q.cu([(-30,-120),(-120,-80+d),(-130,-6),(-60,-20),(0,-4),(60,-20),(130,-6),(120,-80-d),(30,-120)],'2a1050'); q.cu([(-26,-116),(-88,-60),(-80,-16),(0,-10),(80,-16),(88,-60),(26,-116)],'561c8a',ct=0)
    q.po([(-36,-14),(-44,-104),(0,-124),(44,-104),(36,-14),(0,-4)],'23203c'); q.po([(0,-104),(20,-80),(0,-44),(-20,-80)],'ff4aa8',ct=4); q.brilho(0,-76,34,'ff80d0',.7)
    y=-150 if at else -84; q.ln([(40,-96),(84,y)],'23203c',18,5); q.ln([(-40,-96),(-84,-80+d)],'23203c',18,5); q.el(92,y-10,17,17,'ff4aa8'); q.brilho(92,y-10,44,'ff80d0',.8); q.el(-90,-76+d,13,13,'3c3666')
    q.cu([(-40,-120),(-46,-170),(0,-192),(46,-170),(40,-120),(0,-108)],'3c3666'); q.po([(-38,-168),(-70,-216),(-18,-186)],'d8d0ff'); q.po([(38,-168),(70,-216),(18,-186)],'d8d0ff'); q.po([(-12,-184),(0,-226),(12,-184)],'ff4aa8'); q.cu([(-26,-150),(8,-140),(38,-152),(34,-128),(6,-124),(-22,-130)],'0c0616',ct=3)
    for x in (-8,24): q.brilho(x,-140,16,'60ffff',1); q.el(x,-140,6,4,'d8ffff',ct=0)
INIM=dict(morcego=morcego,lesma=lesma,planta=planta,corvo=corvo,peixe=peixebomba,polvo=polvo,aranha=aranha,esqueleto=esqueleto,olho=olho_flut,slime=slime,escorpiao=escorpiao,escaravelho=escaravelho,areia=areia,lobo=lobo,pinguim=pinguim,brasa=dragaozinho,morcristal=morc_cristal,quartzo=quartzo,patrulha=patrulha,torre=torre,raio=nuvem_raio,cavaleiro=cavaleiro,mimico=mimico)
CHEF=dict(escorpiao_rei=(rei_escorpiao,330,230),fantasma_rei=(rei_fantasma,290,250),golem=(golem_cristal,300,250),soberano=(soberano,310,260))
def quadro(f,p,at,W=140,H=126): q=Q(W,H); f(q,p,at); return q.fim()
def estrelas(q,y):
    for x,yy in ((-26,y),(0,y-12),(26,y)): q.po([(x+math.cos(-PI/2+k*PI/5)*(9 if k%2==0 else 4),yy+S_(-PI/2+k*PI/5)*(9 if k%2==0 else 4)) for k in range(10)],'ffd030',ct=2.5)
def morto(f,W=140,H=126,e=.45):
    q=Q(W,H); q.c.save(); q.c.scale(1.08,e); f(q,.1,False); q.c.restore(); estrelas(q,-(H-6)*e*.62-16); return q.fim()
# ---- itens
def tonico(q,p,at):
    q.brilho(0,-34,46,'ff9020',.5); q.cu([(-20,0),(-24,-30),(-9,-42),(-8,-56),(8,-56),(9,-42),(24,-30),(20,0)],'e8542a'); q.po([(-10,-56),(-10,-66),(10,-66),(10,-56)],'8a5a2c',ct=4); q.cu([(-15,-8),(-16,-28),(16,-28),(15,-8)],'fff0c8',ct=2)
    for k in range(5): q.el(-9+k*4.5,-20-(k%2)*3,5,5,'5a2c14',ct=0)
def capa(q,p,at):
    d=w(p)*4; q.cu([(-16,-62),(16,-62),(24,-30),(34+d,-2),(12,-9),(0,0),(-14,-9),(-34+d,-2),(-24,-30)],'e0263a'); q.cu([(-2,-56),(8,-56),(10,-14),(0,-10)],'ff6a70',ct=0); q.ln([(-14,-62),(14,-62)],'f2c040',8); q.el(0,-61,7,7,'f2c040',ct=3)
def bola_fogo(q,p,at):
    c=q.c; c.save(); c.translate(0,-24); c.rotate(p*2*PI); q.brilho(0,0,28,'ff9020',.7); q.cu([(16,0),(12,14),(-4,15),(-26,8),(-14,0),(-22,-12),(-2,-15),(12,-12)],'ff7a18',ct=4); q.el(3,0,8,8,'ffe470',ct=0); c.restore()
def tiro(cor):
    def f(q,p,at): q.brilho(0,-24,26,cor,.6); q.el(0,-24,11+w(p),11-w(p),cor,ct=4); q.el(-3,-28,4,3,'ffffff',ct=0)
    return f
def bola_neve(q,p,at): q.el(0,-24,13,13,'e4f4ff',ct=4)
def lamina(q,p,at): c=q.c; c.save(); c.translate(0,-30); c.rotate(p*PI/2); q.po([(math.cos(k*PI/8)*(27 if k%2==0 else 17),S_(k*PI/8)*(27 if k%2==0 else 17)) for k in range(16)],'b8c2d6'); q.el(0,0,8,8,'d8503a',ct=3); c.restore()
def onda(q,p,at): q.cu([(-26,0),(-16,-22),(4,-40),(0,-24),(20,-28),(26,0)],'d8b080',ct=4)
def bomba(q,p,at): q.el(0,-22,19,19,'3a4058'); q.ln([(6,-40),(14,-50)],'a88a5a',4,3); q.brilho(15,-52,12,'ffc030',1)
def tijolo(q,p,at): q.po([(-46,4),(-46,-88),(46,-88),(46,4)],'b87444',ct=4); [q.ln([(-46,y),(46,y)],'7a4626',2,1) for y in (-28,-58)]; [q.ln([(x,y),(x,y-28)],'7a4626',2,1) for x,y in ((-14,2),(18,2),(4,-30),(-26,-60),(28,-60))]
def caixa_usada(q,p,at): q.po([(-45,3),(-45,-87),(45,-87),(45,3)],'8a7a68',ct=5); [q.el(x,y,5,5,'5c5044',ct=2) for x in (-34,34) for y in (-8,-76)]
def plataforma(q,p,at): q.po([(-92,-34),(92,-34),(84,-8),(-84,-8)],'c88a4a',ct=5); q.po([(-94,-40),(94,-40),(94,-28),(-94,-28)],'f0c060',ct=4); [q.el(x,-18,5,5,'7a4a20',ct=2) for x in (-60,0,60)]
def martelo(q,p,at): q.po([(-70,0),(-76,-150),(76,-150),(70,0)],'7c869e'); q.po([(-70,0),(-50,-26),(-26,0),(0,-26),(26,0),(50,-26),(70,0)],'c8d0e0',ct=4); q.olho(-22,-96,16,0); q.olho(24,-96,16,0); q.boca(0,-58,30,-4)
def marco(q,p,at): q.ln([(0,0),(0,-120)],'8c98ae',9); q.el(0,-126,11,11,'f2c040')
ITENS=dict(tonico=(tonico,1,100,100),capa_item=(capa,4,100,90),fogo=(bola_fogo,4,60,60),tiro_roxo=(tiro('b060ff'),2,60,60),tiro_verde=(tiro('80d830'),2,60,60),tiro_azul=(tiro('50c8ff'),2,60,60),tiro_verm=(tiro('ff5040'),2,60,60),neve=(bola_neve,1,60,60),lamina=(lamina,4,80,80),onda=(onda,1,70,60),bomba=(bomba,1,70,80),tijolo=(tijolo,1,104,104),usada=(caixa_usada,1,104,104),plataforma=(plataforma,1,200,60),martelo=(martelo,1,170,170))
def bloco_gelo(q,p,at): q.po([(-46,4),(-46,-88),(46,-88),(46,4)],'9fe4ff',ct=4); q.po([(-38,-20),(-14,-80),(2,-80),(-30,-8)],'f0fcff',ct=0); q.po([(14,-6),(34,-60),(40,-60),(26,-6)],'dff7ff',ct=0); [q.ln([(x-7,y),(x+7,y)],'ffffff',2,0) or q.ln([(x,y-7),(x,y+7)],'ffffff',2,0) for x,y in ((18,-70),(-6,-22))]
def mato(q,p,at):
    r=random.Random(3)
    for k in range(15): x,y=r.uniform(-34,34),r.uniform(-78,-8); q.el(x,y,17,14,('4f7a2a','6a9436','3f6424')[k%3],ct=3)
    for k in range(7): x,y=r.uniform(-34,34),r.uniform(-76,-12); q.po([(x-5,y+4),(x,y-13),(x+5,y+4)],'d8b868',ct=2)
def porta_el(q,p,at):
    q.po([(-46,4),(-46,-92),(46,-92),(46,4)],'5a6278',ct=4)
    for y in (-78,-54,-30,-6): q.ln([(-36,y),(36,y)],'2a2f44',7,2)
    q.po([(6,-80),(-18,-38),(-2,-38),(-8,-6),(20,-50),(4,-50)],'ffe040',ct=4)
def terminal(q,p,at): q.po([(-30,4),(-26,-56),(26,-56),(30,4)],'6a7490',ct=4); q.brilho(0,-66,34,'50c8ff',.7); q.el(0,-62,20,20,'2a80d0'); q.po([(4,-78),(-10,-60),(0,-60),(-4,-46),(11,-65),(2,-65)],'ffffff',ct=0)
def rachada(q,p,at): q.po([(-46,4),(-46,-88),(46,-88),(46,4)],'a08468',ct=4); [q.ln(l,'2a1c14',3.5,0) for l in ([(-8,-86),(-16,-60),(2,-44),(-10,-20),(4,2)],[(2,-44),(24,-52),(44,-38)],[(-10,-20),(-28,-26),(-44,-14)],[(-16,-60),(-36,-66)])]
def terra(q,p,at):
    q.po([(-46,4),(-46,-88),(46,-88),(46,4)],'8a5a34',ct=0); r=random.Random(5)
    for k in range(17): q.el(r.uniform(-38,38),r.uniform(-80,-4),r.uniform(4,9),r.uniform(3,6),('a87446','6e4424','c89058')[k%3],ct=1.5)
def fresta(q,p,at): q.po([(-46,4),(-46,-88),(46,-88),(46,4)],'5c5468',ct=4); q.cu([(-26,4),(-27,-30),(-14,-46),(14,-46),(27,-30),(26,4)],'140c1c',ct=4,luz=0); q.ln([(-34,-68),(34,-68)],'7c7288',5,2)
def fragil(q,p,at): q.po([(-44,4),(-44,-88),(44,-88),(44,4)],'d8c8a0',ct=4); [q.ln([(x,-82),(x,-2)],'a89468',5,1) for x in (-26,-9,9,26)]; q.ln([(-40,-50),(-10,-38),(12,-54),(40,-40)],'4a3a20',4,0)
def portao(q,p,at): [q.ln([(x,4),(x,-90)],'8c98b4',8,3) for x in (-34,-11,11,34)]; q.ln([(-44,-60),(44,-60)],'c08a3a',8,3); q.ln([(-44,-22),(44,-22)],'c08a3a',8,3)
def pressao(q,p,at): q.po([(-44,4),(-40,-10),(40,-10),(44,4)],'5a6278',ct=4); q.po([(-32,-10),(-28,-24 if not at else -14),(28,-24 if not at else -14),(32,-10)],'b06ae8',ct=4)
def pedestal(q,p,at): q.po([(-36,4),(-30,-10),(30,-10),(36,4)],'8a90a8',ct=4); q.po([(-22,-10),(-18,-34),(18,-34),(22,-10)],'a8b0c8',ct=4); q.po([(-32,-34),(-34,-44),(34,-44),(32,-34)],'f2c040',ct=4)
def floco(q,p,at):
    q.brilho(0,-36,44,'60d0ff',.5)
    for k in range(6): a=k*PI/3+PI/2; x,y=math.cos(a),S_(a); q.ln([(0,-36),(x*30,-36+y*30)],'d8f6ff',6,3.5); [q.ln([(x*18,-36+y*18),(x*18+math.cos(a+s)*11,-36+y*18+S_(a+s)*11)],'d8f6ff',4,2.5) for s in (-.8,.8)]
    q.el(0,-36,8,8,'50b8f0',ct=3)
def bandana(q,p,at): q.cu([(-34,-46),(0,-60),(34,-46),(34,-30),(0,-42),(-34,-30)],'e0304c'); q.cu([(28,-42),(44,-30),(40,-6),(30,-14),(22,-34)],'b81c3c'); q.po([(-14,-56),(14,-56),(14,-40),(-14,-40)],'c8d0e0',ct=3)
def frasco_mini(q,p,at): q.brilho(0,-26,36,'60e060',.5); q.cu([(-16,0),(-18,-22),(-6,-32),(-6,-42),(6,-42),(6,-32),(18,-22),(16,0)],'48c850'); q.po([(-8,-42),(-8,-50),(8,-50),(8,-42)],'8a5a2c',ct=3); q.po([(-7,-20),(7,-20),(0,-8)],'ffffff',ct=2)
def halter(q,p,at): q.brilho(0,-30,46,'a060ff',.5); q.ln([(-26,-30),(26,-30)],'c8d0e0',9); [q.po([(x-7,-8),(x-7,-52),(x+7,-52),(x+7,-8)],'7a3ad0',ct=4) for x in (-24,24)]; [q.po([(x-4,-16),(x-4,-44),(x+4,-44),(x+4,-16)],'a868f0',ct=4) for x in (-38,38)]
def bolha(q,p,at): q.el(0,-24,15,15,'8ae8ff',ct=2.5,alfa=.55); q.el(-5,-30,4,3,'ffffff',ct=0)
def icone(tipo):
    def f(q,p,at):
        if tipo in('castelo','forte'):
            c1='b8a8d8' if tipo=='castelo' else 'a89880'; [q.po([(x-13,0),(x-13,-h),(x+13,-h),(x+13,0)],c1) for x,h in ((-32,50),(32,50),(0,64))]; [q.po([(x-17,-h),(x,-h-28),(x+17,-h)],'d83a4a' if tipo=='castelo' else '6a7486') for x,h in ((-32,50),(32,50),(0,64))]; q.cu([(-9,0),(-9,-22),(9,-22),(9,0)],'2a1830',ct=3)
        elif tipo=='casa': q.po([(-30,0),(-32,-44),(32,-44),(30,0)],'6a5488'); q.po([(-42,-42),(-10,-80),(6,-70),(14,-84),(42,-42)],'3c2c58'); q.po([(-8,0),(-8,-26),(10,-26),(10,0)],'1c1028',ct=3); [q.el(x,-34,5,6,'ffd850',ct=2) for x in (-20,22)]
        elif tipo=='caverna': q.cu([(-42,2),(-38,-44),(-6,-70),(30,-54),(42,2)],'7c8496'); q.cu([(-18,2),(-18,-26),(2,-40),(20,-24),(20,2)],'16121e',ct=3)
        elif tipo=='ar': [q.el(x,y,r,r*.85,'f4faff') for x,y,r in ((-24,-20,18),(24,-20,18),(0,-32,24))]; [q.el(x,y,r,r*.85,'ffffff',ct=0) for x,y,r in ((-22,-20,15),(22,-20,15),(0,-31,21))]
        elif tipo in('bonus','secreta'): estrela=[(math.cos(-PI/2+k*PI/5)*(38 if k%2==0 else 17),-38+S_(-PI/2+k*PI/5)*(38 if k%2==0 else 17)) for k in range(10)]; q.po(estrela,'ffd030' if tipo=='bonus' else 'c070ff')
        else: q.el(0,-14,30,15,'9a5a2a'); q.el(0,-20,30,15,'ffc83a')
    return f
ITENS.update(gelo_esp=(bloco_gelo,1,104,104),mato=(mato,1,110,110),porta_el=(porta_el,1,104,108),terminal=(terminal,1,100,110),rachada=(rachada,1,104,104),terra=(terra,1,104,104),fresta=(fresta,1,104,104),fragil=(fragil,1,104,104),portao=(portao,1,110,110),pressao=(pressao,1,104,50),pedestal=(pedestal,1,90,60),floco=(floco,1,90,90),bandana=(bandana,1,100,80),frasco_mini=(frasco_mini,1,80,70),halter=(halter,1,110,80),bolha=(bolha,1,60,60),**{'mapa_'+t:(icone(t),1,110,110) for t in('fase','castelo','forte','casa','caverna','ar','bonus','secreta')})
if __name__=='__main__':
    import cv2
    T=[quadro(f,.25*(i%4),i%3==2) for i,f in enumerate(INIM.values())]+[morto(slime)]
    v=np.full((126*3+260+110,140*9,3),(235,205,140),np.uint8)
    def cola(im,x,y): h,w_=im.shape[:2]; a=im[...,3:]/255.; v[y:y+h,x:x+w_]=v[y:y+h,x:x+w_]*(1-a)+im[...,:3]*a
    for i,t in enumerate(T): cola(t,(i%9)*140,(i//9)*126)
    x=0
    for i,(f,W,H) in enumerate(CHEF.values()): cola(quadro(f,.2,i%2,W,H),x,378); x+=W
    x=0
    for f,n,W,H in list(ITENS.values())[:-1]: cola(quadro(f,.1,0,W,H),x,638); x+=min(W,104)+(96 if W>150 else 0)
    cv2.imwrite('v3.png',v)

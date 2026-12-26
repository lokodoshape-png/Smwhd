"""Blocos planos feitos com a pedra e a cobertura de cada mundo: estrela, poder, usado, tijolo e pedra."""
import cv2,numpy as np,cairocffi as C,math
from cabelo import surf,arr
def faz(F,S,N=150):
    pd=F[20:20+96,20:20+96]; pd=cv2.resize(pd,(N,N),interpolation=cv2.INTER_CUBIC); md=F.reshape(-1,3).mean(0)[::-1]/255; tp=S[8:26,:,:3].reshape(-1,3).mean(0)[::-1]/255
    cl=lambda c,k:tuple(min(1,max(0,v*k)) for v in c); mix=lambda a,b,t:tuple(x*(1-t)+y*t for x,y in zip(a,b)); o=[]
    def rr(c,x,y,w,h,r): c.new_path(); [c.arc(cx,cy,r,a,a+math.pi/2) for cx,cy,a in ((x+w-r,y+r,-math.pi/2),(x+w-r,y+h-r,0),(x+r,y+h-r,math.pi/2),(x+r,y+r,math.pi))]; c.close_path()
    def estrela(c,cx,cy,R): c.new_path(); [c.line_to(cx+math.cos(-math.pi/2+k*math.pi/5)*(R if k%2==0 else R*.48),cy+math.sin(-math.pi/2+k*math.pi/5)*(R if k%2==0 else R*.48)) for k in range(10)]; c.close_path()
    for t in ('estrela','poder','usado','tijolo','pedra'):
        s=C.ImageSurface(C.FORMAT_ARGB32,N,N); c=C.Context(s); c.set_line_join(C.LINE_JOIN_ROUND)
        rr(c,3,3,N-6,N-6,13); c.save(); c.clip_preserve()
        if t in('estrela','poder','usado'):
            im=np.dstack([pd,np.full((N,N),255,np.uint8)]); c.set_source_surface(surf(im)); c.paint(); c.set_source_rgba(*cl(md,.55 if t!='usado' else .5),.35); c.paint()
            # moldura talhada
            g=C.LinearGradient(0,0,0,N); q=mix(md,(1,.93,.8),.45) if t!='usado' else mix(md,(.5,.5,.5),.4); g.add_color_stop_rgb(0,*cl(q,1.12)); g.add_color_stop_rgb(1,*cl(q,.62)); rr(c,3,3,N-6,N-6,13); rr(c,23,23,N-46,N-46,8); c.set_fill_rule(C.FILL_RULE_EVEN_ODD); c.set_source(g); c.fill(); c.set_fill_rule(C.FILL_RULE_WINDING)
            rr(c,23,23,N-46,N-46,8); c.set_source_rgba(.07,.04,.08,.9); c.set_line_width(4.5); c.stroke(); c.move_to(9,N-12); c.line_to(9,10); c.line_to(N-12,10); c.set_source_rgba(1,1,1,.38); c.set_line_width(4); c.stroke()
            for x in (13.5,N-13.5):
                for y in (13.5,N-13.5): c.arc(x,y,5,0,7); c.set_source_rgba(.07,.04,.08,.75); c.fill(); c.arc(x-1,y-1.4,2.6,0,7); c.set_source_rgba(1,1,1,.5); c.fill()
            if t!='usado':
                if t=='poder': g=C.RadialGradient(N/2,N/2,4,N/2,N/2,52); g.add_color_stop_rgba(0,1,.95,.6,.85); g.add_color_stop_rgba(1,1,.8,.3,0); c.set_source(g); c.arc(N/2,N/2,52,0,7); c.fill()
                estrela(c,N/2,N/2+4,40); c.set_source_rgb(.09,.05,.08); c.set_line_width(10); c.stroke_preserve(); g=C.LinearGradient(0,N*.25,0,N*.78); a,b=((1,.93,.50),(.95,.60,.14)) if t=='estrela' else ((1,1,.86),(1,.74,.22)); g.add_color_stop_rgb(0,*a); g.add_color_stop_rgb(1,*b); c.set_source(g); c.fill(); estrela(c,N/2-2,N/2,22); c.set_source_rgba(1,1,1,.32); c.fill()
        elif t=='tijolo':
            c.set_source_rgb(.09,.06,.07); c.paint(); q=mix(md,(.80,.52,.34),.35); L=3; h=N/L
            for l in range(L):
                xs=(-N/4,N/4,3*N/4) if l%2 else (0,N/2)
                for k,x in enumerate(xs): rr(c,x+2,l*h+2,N/2-4,h-4,7); f=1+((l*3+k*5)%4-1.5)*.07; g=C.LinearGradient(0,l*h,0,l*h+h); g.add_color_stop_rgb(0,*cl(q,1.28*f)); g.add_color_stop_rgb(1,*cl(q,.74*f)); c.set_source(g); c.fill_preserve(); c.set_source_rgb(.08,.05,.07); c.set_line_width(4); c.stroke(); c.move_to(x+10,l*h+9); c.line_to(x+N/2-14,l*h+9); c.set_source_rgba(1,1,1,.28); c.set_line_width(3.5); c.stroke()
        else:
            q=mix(md,(.56,.58,.66),.72); g=C.LinearGradient(0,0,N,N); g.add_color_stop_rgb(0,*cl(q,1.3)); g.add_color_stop_rgb(1,*cl(q,.72)); c.set_source(g); c.paint()
            for p in (((0,46),(52,58),(66,0)),((52,58),(62,104),(28,N)),((62,104),(112,92),(N,112)),((112,92),(104,44),(N,30))): c.new_path(); [c.line_to(*v) for v in p]; c.set_source_rgba(.08,.05,.09,.75); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgba(1,1,1,.16); c.set_line_width(2); c.stroke()
            c.move_to(9,N-12); c.line_to(9,10); c.line_to(N-12,10); c.set_source_rgba(1,1,1,.35); c.set_line_width(4); c.stroke()
        c.restore(); rr(c,3,3,N-6,N-6,13); c.set_source_rgb(.07,.04,.08); c.set_line_width(6); c.stroke(); o.append(arr(s))
    return o
if __name__=='__main__':
    import cenario; F,S=cenario.terrenos(); cv2.imwrite('v19.png',np.vstack([np.hstack([(lambda b:(b[...,:3]*(b[...,3:]/255.)+np.array([240,200,130])*(1-b[...,3:]/255.)).astype(np.uint8))(b) for b in faz(F[n],S[n])]) for n in('colinas','deserto','gelo','cristal')]))

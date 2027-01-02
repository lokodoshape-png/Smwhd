"""Nado por direção para todas as formas: para a frente, para cima (braçada de peito em pé) e mergulho para baixo. O Submarino ganha ombro preso ao tronco"""
import sys,json; sys.path.insert(0,'/home/claude/rw/tools')
import nado94 as N
from nado94 import *
h,w=380,380; N.h=h; N.w=w; NK=(190,170); N.NK=NK
F=['ricky','cabeludo','capa','eletrico','gelo','blindado','ninja','mineiro','gigante','rickanjo']
def roda(p,g): t=np.deg2rad(g); return (p[0]*np.cos(t)+p[1]*np.sin(t),-p[0]*np.sin(t)+p[1]*np.cos(t))
def perna(c,i,amp,abre=0.):
    gg=np.clip((gy-(168+Y))/46,0,1); gg=gg*gg; d=np.where(gx<116,1,-1)*(np.sin(i*np.pi/2)*amp-abre)*gg; return cv2.remap(c,gx-d.astype(np.float32),gy,cv2.INTER_NEAREST)
def escuro(im,k=.70): o=im.copy(); o[...,:3]=(o[...,:3]*k).astype(np.uint8); return o
def deita(P,i,g,g2=0):
    """a braçada de peito de sempre, com o corpo inteiro virado em g graus"""
    c,pc,hd,ph,a,(pa,a0)=P; o=np.zeros((h,w,4),np.uint8); dy=-[0,0,1,3,4,3,1,0][i]; at=lambda x,y:(lambda q:(NK[0]+q[0],NK[1]+q[1]))(roda((x,y+dy),g))
    sobre(o,aff(escuro(a[:,::-1]),(W-1-pa[0],pa[1]),180-a0-BR[i]+10+g,at(8+4*g2,9))); sobre(o,aff(perna(c,i,9),pc,TH[i]+g,at(-2,8))); sobre(o,aff(hd,ph,[-4,-4,-3,0,3,4,2,-2][i]+g*.72,at(8,4))); sobre(o,aff(a,pa,a0-BR[i]+g,at(-12+2*g2,18+2*g2))); return o
# para cima: os braços saem do alto, abrem para os lados e empurram a água para baixo; as pernas fecham na hora do empurrão
SO=[0,.02,.12,.42,.78,1.,.72,.30]
def alto(f,P,i): # braços esticados lá no alto: a pose de se pendurar, inteira
    b=tela(f+'_borda'); o=np.zeros((h,w,4),np.uint8); sobre(o,aff(perna(b,i,5),P[1],[0,2,3][i],(NK[0]-2,NK[1]+8+[0,-1,1][i]))); return o
def sobe(P,i,g2=0):
    c,pc,hd,ph,a,(pa,a0)=P; u=SO[i]; o=np.zeros((h,w,4),np.uint8); n=(NK[0],NK[1]+[0,1,2,1,-3,-5,-3,-1][i])
    sobre(o,aff(escuro(a[:,::-1],.78),(W-1-pa[0],pa[1]),180-a0+82-150*u,(n[0]+17+5*g2,n[1]+15))); sobre(o,aff(perna(c,i,5,8*np.sin(np.pi*min(1,u*1.3))),pc,3*np.sin(i*np.pi/4),(n[0]-2,n[1]+8))); sobre(o,aff(a,pa,a0+92+146*u,(n[0]-20-4*g2,n[1]+17))); sobre(o,aff(hd,ph,9-7*u,(n[0]+1,n[1]+2))); return o
def corta(q,cx=None):
    ys,xs=np.where(q[...,3]>0); return int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1
def tudo():
    Q={}
    for f in F:
        P=pecas(f); g2=f=='gigante'
        if f=='ricky': Q['ricky_nada']=[deita(P,i,0) for i in range(8)]
        Q[f+'_sobe_n']=[alto(f,P,i) for i in range(3)]+[sobe(P,i,g2) for i in range(3,8)]; Q[f+'_desce_n']=[deita(P,i,-68,g2) for i in range(8)]
    return Q
def folha(Q,nome,extra={}):
    M=json.load(open(J+'sprites.json')); S=np.zeros((4000,2000,4),np.uint8); x=y=2; hl=0
    for k,L in Q.items():
        qs=[]
        for q in L:
            x0,x1,y0,y1=corta(q)
            if x+x1-x0+2>2000: x=2; y+=hl+3; hl=0
            S[y:y+y1-y0,x:x+x1-x0]=q[y0:y1,x0:x1]
            # as poses em pé e de mergulho giram em torno do meio do corpo
            ox,oy=(NK[0]-24-x0,NK[1]+82-y0) if k.endswith('_nada') else ((x1-x0)/2+(4 if 'desce' in k else 0),(y1-y0)/2+42)
            qs.append([x,y,x1-x0,y1-y0,float(ox),float(oy)]); x+=x1-x0+3; hl=max(hl,y1-y0)
        M[k]=dict(folha=nome,q=qs,k=.5292,**extra.get(k,{}))
    cv2.imwrite(J+nome+'.png',S[:y+hl+2]); json.dump(M,open(J+'sprites.json','w'),ensure_ascii=False); print(nome,y+hl)
if __name__=='__main__': folha(tudo(),'nado13')

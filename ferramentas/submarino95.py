"""Nado do Submarino: capacete, tronco, cilindro, pernas e braços como peças; 'nada' (braçada de peito), 'rapido' (torpedo) e 'jato' (tiro)"""
import sys,json; sys.path.insert(0,'/home/claude/rw/tools')
from nado94 import *
B=(16,20,34)
def so(im,P): o=im.copy(); o[~pol(P)]=0; return o
def bloco(im,f): # desenha na grade de 2 px, como o resto
    s=np.zeros((H//2,W//2,4),np.uint8); f(s); s=cv2.resize(s,(W,H),interpolation=0); m=s[...,3]>0; im[m]=s[m]
P0=tela('submarino_pula'); y=lambda v:v+Y
cab=so(P0,[(72,28),(150,28),(166,56),(172,72),(172,97),(160,110),(152,120),(151,138),(102,141),(97,122),(84,114),(58,118),(56,90),(68,72)])
nn,ll,ss,_=cv2.connectedComponentsWithStats((cab[...,3]>127).astype(np.uint8)); cab[ll!=1+int(np.argmax(ss[1:,4]))]=0
tr=so(P0,[(100,126),(152,126),(152,158),(144,166),(130,170),(98,174),(88,166),(88,152),(100,146)])
def tq(s,g): # cilindro propulsor: tampa redonda, cintas, aletas e bocal com hélice (g = giro)
    c=lambda x:y(x)//2; R=lambda x0,a,x1,b,k: cv2.rectangle(s,(x0,c(a)),(x1,c(b)),k+(255,),-1)
    cv2.fillPoly(s,[np.int32([(26,c(182)),(33,c(158)),(33,c(180))])],B+(255,)); cv2.fillPoly(s,[np.int32([(28,c(178)),(32,c(164)),(32,c(178))])],(60,90,225,255))
    cv2.circle(s,(41,c(124)),8,B+(255,),-1); cv2.circle(s,(41,c(124)),7,(40,170,245,255),-1)
    R(33,124,49,174,B); R(34,124,48,172,(30,150,235)); R(36,126,39,172,(80,220,255)); R(46,124,48,172,(15,95,170))
    for v in (132,156): R(33,v,49,v+6,(95,70,45)); R(36,v,39,v+2,(190,160,120))
    R(35,174,47,178,(70,55,40)); R(32,178,50,188,B); R(33,180,49,186,(150,130,105)); R(35,180,38,186,(215,200,180))
    R(33+g*4,180,35+g*4,186,(70,55,40))
TAN=[np.zeros_like(P0) for _ in range(4)]
for g,t in enumerate(TAN): bloco(t,lambda s:tq(s,g))
BO=(82.,float(y(190)))
per=so(P0,[(84,164),(122,164),(122,176),(114,190),(104,206),(98,224),(72,224),(74,192),(84,176)])
bra=so(P0,[(153,106),(170,100),(172,74),(178,60),(208,60),(208,92),(192,106),(182,120),(162,134),(150,134),(150,118)])
omb=np.zeros_like(P0)
bloco(omb,lambda s:(cv2.circle(s,(77,y(125)//2),8,B+(255,),-1),cv2.circle(s,(77,y(125)//2),7,(25,115,235,255),-1),cv2.circle(s,(76,y(123)//2),4,(45,140,250,255),-1)))
m=bra[...,3]>127; omb[m]=bra[m]; bra=omb; PB=(154.,float(y(125))); A0=-53
def esc(im,k): o=im.copy(); o[...,:3]=(o[...,:3]*k).astype(np.uint8); return o
BI=[]
def monta(br,brl,p1,p2,th,hb,dy,cx=0,g=0):
    c=np.zeros((H,W,4),np.uint8)
    def r(im,piv,ang,dx=0): M=cv2.getRotationMatrix2D(piv,ang,1.); M[0,2]+=dx; q=cv2.warpAffine(im,M,(W,H),flags=0); k=q[...,3]>127; c[k]=q[k]
    r(esc(per,.72),(104.,float(y(170))),p2,24); r(per,(104.,float(y(170))),p1); k=tr[...,3]>127; c[k]=tr[k]; r(TAN[g%4],(0,0),0)
    o=np.zeros((h,w,4),np.uint8); n=(NK[0]+cx,NK[1]-dy)
    t=np.deg2rad(th); dx,dy_=BO[0]-126,BO[1]-y(136.); BI.append((n[0]-2+np.cos(t)*dx+np.sin(t)*dy_,n[1]+8-np.sin(t)*dx+np.cos(t)*dy_,-th))
    sobre(o,aff(esc(bra,.70),PB,A0-brl,(n[0]+14,n[1]+16)))
    sobre(o,aff(c,(126.,y(136.)),th,(n[0]-2,n[1]+8))); sobre(o,aff(cab,(126.,y(130.)),hb,(n[0]+10,n[1]+6))); sobre(o,aff(bra,PB,A0-br,(n[0]-2,n[1]+20)))
    a=(o[...,3]>127).astype(np.uint8); bd=(a>0)&(cv2.erode(a,np.ones((3,3),np.uint8))==0)&(o[...,:3].max(2)>95); o[bd]=B+(255,); return o
Q={}; C=lambda i,f=0:np.cos(i*np.pi/4+f)
Q['nada']=[monta(-4+3*C(i),24+9*C(i,1),12*C(i)+4,-12*C(i)+4,-82+2*C(i,2),-26,C(i),2,i) for i in range(8)] # um braço na frente, o outro ao lado: o cilindro empurra
Q['rapido']=[monta(-2+2*C(2*i),6+2*C(2*i),7*C(2*i)+6,-7*C(2*i)+2,-88+1.5*C(2*i,1),-32,C(2*i,1)*1.5,6,i) for i in range(8)]
Q['boia']=[monta(50+22*C(i),70-22*C(i),20*C(i,.8)-4,-20*C(i,.8)-4,-34+2*C(i,2),-4+2*C(i),2*C(i,1),0,i) for i in range(8)]
Q['jato']=[monta([-6,2,0,0][i],[44,38,34,40][i],[14,-8,-12,4][i],[-10,10,14,-4][i],-80,[-16,-22,-20,-18][i],0,[0,-8,-5,-2][i],i) for i in range(4)]
if __name__=='__main__':
    M=json.load(open(J+'sprites.json')); S=np.zeros((1200,2000,4),np.uint8); x=yy=2; hl=0; b=0
    for nome,L in Q.items():
        qs=[]
        for q in L:
            ys,xs=np.where(q[...,3]>0); x0,x1,y0,y1=int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1
            if x+x1-x0+2>2000: x=2; yy+=hl+3; hl=0
            S[yy:yy+y1-y0,x:x+x1-x0]=q[y0:y1,x0:x1]; qs.append([x,yy,x1-x0,y1-y0,float(NK[0]-24-x0),float(NK[1]+82-y0)]); x+=x1-x0+3; hl=max(hl,y1-y0)
        M['submarino_'+nome]=dict(folha='nadosub',q=qs,k=.5292,bico=[[round(float(u-(NK[0]-24)),1),round(float(v-(NK[1]+82)),1),round(float(a),1)] for u,v,a in BI[b:b+len(L)]]); b+=len(L)
    cv2.imwrite(J+'nadosub.png',S[:yy+hl+2]); json.dump(M,open(J+'sprites.json','w'),ensure_ascii=False)
    bg=lambda o:(o[...,:3]*(o[...,3:]/255.)+np.array([170,130,90])*(1-o[...,3:]/255.)).astype(np.uint8)[20:250]
    V=[bg(q) for q in Q['nada']+Q['rapido']+Q['boia']+Q['jato']]; cv2.imwrite('/tmp/s2.png',cv2.resize(np.vstack([np.hstack([V[i][:,60:] for i in r]) for r in ((0,2,4),(8,10,25),(16,18,20))]),None,fx=2,fy=2,interpolation=0))

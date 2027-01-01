import sys; sys.path.insert(0,'/home/claude/rw/boneco'); from gente import *
import rage as r
F=Folha('/home/claude/rw/tools/hf13/chefe-ragegamer-1.png'); ALT=207
def corda(s,T,lado,n,cot,g,f):
    """cabo preso nas duas pontas do controle: a barriga cai pelo peso e chega atrasada"""
    if lado!='perto' or n!='ante': return
    p0,p1=s.J['ante']; a=g-math.atan2(p1[1]-p0[1],p1[0]-p0[0]); c,q=math.cos(a),math.sin(a); R=lambda x,y:(cot[0]+c*(x-p0[0])-q*(y-p0[1]),cot[1]+q*(x-p0[0])+c*(y-p0[1]))
    A_,B_=R(37,202),R(62,231); nx,ny=R(20,246); mx,my=(A_[0]+B_[0])/2,(A_[1]+B_[1])/2; qx,qy=mx+(nx-mx)*.75-4*math.sin(W2*f-1.2),my+(ny-my)*.45+30
    t=np.linspace(0,1,26)[:,None]; C=(1-t)**3*np.array([A_])+3*(1-t)**2*t*np.array([[qx+(A_[0]-mx)*.9,qy]])+3*(1-t)*t**2*np.array([[qx+(B_[0]-mx)*.9,qy+4]])+t**3*np.array([B_]); C=np.int32(C*Z*16)
    for l,cor in ((7.4,(24,14,18)),(4.4,(196,122,98)),(1.9,(255,226,196))):
        m=np.zeros(T.shape[:2],np.uint8); cv2.polylines(m,[C],False,255,int(round(l*Z)),cv2.LINE_AA,4); k=(m/255.)[...,None]; T[:]=T*(1-k)+np.array([*cor,255.],np.float32)*k
B=Gente('ragegamer',W=400,GX=150,hh=79,om1=(-10,-66),om2=(32,-64),pes=(7,-82),cabs=[],ab=27,q=((8,2),(2,4)),pet=(-4,-17),perto=('braco','ante','soco'),longe=('braco2','ante2','ante2'),tl=.80,tp=.76,ponta=(22,18),antes_braco=corda,ttraco=0,miolo=None,base=dict(a1=(-12,30),a2=(8,38)))
for n in ('tronco','braco','ante','coxa','canela','pe'):
    im,o,a,b=r.P[n]; im=im.copy()
    if n=='tronco':
        _,l,st,_x=cv2.connectedComponentsWithStats((im[...,3]>0).astype(np.uint8)); im[l!=1+int(st[1:,4].argmax()),3]=0
    B.P[n]=(im,o); B.J[n]=(a,b)
B.J['tronco']=((650,524),None); p=B.poe
p('braco2',F,[(133,447),(144,453),(152,463),(153,477),(151,491),(146,499),(138,508),(130,498),(138,484),(140,470)],(142,462),(142,497))
p('ante2',F,[(139,497),(147,490),(154,483),(166,485),(177,494),(185,508),(183,527),(170,539),(156,535),(147,524),(137,510)],(145,497),(168,520))
p('soco',F,[(1018,472),(1044,474),(1052,463),(1104,459),(1129,461),(1142,480),(1141,500),(1122,521),(1094,515),(1060,519),(1050,511),(1024,509),(1016,492)],(1022,490),(1090,490),azul=(0,0,0,0))
p('punho',F,[(778,797),(771,776),(770,750),(777,734),(792,729),(806,723),(821,732),(823,745),(812,752),(812,766),(802,771),(797,791)],(790,785),(796,746))
p('punho2',F,[(881,738),(882,722),(894,713),(914,717),(922,731),(933,746),(935,772),(922,787),(904,784),(894,768),(893,748)],(908,778),(902,738))
p('estrela',F,[(834,778),(890,774),(897,800),(894,832),(876,844),(832,832)],(876,810),so=lambda r,g,b:((r>215)&(r-b>60)&(g>70))|(np.minimum(np.minimum(r,g),b)>190))
def acoes():
    b=B.R0; Q=B.quadro; s=sn; A=comuns(B,ab=27,S=46,Sc=62,al=20,cp=4,bp=((-12,30),(8,38)),incc=.20,inca=.03,a_sent=((-10,74),(22,66)),sent=dict(hh=56,n=(36,0,0),d=(50,0,0)))
    arma=dict(b,hh=70,inc=-.16,a1=(-66,82),a2=(54,60),n=(-34,0,0),d=(30,0,0)); so=dict(b,hh=68,inc=.34,a1=(64,26),a2=(-30,40),n=(-48,0,.35),d=(40,0,0),x=10.)
    L=[(b,0),(T_(b,arma,.55),0),(arma,0),(dict(arma,inc=-.22,a1=(-72,90)),0),(T_(arma,so,.55),1),(so,1),(dict(so,inc=.38,x=14.),1),(dict(so,inc=.35,x=13.),1),(dict(so,inc=.34),1),(T_(so,b,.35),1),(T_(so,b,.7),0),(T_(so,b,.93),0)]
    A['ataca']=[Q(**dict(q,p1=o,cf=i/6)) for i,(q,o) in enumerate(L)]
    re=dict(b,hh=66,inc=.26,a1=(14,70),a2=(34,86)); ex=dict(b,hh=80,inc=-.10,a1=(-112,-52),a2=(112,60),n=(-34,0,0),d=(36,0,0)); E=lambda t:('estrela',(20,-50),.25*t,t)
    A['especial']=[Q(**dict(T_(b,re,t),cf=t)) for t in (0,.6,1)]+[Q(**dict(re,inc=.28,hh=65,frente=E(.35)))]
    B.c['perto']=('braco','ante','punho'); B.c['longe']=('braco2','ante2','punho2')
    A['especial']+=[Q(**dict(T_(re,ex,t),p1=1,p2=1,cf=t,frente=E(t))) for t in (.5,1)]+[Q(**dict(ex,p1=1,p2=1,hh=80+1.5*s(i/6),inc=-.10+.02*(-1)**i,a1=(-112+5*s(i/6),-52),a2=(112+5*s(i/6,.3),60),cf=i/6,frente=E(1+.10*s(i/3)))) for i in range(6)]
    B.c['perto']=('braco','ante','soco'); B.c['longe']=('braco2','ante2','ante2'); return A
if __name__=='__main__':
    A=acoes(); print(prancha(A,'/tmp/pr_ragegamer.png',B.W,B.H,clareia=True)); amostra(A,'/tmp/am_ragegamer.png',[('parado',0),('anda',0),('anda',5),('corre',3),('senta',0),('ataca',3),('ataca',6),('especial',7)],clareia=True,W=400)

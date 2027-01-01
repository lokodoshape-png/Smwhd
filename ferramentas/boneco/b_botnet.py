import sys; sys.path.insert(0,'/home/claude/rw/boneco'); from gente import *
F=Folha('/home/claude/rw/tools/hf13/chefe-botnet-1.png'); ALT=196; B=Boneco(400,300,180,270); p=B.poe; CO=(12,10,14)
p('corpo',F,[(43,166),(52,149),(62,139),(78,131),(90,127),(100,140),(102,129),(110,125),(142,129),(147,142),(150,146),(156,141),(161,156),(174,160),(178,166),(173,200),(169,217),(160,221),(156,222),(154,232),(142,249),(132,257),(118,263),(106,269),(96,263),(90,253),(76,253),(66,243),(72,236),(66,224),(66,212),(56,212),(50,201),(41,200),(39,188),(43,186)],(110,240),apaga=[([(64,206),(78,207),(104,234),(96,250),(84,238),(66,226)],(46,32,36))])
p('ant1',F,[(83,98),(85,91),(95,91),(99,100),(97,106),(101,120),(103,140),(105,150),(96,149),(93,130),(89,106)],(101,148)); p('ant2',F,[(143,149),(145,134),(151,118),(157,106),(159,97),(168,95),(176,101),(173,110),(164,111),(157,128),(152,147)],(147,148))
p('fe1',F,[(65,212),(74,207),(84,215),(101,231),(99,247),(84,237),(69,225)],(96,239),(70,213)); p('fe2',F,[(138,236),(150,221),(164,215),(169,224),(151,245),(137,249)],(142,243),(163,220)); p('fe3',F,[(1009,502),(1020,499),(1053,527),(1053,541),(1040,537),(1014,517)],(1046,533),(1017,508)); p('fe4',F,[(1094,512),(1108,500),(1118,498),(1120,508),(1104,518),(1096,520)],(1098,517),(1115,503))
p('ga1',F,[(27,212),(36,203),(45,208),(41,222),(31,242),(27,262),(21,281),(14,285),(9,268),(11,244),(17,230)],(38,210),(17,283)); p('ga2',F,[(59,214),(66,205),(73,210),(71,226),(63,246),(63,262),(59,285),(52,281),(45,258),(45,242),(53,226)],(66,212),(57,283))
p('ga3',F,[(155,220),(162,213),(169,222),(175,240),(177,262),(173,285),(166,283),(157,256),(153,238)],(161,219),(170,283)); p('ga4',F,[(169,210),(178,207),(187,220),(195,238),(195,256),(189,278),(181,271),(179,250),(173,230)],(176,213),(186,276))
QI=np.float32([(112,161),(167,166),(163,212),(110,210)]); QB=np.float32([(1046,453),(1089,451),(1094,496),(1049,498)])
def face(modo,br=0.):
    """troca só a imagem da tela: grito do próprio desenho, ou a luz carregando"""
    I,o=B.P['corpo']; J=I.copy(); h,w=I.shape[:2]; d=QI-np.float32(o); m=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(m,np.int32(d),255)
    if modo==1: T=cv2.getPerspectiveTransform(QB,d); W_f=cv2.warpPerspective(F.a.astype(np.uint8),T,(w,h)); J[...,:3][m>0]=W_f[m>0]
    if br>0:
        cx,cy=d.mean(0); yy,xx=np.mgrid[:h,:w]; r=np.hypot((xx-cx)/1.1,yy-cy); R_=4+24*br; t=np.clip((R_-r)/7,0,1)[...,None]; t2=np.clip((R_+9-r)/12,0,1)[...,None]; c=J[...,:3].astype(float)*.55; c=c*(1-t2)+np.array([255,70,20])*t2; c=c*(1-t)+np.array([255,246,214])*t; J[...,:3][m>0]=np.clip(c,0,255).astype(np.uint8)[m>0]
    return J
PES=[(-88,-14,-1,'fe1','ga1',.72,0.),(-46,-14,-1,'fe3','ga2',1.,.5),(58,30,1,'fe2','ga3',1.,0.),(84,36,1,'fe4','ga4',.72,.5)] # pé, junta, lado, peças, tom, fase
B0=dict(x=0.,hh=42.,inc=0.,a=0.,modo=0,br=0.,pes=None,cf=0.)
def quadro(**k):
    P=dict(B0); P.update(k); M=B.tela(); bx,by=B.GX+P['x'],B.GY-P['hh']; inc=P['inc']; c,q=math.cos(inc),math.sin(inc); R=lambda dx,dy:(bx+c*dx-q*dy,by+q*dx+c*dy); G=lambda f,t=2.4:B.grupo(M,f,t,CO)
    def pata(i):
        fx,jx,ld,nf,ng,tom,_=PES[i]; d=(P['pes'] or [(0,0)]*4)[i]; L1,L2=B.comp(nf),B.comp(ng); J=R(jx,-2); al=(B.GX+fx+d[0],B.GY+d[1]); dx,dy=al[0]-J[0],al[1]-J[1]; D=max(min(math.hypot(dx,dy),L1+L2-1),abs(L2-L1)+2); b=math.atan2(dy,dx); w=math.acos(np.clip((L1*L1+D*D-L2*L2)/(2*L1*D),-1,1)); kn=(J[0]+L1*math.cos(b-w*ld),J[1]+L1*math.sin(b-w*ld)); al=(J[0]+D*math.cos(b),J[1]+D*math.sin(b))
        def f(T): B.osso(T,nf,J,kn,tom); B.osso(T,ng,kn,al,tom)
        G(f)
    pata(0); pata(3)
    for n,o,s_ in (('ant1',(-9,-92),1),('ant2',(37,-92),-1)): G(lambda T:B.mole(T,n,R(*o),inc+P['a']*s_,P['cf']*2,2.5),1.6)
    G(lambda T:B.gira(T,'corpo',(bx,by),inc,im=face(P['modo'],P['br'])),0); pata(1); pata(2); M[(B.GY+5)*Z:]=0; B.tapa(M,60); return M
def acoes():
    b=dict(B0); Q=quadro; s=sn; A={}; Ps=lambda f,S,al,du:[passo(f+PES[i][6],S,al,du)[:2] for i in range(4)]
    A['parado']=[Q(hh=42+2.2*s(i/10),inc=.015*s(i/10,-.2),a=.07*s(i/10,-.3),cf=i/10) for i in range(10)]
    A['anda']=[Q(hh=43+2.5*math.cos(2*W2*(i/12)),inc=.03*s(i/12),a=.10*s(i/6),pes=Ps(i/12,24,16,.56),cf=i/12) for i in range(12)]
    A['corre']=[Q(hh=45+4*math.cos(2*W2*(i/10)),inc=.10+.04*s(i/10),a=-.22+.10*s(i/5),pes=Ps(i/10,36,26,.44),cf=i/10,modo=1) for i in range(10)]
    A['senta']=[Q(hh=24+1.2*s(i/8),inc=-.03,a=.10*s(i/8,-.2),pes=[(6,0),(8,0),(-4,0),(-6,0)],cf=i/8) for i in range(8)]
    bx=dict(b,hh=26.,inc=.08,a=-.2); A['levanta']=[Q(**dict(T_(bx,b,ss(t/5)),cf=t/6)) for t in range(6)]
    def bp(a,c): return [(0,0),(0,0),a,c]
    O=(0.,0.); ar=((-4.,-58.),(-10.,-66.)); es=((62.,-34.),(58.,-44.)); ch=((48.,0.),(36.,0.)); mx=lambda a,c,t:tuple(tuple(mix(u,v,t) for u,v in zip(p_,q_)) for p_,q_ in zip(a,c))
    L=[((O,O),42,0,0,0),(mx((O,O),ar,.5),36,-.06,0,0),(ar,34,-.13,0,0),(mx((O,O),ar,1.12),33,-.16,0,1),(mx(ar,es,.6),40,.02,6,1),(es,42,.12,14,1),(mx(es,ch,.6),36,.16,16,1),(ch,32,.17,16,1),(ch,34,.15,14,1),(mx(ch,(O,O),.4),37,.10,9,0),(mx(ch,(O,O),.75),40,.04,4,0),((O,O),42,.01,0,0)]
    A['ataca']=[Q(hh=h,inc=n,x=x,modo=m,pes=bp(*q),a=-n*1.2,cf=i/6) for i,(q,h,n,x,m) in enumerate(L)]
    A['especial']=[Q(hh=42-16*t,inc=.05*t,a=-.3*t,br=.02+.25*t,cf=t) for t in (.1,.5,.9,1.)]+[Q(hh=40,inc=-.03,br=.55,a=.1,cf=.2),Q(hh=48,inc=-.07,br=.85,a=.25,cf=.4)]+[Q(hh=48+1.5*(-1)**i,inc=-.06+.012*(-1)**i,br=.92+.08*s(i/3),a=.25+.10*s(i/3),cf=i/6) for i in range(6)]
    pl=lambda y,x:[(-x,y),(-x*.6,y),(x*.6,y),(x,y)]
    A['salta']=[Q(hh=26,a=-.2,cf=0.),Q(hh=60,pes=pl(-8,-8),a=.2,cf=.2),Q(hh=70,pes=pl(-24,-18),cf=.4),Q(hh=66,pes=pl(-14,6),a=-.2,cf=.6),Q(hh=25,pes=pl(0,10),a=.25,cf=.8)]
    A['dano']=[Q(x=-8,hh=38,inc=-.20,a=.3,modo=1,cf=0.),Q(x=-12,hh=36,inc=-.25,a=.4,modo=1,cf=.3),Q(x=-5,hh=40,inc=-.10,a=.15,modo=1,cf=.6)]
    A['tonto']=[Q(hh=34+3*s(i/8,.2),inc=.09*s(i/8),x=5*s(i/8,.1),a=.25*s(i/8,.3),cf=i/8) for i in range(8)]
    return A
if __name__=='__main__':
    A=acoes(); print(prancha(A,'/tmp/pr_botnet.png',B.W,B.H)); amostra(A,'/tmp/am_botnet.png',[('parado',0),('anda',2),('corre',4),('senta',3),('ataca',3),('ataca',6),('especial',7),('salta',2)],W=400,H=300)

"""boneco articulado do Rage Gamer: peças recortadas do próprio desenho, pé plantado no chão por cinemática inversa"""
import numpy as np,cv2,math,sys
from PIL import Image,ImageDraw
A=Image.open('/home/claude/rw/tools/hf13/chefe-ragegamer-1.png').convert('RGB'); a=np.array(A).astype(int)
al=~((a[...,2]>150)&(a[...,2]-np.maximum(a[...,0],a[...,1])>70)); al=cv2.erode(al.astype(np.uint8),np.ones((2,2),np.uint8))
azul=np.zeros(al.shape,bool); azul[206:222,57:71]=True; al[azul]=1 # botão azul do controle não é fundo
z=3 # trabalha em 3x
# curva de braço medida em vídeo, da skill /movimento (0 = pé de perto encostando na frente)
AND=dict(braco=[-24,-26,-6,14,32,28,12,-6],ante=[-4,-4,10,44,70,62,32,6])
def curva(v,t):
    n=len(v); x=(t%1)*n; i=int(x); f=x-i; p=[v[(i+k)%n] for k in(-1,0,1,2)]
    return .5*(2*p[1]+(p[2]-p[0])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(3*p[1]-p[0]-3*p[2]+p[3])*f**3)
def peca(poly,lava=None):
    m=Image.new('L',A.size,0); ImageDraw.Draw(m).polygon(poly,fill=255); m=(np.array(m)>0)&(al>0); c=a.copy()
    if lava: lava(c)
    # franja azul vira escura
    fr=(c[...,2]-np.maximum(c[...,0],c[...,1])>12)&m&~azul; c[fr]=c[fr]*0+np.array([22,16,20])
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]; x0,y0,x1,y1=min(xs)-2,min(ys)-2,max(xs)+2,max(ys)+2
    o=np.dstack([c,m*255])[y0:y1,x0:x1].astype(np.uint8); return o,(x0,y0)
FOGO=[(600,378),(692,378),(692,424),(685,420),(677,416),(662,416),(656,421),(656,412),(649,413),(648,424),(651,434),(653,441),(640,439),(622,439),(606,437)]
def branco(c):
    r=c[505:522,618:655]; k=(r.min(2)>110); r[k]=(40,38,36); c[505:522,618:655]=r
P={}
P['tronco']=peca([(612,384),(706,384),(708,440),(697,470),(698,490),(682,508),(678,524),(664,534),(652,541),(634,533),(622,524),(627,506),(614,482),(622,468),(619,443),(616,437)],branco)+((640,458),(650,524))   # ombro, quadril
P['braco']=peca([(36,182),(35,165),(46,152),(56,146),(57,134),(70,122),(94,121),(105,134),(105,150),(99,162),(90,172),(84,186),(66,176),(52,186)])+((86,142),(58,176)) # ombro, cotovelo
P["braco2"]=peca([(38,178),(36,165),(46,152),(56,146),(57,134),(70,122),(94,121),(105,134),(105,150),(99,162),(90,172),(80,177),(70,173),(62,168),(52,171)])+((86,142),(58,176))
P['cabo']=peca([(40,203),(27,212),(26,246),(48,254),(66,242),(64,230),(54,232),(52,240),(44,238),(42,214)])+((50,214),(44,250))
P['ante']=peca([(64,168),(50,170),(38,176),(30,190),(31,203),(42,213),(54,232),(62,234),(78,237),(90,229),(104,222),(105,208),(97,197),(90,192),(88,184),(76,174)])+((58,176),(90,214))
P['ante2']=peca([(700,170),(714,166),(727,174),(742,190),(742,222),(720,229),(706,220),(698,205)])+((711,178),(722,208))
P['coxa']=peca([(648,520),(664,511),(686,512),(708,526),(711,540),(706,551),(690,553),(672,551),(654,546),(646,534)])+((662,530),(697,541))
P['canela']=peca([(672,222),(684,217),(696,219),(703,226),(703,240),(697,262),(690,268),(672,268),(667,246),(666,234)])+((687,224),(680,266))
P['pe']=peca([(668,256),(698,256),(718,264),(719,282),(692,287),(668,286),(665,270)])+((680,264),(716,280))
_o,_g,_1,_2=P['tronco']; _m=Image.new('L',(_o.shape[1],_o.shape[0]),0); ImageDraw.Draw(_m).polygon([(x-_g[0],y-_g[1]) for x,y in FOGO],fill=255); _m=np.array(_m)>0; _r=_o.astype(int); _m&=(_r[...,0]>150)&(_r[...,0]-_r[...,2]>40)|(_r[...,2]>150); _o[_m,3]=0
W,H,GX,GY=300,270,140,250
def rot(M,img,org,piv,pos,ang,esc=1.0,tom=1.0,flip=False):
    """cola a peça com o ponto piv em pos, girada ang graus"""
    im=img.copy(); 
    if tom!=1: im[...,:3]=(im[...,:3]*tom).astype(np.uint8)
    c,s=math.cos(ang)*esc,math.sin(ang)*esc; px,py=piv[0]-org[0],piv[1]-org[1]
    T=np.float32([[c*z,-s*z,(pos[0]-c*px+s*py)*z],[s*z,c*z,(pos[1]-s*px-c*py)*z]])
    pm=im.astype(np.float32); pm[...,:3]*=pm[...,3:]/255
    w=cv2.warpAffine(pm,T,(W*z,H*z),flags=cv2.INTER_LINEAR); k=w[...,3:]/255; M[:]=w+M*(1-k)
def osso(M,n,pos,fim,tom=1.0):
    img,org,p,q=P[n]; a0=math.atan2(q[1]-p[1],q[0]-p[0]); a1=math.atan2(fim[1]-pos[1],fim[0]-pos[0]); rot(M,img,org,p,pos,a1-a0,1.0,tom)
L1=math.hypot(35,11); L2=math.hypot(7,42)
def perna(M,quad,tor,pang,tom):
    dx,dy=tor[0]-quad[0],tor[1]-quad[1]; D=min(math.hypot(dx,dy),L1+L2-.5); D=max(D,12); b=math.atan2(dy,dx); c=math.acos(np.clip((L1*L1+D*D-L2*L2)/(2*L1*D),-1,1)); j=(quad[0]+L1*math.cos(b-c),quad[1]+L1*math.sin(b-c)); t=(quad[0]+D*math.cos(b),quad[1]+D*math.sin(b))
    osso(M,'pe',t,(t[0]+36*math.cos(.42+pang),t[1]+36*math.sin(.42+pang)),tom); osso(M,'canela',j,t,tom); osso(M,'coxa',quad,j,tom)
ss=lambda t:t*t*(3-2*t)
def pe(f,S,alt,duty):
    """f 0..1: apoio anda para trás na velocidade do chão; depois o pé voa para a frente"""
    f%=1
    if f<duty:
        u=f/duty; x=S*(1-2*u); ang=-.26*(1-min(1,u/.16)) if u<.16 else (0 if u<.66 else .62*ss((u-.66)/.34)); y=0
    else:
        u=(f-duty)/(1-duty); x=-S+2*S*ss(u); y=-alt*math.sin(u*math.pi)**.9; ang=.62*(1-ss(min(1,u/.45))) if u<.45 else -.26*ss((u-.45)/.55)
    return x,y,ang
def fogo(M,f,topo,cx):
    """a chama balança: cada linha acima da cabeça desliza um pouco, mais na ponta"""
    o=M.copy(); yb=int(topo*z)
    for y in range(0,yb):
        k=((yb-y)/(46*z)); k=min(1.2,k); d=int(round(z*(k**1.3)*(3.2*math.sin(2*math.pi*(f*2)+y/(z*7.))-2.2)))
        if d: M[y]=np.roll(o[y],d,0)
CAB=None
def rot_cabo(M,cot,g,ga):
    """corda presa nas duas pontas do controle: a barriga cai pelo peso e chega atrasada"""
    p0,p1=P['ante'][2],P['ante'][3]; r=g-math.atan2(p1[1]-p0[1],p1[0]-p0[0]); c,s=math.cos(r),math.sin(r); R=lambda x,y:(cot[0]+c*(x-p0[0])-s*(y-p0[1]),cot[1]+s*(x-p0[0])+c*(y-p0[1]))
    A_,B_=R(37,202),R(62,231); nx,ny=R(20,246); mx,my=(A_[0]+B_[0])/2,(A_[1]+B_[1])/2; qx,qy=mx+(nx-mx)*.75-34*ga,my+(ny-my)*.45+30
    t=np.linspace(0,1,26)[:,None]; C=(1-t)**3*np.array([A_])+3*(1-t)**2*t*np.array([[qx+(A_[0]-mx)*.9,qy]])+3*(1-t)*t**2*np.array([[qx+(B_[0]-mx)*.9,qy+4]])+t**3*np.array([B_]); C=np.int32(C*z*16)
    for l,cor in ((7.4,(24,14,18)),(4.4,(196,122,98)),(1.9,(255,226,196))):
        m=np.zeros(M.shape[:2],np.uint8); cv2.polylines(m,[C],False,255,int(round(l*z)),cv2.LINE_AA,4); k=(m/255.)[...,None]; M[:]=M*(1-k)+np.array([*cor,255.])*k
def quadro(f,S=46,alt=20,duty=.58,anda=True,corre=False):
    if corre: S,alt,duty=62,34,.42
    M=np.zeros((H*z,W*z,4),np.float32); w=2*math.pi
    if anda: bob=3.6*math.cos(2*w*(f-.06)); inc=.045*math.sin(2*w*(f-.02))+(.02 if not corre else .20); gira=3.0*math.cos(w*f)
    else: bob=2.0*math.sin(w*f); inc=.02*math.sin(w*f); gira=0
    hy=GY-79+bob; hx=GX; A1=(hx+gira*.8+2,hy+4); A2=(hx-gira*.8+6,hy+2)
    if anda: n=pe(f,S,alt,duty); d=pe(f+.5,S,alt,duty)
    else: n=(-27,0,0); d=(25,0,0)
    def tz(p): # tornozelo a partir da sola, girando pela ponta ou pelo calcanhar
        x,y,an=p; tx,ty=-4,-17; px,py=(20,0) if an>0 else (-12,0); c,s=math.cos(an),math.sin(an); rx,ry=tx-px,ty-py; return (GX+6+x+px+c*rx-s*ry,GY+y+py+s*rx+c*ry,an)
    tn=tz(n); td=tz(d)
    # tronco
    img,org,om,qd=P['tronco']; c,s=math.cos(inc),math.sin(inc); R=lambda p:(hx+4+c*(p[0]-qd[0])-s*(p[1]-qd[1]),hy+s*(p[0]-qd[0])+c*(p[1]-qd[1]))
    omb=R(om); omb2=R((682,462))
    fb=.72 if not corre else 1.15
    sw=math.cos(w*(f-.03)) if anda else .15+.06*math.sin(w*f); sw2=math.cos(w*(f-.08)) if anda else .1
    def ang(t): # ângulo do braço e dobra do cotovelo, em radianos a partir do eixo x
        if anda: u,d=curva(AND['braco'],t)*fb,curva(AND['ante'],t)*.62*min(1.2,fb*1.3)+24
        else: u,d=-14+3*math.sin(w*t),30+4*math.sin(w*t-.6)
        b=math.radians(90-u+8)+inc*.5; return b,b-math.radians(d)
    L=math.hypot(28,34)
    b,g=ang(f+.5); cot=(omb2[0]+L*math.cos(b),omb2[1]+L*math.sin(b)); osso(M,'ante2',(cot[0],cot[1]-3),(cot[0]+50*math.cos(g),cot[1]+50*math.sin(g)),.78); osso(M,"braco2",omb2,cot,.62)
    perna(M,A2,td,td[2],.74)
    perna(M,A1,tn,tn[2],1.0)
    rot(M,img,org,qd,(hx+4,hy),inc)
    global CAB; CAB=(*R((657,442)),inc)
    # braço da frente
    b,g=ang(f); b+=.18; cot=(omb[0]+L*math.cos(b),omb[1]+L*math.sin(b))
    # cabo: pêndulo que persegue a mão com atraso
    gi=lambda t: ang(t)[1]; ga=gi(f-.10)-gi(f); rot_cabo(M,cot,g,ga if anda else .10*math.sin(w*f-1.2))
    osso(M,'ante',cot,(cot[0]+50*math.cos(g),cot[1]+50*math.sin(g))); osso(M,'braco',omb,cot)
    return M
def reduz(M,esc):
    """de 3x para a altura do jogo, com a borda firme de pixel art"""
    w,h=round(W*esc),round(H*esc); q=cv2.resize(M,(w,h),interpolation=cv2.INTER_AREA); k=q[...,3]/255; c=np.where(k[...,None]>.05,q[...,:3]/np.maximum(k[...,None],.05),0); b=cv2.GaussianBlur(c,(0,0),.8); c=np.clip(c+(c-b)*.55,0,255)
    # caverna escura: o preenchimento cinza sobe um pouco para o corpo não sumir no fundo; o traço preto fica
    lu=c.mean(2); g=1+1.35*np.clip((lu-13)/13,0,1)*np.clip((88-lu)/34,0,1); c=np.clip(c*g[...,None]*np.array([1.04,.97,1.0]),0,255)
    den=cv2.erode((k>.5).astype(np.uint8),np.ones((5,5),np.uint8))>0; esc_=den&(c.mean(2)<40); c[esc_]=c[esc_]*.45+np.array([40,29,34])*.9
    return np.dstack([c,np.where(k>.5,255,0)]).astype(np.uint8)
ESC=143/207
def chamas():
    """as 8 chamas desenhadas da folha original, alinhadas pela cabeça"""
    T=a[410:470,646:704].astype(np.uint8); O=[]
    for cx in (90,268,440,600,790,962,1130,1310):
        x0=int(cx*1536/1400)-75; c=a[62:180,max(0,x0):x0+185].astype(np.uint8); b=None
        for g in range(-16,17,4):
            R=cv2.getRotationMatrix2D((29,30),-g,1); t=cv2.warpAffine(T,R,(58,60),borderValue=(0,0,255)); _,v,_,p=cv2.minMaxLoc(cv2.matchTemplate(c,t,cv2.TM_CCOEFF_NORMED))
            if b is None or v>b[0]: b=(v,p[0],p[1],g)
        v,px,py,g=b; r=math.radians(g); dx,dy=657-646-29,442-410-30; ex,ey=px+29+math.cos(r)*dx-math.sin(r)*dy,py+30+math.sin(r)*dx+math.cos(r)*dy # fone de ouvido = âncora
        q=c.astype(int); m=(q[...,0]>165)&(q[...,0]-q[...,2]>45)&(np.maximum(q[...,1],0)>30); k=al[62:180,max(0,x0):x0+185]>0; yy,xx=np.mgrid[:q.shape[0],:q.shape[1]]
        m&=k&(yy<ey+1)&(xx<ex+36)&(xx>ex-60); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(m)
        s_=np.zeros_like(m); 
        for i in range(1,n):
            if st[i,4]>14 and st[i,1]<ey-8: s_[l==i]=1
        # raiz da chama por trás da cabeça: não sobra vão entre o fogo e a tiara
        cr,sr=math.cos(r),math.sin(r); ux,uy=(xx-ex)*cr+(yy-ey)*sr,-(xx-ex)*sr+(yy-ey)*cr; raiz=(((ux-9)/22)**2+((uy+10)/25.5)**2<1)&(s_==0); c=c.copy(); c[raiz]=np.where((uy[raiz]>-27)[:,None],[255,214,52],[255,164,30]); s_[raiz]=1
        print('chama',round(v,2),g); O.append((np.dstack([c,s_*255]),(ex,ey),r))
    return O
def fogo_quadro(o,tam=(130,120)):
    im,an,r=o; M=np.zeros((tam[1]*z,tam[0]*z,4),np.float32); 
    global W,H; W0,H0=W,H; W,H=tam; rot(M,im,(0,0),an,(80,92),-r,1.10); W,H=W0,H0; return M
def red2(M,w,h):
    global W,H; W0,H0=W,H; W,H=w,h; o=reduz(M,ESC); W,H=W0,H0; return o
def lava(q):
    c=q[...,:3].astype(int); m=(q[...,3]>0)&(c[...,0]>150)&(c[...,0]-c[...,2]>90)&(c[...,1]<175); o=q.copy(); o[...,3]=np.where(m,255,0); return o
def exporta(D,C,G):
    """folha única + cadastro do motor: corpo, e por cima/atrás as camadas vivas com relógio próprio"""
    import json; J='/home/claude/rw/jogo/arte/'; d=json.load(open(J+'sprites.json')); M=d.get('meta',d); K=1.24; itens=[]; X,Y=146*ESC,250*ESC
    def q(n,i,im,ax,ay):
        im=Image.fromarray(im); b=im.getbbox() or (0,0,1,1); itens.append((n,i,im.crop(b),ax-b[0],ay-b[1]))
    NM={'f':'ragegamer_anda','r':'ragegamer_corre','i':'ragegamer_parado'}
    for k,n in NM.items():
        for i,im in enumerate(D[k]): q(n,i,im,X,Y); q(n+'_l',i,lava(im),X,Y)
    for i,g in enumerate(G): q('ragegamer_fogo',i,g,80*ESC,92*ESC)
    for n in set(x[0] for x in itens): M[n]={'folha':'bonecos','k':K,'q':[None]*sum(1 for x in itens if x[0]==n)}
    x=y=1; hl=0; L=1024; F=Image.new('RGBA',(L,2048))
    for n,i,im,ax,ay in sorted(itens,key=lambda t:-t[2].height):
        if x+im.width+1>L: x=1; y+=hl+1; hl=0
        F.paste(im,(x,y)); M[n]['q'][i]=[x,y,im.width,im.height,round(ax,1),round(ay,1)]; x+=im.width+1; hl=max(hl,im.height)
    F=F.crop((0,0,L,y+hl+1)); F.save(J+'bonecos.png')
    for k,n in NM.items():
        M[n]['vivo']=[{'n':'ragegamer_fogo','atras':1,'fps':11,'vento':.0011,'ps':[[round(c[0]-X,1),round(c[1]-Y,1),round(c[2],3)] for c in C[k]]},{'n':n+'_l','pulso':1}]
    M['ragegamer_anda']['ciclo']=round(2*46/.58*ESC*K,1); M['ragegamer_corre']['ciclo']=round(2*62/.42*ESC*K,1); json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':')); print('folha',F.size)
if __name__=='__main__':
    N=12; D={}; C={}
    for nome,n,kw in (('f',N,{}),('r',N,{'corre':True}),('i',8,{'anda':False})):
        D[nome]=[]; C[nome]=[]
        for i in range(n): D[nome].append(reduz(quadro(i/n,**kw),ESC)); C[nome].append((CAB[0]*ESC,CAB[1]*ESC,CAB[2]))
    G=[red2(fogo_quadro(o),130,120) for o in chamas()]
    import pickle; pickle.dump({'D':D,'C':C,'G':G,'ga':(80*ESC,92*ESC)},open('/tmp/rage.pkl','wb'))
    exporta(D,C,G) if len(sys.argv)>1 else None
    h,w=D['f'][0].shape[:2]; V=Image.new('RGB',(w*6,h*3),(90,110,130)); L=D['f']+D['r'][::2]; K=C['f']+C['r'][::2]
    for i,(q,c) in enumerate(zip(L,K)):
        b=Image.new('RGBA',(w,h)); g=Image.fromarray(G[i%8]); b.alpha_composite(g,(max(0,round(c[0]-80*ESC)),max(0,round(c[1]-92*ESC)))); b.alpha_composite(Image.fromarray(q)); V.paste(b,(i%6*w,i//6*h),b)
    V=V.resize((V.width*3//2,V.height*3//2),0); V.save('/tmp/rb.png')

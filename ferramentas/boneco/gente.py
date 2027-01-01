"""corpo de duas pernas (ou vestido) em cima do motor articula. cfg = medidas do personagem."""
from articula import *
W2=2*math.pi
def sn(f,o=0): return math.sin(W2*(f+o))
def T_(a,b,t):
    o={}
    for k in a:
        x,y=a[k],b.get(k,a[k]); o[k]=tuple(mix(p,q,t) for p,q in zip(x,y)) if isinstance(x,tuple) else (mix(x,y,t) if isinstance(x,(int,float)) else x)
    return o
class Gente(Boneco):
    """cfg: om1,om2,pes (ombro de perto, de longe e pescoço, a partir do quadril), hh (altura do quadril em pé), q (quadris), moles=[(peça,deslocamento,força,frente,giro)], ab=[aberta], base"""
    def __init__(s,nome,W=360,H=330,GX=170,GY=300,**c):
        super().__init__(W,H,GX,GY); s.nome=nome; s.c=dict(q=((16,4),(-14,6)),perto=('braco','ante','ante'),longe=('braco2','ante2','ante2'),tl=.80,tp=.78,pernas=True,omb=[],antes=[],ponta=(24,18),pet=(-4,-18),traco=3.0,cor=(14,12,18),miolo=None,corm=(44,40,50)); s.c.update(c)
        s.R0=dict(x=0.,hh=s.c['hh'],inc=0.,cab=0.,boca=0,n=(-s.c.get('ab',24),0,0),d=(s.c.get('ab',24)+4,0,0),a1=(4,10),a2=(10,24),p1=0,p2=0,capa=4,cf=0.,sent=0,ey=1.,troca=None,extra=None,frente=None,saia=0.); s.R0.update(s.c.get('base',{}))
    def quadro(s,**k):
        P=dict(s.R0); P.update(k); C=s.c; M=s.tela(); hx,hy=s.GX+P['x'],s.GY-P['hh']; c,q=math.cos(P['inc']),math.sin(P['inc']); inc=P['inc']; R=lambda dx,dy:(hx+c*dx-q*dy,hy+q*dx+c*dy); G=lambda f,t=None:s.grupo(M,f,C['traco'] if t is None else t,C['cor'])
        dd=sum(abs(u-v) for u,v in zip(P['a1'],P['a2']))
        if dd<14: sg=-1 if P['a2'][1]-P['a1'][1]<-2 else 1; P['a2']=(P['a2'][0]+(14-dd)*.35*(-1 if P['a2'][0]<P['a1'][0] else 1),P['a2'][1]+(14-dd)*.9*sg) # no cruzamento dos braços o de trás abre um pouco, sem pulo
        om1,om2=R(*C['om1']),R(*C['om2']); s.confere_bracos(C['perto'],C['longe'],P['a1'],P['a2'],s.nome)
        def chao(m): # capa encosta no chão e dobra, não atravessa nem fica cortada
            I,o=s.P[m[0]]; L=o[1]+I.shape[0]-4-s.J[m[0]][0][1]; return max(.45,min(1.,(s.GY+1-R(*m[1])[1])/L))
        def moles(fr):
            for i,m in enumerate(C.get('moles',[])):
                if m[3]!=fr: continue
                an=inc*m[4]-P['saia']*(1 if m[0]=='saia' else 0); G(lambda T:s.mole(T,m[0],R(*m[1]),an,P['cf']+i*.23,P['capa']*m[2],1.,1.,chao(m) if m[0][:4] in('capa','caud') else .80 if P['sent'] and fr==0 and (C['pernas'] or m[0].startswith('capa')) else 1.),2.0)
        moles(0)
        def braco(om,A,fist,tom,lado,i):
            nb,na,nf=C[lado]; n=nf if fist else na; L=s.comp(n); LB=s.comp(nb); g0=rad(A[1])
            for _ in range(40): # a mão nunca entra no chão
                b=math.pi/2-rad(A[0]); cot=(om[0]+LB*math.cos(b),om[1]+LB*math.sin(b)); g=b-g0; m=(cot[0]+L*math.cos(g),cot[1]+L*math.sin(g))
                if m[1]+C['ponta'][i]*max(0,math.sin(g))<=s.GY+1: break
                g0+=.05
            def d(T):
                if C.get('antes_braco'): C['antes_braco'](s,T,lado,n,cot,g,P['cf'])
                if C.get('atebaixo'): s.osso(T,nb,om,cot,tom); s.osso(T,n,cot,m,tom)
                else: s.osso(T,n,cot,m,tom); s.osso(T,nb,om,cot,tom)
            G(d); return m,g
        m2,g2=braco(om2,P['a2'],P['p2'],C['tl'],'longe',1)
        if P['extra'] and not P['extra'][0].startswith('+'): e=P['extra']; G(lambda T:s.mole(T,e[0],(m2[0]+e[1][0],m2[1]+e[1][1]) if len(e)<4 else R(*e[1]),inc*.3,P['cf'],e[2],1.0,e[4] if len(e)>4 else 1.,1.),2.0)
        for n,o,t in C['omb']:
            if t<1: s.gira(M,n,R(*o),inc,t)
        if C['miolo']: G(lambda T:cv2.fillPoly(T,[np.int32([(x*Z,y*Z) for x,y in (R(*v) for v in C['miolo'])])],tuple(C['corm'])+(255,),cv2.LINE_AA))
        def perna(i,k_,tom):
            x,y,an=P[k_]; px=18 if an>0 else -8; tx,ty=C['pet']; cc,ss_=math.cos(an),math.sin(an); rx,ry=tx-px,ty; p=(s.GX+x+px+cc*rx-ss_*ry,s.GY+y+ss_*rx+cc*ry); a=C['q'][i]; G(lambda T:s.perna(T,(hx+a[0],hy+a[1]),p,an,tom))
        if C.get('vestido'): # pés por baixo da saia; a saia acompanha o passo
            def sap(k_,tom,i):
                x,y,an=P[k_]; J=s.J['sapato'][0]; an_=max(-.3,min(.5,an)); px=C['sapx']; G(lambda T:s.gira(T,'sapato',(s.GX+x,s.GY+y-C['saph']-(3 if an>0 else 0)),an_,tom),2.)
            sap('d',C['tp'],0); sap('n',1.,1)
            if P['sent']: L=C['coxa_v']; kx,ky=hx+L,hy+10; G(lambda T:s.dobra(T,'saia',[(hx-2,hy-4),(hx+L*.45,hy+1),(kx,ky),(kx+7,ky+14),(kx+5,s.GY-5)],P['cf'],2.,1.,C.get('larg_v',.86)),2.)
            else: k_=(P['n'][0]+P['d'][0])/2*.25; G(lambda T:s.mole(T,'saia',(hx,hy),inc*.35-rad(k_)*.6,P['cf'],P['capa']*.55,1.,1.,P['hh']/C['hh']),2.)
        if C['pernas'] and not P['sent']: perna(0,'d',C['tp']); perna(1,'n',1.0)
        tr=(P['troca'] or {}).get('tronco','tronco'); G(lambda T:s.gira(T,tr,(hx,hy),inc,1.,1.,P['ey']),C.get('ttraco',None))
        if C['pernas'] and P['sent']: perna(0,'d',C['tp']); perna(1,'n',1.0)
        moles(1)
        for cf_,ca_,of,sg in C['cabs'] if 'cabs' in C else [('cab','cabr',C['pes'],1.)]: # personagem com mais de uma cabeça: cada uma mexe no seu tempo
            hd=(P['troca'] or {}).get(cf_,ca_ if (P['boca'] if sg>0 else P['boca']>1) else cf_); G(lambda T:s.gira(T,hd,R(of[0],of[1]*P['ey']),inc+P['cab']*sg),2.0)
        moles(2)
        m1,g1=braco(om1,P['a1'],P['p1'],1.,'perto',0)
        for n,o,t in C['omb']:
            if t>=1: s.gira(M,n,R(*o),inc+rad(-P['a1'][0]*.18))
        if P.get('frente'):
            for e in (P['frente'] if isinstance(P['frente'],list) else [P['frente']]): s.gira(M,e[0],R(*e[1]),e[2]+inc*(1 if len(e)>4 else 0),1.,e[3],e[3])
        M[(s.GY+5)*Z:]=0; s.tapa(M); s.maos=(m1,m2,g1,g2); return M
def andar(g,f,S,al,du,inc,fb,cap,b1=(4,12),b2=(9,25),hh=None,boca=0,**k):
    u=math.cos(W2*f); H=hh or g.c['hh']; am=g.c.get('sobe',.042)*H
    return g.quadro(hh=H*(.975 if du>.5 else 1.0)+am*math.cos(2*W2*(f-.56)),inc=inc+.05*math.sin(2*W2*(f-.02)),cab=-inc*.7-.03*math.sin(2*W2*(f-.1)),n=passo(f,S,al,du),d=passo(f+.5,S,al,du),a1=(b1[0]-28*fb*u,b1[1]+8*fb*(1-u)),a2=(b2[0]+25*fb*math.cos(W2*(f-.045)),b2[1]+7*fb*(1+u)),cf=2*f,capa=cap,boca=boca,saia=.05*math.sin(W2*f),**k)
def comuns(B,ab=30,S=34,Sc=48,al=17,dp=1.,inca=.04,incc=.20,cp=7,sent=None,a_sent=((-12,86),(18,62)),bp=((4,12),(9,24))):
    """ações que todo corpo de duas pernas tem; ataque e especial ficam no cadastro de cada um"""
    b=B.R0; h=b['hh']; Q=B.quadro; s=sn; A={}; (u1,v1),(u2,v2)=bp
    A['parado']=[Q(hh=h*(.985+.022*s(i/10)),inc=b['inc']+.018*s(i/10),cab=-.03*s(i/10,-.15),a1=(u1+3*s(i/10,-.1),v1+3*s(i/10,-.2)),a2=(u2+3*s(i/10,-.35),v2+4*s(i/10,-.4)),cf=i/10,capa=cp*.7) for i in range(10)]
    A['anda']=[andar(B,i/12,S,al,.58,inca,dp,cp,*bp) for i in range(12)]; A['corre']=[andar(B,i/10,Sc,al*1.6,.42,incc,1.55*dp,cp*1.6,*bp,boca=0) for i in range(10)]
    se=dict(sent=1,hh=h*.68,n=(30,0,0),d=(44,0,0),inc=-.08); se.update(sent or {}); (p1,q1),(p2,q2)=a_sent
    A['senta']=[Q(**{**se,'hh':se['hh']+1.0*s(i/8)},cab=.05*s(i/8,-.2),a1=(p1+2*s(i/8),q1),a2=(p2,q2+7*s(i/8,.3)),cf=i/8,capa=cp*.5) for i in range(8)]
    bx=dict(b,hh=h*.80,inc=.36,cab=-.24,n=(8,0,0),d=(34,0,0),a1=(-28,22),a2=(-12,40),x=-9.,capa=cp); A['levanta']=[Q(**dict(T_(bx,b,ss(t/5)),cf=t/6)) for t in range(6)]
    A['salta']=[Q(**dict(b,**q,cf=i/5)) for i,q in enumerate((dict(hh=h*.80,inc=.26,cab=-.16,a1=(-40,16),a2=(-22,36)),dict(hh=h*1.13,inc=.0,a1=(50,30),a2=(86,40),n=(-24,-14,.6),d=(20,-12,.4),capa=-cp*1.6),dict(hh=h*1.22,inc=.06,a1=(62,28),a2=(100,40),n=(-8,-32,.3),d=(30,-28,.1),capa=-cp*1.9),dict(hh=h*1.18,inc=.10,a1=(66,16),a2=(114,30),n=(-16,-24,.1),d=(28,-18,-.1),capa=-cp*2.3),dict(hh=h*.78,inc=.30,cab=-.18,a1=(22,10),a2=(48,26),n=(-32,0,0),d=(36,0,0),capa=cp*1.8)))]
    A['dano']=[Q(**dict(b,**q,boca=2,cf=i/4)) for i,q in enumerate((dict(hh=h*.95,inc=-.30,cab=-.2,a1=(40,40),a2=(68,60),capa=cp*1.8),dict(hh=h*.91,inc=-.36,cab=-.06,a1=(26,66),a2=(86,46),capa=cp*2),dict(hh=h*.96,inc=-.15,a1=(14,26),a2=(36,40),capa=cp)))]
    A['tonto']=[Q(**dict(b,hh=h*.94+2*s(i/8,.2),inc=.12*s(i/8),cab=.22*s(i/8,.25),a1=(6+11*s(i/8,.1),10),a2=(14-9*s(i/8,.3),30),n=(-ab,0,0),d=(ab+2,0,0),cf=i/8,capa=cp)) for i in range(8)]
    return A
def prancha(A,f,W,H,esc=.5,fundo=(84,96,124),**k_):
    w,h=round(W*esc),round(H*esc); n=max(len(v) for v in A.values()); V=Image.new('RGB',(w*n+70,h*len(A)),fundo); D=ImageDraw.Draw(V)
    for j,(k,v) in enumerate(A.items()):
        D.text((4,j*h+h//2),k,fill='white')
        for i,m in enumerate(v): im=Image.fromarray(reduz(m,esc,**k_)); V.paste(im,(70+i*w,j*h),im)
    V.save(f); return V.size
def amostra(A,f,S,esc=1.5,W=360,H=330,col=4,**k):
    w,h=round(W*esc),round(H*esc); V=Image.new('RGB',(col*w,-(-len(S)//col)*h),(84,96,124))
    for n,(a,i) in enumerate(S): im=Image.fromarray(reduz(A[a][i],esc,0,**k)); V.paste(im,(n%col*w,n//col*h),im)
    V.save(f)

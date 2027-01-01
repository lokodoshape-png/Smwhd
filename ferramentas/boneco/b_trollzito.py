import sys; sys.path.insert(0,'/home/claude/rw/boneco'); from articula import *
F=Folha('/home/claude/rw/tools/hf13/chefe-trollzito-1.png'); B=Boneco(360,330,170,300); w2=2*math.pi
B.poe('cab',F,[(165,22),(174,11),(200,11),(215,18),(217,34),(211,42),(214,52),(211,62),(215,74),(211,84),(197,91),(178,89),(168,80),(166,64),(158,58),(153,44),(164,38)],(174,82))
B.poe('cabr',F,[(931,262),(940,247),(962,243),(983,246),(985,262),(983,274),(987,290),(985,316),(969,320),(952,317),(946,300),(940,287),(937,272)],(950,308))
B.poe('tronco',F,[(903,326),(914,320),(932,342),(938,330),(936,300),(928,286),(946,284),(950,308),(960,318),(984,316),(988,284),(998,292),(1004,320),(1007,345),(1008,372),(999,384),(988,400),(984,420),(970,434),(959,418),(957,397),(940,389),(917,389),(920,374),(908,352)],(955,384),azul=(936,312,1002,352))
B.poe('ombr',F,[(87,68),(98,51),(122,35),(150,27),(167,31),(162,44),(162,62),(165,84),(152,93),(138,97),(128,86),(112,75),(96,71)],(112,76),azul=(92,42,164,92))
B.poe('ombr2',F,[(210,54),(218,62),(223,78),(222,98),(210,105),(203,101),(206,86),(213,74)],(212,82),azul=(0,0,0,0))
B.poe('braco',F,[(94,70),(110,68),(128,80),(138,97),(139,108),(133,121),(122,128),(112,131),(96,134),(85,128),(84,116),(89,100),(90,84)],(112,84),(106,122))
B.poe('ante',F,[(84,112),(100,108),(122,118),(131,132),(134,156),(142,168),(150,184),(153,208),(143,216),(134,223),(116,223),(103,212),(97,186),(97,166),(88,142)],(106,122),(122,180))
B.poe('punho',F,[(184,352),(196,333),(205,318),(224,309),(248,322),(253,344),(244,374),(214,392),(192,386)],(198,368),(230,338))
B.poe('coxa',F,[(968,640),(976,628),(986,628),(998,642),(1006,662),(1000,678),(985,682),(968,674),(964,656)],(980,638),(985,670))
B.poe('canela',F,[(964,662),(1000,666),(998,684),(992,694),(978,698),(962,694),(964,678)],(984,668),(977,692))
B.poe('pe',F,[(958,684),(990,682),(1004,690),(1015,698),(1013,709),(960,709)],(976,690),(1004,700))
B.poe('capa',F,[(849,412),(864,368),(887,310),(908,324),(924,356),(926,396),(920,430),(896,436),(872,440)],(902,326),tira='verde')
B.poe('ante2',F,[(181,120),(190,112),(204,100),(212,102),(212,118),(222,140),(233,162),(233,172),(228,184),(214,190),(196,190),(185,180),(186,160),(178,140)],(199,116),(206,164))
B.poe('mega',F,[(1002,546),(1008,536),(1030,532),(1054,514),(1066,508),(1078,518),(1087,550),(1080,578),(1064,578),(1044,566),(1012,564),(1003,560)],(1018,560))
B.poe('punho2',F,[(981,264),(983,244),(990,234),(1010,230),(1030,235),(1038,252),(1037,272),(1029,295),(1018,308),(1003,318),(1000,300),(1001,286),(992,278),(986,274)],(1012,304),(1006,262))
B.poe('braco2',F,[(1997,64),(2012,65),(2027,80),(2034,98),(2026,108),(2012,109),(2000,122),(1984,126),(1974,112),(1978,98),(1988,82)],(2010,78),(1996,112))
FR=dict(perto=('braco','ante','punho'),longe=('braco2','ante2','punho2'))
LB,LA=B.comp('braco'),B.comp('ante'); ALT=212; ESC=133/212; K=1.24
REP=dict(x=0,hh=74,inc=.0,cab=0.,boca=0,n=(-26,0,0),d=(30,0,0),a1=(4,10),a2=(10,14),p1=0,p2=0,capa=4,cf=0.,sent=0,mega=0,ang=0.,ey=1.)
def quadro(f=0,**k):
    P=dict(REP); P.update(k); M=B.tela(); hx,hy=B.GX+P['x'],B.GY-P['hh']; c,s=math.cos(P['inc']),math.sin(P['inc']); R=lambda dx,dy:(hx+c*dx-s*dy,hy+s*dx+c*dy)
    om1,om2,pes=R(-44,-76),R(38,-62),R(8,-72); omb=R(-44,-84); inc=P['inc']
    B.mole(M,'capa',R(-50,-62),inc*.6+P['ang'],P['cf'],P['capa'])
    def braco(om,A,fist,tom,lado):
        nb,na,np_=FR[lado]; n0=na
        g0=rad(A[1]); n=np_ if fist else na; L=B.comp(n); LB=B.comp(nb); ponta=14 if fist else (24 if lado=='longe' else 36)
        for _ in range(40): # mão nunca entra no chão: dobra o cotovelo até caber
            b=math.pi/2-rad(A[0]); cot=(om[0]+LB*math.cos(b),om[1]+LB*math.sin(b)); g=b-g0; m=(cot[0]+L*math.cos(g),cot[1]+L*math.sin(g))
            if m[1]+ponta*max(0,math.sin(g))<=B.GY+1: break
            g0+=.05
        def d(T): B.osso(T,n,cot,m,tom); B.osso(T,nb,om,cot,tom)
        B.grupo(M,d); return m
    q=[(hx+16,hy+4),(hx-14,hy+6)]
    def pe(p):
        x,y,an=p; px=18 if an>0 else -8; tx,ty=-4,-18; cc,sn=math.cos(an),math.sin(an); rx,ry=tx-px,ty; return (B.GX+x+px+cc*rx-sn*ry,B.GY+y+sn*rx+cc*ry)
    B.confere_bracos(FR['perto'],FR['longe'],P['a1'],P['a2'],'trollzito'); m2=braco(om2,P['a2'],P['p2'],.80,'longe')
    if P['mega']: B.gira(M,'mega',(m2[0]+4,m2[1]-14),inc-.05)
    def perna(i,k,tom): B.grupo(M,lambda T:B.perna(T,q[i],pe(P[k]),P[k][2],tom))
    B.gira(M,'ombr2',R(36,-66),inc,.9); sent=P['sent']
    def costas(T):
        p=[R(*v) for v in ((-46,-70),(-20,-84),(20,-74),(6,-44),(-26,-24),(-40,-44))]; cv2.fillPoly(T,[np.int32([(x*Z,y*Z) for x,y in p])],(44,72,34,255),cv2.LINE_AA)
    B.grupo(M,costas)
    if not sent: perna(0,'d',.74); perna(1,'n',1.0)
    B.grupo(M,lambda T:B.gira(T,'tronco',(hx,hy),inc,1.0,1.0,P['ey']))
    if sent: perna(0,'d',.80); perna(1,'n',1.0)
    hd='cabr' if P['boca'] else 'cab'; B.grupo(M,lambda T:B.gira(T,hd,(pes[0],pes[1]+4),inc+P['cab']),2.0)
    braco(om1,P['a1'],P['p1'],1.0,'perto')
    B.gira(M,'ombr',(om1[0]+2,om1[1]-4),inc+rad(-P['a1'][0]*.18)); B.tapa(M); return M
def acoes():
    A={}
    s=lambda f,o=0:math.sin(w2*(f+o))
    A['parado']=[quadro(hh=73+2*s(i/10),inc=.015*s(i/10),cab=-.02*s(i/10,-.1),a1=(4+2*s(i/10,-.12),10+3*s(i/10,-.2)),a2=(9+2*s(i/10,-.3),24+3*s(i/10,-.38)),cf=i/10,capa=6) for i in range(10)]
    def anda(f,S,al,du,inc,fb,cap): 
        u=math.cos(w2*f); return quadro(hh=(72 if du>.5 else 74)+3.2*math.cos(2*w2*(f-.56)),inc=inc+.05*math.sin(2*w2*(f-.02)),cab=-inc*.7-.03*math.sin(2*w2*(f-.1)),n=passo(f,S,al,du),d=passo(f+.5,S,al,du),a1=(4-30*fb*u,12+16*fb*(1-u)*.5),a2=(9+27*fb*math.cos(w2*(f-.045)),25+15*fb*(1+u)*.5),cf=2*f,capa=cap)
    A['anda']=[anda(i/12,34,16,.58,.03,1,7) for i in range(12)]
    A['corre']=[anda(i/10,46,26,.42,.20,1.5,12) for i in range(10)]
    SE=dict(sent=1,hh=52,inc=-.10,n=(26,0,0),d=(54,-2,0))
    A['senta']=[quadro(**{**SE,'hh':52+1.2*s(i/8)},cab=.05*s(i/8,-.2),a1=(-12+2*s(i/8),84),a2=(16,58+5*s(i/8,.3)),cf=i/8,capa=3) for i in range(8)]
    def T(a,b,t): return {k:(tuple(mix(x,y,t) for x,y in zip(a[k],b[k])) if isinstance(a[k],tuple) else mix(a[k],b[k],t)) for k in a}
    base=dict(hh=74,inc=0.,cab=0.,n=(-26,0,0),d=(30,0,0),a1=(4,10),a2=(9,24),capa=5,x=0)
    A['levanta']=[quadro(**T(dict(base,hh=62,inc=.34,cab=-.2,n=(14,0,0),d=(34,0,0),a1=(-26,20),a2=(-12,34),x=-10,capa=8),base,ss(t/5)),cf=t/6) for t in range(6)]
    alto=dict(base,hh=78,inc=-.20,cab=-.10,a1=(170,20),a2=(150,34),capa=10); arma=dict(base,hh=60,inc=-.10,cab=.05,a1=(-50,30),a2=(-22,52),capa=8); bate=dict(base,hh=60,inc=.50,cab=-.42,n=(-30,0,0),d=(34,0,0),a1=(34,12),a2=(56,22),capa=16)
    L=[(base,0),(T(base,arma,.7),0),(arma,0),(T(arma,alto,.5),1),(alto,1),(T(alto,dict(alto,hh=82,inc=-.26),1),1),(T(alto,bate,.3),1),(bate,1),(T(bate,dict(bate,hh=62,inc=.47),1),1),(T(bate,base,.25),1),(T(bate,base,.6),0),(T(bate,base,.9),0)]
    L=[(dict(p,a2=tuple(mix(u,v,.4) for u,v in zip(p['a2'],L[max(0,i-1)][0]['a2']))),b) for i,(p,b) in enumerate(L)] # o braço de trás chega um tempo depois
    A['ataca']=[quadro(**p,boca=b,p1=1 if 1<i<11 else 0,p2=1 if 1<i<11 else 0,cf=i/12) for i,(p,b) in enumerate(L)]
    ins=dict(base,hh=78,inc=-.14,cab=-.18,a1=(-14,34),a2=(64,70)); gr=dict(base,hh=68,inc=.20,cab=.02,n=(-32,0,0),d=(34,0,0),a1=(-34,46),a2=(74,52),capa=14)
    A['especial']=[quadro(**T(base,ins,t),mega=1 if t>.3 else 0,p2=t>.3,cf=t) for t in(0,.5,1,1.08)]+[quadro(**T(ins,gr,t),boca=1,mega=1,p2=1,cf=t) for t in(.5,1)]+[quadro(**dict(gr,inc=.20+.035*(-1)**i,hh=68+(i%2)),boca=1,mega=1,p2=1,cf=i/6) for i in range(6)]
    A['salta']=[quadro(**p,cf=i/5) for i,p in enumerate((dict(base,hh=52,inc=.22,cab=-.1,a1=(-40,16),a2=(-22,34)),dict(base,hh=84,inc=-.05,a1=(56,30),a2=(86,40),n=(-20,-14,.5),d=(18,-10,.5),capa=-14),dict(base,hh=92,inc=.05,a1=(116,20),a2=(98,44),n=(-10,-30,.3),d=(28,-26,.2),capa=-16),dict(base,hh=90,inc=.12,a1=(128,10),a2=(108,38),n=(-16,-22,.1),d=(30,-18,-.1),capa=-20),dict(base,hh=50,inc=.30,cab=-.2,a1=(34,10),a2=(54,26),n=(-34,0,0),d=(36,0,0),capa=16)))]
    A['dano']=[quadro(**p,boca=1,cf=i/4) for i,p in enumerate((dict(base,hh=70,inc=-.30,cab=-.25,a1=(40,40),a2=(66,62),capa=14),dict(base,hh=66,inc=-.36,cab=-.10,a1=(30,62),a2=(82,50),capa=16),dict(base,hh=70,inc=-.16,cab=-.05,a1=(18,26),a2=(36,40))))]
    A['tonto']=[quadro(hh=68+2*s(i/8,.2),inc=.10*s(i/8),cab=.22*s(i/8,.25),a1=(8+10*s(i/8,.1),8),a2=(14-8*s(i/8,.3),28),n=(-30,0,0),d=(32,0,0),cf=i/8,capa=7) for i in range(8)]
    return A
if __name__=='__main__':
    A=acoes(); esc=.5; w,h=round(B.W*esc),round(B.H*esc); n=max(len(v) for v in A.values()); V=Image.new('RGB',(w*n+70,h*len(A)),(84,96,124)); D=ImageDraw.Draw(V)
    for j,(k,v) in enumerate(A.items()):
        D.text((4,j*h+h//2),k,fill='white')
        for i,m in enumerate(v): im=Image.fromarray(reduz(m,esc)); V.paste(im,(70+i*w,j*h),im)
    V.save('/tmp/pr.png'); print(V.size)

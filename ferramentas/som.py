"""Áudio original por síntese: 16 músicas curtas em laço e efeitos."""
import re,random
src=open('/home/claude/tuim/tools/som.py').read(); src=(src[:src.index('BPM=124')]+src[src.index('def varre'):src.index("salva('pula'")]).replace("os.path.dirname(os.path.abspath(__file__))+'/../assets/'","'/home/claude/rw/jogo/som/'"); exec(src)
def quad(m,d,k=3): x=t(d); w=2*np.pi*f(m)*x; return sum(np.sin(w*(2*i+1))/(2*i+1) for i in range(k))*np.minimum(1,x/.006)*np.exp(-2.6*x/d)
def corda(m,d): x=t(d+.2); return sum(np.sin(2*np.pi*f(m)*(1+e)*x)+.4*np.sin(4*np.pi*f(m)*(1+e)*x) for e in(-.003,.003))*np.minimum(1,x/.12)*np.minimum(1,np.maximum(0,(d+.2-x)/.2))*.5
def sino(m,d=1.2): x=t(d); w=2*np.pi*f(m)*x; return (np.sin(w)+.5*np.sin(2.76*w)*np.exp(-4*x)+.25*np.sin(5.4*w)*np.exp(-9*x))*np.exp(-3*x)
def caixa(): x=t(.14); return rng.standard_normal(len(x))*np.exp(-26*x)*.6+np.sin(2*np.pi*190*x)*np.exp(-30*x)*.5
def metalz(): x=t(.3); return (np.sin(2*np.pi*523*x)+np.sin(2*np.pi*787*x)+np.sin(2*np.pi*1231*x))*np.exp(-14*x)
ESC={'maior':[0,2,4,5,7,9,11],'menor':[0,2,3,5,7,8,10],'dorico':[0,2,3,5,7,9,10],'frigio':[0,1,4,5,7,8,10],'lidio':[0,2,4,6,7,9,11],'mixo':[0,2,4,5,7,9,10]}
def musica(nome,bpm,tom,esc,prog,sem,lead,acomp,bat,swing=0.,suave=False):
    r=random.Random(sem); E=ESC[esc]; Q=60/bpm; bars=24; N=int(bars*4*Q*SR); X=np.zeros((N,2)); nt=lambda g:tom+12*(g//7)+E[g%7]
    def poe(x,b,g,p=0.): k=(np.arange(len(x))+int(b*Q*SR))%N; X[k,0]+=x*g*(1-max(0,p)); X[k,1]+=x*g*(1+min(0,p))
    ritmos=[[1,.5,.5,1,1],[.5,.5,1,.5,.5,1],[1.5,.5,1,1],[.5,.5,.5,.5,2],[2,1,1],[.75,.75,.5,1,1]]
    def frase(b0):
        out=[];g=7+r.choice([0,2,4])
        for c in range(4):
            q=0; ch=prog[(b0+c)%len(prog)]
            for i,d in enumerate(r.choice(ritmos)):
                if i==0 or q%2==0: alvo=[ch+7,ch+9,ch+11,ch+4]; g=min(alvo,key=lambda a:abs(a-g)+r.random()*2.2)
                else: g+=r.choice([-1,1,1,-1,2,-2])
                g=max(4,min(15,g)); out.append((c*4+q,g,d)); q+=d
        out[-1]=(out[-1][0],prog[(b0+3)%len(prog)]+7,out[-1][2]); return out
    fa,fb=frase(0),frase(4); fa2=fa[:len(fa)*3//4]+[(q,g+ (1 if i%2 else 0),d) for i,(q,g,d) in enumerate(fa[len(fa)*3//4:])]
    for o,fr in ((0,fa),(16,fa2),(32,fb),(48,fb),(64,fa),(80,fa2)):
        for q,g,d in fr:
            poe(lead(nt(g),d*Q*.92),o+q+(swing if q%1==.5 else 0),.22,.1)
            if o>=48: poe(sino(nt(g)+12,.5),o+q,.05,-.4)
    for b in range(bars):
        ch=prog[b%len(prog)]; o=b*4
        for q,n in (((0,0),(2,4)) if suave else ((0,0),(1,4),(2,0),(3,4),(3.5,2))): poe(baixo(nt(ch+n)-24,.5),o+q,.5)
        if suave:
            for n in (0,2,4): poe(corda(nt(ch+n)-12 if n else nt(ch+n)-12,4*Q),o,.09,(n-2)*.2)
        for k in range(8): poe(acomp(nt(ch+[0,2,4,2][k%4]+(7 if k%8>3 else 0)-0),.32),o+k*.5+(swing if k%2 else 0),.10,.5 if k%2 else -.5)
        for s,qs,fn in bat: [poe(fn(),o+q,s,.15) for q in qs]
    d=int(.75*Q*SR); X=X+np.roll(X,d,0)[:,::-1]*.18+np.roll(X,2*d,0)*.07; salva('m_'+nome,X,'3')
ch=lambda:chocalho(); B1=[(.5,(0,2),bumbo),(.22,(1,3),caixa),(.07,(0,.5,1,1.5,2,2.5,3,3.5),ch)]; B2=[(.55,(0,1.5,2.5),bumbo),(.25,(1,3),caixa),(.08,(.5,1.5,2.5,3.5),ch)]; B3=[(.45,(0,2.75),bumbo),(.14,(1.5,3),lambda:bloco(620)),(.06,(1,2,3),ch)]
q3=lambda m,d:quad(m,d); fl=lambda m,d:flauta(m,d); si=lambda m,d:sino(m,max(d,.6)); ma=lambda m,d:marimba(m,.6)
def main(so=None):
    L=dict(colinas=(138,60,'maior',[0,3,4,0,5,3,4,4],11,fl,ma,B1,.08),deserto=(118,62,'frigio',[0,1,0,1,3,1,0,0],7,q3,ma,B3),gelo=(112,64,'lidio',[0,1,4,0,5,1,4,4],21,si,ma,B3),sombra=(104,57,'menor',[0,5,3,4,0,5,4,4],31,fl,si,B3),lava=(150,57,'menor',[0,0,5,6,0,3,4,4],5,q3,q3,B2),ceu=(126,65,'maior',[0,4,5,3,0,4,3,4],14,fl,si,B1),cristal=(108,61,'dorico',[0,3,0,6,5,3,4,4],25,si,si,B3),metal=(132,58,'dorico',[0,0,3,3,6,5,0,0],17,q3,q3,[(.55,(0,1,2,3),bumbo),(.12,(1.5,3.5),metalz),(.24,(1,3),caixa)]),final=(144,55,'menor',[0,5,6,0,3,5,4,4],41,q3,si,B2),caverna=(96,55,'dorico',[0,0,3,0,5,3,4,0],19,si,ma,B3),casa=(92,56,'frigio',[0,1,0,5,1,0,4,0],23,si,si,[(.3,(0,),bumbo)]),castelo=(128,55,'menor',[0,3,5,4,0,3,4,4],29,q3,ma,B2),chefe=(164,57,'frigio',[0,1,0,1,5,6,4,4],37,q3,q3,B2),bonus=(156,67,'maior',[0,5,3,4],43,ma,ma,B1),mapa=(108,65,'mixo',[0,6,3,0,5,6,4,4],47,fl,ma,B3),menu=(120,60,'maior',[0,4,5,3,0,3,4,0],53,fl,ma,B1))
    for n,a in L.items():
        if so is None or n in so: musica(n,*a,suave=n in('gelo','sombra','ceu','cristal','mapa','casa'))
    j=lambda ns,p=.13,fn=lambda n:marimba(n,1.):[(i*p,fn(n),.7) for i,n in enumerate(ns)]
    salva('m_vitoria',junta(*j((72,76,79,84,79,84,88,91)),*[(1.05,flauta(n,1.4),.3) for n in (72,77,81,84)])); salva('m_perdeu',junta(*j((72,71,70,69,64,60),.17,lambda n:quad(n,.4))))
    S=dict(pula=junta((0,varre(300,720,.18,(1,2,3)),.8)),asa=junta((0,ruido(.18,20,14),.8),(.02,varre(420,840,.12),.3)),bica=junta((0,ruido(.2,16,5),.5),(0,varre(900,300,.14,(1,2,3)),.5)),moeda=junta((0,sino(86,.3),.7),(.06,sino(91,.5),.8)),joia=junta(*j((79,84,88,91,96),.07,lambda n:sino(n,.7))),dano=junta((0,varre(520,140,.35,(1,2,3),5),.8),(0,ruido(.1,30,4),.4)),perde=varre(900,160,.5,(1,2,3),3)*(1+.5*np.sin(2*np.pi*18*t(.5))),morre=junta((0,varre(700,90,.7,(1,2,3),3),.8)),quebra=junta((0,ruido(.25,18,3),.8),(.03,bloco(1300),.6),(.08,bloco(950),.5),(.13,bloco(1500),.4)),acerta=junta((0,varre(300,90,.2,(1,2)),1),(0,ruido(.08,40,3),.5)),pisa=junta((0,varre(260,620,.13,(1,2,3)),.8),(0,ruido(.06,50,6),.5)),mola=varre(180,760,.4,(1,2,3),6)*(1+.4*np.sin(2*np.pi*26*t(.4))),bandeira=junta(*j((72,79,84),.12)),clique=bloco(1100),pousa=ruido(.09,45,20),item=junta(*j((67,72,76,79),.05,lambda n:quad(n,.12))),poder=junta(*j((60,67,72,76,79,84,88),.06,lambda n:quad(n,.3))),vida=junta(*j((76,79,84,83,88,91),.09,lambda n:sino(n,.6))),bloco=bloco(420),fogo=junta((0,ruido(.25,12,5),.7),(0,varre(700,260,.2),.4)),gelo=junta((0,sino(98,.4),.5),(.05,sino(103,.5),.5),(0,ruido(.15,24,2),.2)),raio=junta((0,ruido(.22,14,2)*np.sign(np.sin(2*np.pi*70*t(.22))),.6),(0,varre(1800,300,.2,(1,2,3)),.4)),laser=varre(1500,320,.25,(1,3),7),cospe=junta((0,varre(200,480,.12,(1,2)),.7),(0,ruido(.08,30,8),.4)),impacto=junta((0,varre(150,38,.45,(1,2),6),1),(0,ruido(.3,14,12),.7)),voo=junta((0,ruido(.6,5,18),.8),(0,varre(240,900,.55,(1,2),3),.4)),corte=junta((0,ruido(.14,22,2),.6),(0,varre(2400,900,.12),.3)),agua=junta((0,ruido(.35,9,10),.7),(.08,varre(300,700,.15),.4)),nada=junta((0,varre(260,560,.12),.6),(.07,varre(420,800,.1),.4)),some=junta((0,varre(900,120,.5,(1,2),3)*(1+.7*np.sin(2*np.pi*11*t(.5))),.7)),chefe_dano=junta((0,varre(200,60,.35,(1,2,3),5),1),(0,ruido(.2,18,4),.5)))
    for n,x in S.items(): salva(n,x,'2')
if __name__=='__main__': main()

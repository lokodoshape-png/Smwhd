"""Efeitos sonoros do Ricky World, todos por sintese: cada um tem ataque, corpo e cauda. Uso: efeitos.py"""
import numpy as np,soundfile,subprocess,os
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; OUT='../jogo/som/'; R=np.random.default_rng(11)
T=lambda d:np.arange(int(d*SR))/SR
def env(d,a=.004,q=5.): t=T(d); return np.minimum(1,t/a)*np.exp(-q*t/d)*np.minimum(1,(d-t)/.008).clip(0)
def fase(f): return 2*np.pi*np.cumsum(f)/SR
def desl(a,b,d,k=1.): t=T(d)/d; return a*(b/a)**(t**k)
def sen(f): return np.sin(fase(f))
def pul(f,duty=.5): p=(fase(f)/(2*np.pi))%1; return np.where(p<duty,1.,-1.)
def tri(f): p=(fase(f)/(2*np.pi))%1; return 4*np.abs(p-.5)-1
def fil(x,t,a,b=None): return sosfilt(butter(2,a if b is None else [a,b],t,fs=SR,output='sos'),x)
def rui(d,a=None,b=None): x=R.normal(0,1,int(d*SR)); return x if a is None else fil(x,'band' ,a,b)*2.2
def sino(f,d,m=3.5,i=2.2,q=5): t=T(d); return np.sin(2*np.pi*f*t+i*np.exp(-6*t/d)*np.sin(2*np.pi*f*m*t))*env(d,.002,q)
def bumbo(f0=170,f1=44,d=.28): return sen(desl(f0,f1,d,.35))*env(d,.002,5)
def mix(*p): 
    n=max(int(o*SR)+len(x) for o,x,g in p); y=np.zeros(n)
    for o,x,g in p: i=int(o*SR); y[i:i+len(x)]+=x*g
    return y
IRS={k:(lambda n:R.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR*q)[:,None])(int(s*SR)) for k,s,q in(('p',.22,22),('m',.6,9),('g',1.4,4))}
def salva(n,x,sala='p',mo=.12,alvo=.9,sat=1.4,q='4'):
    x=np.tanh(x/np.abs(x).max()*sat); I=IRS[sala]; x=np.concatenate([x,np.zeros(len(I)//2)]); w=np.stack([fftconvolve(x,I[:,c])[:len(x)] for c in(0,1)],1); w/=np.abs(w).max()+1e-9; y=x[:,None]*(1-mo*.4)+w*mo; y=fil(y.T,'high',45).T; y*=alvo/np.abs(y).max(); f=int(.012*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; soundfile.write('/tmp/e.wav',y,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/e.wav','-c:a','libvorbis','-q:a',q,OUT+n+'.ogg'],check=True)
hz=lambda m:440*2**((m-69)/12)
S={}
S['pula']=(mix((0,(tri(desl(210,620,.2,.7))*.7+pul(desl(210,620,.2,.7),.25)*.18)*env(.2,.004,3.4),.9),(0,rui(.05,900,5000)*env(.05),.18)),'p',.07,.55)
S['pousa']=(mix((0,bumbo(120,50,.13),.9),(0,rui(.09,300,2200)*env(.09,.002,6),.4)),'p',.08,.5)
S['asa']=(mix((0,rui(.22,500,2600)*env(.22,.05,3.4),.8),(.02,sen(desl(380,760,.16))*env(.16,.02,4),.35)),'p',.12,.55)
S['moeda']=(mix((0,sino(hz(83),.10,2,1.2),.6),(.055,sino(hz(88),.42,2,1.4,6),.9),(.055,sino(hz(100),.25,1,0.4,7),.25)),'p',.16,.6)
S['joia']=(mix(*[(i*.06,sino(hz(n),.5,3.5,1.8,5),.6) for i,n in enumerate((76,83,88,92,95))],(.3,rui(.4,6000,14000)*env(.4,.05,4),.08)),'m',.25,.7)
S['vida']=(mix(*[(i*.085,sino(hz(n),.45,2,1.4,5),.7) for i,n in enumerate((67,72,76,79,84))],(.42,sino(hz(88),.8,2,1.6,4),.7),(.42,sino(hz(84),.8,2,1.6,4),.5)),'m',.25,.75)
S['item']=(mix(*[(i*.05,tri(np.full(int(.09*SR),hz(n)))*env(.09,.003,3),.6) for i,n in enumerate((60,64,67,72,76))]),'p',.14,.6)
S['poder']=(mix((0,(pul(desl(130,520,.5),.3)*.3+sen(desl(130,520,.5)))*env(.5,.03,2),.5),*[(.05+i*.055,sino(hz(n),.4,2,2,5),.5) for i,n in enumerate((60,64,67,72,76,79,84))],(.42,rui(.5,3000,12000)*env(.5,.01,5),.18)),'m',.25,.8)
S['perde']=(mix(*[(i*.07,pul(np.full(int(.1*SR),hz(n)),.3)*env(.1,.003,3),.5) for i,n in enumerate((76,71,67,62,57))]),'p',.14,.65)
S['dano']=(mix((0,pul(desl(520,130,.2),.4)*env(.2,.002,3),.6),(0,rui(.12,400,3500)*env(.12,.001,5),.6),(0,bumbo(200,60,.16),.6)),'p',.1,.75)
S['morre']=(mix((0,sen(desl(760,150,.75,1.2)*(1+.03*np.sin(2*np.pi*11*T(.75))))*env(.75,.004,1.8),.7),(0,rui(.14,500,4000)*env(.14,.001,5),.5),(.72,bumbo(120,38,.35),.9)),'m',.2,.8)
S['pisa']=(mix((0,bumbo(260,70,.12),.8),(.0,rui(.07,700,4200)*env(.07,.001,5),.5),(.03,sen(desl(300,680,.1))*env(.1,.004,4),.5)),'p',.08,.7)
S['acerta']=(mix((0,rui(.09,900,5200)*env(.09,.001,5),.7),(0,bumbo(320,110,.1),.7)),'p',.08,.65)
S['bica']=(mix((0,rui(.13,250,1600)*env(.13,.006,4),.7),(.03,bumbo(190,60,.16),.8)),'p',.08,.7)
S['corte']=(mix((0,rui(.2,2600,11000)*env(.2,.03,4),.8),(.02,sen(desl(2400,700,.14))*env(.14,.004,5),.25)),'p',.12,.6)
S['quebra']=(mix(*[(o,rui(.12,a,a*4)*env(.12,.001,6),g) for o,a,g in((0,500,.9),(.035,1200,.6),(.07,800,.5),(.12,1900,.35),(.17,1100,.25))],(0,bumbo(180,55,.2),.8)),'p',.14,.8)
S['bloco']=(mix((0,tri(desl(330,250,.09))*env(.09,.001,4),.8),(0,rui(.04,1500,6000)*env(.04,.001,5),.35)),'p',.07,.6)
S['mola']=(mix((0,sen(desl(170,760,.36,.6)*(1+.09*np.sin(2*np.pi*26*T(.36))))*env(.36,.004,2.6),.9)),'p',.12,.7)
S['bandeira']=(mix((0,rui(.2,700,4000)*env(.2,.04,4),.3),*[(.06+i*.09,sino(hz(n),.5,2,1.6,5),.65) for i,n in enumerate((67,72,76))],(.33,sino(hz(79),.9,2,1.8,4),.8)),'m',.24,.75)
S['fogo']=(mix((0,rui(.26,300,2400)*env(.26,.012,4),.8),(0,sen(desl(520,140,.2))*env(.2,.004,4),.5)),'p',.12,.62)
S['gelo']=(mix(*[(o,sino(f,.35,5.3,2.4,7),.45) for o,f in((0,2100),(.03,2790),(.07,3400),(.1,2500))],(0,rui(.25,5000,14000)*env(.25,.01,5),.3)),'m',.22,.6)
S['raio']=(mix((0,pul(1400+900*np.sign(np.sin(2*np.pi*73*T(.28)))+R.normal(0,240,int(.28*SR)),.3)*env(.28,.002,3),.4),(0,rui(.22,1800,12000)*env(.22,.001,4),.6),(0,bumbo(240,50,.2),.5)),'p',.14,.7)
S['laser']=(mix((0,pul(desl(240,1500,.5,1.6),.25)*env(.5,.15,.8),.4),(0,sen(desl(120,750,.5,1.6))*env(.5,.15,.8),.6)),'p',.16,.65)
S['cospe']=(mix((0,sen(desl(620,210,.14))*env(.14,.003,3.4),.8),(0,rui(.08,600,3000)*env(.08,.002,5),.4)),'p',.1,.58)
S['some']=(mix((0,sen(desl(1300,260,.42)*(1+.05*np.sin(2*np.pi*19*T(.42))))*env(.42,.03,2.6),.6),(0,rui(.42,1500,9000)*env(.42,.08,3),.3)),'m',.28,.6)
S['impacto']=(mix((0,bumbo(150,30,.55),1.),(0,rui(.3,80,900)*env(.3,.002,5),.7),(0,rui(.06,2000,8000)*env(.06,.001,5),.3)),'m',.16,.95,2.2)
S['chefe_dano']=(mix((0,bumbo(220,44,.32),.9),(0,pul(desl(420,90,.3),.35)*env(.3,.002,3),.45),(0,rui(.2,500,5000)*env(.2,.001,5),.5)),'m',.16,.85,1.9)
S['voo']=(mix((0,rui(.6,300,1800)*env(.6,.16,2),.7),(0,sen(desl(200,900,.55))*env(.55,.08,2),.4)),'m',.18,.65)
S['agua']=(mix((0,rui(.4,300,1700)*env(.4,.01,4),.8),*[(o,sen(desl(a,a*2.1,.08))*env(.08,.004,4),.35) for o,a in((.08,420),(.15,610),(.21,520),(.28,760))]),'m',.2,.7)
S['nada']=(mix((0,rui(.2,250,1200)*env(.2,.03,3.6),.7),(.05,sen(desl(300,640,.09))*env(.09,.005,4),.4)),'p',.14,.5)
S['clique']=(mix((0,sino(hz(84),.07,2,.8,5),.8),(0,rui(.012,3000,9000),.15)),'p',.05,.34)
# novos
S['confirma']=(mix((0,sino(hz(76),.12,2,1.,4),.7),(.07,sino(hz(83),.3,2,1.2,5),.9)),'p',.14,.55)
S['volta_menu']=(mix((0,sino(hz(76),.1,2,1.,4),.7),(.06,sino(hz(69),.24,2,1.,5),.9)),'p',.12,.5)
S['segredo']=(mix(*[(i*.11,sino(hz(n),.6,3.5,1.6,4.5),.6) for i,n in enumerate((79,78,75,69,68,76,80,84))]),'g',.3,.75)
S['porta']=(mix((0,rui(.45,120,900)*env(.45,.05,2),.7),(0,tri(desl(90,60,.45))*env(.45,.03,2),.5),(.42,bumbo(140,40,.35),1.)),'m',.2,.8)
S['pix']=(mix((0,sino(hz(88),.14,2,1.2,4),.8),(.11,sino(hz(93),.16,2,1.2,4),.8),(.22,sino(hz(100),.7,2,1.4,5),1.)),'m',.2,.75)
S['pena']=(mix((0,rui(.12,2500,9000)*env(.12,.01,4),.5),(0,sen(desl(980,1500,.1))*env(.1,.004,4),.35)),'p',.14,.4)
S['inimigo']=(mix((0,sen(desl(700,180,.22))*env(.22,.003,3),.6),(0,rui(.12,700,4000)*env(.12,.002,5),.5),(.05,sino(hz(79),.2,2,1.,6),.3)),'p',.12,.62)
S['cura']=(mix(*[(i*.07,sino(hz(n),.5,2,1.,4.5),.6) for i,n in enumerate((72,76,79,84))]),'m',.26,.65)
S['anjo']=(mix(*[(0,sen(np.full(int(1.8*SR),hz(n))*(1+.004*np.sin(2*np.pi*5.2*T(1.8))))*np.minimum(1,T(1.8)/.35)*np.minimum(1,(1.8-T(1.8))/.7),.3) for n in(60,64,67,72,76)],*[(.2+i*.09,sino(hz(n),.9,2,1.6,4),.35) for i,n in enumerate((72,76,79,84,88,91,96))]),'g',.4,.85)
S['liquidificador']=(mix((0,(pul(desl(70,185,1.3,.4),.4)*.5+rui(1.3,400,5000)*.35)*np.minimum(1,T(1.3)/.1)*np.minimum(1,(1.3-T(1.3))/.25)*(1+.35*np.sin(2*np.pi*31*T(1.3))),.8)),'p',.1,.8)
# bipes do videogame de mao: jogo inventado, sons proprios
q8=lambda n,d,du=.25:pul(np.full(int(d*SR),hz(n)),du)*env(d,.002,2.6)
S['mini_pulo']=(mix((0,pul(desl(330,990,.13,.6),.25)*env(.13,.002,2),.6)),'p',.02,.26,1.1)
S['mini_ponto']=(mix((0,q8(85,.05),.6),(.05,q8(92,.16),.6)),'p',.02,.26,1.1)
S['mini_tiro']=(mix((0,pul(desl(1500,320,.12),.5)*env(.12,.002,2.4),.6)),'p',.02,.24,1.1)
S['mini_bate']=(mix((0,rui(.1,800,6000)*env(.1,.001,4),.5),(0,pul(desl(300,90,.12),.5)*env(.12,.002,3),.5)),'p',.02,.26,1.1)
S['mini_vence']=(mix(*[(i*.09,q8(n,.12),.55) for i,n in enumerate((72,76,79,84,79,88))]),'p',.04,.32,1.1)
S['mini_perde']=(mix(*[(i*.13,q8(n,.15,.5),.55) for i,n in enumerate((71,67,62,57))]),'p',.04,.3,1.1)
if __name__=='__main__':
    for n,a in S.items(): salva(n,*a)
    print(len(S),'efeitos')

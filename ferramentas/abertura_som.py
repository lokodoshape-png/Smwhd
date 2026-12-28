"""efeitos sonoros da abertura, feitos por sintese (nenhuma amostra de terceiros)"""
import numpy as np,wave,subprocess
R='/home/claude/rw/jogo/som/'; SR=44100; rng=np.random.default_rng(11)
t=lambda d:np.arange(int(d*SR))/SR
def salva(n,x,g=.85):
    x=np.asarray(x,float); k=int(.004*SR); x[-k:]*=np.linspace(1,0,k)[:,None] if x.ndim>1 else np.linspace(1,0,k); x=x/max(1e-6,np.abs(x).max())*g
    w=wave.open('/tmp/s.wav','wb'); w.setnchannels(1 if x.ndim==1 else 2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/s.wav','-c:a','libvorbis','-q:a','5',R+n+'.ogg'],check=True)
def filtra(x,lo,hi): F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); return np.fft.irfft(F,len(x))
def ruido(d,lo,hi): return filtra(rng.standard_normal(int(d*SR)),lo,hi)*3
def tom(fr,x=None): return np.sin(2*np.pi*np.cumsum(fr)/SR)
def junta(d,*p):
    y=np.zeros(int(d*SR))
    for o,x,g in p: a=int(o*SR); b=min(len(y),a+len(x)); y[a:b]+=x[:b-a]*g
    return y
def eco(x,m=.35,d=1.2): n=int(d*SR); h=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*5/d); X=np.fft.rfft(x,len(x)+n); y=np.fft.irfft(X*np.fft.rfft(h,len(x)+n),len(x)+n); y/=max(1e-6,np.abs(y).max()); z=np.zeros(len(x)+n); z[:len(x)]=x/max(1e-6,np.abs(x).max()); return z+y*m
def varre(a,b,d,k=1.): x=t(d); return tom(a+(b-a)*(x/d)**k)
def env(d,at,dec): x=t(d); return np.minimum(1,x/at)*np.exp(-dec*x)
def pio(f0,d=.12,s=1): x=t(d); return tom(f0*(1+.35*s*np.sin(np.pi*x/d)+.05*np.sin(2*np.pi*38*x)))*np.sin(np.pi*x/d)**.6
def main():
    # ambiente: vento leve e passarinhos, 9 s
    x=t(9); v=ruido(9,120,700)*(.35+.25*np.sin(2*np.pi*.17*x))*.5; P=[(rng.uniform(.4,8.3),pio(rng.uniform(2400,4200),rng.uniform(.06,.16),rng.choice([-1,1])),rng.uniform(.10,.3)) for _ in range(26)]; salva('ab_vento',(v+eco(junta(9,*P),.4,.8)[:len(v)])*np.minimum(1,np.minimum(x/1.5,(9-x)/1.5)),.42)
    salva('ab_letra',eco(junta(.7,(0,varre(170,48,.5,.4)*env(.5,.002,7),1),(0,ruido(.25,300,5000)*env(.25,.001,18),.5),(0,ruido(.5,60,300)*env(.5,.002,8),.6)),.2,.7))
    salva('ab_nuvem',ruido(1.5,200,1800)*np.sin(np.pi*t(1.5)/1.5)**1.5,.55)
    salva('ab_tim',eco(sum(np.sin(2*np.pi*f*t(.9))*np.exp(-d*t(.9))*g for f,d,g in ((2637,5,1),(3951,7,.6),(5274,9,.35))),.3,.8),.5)
    x=t(.75); salva('ab_range',filtra(np.sign(np.sin(2*np.pi*np.cumsum(38+34*np.sin(2*np.pi*1.7*x)**2+rng.standard_normal(len(x))*2)/SR)),500,2600)*np.sin(np.pi*x/.75),.5)
    x=t(.5); salva('ab_escapa',tom(520+900*(x/.5)**.5+160*np.sin(2*np.pi*17*x))*np.exp(-3*x),.6)
    x=t(.62); salva('ab_queda',tom(1900*np.exp(-1.7*x/.62)+18*np.sin(2*np.pi*9*x))*np.minimum(1,x/.03)*.8,.55)
    P=[(0,varre(120,30,1.1,.35)*env(1.1,.002,4),1.3),(0,ruido(.9,80,2500)*env(.9,.001,6),.9)]+[(rng.uniform(.05,.8),ruido(.09,500,4000)*env(.09,.001,45),rng.uniform(.15,.5)) for _ in range(22)]+[(.35+.16*i,varre(700-90*i,300,.09)*env(.09,.002,20),.22) for i in range(4)]
    salva('ab_estrondo',eco(junta(1.5,*P),.3,1.3))
    x=t(.09); salva('ab_estalo',eco(filtra(rng.standard_normal(len(x))*np.exp(-70*x),900,4200)+.4*np.sin(2*np.pi*1500*x)*np.exp(-70*x),.18,.25),.42)
    salva('ab_foto',junta(.55,(0,ruido(.05,1500,9000)*env(.05,.001,60),1),(.085,ruido(.06,800,7000)*env(.06,.001,55),.9),(.18,varre(900,3200,.3,2)*.12*env(.3,.05,3),1)),.6)
    salva('ab_pio',junta(.9,*[(i*.105,pio(1500+230*(i%3)+90*i,.095,1 if i%2 else -1),.8-.03*i) for i in range(8)]),.55)
    x=t(.4); salva('ab_rouba',junta(.55,(0,ruido(.4,400,6000)*np.sin(np.pi*x/.4)**2,1),(.17,varre(400,1400,.12)*env(.12,.002,16),.9)),.6)
    P=[(i*.1,ruido(.05,150,1600)*env(.05,.001,55)+varre(190,90,.05)*env(.05,.001,40),.9 if i%2 else .7) for i in range(16)]; salva('ab_corre',junta(1.6,*P),.40)
    x=t(3.0); salva('ab_desliza',(ruido(3.0,1800,7500)*(.6+.4*np.sin(2*np.pi*3.1*x)**2)+ruido(3.0,200,700)*.5)*np.minimum(1,np.minimum(x/.12,(3-x)/.5)),.42)
    x=t(.55); salva('ab_uoou',filtra(np.sign(tom(330+250*np.sin(np.pi*x/.55)+16*np.sin(2*np.pi*11*x))),300,1500)*np.sin(np.pi*x/.55)**.5,.42)
    x=t(2.4); salva('ab_trovao',eco((ruido(2.4,25,260)*(.4+.6*np.abs(np.sin(2*np.pi*2.3*x+np.sin(9*x))))*np.exp(-1.6*x)+ruido(2.4,900,6000)*np.exp(-16*x)*.7),.4,1.6),.62)
    P=[(i*.055,np.sin(2*np.pi*f*t(.5))*np.exp(-9*t(.5)),.5) for i,f in enumerate([1568,1976,2349,2794,3136,3951,4699,5588,6272,4699,5588])]; salva('ab_cristal',eco(junta(1.2,*P),.5,1.2),.45)
    salva('ab_vup',ruido(.55,250,5200)*np.sin(np.pi*(t(.55)/.55)**1.6)**2,.55)
    salva('ab_tum',eco(junta(.4,(0,varre(230,70,.2,.5)*env(.2,.002,16),1),(0,ruido(.07,600,4000)*env(.07,.001,40),.6),(.16,varre(260,120,.08)*env(.08,.002,30),.35)),.25,.6),.6)
    x=t(.42); z=((x%.21)<.15)*1.; salva('ab_vibra',filtra(np.sign(np.sin(2*np.pi*128*x)),90,900)*z,.45)
    x=t(3.6); g=(x/3.6)**1.6; salva('ab_misterio',eco((sum(tom(np.full(len(x),f)*(1+.004*np.sin(2*np.pi*(.3+.1*i)*x))) for i,f in enumerate((55,58.27,82.4,110,116.5)))*.4+ruido(3.6,300,1600)*.30*g)*np.minimum(1,x/.8)*(.35+g),.5,1.8)[:int(4.4*SR)],.7)
    x=t(1.1); salva('ab_mao',eco(junta(1.5,(0,varre(60,900,.35,3)*np.linspace(0,1,int(.35*SR))**2,.6),(.33,varre(300,45,1.1,.3)*env(1.1,.002,4),1.2),(.33,ruido(1.1,500,5000)*env(1.1,.003,5),.8),(.4,tom(1200+700*np.sin(2*np.pi*6*x))*env(1.1,.05,4),.25)),.45,1.4),.75)
    def metal(fs,d): x=t(d); return sum(filtra(np.sign(np.sin(2*np.pi*f*x*(1+.003*np.sin(2*np.pi*5*x)))),80,2600) for f in fs)*np.minimum(1,x/.012)*np.exp(-2.6*x)
    salva('ab_susto',eco(junta(1.5,(0,metal((196,233.1,277.2,329.6),.22),1),(.26,metal((185,220,261.6,311.1,370),1.1),1.25),(.26,varre(110,40,.6,.4)*env(.6,.002,5),2.)),.35,1.2),.75)
    salva('ab_fuga',junta(1.0,*([(i*.07,ruido(.05,300,2400)*env(.05,.004,40),.7) for i in range(13)]+[(0,varre(2600,3900,.35)*env(.35,.01,3),.5),(.38,varre(3900,2000,.4)*env(.4,.01,4),.4)])),.5)
    salva('ab_engole',junta(.42,(0,varre(420,140,.13)*env(.13,.01,9),1),(.17,varre(130,330,.12)*env(.12,.01,10),.9)),.6)
    salva('ab_soco',eco(junta(.45,(0,varre(180,45,.3,.4)*env(.3,.001,11),1.2),(0,ruido(.09,400,5200)*env(.09,.001,38),1)),.15,.5),.75)
    x=t(1.25); salva('ab_carrega',(varre(180,1700,1.25,2.2)*.4+ruido(1.25,600,7000)*.6)*(x/1.25)**1.8,.55)
    P=[(0,varre(95,28,2.2,.3)*env(2.2,.002,1.9),1.5),(0,ruido(2.4,2500,12000)*env(2.4,.002,2.0),.75),(0,ruido(.4,100,1500)*env(.4,.001,9),1.)]+[(.12+.05*i,np.sin(2*np.pi*f*t(.8))*np.exp(-6*t(.8)),.14) for i,f in enumerate([2093,2637,3136,4186,5274,6272])]; salva('ab_titulo',eco(junta(2.6,*P),.35,1.8),.85)
if __name__=='__main__': main()

"""Efeitos de impacto: gravacoes da Soundza (licenca Soundza Standard, uso comercial livre) cortadas, somadas e niveladas para o jogo"""
import numpy as np,subprocess
from scipy.signal import resample_poly,butter,sosfilt
D='/home/claude/rw/sza/'; O='/home/claude/rw/jogo/som/'; SR=44100
def le(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',D+n+'.wav','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout; x=np.frombuffer(r,np.float32).reshape(-1,2).copy(); a=np.abs(x).max(1); i=np.nonzero(a>.02*a.max())[0]; return x[max(0,i[0]-40):i[-1]+1]/max(1e-6,np.abs(x).max())
def tom(x,f): n=int(len(x)/f); t=np.linspace(0,len(x)-1,n); return np.stack([np.interp(t,np.arange(len(x)),x[:,c]) for c in (0,1)],1).astype(np.float32)
def fim(x,d,q=.08): n=int(d*SR); x=x[:n].copy(); k=min(len(x),int(q*SR)); x[-k:]*=np.linspace(1,0,k)[:,None]**1.5; return x
def sub(d=.32,a=150,b=42,g=1.): t=np.arange(int(d*SR))/SR; f=b+(a-b)*np.exp(-t*26); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*np.minimum(1,t/.002)*g; return np.stack([y,y],1).astype(np.float32)
def mix(*L):
    n=max(int(o*SR)+len(x) for o,x,g in L); y=np.zeros((n,2),np.float32)
    for o,x,g in L: a=int(o*SR); y[a:a+len(x)]+=x*g
    return y
def salva(n,x,alvo=.86,sat=1.5):
    x=np.tanh(x/np.abs(x).max()*sat); x=sosfilt(butter(2,32,'high',fs=SR,output='sos'),x,axis=0); x*=alvo/np.abs(x).max(); k=min(len(x),int(.02*SR)); x[-k:]*=np.linspace(1,0,k)[:,None]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','libvorbis','-q:a','5',O+n+'.ogg'],input=x.astype(np.float32).tobytes(),check=True)
A={n:le(n) for n in 'heavy-impact-hit heavy-punch-hit cartoon-thud-impact fire-spell-1 fireball-spell-burst ice-spell-burst glass-breaking-1 electrical-fault-zap-tonal sword-slash-hit deep-punch-thud rocks-falling-debris bubble-pop-ui-tap sparkle-shimmer bright-pitch-shifted-wind-whoosh bubble-3 medium-explosion-boom deep-boom-hit fire-magic-fireball air-pressure-release balloon-inflation coin-spin-fall portal-phase-jump flamethrower-blast-cooldown wooden-crate-breaking-2'.split()}
H=A.get
S={
'acerta':(mix((0,H('heavy-punch-hit'),.9),(0,sub(.16,190,70),.45)),.74),
'bica':(fim(H('heavy-punch-hit'),.24),.6),
'impacto':(mix((0,H('deep-punch-thud'),.8),(0,sub(.4,130,36),.8),(0,fim(H('rocks-falling-debris'),.4),.28)),.88),
'quebra':(mix((0,fim(H('wooden-crate-breaking-2'),.55,.2),.8),(0,fim(H('rocks-falling-debris'),.45,.2),.5),(0,sub(.2,170,60),.45)),.8),
'fogo':(H('fireball-spell-burst'),.62),
'chefe_dano':(mix((0,H('heavy-impact-hit'),.9),(0,sub(.42,160,40),.8),(.01,fim(H('electrical-fault-zap-tonal'),.18),.16)),.9),
'mt_pisao':(mix((0,fim(H('cartoon-thud-impact'),.42,.2),.9),(0,sub(.2,220,70),.6),(.03,H('bubble-3'),.35)),.8),
'mt_soco':(mix((0,H('heavy-impact-hit'),1.),(0,H('heavy-punch-hit'),.6),(0,sub(.36,170,42),.9)),.92),
'mt_fogo':(mix((0,H('fire-spell-1'),.9),(0,sub(.25,140,50),.35)),.8),
'mt_gelo':(mix((0,H('ice-spell-burst'),.9),(.05,tom(fim(H('sparkle-shimmer'),.6,.3),1.5),.28)),.72),
'mt_caco':(mix((0,H('glass-breaking-1'),.95),(0,sub(.22,200,60),.6),(.05,tom(H('glass-breaking-1'),1.35),.35)),.86),
'mt_raio':(mix((0,H('electrical-fault-zap-tonal'),.9),(0,sub(.2,240,60),.55)),.8),
'mt_corte':(mix((0,H('sword-slash-hit'),1.),(.03,H('heavy-punch-hit'),.45),(.02,sub(.22,200,55),.45)),.84),
'mt_esmaga':(mix((0,H('deep-punch-thud'),.9),(0,sub(.6,120,30),1.1),(.02,H('rocks-falling-debris'),.45)),.94),
'mt_pedra':(mix((0,H('heavy-impact-hit'),.6),(.02,H('rocks-falling-debris'),.95),(0,sub(.3,140,44),.6)),.88),
'mt_bolha':(mix((0,H('bubble-3'),.9),(.12,tom(H('bubble-3'),1.3),.6)),.7),
'mt_estala':(mix((0,H('bubble-pop-ui-tap'),1.),(0,sub(.12,300,110),.5)),.78),
'mt_vento':(fim(tom(H('bright-pitch-shifted-wind-whoosh')[int(.42*SR):],1.25),1.1,.4),.74),
'mt_luz':(fim(H('sparkle-shimmer'),1.7,.7),.7),
'ch_queda':(mix((0,H('deep-boom-hit'),.95),(0,H('heavy-impact-hit'),.6),(0,sub(.7,110,28),.9)),.95),
'ch_bomba':(mix((0,H('medium-explosion-boom')[int(.12*SR):],1.),(0,H('deep-boom-hit'),.8),(0,sub(1.,120,26),1.1),(.15,tom(H('rocks-falling-debris'),.7),.35)),.97),
'ch_erup':(mix((0,H('fire-magic-fireball'),.9),(0,sub(.5,120,34),.9),(.03,H('rocks-falling-debris'),.4)),.9),
'ch_murcha':(fim(tom(H('air-pressure-release'),1.7),1.15,.5),.7),
'ch_incha':(fim(H('balloon-inflation'),.8,.1),.7),
'ch_moedas':(mix((0,H('coin-spin-fall'),1.),(.35,tom(H('coin-spin-fall'),1.18),.6)),.72),
'ch_feixe':(mix((0,tom(H('portal-phase-jump'),.8),.9),(.7,tom(H('portal-phase-jump'),.65)[::-1],.6)),.8),
'ch_ferve':(H('flamethrower-blast-cooldown'),.72)}
for n,(x,v) in S.items(): salva(n,x,v)
print(len(S),'sons')

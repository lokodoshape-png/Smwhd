import os,numpy as np,soundfile as sf,librosa,json
from scipy.signal import fftconvolve,butter,sosfilt
S=44100; J='/home/claude/rw/tools/aposentados/'; F=5.9; N=int(54.6*S); mus=np.zeros((N,2)); fx=np.zeros((N,2)); vz=np.zeros((N,2)); rng=np.random.default_rng(3)
def le(p):
    y,s=librosa.load(p,sr=S,mono=False); y=np.atleast_2d(y); return (y if y.shape[0]==2 else np.vstack([y[0],y[0]])).T
def poe(b,y,t,g=1,pan=0):
    i=int(t*S); n=min(len(y),N-i); b[i:i+n]+=y[:n]*g*np.array([1-max(0,pan),1+min(0,pan)])
c={}
def s(n,t,g=1,tom=1,pan=0):
    k=(n,tom)
    if k not in c: y=le(next(q+n+'.ogg' for q in (J,'/home/claude/rw/jogo/som/') if os.path.exists(q+n+'.ogg'))); c[k]=y if tom==1 else np.vstack([np.interp(np.arange(0,len(y),tom),np.arange(len(y)),y[:,i]) for i in (0,1)]).T
    poe(fx,c[k],t,g,pan)
def grave(t,d=1.4,g=.8,f0=62):
    x=np.arange(int(d*S))/S; y=np.sin(2*np.pi*(f0*x*np.exp(-x*.9)))*np.exp(-x*3.2)+rng.normal(0,.25,len(x))*np.exp(-x*22); poe(fx,np.vstack([y,y]).T,t,g)
def sobe(t,d,g=.35):
    x=np.linspace(0,1,int(d*S)); r=rng.normal(0,1,len(x)); y=sosfilt(butter(2,[400,5000],'band',fs=S,output='sos'),r)*x**2.6; poe(fx,np.vstack([y,np.roll(y,300)]).T,t,g)

sobe(0,.76,.3); grave(.74,1.6,.6); s('ab_carrega',.05,.45)
for k in range(6): s('ab_letra',1.16+k*.4,.5,1+k*.04); grave(1.16+k*.4,.5,.3,80)
s('ab_tim',3.7,.45); sobe(5.0,.95,.2)
s('ab_foto',6.4,.3)
s('ab_estalo',9.16,.7); s('ab_misterio',9.2,.5)
for t in (9.96,10.76,11.16,11.56,11.96,12.16,12.36,12.56): s('ab_vibra',t,.35,.9,.3)
sobe(11.0,1.76,.5); grave(12.76,2,1,55); s('ab_estrondo',12.76,.8); s('ab_escapa',12.8,.5); s('ab_queda',13.6,.4)
s('ab_vup',15.9,.7); s('ab_vento',16.0,.6); grave(17.7,1.5,.8,50); s('ab_trovao',17.7,.5,.8)
for i in range(8): s('ab_soco',19.16+i*.4,.6,.9+.03*(i%3),(-1)**i*.3); grave(19.16+i*.4,.4,.4,85)
grave(22.36,2.2,1,50); s('ab_trovao',22.36,.8,.75); s('ab_mao',22.4,.5,.8); sobe(24.4,1.16,.5)
grave(25.56,1.4,.9); s('ab_titulo',25.56,.4)
for i in range(1,13): s('ab_vup',25.52+i*.8,.28,.9+.05*(i%4),(-1)**i*.4)
for i in range(8): s(['fogo','gelo','raio','corte','impacto','quebra','impacto','voo'][i],35.96+i*.405,.5); s('ab_letra',35.96+i*.405,.35,.9+i*.05)
s('anjo',39.2,.6); s('ab_vento',39.3,.4); grave(39.2,1.4,.7,70)
for i in range(8): s('ab_soco',42.4+i*.4,.4,1+.04*(i%3),(-1)**i*.4)
s('raio',45.6,.45); sobe(46.8,2.76,.8); s('ab_carrega',47.6,.6,.8); grave(49.56,3,1.2,52); s('ab_estrondo',49.56,.8); s('ab_titulo',49.56,.7); s('ab_cristal',50.2,.3)
fx=np.tanh(fx*.62)/1.0; fx/=max(1,np.abs(fx).max()/.9); sf.write('/home/claude/intro/fx.wav',fx,S)
import subprocess; subprocess.run(['ffmpeg','-v','error','-y','-i','/home/claude/intro/fx.wav','-c:a','libvorbis','-q:a','4','/home/claude/rw/jogo/som/intro_fx.ogg'])

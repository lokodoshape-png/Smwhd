# músicas do Labs → laço sem emenda: acha o compasso, corta num múltiplo de 4 e cruza a volta
import json,glob,os,subprocess,sys,numpy as np
J='/home/claude/rw/jogo/som/'; A='/home/claude/au16/'; os.makedirs(A,exist_ok=True); SR=44100
N={'COLINAS':'colinas','DESERTO':'deserto','GELO':'gelo','SOMBRA':'sombra','LAVA':'lava','CEU':'ceu','CRISTAL':'cristal','METAL':'metal','FINAL':'final','CYBER':'cyber','AGUA':'agua','CAVERNA':'caverna','CASTELO':'castelo','BONUS':'bonus','MAPA':'mapa','LOJA':'loja','RAINHA':'chefe_rainha'}
for c in 'TROLLZITO MONEYCOACH CLIMATICO TEORICO RAGEGAMER GURUZINHA HATERZINHO BOTNET TIKTRETA'.split(): N[c]='chefe_'+c.lower()
if 'baixa' in sys.argv:
    for f in glob.glob('/tmp/claude-tool-results/*/toolu_*.txt'):
        t=open(f).read()
        if '16-bit console' not in t or 'generation_links' not in t: continue
        d=json.loads(t); P={g['id']:g['prompt'] for g in d['generations']}
        for l in d['generation_links']: k=P[l['generation_id']].split('.')[0]; print(k,subprocess.run(['curl','-sfL','-o',A+N[k]+'.mp3',l['download_url']]).returncode,end='; ')
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
def forte(x): e=np.sqrt((x.mean(1)[:len(x)//4410*4410].reshape(-1,4410)**2).mean(1)); return np.sqrt((np.sort(e)[len(e)//4:]**2).mean())
def env(x):
    m=np.abs(np.diff(x.mean(1),prepend=0)); h=441; e=m[:len(m)//h*h].reshape(-1,h).mean(1); d=np.maximum(0,np.diff(np.log(e+1e-4),prepend=0)); return d
for n in sorted(set(N.values())):
    if not os.path.exists(A+n+'.mp3'): print('falta',n); continue
    x=le(A+n+'.mp3'); a=np.abs(x).max(1); i=np.argmax(a>.02); x=x[i:]; q=np.where(np.abs(x).max(1)>.01)[0]; x=x[:q[-1]+1]
    # melhor volta: o ponto lá na frente cujo trecho seguinte mais se parece com o começo (ritmo e som)
    E=env(x); S=np.abs(np.fft.rfft(x.mean(1)[:len(x)//2205*2205].reshape(-1,2205)*np.hanning(2205),axis=1))[:,:160]; S=np.log1p(S); w=60 # 3 s
    best=(-9,0)
    for ini in range(0,40,1): pass
    T=len(S); s0=S[2:2+w]; s0=(s0-s0.mean())/s0.std(); e0=E[10:10+300]; e0=(e0-e0.mean())/(e0.std()+1e-6)
    for t in range(int(T*.62),T-w-2):
        s=S[t+2:t+2+w]; s=(s-s.mean())/s.std(); c=(s*s0).mean()
        for f in range(-3,4):
            k=t*5+f+10; e=E[k:k+300]
            if len(e)<300: continue
            e=(e-e.mean())/(e.std()+1e-6); v=c+.8*(e*e0).mean()
            if v>best[0]: best=(v,(t*5+f)*441)
    fim=best[1]; h=int(.012*SR) # ajuste fino por correlação
    ref=x[2205:2205+22050].mean(1); cand=x[fim+2205-h:fim+2205+22050+h].mean(1); r=np.correlate(cand,ref,'valid'); fim+=int(r.argmax())-h
    cf=int(.09*SR); y=x[:fim].copy(); r=np.linspace(0,1,cf)[:,None]; y[:cf]=x[fim:fim+cf]*np.cos(r*np.pi/2)**2+x[:cf]*np.sin(r*np.pi/2)**2
    alvo=.180; g=alvo/forte(y); y=np.tanh(y*g*1.02)/1.02 if np.abs(y).max()*g>.95 else y*g
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','libvorbis','-q:a','4',A+n+'.ogg'],input=y.astype('f4').tobytes()); print(n,'volta',round(fim/SR,2),'parecido',round(best[0],2),'pico',round(float(np.abs(y).max()),2),os.path.getsize(A+n+'.ogg')//1024,'KB')

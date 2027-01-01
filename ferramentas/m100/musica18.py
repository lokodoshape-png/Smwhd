"""trilha dos mapas: Tanner Helland (CC BY 4.0). Acha um trecho que emenda em si mesmo, no tempo da musica, e poe tudo no mesmo volume."""
import sys,subprocess,numpy as np,soundfile as sf,os
from scipy.signal import stft
O='/home/claude/dl/fm/ogg/'; MI='/home/claude/dl/fm/midi/'; S='/home/claude/rw/jogo/som/'; SR=44100; SFT='/usr/share/sounds/sf2/FluidR3_GM.sf2'
def le(n):
    f=O+n+'.ogg'
    if not os.path.exists(f):
        subprocess.run(['fluidsynth','-ni','-q','-g','.5','-r',str(SR),'-T','wav','-F','/tmp/mm.wav',SFT,MI+n+'.mid'],check=True,capture_output=True); f='/tmp/mm.wav'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-ar',str(SR),'-ac','2','/tmp/m0.wav'],check=True); return sf.read('/tmp/m0.wav')[0]
def croma(x):
    f,t,Z=stft(x.mean(1)[::2],SR/2,nperseg=4096,noverlap=4096-1102); A=np.abs(Z); ok=(f>60)&(f<5000); b=np.round(12*np.log2(f[ok]/440)).astype(int); u=np.unique(b); M=np.stack([A[ok][b==k].sum(0) for k in u]); M=np.log1p(M*400); return M/(np.linalg.norm(M,axis=0)+1e-6), A.sum(0), 1102/(SR/2)
def laco(x,mn,mx,ini=0.0):
    M,en,h=croma(x); n=M.shape[1]; w=int(3.0/h); best=(-9,0,0); E=np.convolve(en,np.ones(w)/w,'same'); E/=np.median(E)
    for a in range(int(ini/h),n-int(mn/h)-w,int(.25/h)):
        for b in range(a+int(mn/h),min(a+int(mx/h),n-w),int(.1/h) or 1):
            s=(M[:,a:a+w:3]*M[:,b:b+w:3]).sum(0).mean()-.15*abs(np.log(E[a+w//2]/E[b+w//2]))+ .00025*(b-a)*h
            if s>best[0]: best=(s,a,b)
    s,a,b=best
    # afina a emenda na onda
    A=int(a*h*SR); B=int(b*h*SR); m=x.mean(1); r=m[A:A+SR//2]; B0=B-SR//10; c=[float(np.dot(r,m[B0+k:B0+k+len(r)])/(np.linalg.norm(m[B0+k:B0+k+len(r)])+1e-6)) for k in range(0,SR//5,8)]; B=B0+int(np.argmax(c))*8; return s,A,B
def faz(n,saida,mn=50,mx=95,ini=0.0,alvo=.11,f=None,q='2.6'):
    x=le(n); s,A,B=laco(x,mn,mx,ini); k=int(.35*SR); y=x[A:B].copy(); w=np.linspace(0,1,k)[:,None]; y[-k:]=y[-k:]*np.cos(w*np.pi/2)+x[max(0,A-k):A]*np.sin(w*np.pi/2) if A>=k else y[-k:]
    if f: y=f(np.vstack([y,y,y]))[len(y):2*len(y)]
    r=np.sqrt((y**2).mean()); y=np.tanh(y*alvo/r*1.05)/1.05; sf.write('/tmp/m1.wav',np.clip(y,-1,1),SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/m1.wav','-c:a','libvorbis','-q:a',q,S+'m_'+saida+'.ogg'],check=True)
    print(f'{saida:12s} {n:28s} semelhanca {s:.3f} {A/SR:.1f}-{B/SR:.1f}s = {len(y)/SR:.1f}s salto {abs(y[0]-y[-1]).max():.3f} pico {abs(y).max():.2f} {os.path.getsize(S+"m_"+saida+".ogg")//1024} KB',flush=True)
def agua(y):
    """a mesma musica vista de baixo d'agua: agudos abafados, ondulacao lenta e eco fundo"""
    from scipy.signal import butter,sosfilt
    t=np.arange(len(y))/SR; z=sosfilt(butter(2,1500,fs=SR,output='sos'),y,axis=0)*1.1+y*.10; d=(.006+.0045*np.sin(2*np.pi*.33*t))*SR; i=np.clip(np.arange(len(y))-d,0,len(y)-2); a=i.astype(int); g=(i-a)[:,None]; c=z[a]*(1-g)+z[a+1]*g; o=(z+c)*.5
    for dt,k in((.31,.34),(.62,.2),(.97,.12)): n=int(dt*SR); o[n:]+=o[:-n]*0+z[:-n][:, ::-1]*k
    return o*(1+.12*np.sin(2*np.pi*.21*t))[:,None]
if __name__=='__main__':
    L=[('Familiar Roads','mapa_1'),('King of the Desert','mapa_2'),('White Knight (remix of DragonFyre\'s original)','mapa_3'),('The Forest Awakes','mapa_4'),('Assault on Mist Castle','mapa_5'),('From Here','mapa_6'),('Crossroads','mapa_7'),('Clowns','mapa_8'),('Dark Knight','mapa_9'),('Syntheticity','mapa_10')]
    for n,s in L: faz(n,s)

"""bocas do menu (fases/boca.json) e trilha de voz da intro (som/intro_voz.ogg), a partir das falas novas"""
import json,glob,subprocess,numpy as np,librosa,soundfile as sf
R='/home/claude/rw/jogo/'
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
B=json.load(open(R+'fases/boca.json'))
for s in list(B):
    y,sr=librosa.load(R+f'som/voz/ricky_{h(s)}.ogg',sr=22050); hop=sr//30; r=librosa.feature.rms(y=y,frame_length=hop*2,hop_length=hop)[0]; c=librosa.feature.spectral_centroid(y=y,sr=sr,n_fft=2048,hop_length=hop)[0]; r=r/np.percentile(r,95); m=np.median(c[r>.2]); o=[]
    for a,b in zip(r,c): o.append('0' if a<.10 else '1' if a<.22 else '5' if b<m*.78 and a<.85 else '2' if b>m*1.25 else '4' if a>.72 else '3')
    for i in range(1,len(o)-1): # nada de boca que dura um quadro só
        if o[i]!=o[i-1] and o[i]!=o[i+1]: o[i]=o[i-1]
    B[s]=''.join(o)
json.dump(B,open(R+'fases/boca.json','w'),ensure_ascii=False)
A=json.load(open(R+'fases/abertura.json')); S=44100; V=np.zeros(int(54.6*S)); fim=[a[0] for a in A][1:]+[54.]
for i,a in enumerate(A):
    f=f'/home/claude/rw/voz/el/sai/intro_{h(a[2])}.ogg'; d=librosa.get_duration(path=f); cabe=min(fim[i]-a[0]-.15,3.4); te=max(1.,d/cabe)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',f'atempo={te:.3f},highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=3,aecho=0.8:0.5:45|95:0.10|0.06,loudnorm=I=-14:TP=-1.5:LRA=9','-ar','44100','-ac','1','/tmp/w.wav'],check=True)
    y,_=librosa.load('/tmp/w.wav',sr=S); k=int(a[0]*S); V[k:k+len(y)]+=y; a[1]=round(a[0]+len(y)/S,2); print(a)
json.dump(A,open(R+'fases/abertura.json','w'),ensure_ascii=False); sf.write('/home/claude/voz/intro_voz.wav',np.clip(V,-1,1),S); subprocess.run(['ffmpeg','-v','error','-y','-i','/home/claude/voz/intro_voz.wav','-c:a','libvorbis','-q:a','5',R+'som/intro_voz.ogg'])

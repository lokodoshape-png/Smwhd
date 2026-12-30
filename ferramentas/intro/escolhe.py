import librosa,numpy as np,soundfile as sf,glob,re,unicodedata,difflib,json,subprocess
from transformers import pipeline
P=pipeline('automatic-speech-recognition',model='openai/whisper-base')
L=["Era só mais uma live","até a Feiticeira invadir a transmissão","Dez mundos todos no escuro","E ela no trono de todos eles","Só que ela mexeu com o streamer errado","É hora de acender tudo de novo","Vem comigo chat"]
SL=[(6.25,2.85),(9.45,3.2),(16.2,2.9),(22.6,2.9),(25.75,3.0),(39.45,2.9),(46.0,2.4)]
N=lambda s:re.sub('[^a-z ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn'))
esc=[]
for i,t in enumerate(L):
    best=None
    for f in sorted(glob.glob(f'ab/M_{i}_*.wav')):
        y,s=librosa.load(f,sr=24000); y,_=librosa.effects.trim(y,top_db=34); z=librosa.resample(y,orig_sr=24000,target_sr=16000); T=P({'array':z,'sampling_rate':16000},generate_kwargs={'language':'portuguese','task':'transcribe'})['text']; r=difflib.SequenceMatcher(None,N(t),N(T)).ratio()
        p,_,_=librosa.pyin(z,fmin=60,fmax=450,sr=16000); p=p[~np.isnan(p)]; semi=12*np.log2(p/np.median(p)); amp=np.percentile(semi,95)-np.percentile(semi,5); d=len(y)/24000; n=r*2+min(amp,16)/16-max(0,d-SL[i][1])*1.2
        print(i,f[-5],round(r,2),'dur',round(d,2),'melodia',round(float(amp),1),'tom',int(np.median(p)),'|',T)
        if best is None or n>best[0]: best=(n,f,y)
    esc.append(best[1]); sf.write(f'v_{i}.wav',best[2],24000)
print(esc)
S=44100; V=np.zeros(int(54.6*S))
for i,(t,mx) in enumerate(SL):
    d=librosa.get_duration(path=f'v_{i}.wav'); k=.93; te=max(1.0,min(1.15,d/mx)); subprocess.run(['ffmpeg','-v','error','-y','-i',f'v_{i}.wav','-af',f'asetrate=24000*{k},aresample=44100,atempo={te/k:.4f},highpass=f=75,equalizer=f=170:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=3.5:attack=6:release=110:makeup=5,aecho=0.8:0.55:42|95:0.13|0.08,loudnorm=I=-14:TP=-1.5:LRA=9','-ar','44100','-ac','1',f'w_{i}.wav'],check=True)
    y,_=librosa.load(f'w_{i}.wav',sr=S); a=int(t*S); V[a:a+len(y)]+=y; print(i,t,round(t+len(y)/S,2))
sf.write('intro_voz.wav',np.clip(V,-1,1),S); subprocess.run(['ffmpeg','-v','error','-y','-i','intro_voz.wav','-c:a','libvorbis','-q:a','5','/home/claude/rw/jogo/som/intro_voz.ogg'])

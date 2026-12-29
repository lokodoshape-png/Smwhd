"""falas novas da 0.9.8: 2 tomadas, fica a que se entende melhor"""
import sys,torch,random,numpy as np,soundfile as sf,librosa,json,os,difflib,re,unicodedata,subprocess
sys.path.insert(0,'/home/claude/cbx/sp'); torch.set_num_threads(2)
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
R='/home/claude/rw/'; O=R+'jogo/som/voz/'; B=R+'voz/bruto98/'; os.makedirs(B,exist_ok=True)
H=json.load(open(R+'jogo/fases/historia.json')); F=json.load(open(R+'jogo/fases/falas.json')); L=[]
for k,p in H.items():
    for x in p:
        if x[0]=='fala' and x[1] in('ricky','moneycoach','tiktreta') and x[2].strip('. '): L.append((x[1],x[2]))
for q in('moneycoach','tiktreta'): L+=[(q,t) for t in F[q]['marcos']+F[q]['luta']]
m=open(R+'jogo/src/ui/menu_principal.gd').read(); L+=[('ricky',t) for t in re.findall(r'"([^"]+)"',re.search(r'const FALA := \{(.*)\}',m)[1])[1::2]]
L=[x for x in dict.fromkeys(L) if not os.path.exists(f'{O}{x[0]}_{h(x[1])}.ogg')]; L.sort(key=lambda x:x[0]); print(len(L),'falas',flush=True)
D=lambda t:t.replace('TIKTRETA','Tíqui-Treta').replace('live','laivi').replace('masterclass','másterclés').replace('streamer','istrímer')
if L:
    from src.chatterbox.mtl_tts import ChatterboxMultilingualTTS
    M=ChatterboxMultilingualTTS.from_pretrained('cpu'); ul=None
    for c,t in L:
        ref,ex,cf={'ricky':('ricky',.75,.35),'moneycoach':('moneycoach',.8,.35),'tiktreta':('trollzito',.95,.3)}[c]
        if ul!=c: M.prepare_conditionals(f'{R}voz/ref/{ref}.wav',exaggeration=ex); ul=c
        for s in range(int(os.environ.get('TOM','1'))):
            a=f'{B}{c}_{h(t)}_{s}.wav'
            if os.path.exists(a): continue
            q=h(t)%9999+s*31; torch.manual_seed(q); random.seed(q); np.random.seed(q); tx=D(t); tx=tx if not tx.isupper() else tx.capitalize()
            with torch.inference_mode(): w=M.generate(tx,language_id='pt',exaggeration=ex,temperature=.75,cfg_weight=cf).squeeze(0).numpy()
            sf.write(a,w,M.sr); print(c,s,t[:40],round(len(w)/M.sr,1),flush=True)
    del M
    from transformers import pipeline
    P=pipeline('automatic-speech-recognition',model='openai/whisper-base'); N=lambda s:re.sub(r'[^a-z ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn'))
    S='silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,'; pi=lambda k:f'asetrate=24000*{k},aresample=44100,atempo={1/k:.4f}'
    for c,t in L:
        best=None
        for s in range(int(os.environ.get('TOM','1'))):
            a=f'{B}{c}_{h(t)}_{s}.wav'
            if not os.path.exists(a): continue
            w,sr=librosa.load(a,sr=16000); T=P({'array':w,'sampling_rate':16000},generate_kwargs={'language':'portuguese','task':'transcribe'})['text']; n=difflib.SequenceMatcher(None,N(t),N(T)).ratio()-max(0,len(w)/16000-len(t)*.1-1.6)*.2
            if best is None or n>best[0]: best=(n,a,T)
        fx={'ricky':'aresample=44100,highpass=f=80,treble=g=1.5','moneycoach':pi(1.03)+',highpass=f=120,treble=g=3'}.get(c); o=f'{O}{c}_{h(t)}.ogg'; fim=',loudnorm=I=-15:TP=-1.5:LRA=7,apad=pad_dur=0.08'
        if c=='tiktreta': cmd=['-filter_complex',f'[0:a]{S}asplit=3[a][b][d];[a]{pi(1.42)},volume=.75,adelay=14[x];[b]{pi(.80)},bass=g=5:f=110[y];[d]{pi(1.02)},volume=.5,aphaser=speed=.8[z];[x][y][z]amix=inputs=3:normalize=0,aecho=.8:.45:42:.2{fim}[o]','-map','[o]']
        else: cmd=['-af',S+fx+fim]
        subprocess.run(['ffmpeg','-v','error','-y','-i',best[1],*cmd,'-ac','1','-ar','32000','-c:a','libvorbis','-q:a','3',o],check=True); print('OK' if best[0]>.6 else 'RUIM',round(best[0],2),c,t[:44],'|',best[2][:60],flush=True)
print('FIMVOZ',flush=True)

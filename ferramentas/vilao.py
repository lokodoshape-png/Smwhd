import sys,torch,random,numpy as np,soundfile as sf,librosa
sys.path.insert(0,'/home/claude/cbx/sp'); torch.set_num_threads(2)
from src.chatterbox.mtl_tts import ChatterboxMultilingualTTS
M=ChatterboxMultilingualTTS.from_pretrained('cpu')
from transformers import pipeline
import difflib,re,unicodedata
L=lambda s:re.sub(r'[^a-z ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn'))
V=[('tik','teorico','Hehehe... Tão todos felizes, né?',.75,.35),('treta','trollzito','Isso... é o que veremos.',.7,.3)]
G=[]
for c,r,t,ex,cf in V:
    M.prepare_conditionals(f'/home/claude/rw/voz/ref/{r}.wav',exaggeration=ex)
    for s in range(4):
        torch.manual_seed(50+s); random.seed(50+s); np.random.seed(50+s)
        with torch.inference_mode(): w=M.generate(t,language_id='pt',exaggeration=ex,temperature=.8,cfg_weight=cf).squeeze(0).numpy()
        G.append((c,s,t,w,M.sr)); print(c,s,len(w)/M.sr,flush=True)
del M; P=pipeline('automatic-speech-recognition',model='openai/whisper-base'); B={}
for c,s,t,w,sr in G:
    o=P({'array':librosa.resample(w,orig_sr=sr,target_sr=16000),'sampling_rate':16000},generate_kwargs={'language':'portuguese','task':'transcribe'})['text']; alvo=L(t.replace('Hehehe...','')); n=difflib.SequenceMatcher(None,alvo,L(o)).ratio()-max(0,len(w)/sr-4.5)*.2; print(c,s,round(n,2),round(len(w)/sr,1),o,flush=True)
    if c not in B or n>B[c][0]: B[c]=(n,w,sr)
for c,(n,w,sr) in B.items(): sf.write(f'/home/claude/rw/voz/bruto/vilao_{c}.wav',w,sr)

"""Regrava as falas da abertura: varias tomadas, fica a mais expressiva entre as que se entendem"""
import sys,torch,random,numpy as np,soundfile as sf,librosa,json,os,difflib,re,unicodedata
sys.path.insert(0,'/home/claude/cbx/sp'); torch.set_num_threads(2)
from src.chatterbox.mtl_tts import ChatterboxMultilingualTTS
L=lambda s:re.sub(r'[^a-z ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn'))
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
A=[('Opa, opa! Tô caindooooo!','Ôpa! Ôpa, ôpa, ôpa... eu tô caindooooo!',1.2,4),('Selfie!','Olha a sélfi, galera!',1.0,3),('Ei! Volta aquiiiii!','Ei! Eeei! Volta aquiiii!',1.2,2),('O quêêêêê?!','Hã?! O quêêêê?!',1.2,2),('Agora é pessoal!','Ah, é?! Agora... é pessoal!',1.0,2),('Ricky World!','Ricky World!',1.1,2)]
H=json.load(open('/home/claude/rw/jogo/fases/historia.json')); R={x[1]:x[2] for x in json.load(open('/home/claude/rw/voz/ricky.json')) if x[0]=='ricky'}
for p in H['abertura']:
    if p[0]=='fala' and p[1]=='ricky': A.append((p[2],R[p[2]],.95,1))
A.append(('Nuvem! Pula de novo no ar e cria uma nuvem pra pisar.','Nuvem! Pula de novo no ar e cria uma nuvem pra pisar!',.7,1))
M=ChatterboxMultilingualTTS.from_pretrained('cpu'); G=[]; ue=None
for o,t,ex,n in A:
    if ue!=ex: M.prepare_conditionals('/home/claude/rw/voz/ref/ricky.wav',exaggeration=ex); ue=ex
    for s in range(n):
        arq=f'/home/claude/cbx/tom/{h(o)}_{s}.npy'; os.makedirs('/home/claude/cbx/tom',exist_ok=True)
        if os.path.exists(arq): G.append((o,t,s,np.load(arq),M.sr)); continue
        q=300+s*7+len(o); torch.manual_seed(q); random.seed(q); np.random.seed(q)
        with torch.inference_mode(): w=M.generate(t,language_id='pt',exaggeration=ex,temperature=.9,cfg_weight=.28).squeeze(0).numpy()
        np.save(arq,w); G.append((o,t,s,w,M.sr)); print('G',o[:30],s,round(len(w)/M.sr,1),flush=True)
del M
from transformers import pipeline
P=pipeline('automatic-speech-recognition',model='openai/whisper-base'); B={}
for o,t,s,w,sr in G:
    x,_=librosa.effects.trim(w,top_db=38); T=P({'array':librosa.resample(x,orig_sr=sr,target_sr=16000),'sampling_rate':16000},generate_kwargs={'language':'portuguese','task':'transcribe'})['text']; n=difflib.SequenceMatcher(None,L(t),L(T)).ratio()
    f0,v,_=librosa.pyin(x,fmin=70,fmax=600,sr=sr,frame_length=1024); f=f0[~np.isnan(f0)]; em=float(np.std(12*np.log2(f/np.median(f)))) if len(f)>5 else 0; d=len(x)/sr; nota=min(n,.8)*1.6+min(em,7)*.12-max(0,d-(len(t)*.095+1.6))*.35
    print('N',round(nota,2),'texto',round(n,2),'tom',round(em,1),round(d,1),'s',o[:26],'|',T.strip()[:60],flush=True)
    if o not in B or nota>B[o][0]: B[o]=(nota,x,sr)
for o,(n,x,sr) in B.items():
    if 'caind' in o: # na queda a voz desce de tom e some
        k=int(len(x)*.62); a,b=x[:k].copy(),x[k:]; m=int(len(b)*1.5); sp=np.linspace(1.0,.62,m); pos=np.cumsum(sp); pos=pos/pos[-1]*(len(b)-1); b=np.interp(pos,np.arange(len(b)),b)*np.linspace(1,.25,m); z=min(240,len(a),len(b)); a[-z:]=a[-z:]*np.linspace(1,0,z)+b[:z]*np.linspace(0,1,z); x=np.concatenate([a,b[z:]])
    sf.write(f'/home/claude/rw/voz/bruto/ricky_h{h(o)}.ogg',x,sr,format='OGG',subtype='VORBIS')
print('PRONTO',flush=True)

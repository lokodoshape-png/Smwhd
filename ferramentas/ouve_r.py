import json,difflib,re,unicodedata,librosa,torch,os
from transformers import pipeline
torch.set_num_threads(2); P=pipeline('automatic-speech-recognition',model='openai/whisper-base'); L=lambda s:re.sub(r'[^a-z0-9 ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn'))
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
r=0
for c,t,x,_ in json.load(open('/home/claude/rw/voz/ricky.json')):
    f=f'/home/claude/rw/voz/bruto/{c}_h{h(t)}.ogg'; a,_=librosa.load(f,sr=16000); o=P({'array':a,'sampling_rate':16000},generate_kwargs={'language':'portuguese','task':'transcribe'})['text']; n=difflib.SequenceMatcher(None,L(t),L(o)).ratio()
    if n<.62 and len(t)>14 or len(a)/16000>len(t)*.14+3.0: print('RUIM',round(n,2),round(len(a)/16000,1),c,t,'|',o.strip()[:70],flush=True); os.rename(f,f+f'.r{r}'); r+=1
print('TOTAL RUINS',r)

from cb import *
import librosa,json,random
from transformers import pipeline
M=modelo(); L=[("Era só mais uma laive...",.7),("até a Feiticeira invadir a transmissão!",1.1),("Dez mundos... todos no escuro.",.7),("E ela... no trono de todos eles.",.8),("Só que ela mexeu com o istrímer errado!",1.2),("É hora de acender tudo de novo!",1.2),("Vem comigo, tchéti!",1.3)]
import os
for nome,ref in [('M','/home/claude/rw/voz/ref/ricky')]:
    for i,(l,ex) in enumerate(L):
        for s in range(4):
            o=f'ab/{nome}_{i}_{s}.wav'
            if os.path.exists(o): continue
            torch.manual_seed(100*s+i+5); random.seed(s); np.random.seed(s); w=M.generate(l,'pt',audio_prompt_path=ref+'.wav',exaggeration=ex,cfg_weight=(.45 if s%2 else .3),temperature=.8).squeeze().numpy(); sf.write(o,w,M.sr); print('F',o,round(len(w)/M.sr,2),flush=True)
print('PRONTO')

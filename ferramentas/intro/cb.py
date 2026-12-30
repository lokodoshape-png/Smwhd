import sys,json,time,torch,soundfile as sf,numpy as np
from pathlib import Path
import chatterbox.mtl_tts as m
from safetensors.torch import load_file
torch.set_num_threads(2)
def modelo():
    d=Path('/home/claude/voz/cb'); ve=m.VoiceEncoder(); ve.load_state_dict(torch.load(d/'ve.pt',map_location='cpu',weights_only=True))
    t3=m.T3(m.T3Config.multilingual()); r=t3.load_state_dict(load_file(d/'t3_mtl23ls_v3.safetensors'),strict=False); print('t3',r)
    s=m.S3Gen(); r=s.load_state_dict(load_file(d/'s3gen_v3.safetensors'),strict=False); print('s3',str(r)[:300])
    return m.ChatterboxMultilingualTTS(t3.eval(),s.eval(),ve.eval(),m.MTLTokenizer(str(d/'grapheme_mtl_merged_expanded_v1.json')),'cpu')
if __name__=='__main__':
    M=modelo(); L=["Ela apagou a luz de todos os mundos?","Então eu vou lá buscar, uma por uma.","Bora! Hoje essa live não cai!","Ei, Feiticeira! Olha pra cá!"]
    for v in sys.argv[1:]:
        o=[]
        for l in L:
            t=time.time(); torch.manual_seed(7); w=M.generate(l,'pt',audio_prompt_path=f's_{v}.wav',exaggeration=.6,cfg_weight=.4).squeeze().numpy(); print(v,len(w)/M.sr,time.time()-t,flush=True); o+=[w,np.zeros(int(M.sr*.4),'f4')]
        sf.write(f'c_{v}.wav',np.concatenate(o),M.sr)

"""passa as falas gravadas para voz de homem: baixa o tom e alarga a garganta (formantes). Só aceita se a medida cair na faixa masculina"""
import parselmouth,numpy as np,subprocess,json,os,sys,glob; from parselmouth.praat import call
sys.path.insert(0,'/home/claude/rw/tools'); from tom_vozes import mede,h
J='/home/claude/rw/jogo/'; B='/home/claude/rw/voz/subs/'; F=json.load(open(J+'fases/falas.json'))
ALVO=dict(cogumelo=(98,.80,.70),escaravelho=(112,.90,.70),pinguim=(122,.88,.75),lanterna=(84,.75,.70),caranguejo=(116,.74,.75),quartzo=(74,.82,.70),vigia=(108,.80,.65)) # tom mediano, garganta, variação
fx={'lanterna':'aecho=0.8:0.7:90|170:0.22|0.12,','quartzo':'bass=g=3:f=110,'}
R=[]
for k,(t0,fo,va) in ALVO.items():
    d=F[k]
    for t in dict.fromkeys(d['marcos']+d['luta']):
        w=B+f'{k}_{h(t)}.wav'; s=parselmouth.Sound(w); s=s.convert_to_mono() if s.n_channels>1 else s; s.scale_peak(.7); a=mede(w); n=t0*(1.25 if a[0]>250 else 1.0) # grito continua um pouco mais alto que a fala calma
        z=call(s,'Change gender',70,600,fo,n,va,1.0); o=f'/tmp/eg_{k}.wav'; z.save(o,'WAV'); S=J+f'som/voz/{k}_{h(t)}.ogg'
        af='silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,highpass=f=50,'+fx.get(k,'')+'acompressor=threshold=-21dB:ratio=2.2:attack=8:release=140,loudnorm=I=-16:TP=-1.5:LRA=11'
        subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-af',af,'-ar','44100','-ac','1','-c:a','libvorbis','-q:a','4',S],check=True); m=mede(S); R.append((k,a,m,t))
for k in ALVO:
    q=[r for r in R if r[0]==k]; A=np.median([r[1][0] for r in q]); M=np.median([r[2][0] for r in q]); mx=max(r[2][0] for r in q); f3=np.median([r[2][3] for r in q]); print(f'{k:12s} tom {A:.0f} -> {M:.0f} Hz (fala mais aguda {mx:.0f}), F3 {np.median([r[1][3] for r in q]):.0f} -> {f3:.0f}', 'OK' if mx<175 and f3<2750 else 'RUIM')

"""mede o tom (Hz) e o tamanho da garganta (formantes) de cada fala: homem adulto fica em geral entre 75 e 165 Hz; acima disso soa feminino ou infantil"""
import parselmouth,numpy as np,json,glob,os,sys
J='/home/claude/rw/jogo/'; F=json.load(open(J+'fases/falas.json'))
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
def mede(f):
    import subprocess; w=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','22050','-f','s16le','-'],capture_output=True).stdout; s=parselmouth.Sound(np.frombuffer(w,np.int16)/32768.,22050); p=s.to_pitch_ac(time_step=.01,pitch_floor=55,pitch_ceiling=500); x=p.selected_array['frequency']; v=x[x>0]
    fo=s.to_formant_burg(maximum_formant=5500); T=p.xs()[x>0]; F_=[np.nanmedian([fo.get_value_at_time(k,t) for t in T[::3]]) for k in(1,2,3,4)] if len(T) else [0]*4
    return (float(np.median(v)) if len(v) else 0, float(np.percentile(v,15)) if len(v) else 0, float(np.percentile(v,85)) if len(v) else 0, F_[2],F_[3])
if __name__=='__main__':
    so=sys.argv[1:]
    for k,d in F.items():
        if so and k not in so: continue
        L=list(dict.fromkeys(d['marcos']+d['luta'])); R=[]
        for t in L:
            f=J+f'som/voz/{k}_{h(t)}.ogg'
            if not os.path.exists(f): print('SEM',k,t[:40]); continue
            R.append((mede(f),t))
        print(f'== {k:12s} tom mediano {np.median([r[0][0] for r in R]):.0f} Hz | F3 {np.median([r[0][3] for r in R]):.0f} F4 {np.median([r[0][4] for r in R]):.0f}')
        for (m,a,b,f3,f4),t in R: print(f'   {m:4.0f} ({a:.0f}-{b:.0f}) F3 {f3:.0f} F4 {f4:.0f}  {t[:60]}')

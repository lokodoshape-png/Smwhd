"""Vozes dos chefes: pega as falas geradas, da o carater de cada um (grave, robo, eco) e grava em som/voz/<chefe>_<hash do texto>.ogg"""
import json,glob,base64,subprocess,os,sys,shutil
J='/home/claude/rw/jogo/som/voz/'; V='/home/claude/rw/voz/'; os.makedirs(J,exist_ok=True); os.makedirs(V+'bruto',exist_ok=True)
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
D=json.load(open(V+'falas.json')); T=json.load(open(V+'tts.json'))
def pitch(k): return f'asetrate=24000*{k},aresample=44100,atempo={1/k:.4f}'
FX={'trollzito':pitch(.86)+',bass=g=4:f=110,acompressor=threshold=-20dB:ratio=4,aecho=.8:.5:18:.18',
'moneycoach':pitch(1.03)+',highpass=f=120,treble=g=3',
'climatico':pitch(.93)+',aecho=.8:.6:60|110:.22|.12',
'teorico':pitch(1.06)+',highpass=f=110',
'ragegamer':pitch(.87)+',bass=g=4:f=100,acompressor=threshold=-22dB:ratio=5,aecho=.8:.6:25:.22',
'guruzinha':pitch(1.08)+',treble=g=2',
'haterzinho':pitch(.92)+',highpass=f=140,aecho=.8:.7:45|90:.30|.18',
'botnet':pitch(.90)+',afftfilt=real=\'hypot(re,im)*sin(0)\':imag=\'hypot(re,im)*cos(0)\':win_size=512:overlap=0.75,highpass=f=160,aecho=.8:.6:12:.25',
'rainha':pitch(1.0)+',aecho=.8:.4:40:.10','rainhaf':pitch(.88)+',bass=g=4:f=120,aecho=.8:.6:50|95:.28|.16'}
M={}
for a in sorted(glob.glob('/tmp/claude-tool-results/*/*.txt'),key=os.path.getmtime):
    try: L=json.load(open(a))
    except Exception: continue
    if not(isinstance(L,list) and L and 'ogg' in L[0]): continue
    for x in L:
        for c,t in T.items():
            if x['t'] in t and (c,t.index(x['t'])) and (x.get('n') is None or t[x['n']]==x['t'] if x.get('n') is None or x['n']<len(t) else False):
                k=(c,t.index(x['t'])); 
                if k not in M or x['nota']>M[k]['nota']: M[k]=x
for (c,i),x in M.items(): open(V+f'bruto/{c}_{i}.ogg','wb').write(base64.b64decode(x['ogg']))
falta={}
for c,L in D.items():
    for i,t in enumerate(L):
        b=V+f'bruto/{c}_{i}.ogg'
        if not os.path.exists(b): falta.setdefault(c,[]).append(i); continue
        o=J+f'{c}_{h(t)}.ogg'
        ids=[c]+(['vitamina'] if c=='rainha' else [])
        subprocess.run(['ffmpeg','-v','error','-y','-i',b,'-af','silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,'+FX[c]+',loudnorm=I=-15:TP=-1.5:LRA=7,apad=pad_dur=0.08','-ac','1','-ar','32000','-c:a','libvorbis','-q:a','3',o],check=True)
        if c=='rainha': shutil.copy(o,J+f'vitamina_{h(t)}.ogg')
print('falta',falta,'| notas baixas',[(k,round(x['nota'],2),x['ouviu']) for k,x in M.items() if x['nota']<.75]); print(len(os.listdir(J)),sum(os.path.getsize(J+f) for f in os.listdir(J))//1024,'KB')

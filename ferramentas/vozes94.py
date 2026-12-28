"""Vozes do Ricky, Rickanjo, gritos do Trollzito e esquilos -> som/voz/<quem>_<hash>.ogg e som/tz_*.ogg"""
import json,subprocess,os,shutil
R='/home/claude/rw/'; J=R+'jogo/som/voz/'
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
P=lambda k:f'asetrate=24000*{k},aresample=44100,atempo={1/k:.4f}'
FX={'ricky':'aresample=44100,highpass=f=80,treble=g=1.5','rickanjo':P(.97)+',aecho=.8:.6:55|110:.25|.14','trollzito':P(.86)+',bass=g=4:f=110,acompressor=threshold=-20dB:ratio=4,aecho=.8:.5:18:.18','tik':P(1.55)+',highpass=f=160,treble=g=3,aecho=.8:.4:30:.12','treta':P(1.26)+',bass=g=3:f=180,acompressor=threshold=-22dB:ratio=5,aecho=.8:.5:42:.18'}
W={'LIXO!':'lixo','NOOB!':'noob','FLOPOU!':'flopou','RUIM!':'ruim','CHATO!':'chato','PERDEU!':'perdeu'}
S='silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,'; falta=[]
G=[(c,t) for c,t,_,_ in json.load(open(R+'voz/ricky.json'))]
for c,t in G:
    b=f'{R}voz/bruto/{c}_h{h(t)}.ogg'
    if t.startswith('Seja bem-vindo'): subprocess.run(['ffmpeg','-v','error','-y','-t','3.55','-i',R+'voz/ref/ricky.wav',b],check=True)
    if not os.path.exists(b): falta.append(t); continue
    o=R+f'jogo/som/tz_{W[t]}.ogg' if t in W else J+f'{c}_{h(t)}.ogg'
    subprocess.run(['ffmpeg','-v','error','-y','-i',b,'-af',S+FX[c]+',loudnorm=I=-15:TP=-1.5:LRA=7,apad=pad_dur=0.08','-ac','1','-ar','32000','-c:a','libvorbis','-q:a','3',o],check=True)
print('falta',falta,len(os.listdir(J)))

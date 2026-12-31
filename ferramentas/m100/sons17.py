"""sons próprios de cada transformação, montados com os sons do jogo; todos começam na hora e têm o mesmo volume"""
import subprocess,numpy as np,json
D='/home/claude/rw/jogo/som/'; R=44100
def le(n,tom=1.0):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+n+'.ogg','-af',f'asetrate={int(44100*tom)},aresample=44100','-ar','44100','-ac','1','-f','f32le','-'],capture_output=True).stdout,'f4').copy()
    k=np.argmax(np.abs(a)>np.abs(a).max()*.10); return a[max(0,k-60):]
def mix(o,dur,*p):
    n=int(dur*R); s=np.zeros(n)
    for a,v,t in p:
        k=int(t*R); a=a[:n-k]; s[k:k+len(a)]+=a/np.abs(a).max()*v
    f=int(min(.35*dur,.25)*R); s[-f:]*=np.linspace(1,0,f)**1.5
    s=np.tanh(s/np.abs(s).max()*1.7); s*=.92/np.abs(s).max(); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','44100','-ac','1','-i','-','-c:a','libvorbis','-q:a','5',D+o+'.ogg'],input=s.astype('f4').tobytes(),check=True)
L=le
mix('tr_fogo',.6,(L('mt_fogo'),1,0),(L('asa',.7),.7,0),(L('voo',.8),.4,.02)); mix('tr_gelo',.55,(L('mt_gelo',1.1),1,0),(L('asa',1.3),.45,0),(L('ab_cristal',1.5),.35,.03))
mix('tr_raio',.5,(L('mt_raio',1.1),1,0),(L('raio'),.6,0),(L('mini_tiro',.7),.25,0)); mix('tr_bolha',.5,(L('mt_bolha'),1,0),(L('cospe',1.2),.5,0)); mix('tr_nuvem',.7,(L('mt_vento'),1,0),(L('asa',.6),.7,0),(L('ab_nuvem'),.4,.05))
mix('tr_pena',.45,(L('pena'),1,0),(L('mt_luz',1.3),.5,0)); mix('tr_golpe',.28,(L('bica'),1,0),(L('asa',1.2),.6,0)); mix('tr_broca',.45,(L('bica',.8),.7,0),(L('mt_pedra',.9),1,.03),(L('mt_estala',.7),.4,.03))
mix('tr_desliza',.6,(L('ab_desliza',1.2),1,0),(L('asa',.8),.5,0)); mix('tr_passo_m',.2,(L('pisa',.7),1,0),(L('mt_estala',.55),.35,0)); mix('tr_passo_g',.4,(L('mt_pisao',.6),1,0),(L('pousa',.6),.5,0)); mix('tr_escada',.14,(L('pousa',1.5),1,0),(L('mt_estala',1.2),.15,0))
mix('tr_raspa',.24,(L('ab_desliza',.9),1,0)); mix('tr_plana',.75,(L('voo',.7),1,0),(L('asa',.6),.7,0)); mix('tr_asas',.45,(L('asa',.6),1,0),(L('asa',.75),.6,.12)); mix('tr_flutua',.7,(L('mt_vento',.8),1,0)); mix('tr_quica',.16,(L('mt_fogo',1.6),1,0),(L('pousa',1.3),.6,0))
for n in ('pula','bica','cospe','ab_vup','ab_nuvem','voo','fogo'): a=L(n); mix(n,len(a)/R,(a,1,0)) # sem silêncio no começo: o som sai junto com o aperto

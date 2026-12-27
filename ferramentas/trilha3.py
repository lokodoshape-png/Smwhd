"""Trilha completa do Ricky World. Tudo original: melodias escritas a mao, com o Tema do Ricky voltando em cada mundo.
Cada musica sai em duas camadas do mesmo tamanho: m_X.ogg (exploracao) e m_X_a.ogg (acao: bateria, metais, baixo dobrado).
Banco de sons FluidR3 GM (licenca MIT). Uso: trilha3.py [nomes]"""
import mido,subprocess,numpy as np,random,sys,os,json
from scipy.signal import fftconvolve,butter,sosfilt
from trilha import mel,acorde,nota,NN
import trilha2
from trilha2 import BAT,BX,CP
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; OUT='../jogo/som/'; SR=44100
_r=np.random.default_rng(7); _n=int(1.5*SR); _e=np.exp(-np.arange(_n)/SR*4.2)[:,None]; IR=sosfilt(butter(2,[220,5200],'band',fs=SR,output='sos'),_r.normal(0,1,(_n,2)),axis=0)*_e; IR[:int(.012*SR)]=0; IR/=np.sqrt((IR**2).sum(0))
class M3:
    def __init__(s,bpm,beats,sem): s.bpm=bpm; s.t=beats; s.r=random.Random(sem); s.v=[]; s.can={}; s.cfg={}
    def inst(s,nm,p,v=100,pan=64,rev=40,cho=8,ac=False): c=[k for k in range(16) if k!=9][len(s.can)]; s.can[nm]=c; s.cfg[nm]=(p,v,pan,rev,cho,ac)
    def poe(s,nm,t,n,d,v=95,ac=None,h=.007):
        if t>=s.t: return
        b=nm=='bat'; s.v.append((max(0,t+s.r.uniform(-h,h)),9 if b else s.can[nm],int(n),max(.05,d),int(max(1,min(127,v+s.r.uniform(-5,5)))),(s.cfg[nm][5] if not b else True) if ac is None else ac))
    def som(s,ac,laco):
        m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); cc=lambda c,k,v:mido.Message('control_change',channel=c,control=k,value=v); ev=[(0,0,cc(9,91,26))]
        for nm,(p,v,pan,rev,cho,_) in s.cfg.items(): c=s.can[nm]; ev+=[(0,0,mido.Message('program_change',channel=c,program=p)),(0,0,cc(c,7,v)),(0,0,cc(c,10,pan)),(0,0,cc(c,91,rev)),(0,0,cc(c,93,cho))]
        for k in range(2 if laco else 1):
            for t,c,n,d,v,a in s.v:
                if a!=ac: continue
                q=int((t+k*s.t)*480); ev+=[(q,2,mido.Message('note_on',channel=c,note=max(0,min(127,n)),velocity=v)),(int(q+d*480),1,mido.Message('note_off',channel=c,note=max(0,min(127,n))))]
        ev.append((int((s.t*(2 if laco else 1)+4)*480),3,cc(0,7,100))); ev.sort(key=lambda e:(e[0],e[1])); tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(s.bpm))); u=0
        for a,_,e in ev: tr.append(e.copy(time=a-u)); u=a
        f=f'/tmp/t3_{os.getpid()}'; m.save(f+'.mid'); subprocess.run(['fluidsynth','-ni','-q','-g','.5','-r',str(SR),'-T','raw','-O','s16','-F',f+'.raw',SF,f+'.mid'],check=True,capture_output=True); x=np.fromfile(f+'.raw','<i2').reshape(-1,2).astype(np.float32)/32768; return x
    def salva(s,nome,laco=True,alvo=.125):
        L=int(round(s.t*60/s.bpm*SR)); tem=any(v[5] for v in s.v) and any(not v[5] for v in s.v); S=[]
        for ac in((False,True) if tem else (any(v[5] for v in s.v),)):
            x=s.som(ac,laco); x=x[:L*2+SR] if laco else x[:L+2*SR]; x=sosfilt(butter(2,32,'high',fs=SR,output='sos'),x,axis=0); w=np.stack([fftconvolve(x[:,c],IR[:,c])[:len(x)] for c in(0,1)],1); x=x+w*(.10 if not ac else .06)
            md=x.mean(1,keepdims=True); sd=x-md; x=md+sd*1.25; ar=sosfilt(butter(1,5200,'high',fs=SR,output='sos'),x,axis=0); x=x+ar*.32
            if laco: k=int(.05*SR); f=np.linspace(0,1,k)[:,None]; y=x[L:2*L].copy(); y=np.vstack([y,np.zeros((max(0,L-len(y)),2))]); y[-k:]=y[-k:]*(1-f)+x[L-k:L]*f; x=y
            S.append(x)
        soma=sum(S); q=SR//20; e=np.sqrt(np.convolve((soma**2).mean(1),np.ones(q)/q,'same')+1e-9); lim=np.percentile(e,70); g=np.minimum(1,(lim/np.maximum(e,1e-6))**.38)[:,None]; g=g*alvo/np.sqrt(((soma*g)**2).mean()); pk=np.abs(soma*g).max(); 
        for i,x in enumerate(S):
            y=x*g; y=np.tanh(y*1.15)/1.05; 
            if not laco: z=np.abs(y).max(1)>.0015; y=y[:len(y)-int(np.argmax(z[::-1]))]
            n=nome+('_a' if i else ''); f=f'/tmp/t3_{os.getpid()}.wav'; import soundfile; soundfile.write(f,np.clip(y,-1,1),SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-c:a','libvorbis','-q:a','3.2' if i==0 else '2.2',OUT+'m_'+n+'.ogg'],check=True)
            print(n,round(len(y)/SR,1),'s rms',round(float(np.sqrt((y**2).mean())),3),'pico',round(float(np.abs(y).max()),2),'emenda',round(float(np.abs(y[0]-y[-1]).max()),4) if laco else '',flush=True)
# ------------------------------------------------ Tema do Ricky (em do): volta transposto em todas as musicas
TR=("G4:.5 C5:.5 D5:.5 E5:1 G5:.5 E5:.5 D5:.5 | F5:.75 E5:.25 D5:.5 C5:.5 A4:2 | A4:.5 D5:.5 E5:.5 F5:1 A5:.5 G5:.5 F5:.5 | E5:.75 F5:.25 E5:.5 D5:.5 G4:2","G4:.5 C5:.5 D5:.5 E5:1 G5:.5 C6:.5 B5:.5 | A5:.75 G5:.25 F5:.5 E5:.5 D5:2 | F5:.5 G5:.5 A5:.5 C6:1 B5:.5 A5:.5 G5:.5 | E5:.5 D5:.5 B4:.5 D5:.5 C5:2")
HT=dict(M=['C','F','Dm7','G7','C','Dm7','F','C'],m=['Cm','Fm','Bb','Gm','Cm','Bb','Ab','Cm'])
NOME=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
def tema(menor,raiz,c=4):
    L=[]; 
    for k in(0,1): L+=[(t+k*16,n,d) for t,n,d in mel(TR[k])[0]]
    if menor: L=[(t,n-(1 if n%12 in(4,9,11) else 0),d) for t,n,d in L]
    d=raiz if raiz<=6 else raiz-12; L=[(t,n+d,x) for t,n,x in L]; H=[]
    for h in HT['m' if menor else 'M']:
        b=NN[h[0]]; q=h[1:]
        if q[:1]=='b': b-=1; q=q[1:]
        H.append(NOME[(b+raiz)%12]+q)
    if c==3: L=[(t*.75,n,x*.75) for t,n,x in L]
    return L,H
FILL=[[(0,38),(.25,38),(.5,47),(.75,45)],[(0,48),(.25,47),(.5,45),(.75,43)],[(0,38),(.5,38),(.75,38)],[(0,45),(.25,45),(.5,43),(.75,41)],[(0,38),(.17,38),(.33,38),(.5,47),(.67,45),(.83,43)]]
LEVE={42,44,46,51,54,69,70,75,76,80,81,82,37,39,62,63,60,61}
def abaixo(n,ch): 
    q=[x%12 for x in acorde(ch,4)[1]]; k=n-3
    while k%12 not in q: k-=1
    return k
def peca(nome,bpm,ins,A,A2,B,hA,hB,bat,bx,cp,c=4,intro=False,forma=None,cont=None,q=4,macio=11,metal=61,extra=None,alvo=.125,tom=None):
    chefe=intro; F=forma or (['I','A','A2','B','A2','T','A+','B+','A2+'] if chefe else ['I','A','A2','B','A2','C','A+','A2+','B+','A2+','V']); h0=hA[0]; menor='m' in h0[1:3] and 'M' not in h0; raiz=NN[h0[0]]+(1 if h0[1:2]=='#' else (-1 if h0[1:2]=='b' else 0)); raiz%=12
    if tom is not None: raiz,menor=tom
    TL,TH=tema(menor,raiz,c); n4=max(1,len(hA)); comp={'I':4,'V':4 if not chefe else 2,'T':8 if c==4 else 8,'C':8 if c==4 else 8,'A':n4,'A2':n4,'B':len(hB)}
    tot=sum(comp[f.rstrip('+')] for f in F)*c; m=M3(bpm,tot,sum(map(ord,nome)))
    for k,(p,v,pan) in ins.items(): m.inst(k,p,min(127,int(v*(1.06 if 'solo' in k else 1))),pan,46 if k!='baixo' else 6,10 if k!='baixo' else 0)
    m.inst('macio',macio,82,70,70,14); m.inst('almofada',89 if not chefe else 48,44,64,80,20); m.inst('eco',ins['solo'][0],46,104,80,10); m.inst('voz2',ins.get('solo2',ins['solo'])[0],72,28,56,10)
    m.inst('metal',metal,92,44,40,4,True); m.inst('grave',38 if not chefe else 87,70,64,4,0,True); m.inst('brilho',80 if chefe else 45,46,92,40,16,True)
    o=0; ib=0; H_=lambda r:r if r<44 else r-12
    for s,f in enumerate(F):
        forte=f.endswith('+'); k=f.rstrip('+'); nb=comp[k]; h={'I':[hA[i%n4] for i in range(4)],'V':[hB[-2],hB[-1],hA[0],hB[-1]][-nb:],'A':hA,'A2':hA,'B':hB,'C':TH,'T':TH}[k]; prox=F[(s+1)%len(F)]
        L=TL if k in 'CT' else (mel(A)[0] if k=='A' else (mel(A2)[0] if k=='A2' else (mel(B)[0] if k=='B' else [])))
        so='macio' if k=='C' else ('solo2' if (k in 'BT') and 'solo2' in ins else 'solo'); vf=.86 if k=='C' else 1.
        for t,no,d in L:
            m.poe(so,o+t,no+(12 if k=='C' and macio in(9,10,11,14) and no<67 else 0),d*.92,(103 if t%1==0 else 94)*vf)
            if k!='C' and not chefe and d>=.5: m.poe('eco',o+t+.75,no,d*.6,52)
            if forte: m.poe('voz2',o+t,abaixo(no,h[min(len(h)-1,int(t//c))]),d*.88,84)
            if forte and k!='B' and 'solo2' in ins: m.poe('solo2',o+t,no-12 if no>76 else no,d*.9,74)
        ant=None
        for i,ch in enumerate(h):
            t=o+i*c; r=H_(acorde(ch,2)[0]); v=[x if x<72 else x-12 for x in acorde(ch,4)[1]]; rp=H_(acorde(h[(i+1)%len(h)],2)[0]); calmo=k in 'IC'
            # baixo com nota de passagem para o proximo acorde
            for a,d,l in ([(0,0,c*.9)] if k=='C' else BX[bx]):
                if a>=c: continue
                nn=r+d
                if a>=c-.5 and i<len(h)-1 and k!='I': nn=rp+(1 if rp<r else -1)
                m.poe('baixo',t+a,nn,l,(100 if a%2==0 else 86)*(.8 if calmo else 1)); 
                if not calmo: m.poe('grave',t+a,nn,l*.9,88)
            # almofada que conduz as vozes
            vz=sorted(v[:3]+([v[3]] if len(v)>3 else [])); 
            if ant: vz=[min((x+z for z in(-12,0,12)),key=lambda y:abs(y-ant[min(j,len(ant)-1)])) for j,x in enumerate(vz)]
            ant=vz; [m.poe('almofada',t,x,c*.98,(58 if calmo else 46)) for x in vz]
            if 'cordas' in ins and k not in 'I' and (s>1 or k=='C'): [m.poe('cordas',t,x+12 if x<60 else x,c*.96,(52 if not forte else 66)) for x in vz[:3]]
            # acompanhamento: muda de desenho por parte
            if 'base' in ins:
                if CP[cp] is None or k in 'IC':
                    sq=(v+[v[0]+12])[:4]; ps=[0,2,1,3,2,1,3,2] if i%2 else [0,1,2,3,2,3,1,2]
                    for j in range(int(c*(2 if k=='C' else 4))): st=.5 if k=='C' else .25; m.poe('base',t+j*st,sq[ps[j%8]%len(sq)]+(12 if j%8>5 and not k=='C' else 0),.34 if st==.25 else .7,(70 if j%4==0 else 54)*(.9 if calmo else 1))
                elif cp=='pow': [m.poe('base',t+a,x,d*.9,90) for a,d in CP[cp] if a<c for x in(r+12,r+19,r+24)]
                else: [m.poe('base',t+a+.01*j,x,d,74 if a%1 else 66) for a,d in CP[cp] if a<c for j,x in enumerate(v[:4])]
            # metais e brilho so na camada de acao
            if k in('A','A2','B','T') and (forte or s>2): 
                for a in((.0,1.5,2.5) if i%2==0 else (.5,2,3.25,3.5)):
                    if a<c: [m.poe('metal',t+a,x,.22,86 if forte else 74) for x in v[:3]]
            if forte or chefe: [m.poe('brilho',t+j*.25,(v+[v[0]+12])[(j*3)%4]+12,.2,58) for j in range(int(c*4)) if j%4!=0]
            # bateria: pratos leves ficam na camada calma, o resto na acao
            if k=='C': [m.poe('bat',t+a,p,.2,x*.6,False) for a,p,x in((0,36,60),(c/2,37,48)) ]; [m.poe('bat',t+z*.5,69,.1,30 if z%2 else 42,False) for z in range(int(c*2))]
            else:
                for a,p,x in BAT[bat]:
                    if a>=c or (k=='I' and i<2 and p not in LEVE): continue
                    leve=p in LEVE; m.poe('bat',t+a,p,.2,x*(1.06 if forte else .96),not leve,.004)
                    if not leve and p in(36,38,41,40,45): m.poe('bat',t+a,{36:36,38:37,41:41,40:37,45:45}[p],.2,x*.46,False,.004) # sombra do ritmo na camada calma
                if forte: [m.poe('bat',t+z*.5+.25,42,.1,46) for z in range(int(c*2))]
                if i%4==3 or i==len(h)-1: fl=FILL[(s*3+i)%len(FILL)]; [m.poe('bat',t+c-1+a,p,.2,92+a*22) for a,p in fl]
            if i==0 and s>0: m.poe('bat',t,49 if k!='C' else 51,2,92 if k!='C' else 50,k!='C')
            if i==len(h)-1 and prox.endswith('+') and not forte: [m.poe('bat',t+c-2+z*.25,38,.1,52+z*8) for z in range(8)]
        o+=nb*c
    if extra: extra(m)
    m.salva(nome,alvo=alvo)
def livro():
    P=trilha2.tudo('P'); P={k:{a:b for a,b in v.items() if a!='forma'} for k,v in P.items()}; i=lambda **k:k
    for k,v in dict(deserto=(15,61),gelo=(9,60),sombra=(10,57),lava=(11,61),ceu=(46,60),cristal=(14,62),metal=(4,62),final=(10,61),mapa=(12,57),castelo=(9,61)).items(): P[k]['macio'],P[k]['metal']=v
    P['menu']=dict(bpm=126,ins=i(solo=(56,96,58),solo2=(65,92,78),base=(27,66,38),baixo=(36,98,64),cordas=(48,54,64)),bat='funk',bx='sinc',cp='stac',A=TR[0],A2=TR[1],B="A5:1.5 G5:.5 E5:1 C5:1 | B4:.5 D5:.5 G5:1 F5:.5 E5:.5 D5:1 | C5:.5 E5:.5 A5:1 G5:.5 E5:.5 C5:1 | D5:1 F#5:1 A5:1.5 r:.5",hA=['C6','F6','Dm7','G7'],hB=['Am7','G7','F6','D7'],macio=11,metal=61)
    P['abertura']=dict(bpm=88,ins=i(solo=(4,96,58),solo2=(66,84,78),base=(24,60,40),baixo=(33,96,64),cordas=(49,48,64)),bat='brk',bx='funk',cp='meio',A=TR[0],A2=TR[1],B="E5:1 G5:.5 B5:1 A5:.5 G5:1 | F5:1 E5:.5 C5:.5 A4:2 | D5:1 F5:.5 A5:1 G5:.5 F5:1 | E5:.5 D5:.5 G4:1 B4:.5 D5:.5 G5:1",hA=['CM7','FM7','Dm7','G7'],hB=['Em7','Am7','Dm7','G7'],macio=0,forma=['I','A','A2','B','A2','C','V'])
    P['caverna']=dict(bpm=100,ins=i(solo=(12,98,58),solo2=(71,84,78),base=(45,62,40),baixo=(32,98,64),cordas=(50,50,64)),bat='darb',bx='salto',cp='arp',A="D5:.5 r:.25 F5:.25 E5:.5 C5:.5 D5:1 A4:1 | Bb4:.5 r:.25 D5:.25 C5:.5 A4:.5 G4:2 | D5:.5 F5:.5 G5:.5 A5:.5 Bb5:.75 A5:.25 F5:1 | E5:.5 C#5:.5 A4:.5 E5:.5 D5:2",A2="D5:.5 r:.25 F5:.25 E5:.5 C5:.5 D5:1 F5:1 | G5:.5 r:.25 Bb5:.25 A5:.5 F5:.5 D5:2 | Bb5:.5 A5:.5 G5:.5 F5:.5 E5:.5 F5:.5 D5:1 | C#5:.5 E5:.5 G5:.5 E5:.5 D5:2",B="A5:1.5 G5:.5 F5:1 D5:1 | G5:1.5 F5:.5 E5:1 C5:1 | F5:.5 E5:.5 D5:1 Bb4:.5 D5:.5 F5:1 | E5:1 G5:.5 E5:.5 C#5:2",hA=['Dm','Gm','Bb','A7'],hB=['Dm','C','Bb','A7'],macio=10,metal=58)
    P['casa']=dict(bpm=144,c=3,ins=i(solo=(79,92,58),solo2=(110,70,78),base=(8,70,40),baixo=(43,96,64),cordas=(52,54,64)),bat='valsa',bx='valsa',cp='valsa',A="B4:1 E5:.5 G5:.5 F#5:1 | D#5:1.5 E5:.5 F#5:1 | G5:.5 B5:.5 A5:.5 G5:.5 F#5:.5 E5:.5 | B5:3 | C6:1 B5:.5 A5:.5 E5:1 | B5:1 A5:.5 G5:.5 D#5:1 | E5:.5 G5:.5 F#5:.5 E5:.5 D#5:.5 F#5:.5 | E5:3",A2="B4:1 E5:.5 G5:.5 F#5:1 | D#5:1.5 E5:.5 F#5:1 | G5:.5 B5:.5 E6:1 D6:.5 B5:.5 | C6:3 | A5:1 G5:.5 F#5:.5 E5:1 | G5:1 F#5:.5 E5:.5 B4:1 | A4:.5 C5:.5 B4:.5 A4:.5 F#4:.5 D#5:.5 | E5:3",B="E5:.5 D#5:.5 E5:.5 G5:.5 B5:1 | A5:1.5 F#5:.5 D#5:1 | G5:.5 F#5:.5 G5:.5 B5:.5 D6:1 | C6:1.5 A5:.5 E5:1 | F#5:.5 G5:.5 A5:.5 C6:.5 B5:1 | G5:1 E5:1 B4:1 | C5:.5 E5:.5 A5:.5 G5:.5 F#5:.5 E5:.5 | D#5:3",hA=['Em','B7','Em','Em','Am','Em','B7','Em'],hB=['Em','B7','G','Am','B7','Em','Am','B7'],macio=10,metal=57)
    P['forte']=dict(bpm=124,ins=i(solo=(57,92,58),solo2=(71,94,78),base=(45,78,40),baixo=(43,104,64),cordas=(44,60,64)),bat='marcha',bx='oitava',cp='stac',A="A4:.5 A4:.25 B4:.25 C5:.5 E5:.5 D#5:1 E5:1 | F5:.5 E5:.25 D5:.25 C5:.5 D5:.5 E5:2 | A5:.5 G#5:.5 F5:.5 E5:.5 F5:.5 D5:.5 B4:1 | C5:.5 B4:.25 A4:.25 G#4:.5 B4:.5 A4:2",A2="A4:.5 A4:.25 B4:.25 C5:.5 E5:.5 A5:1 G5:1 | F5:.5 A5:.5 C6:.5 A5:.5 G5:.5 F5:.5 E5:1 | D5:.5 F5:.5 A5:.5 F5:.5 E5:.5 D5:.5 C5:1 | B4:.5 D5:.5 G#4:.5 B4:.5 A4:2",B="C6:1 B5:.5 A5:.5 E5:2 | D6:1 C6:.5 B5:.5 G5:2 | F5:.5 A5:.5 C6:1 B5:.5 A5:.5 F5:1 | E5:.5 G#5:.5 B5:.5 D6:.5 B5:2",hA=['Am','F','Dm','E7'],hB=['Am','G','F','E7'],macio=9,metal=61)
    P['noite']=dict(bpm=86,ins=i(solo=(71,92,58),solo2=(8,88,78),base=(24,66,40),baixo=(32,92,64),cordas=(49,52,64)),bat='gelo',bx='raiz',cp='arp',A="C5:1 E5:.5 A5:1.5 G5:1 | F5:.5 E5:.5 D5:1 A4:2 | Bb4:1 D5:.5 F5:1.5 E5:1 | D5:.5 C5:.5 G4:1 C5:2",A2="C5:1 E5:.5 A5:1 C6:.5 A5:1 | G5:.5 F5:.5 D5:1 F5:2 | D5:.5 F5:.5 A5:.5 Bb5:1 A5:.5 F5:1 | E5:.5 G5:.5 D5:.5 E5:.5 F5:2",B="A5:1.5 Bb5:.5 C6:1 A5:1 | G5:1.5 A5:.5 E5:2 | F5:.5 G5:.5 A5:1 D5:1 F5:1 | E5:1 D5:.5 C5:.5 Bb4:1 G4:1",hA=['FM7','Dm7','BbM7','C7'],hB=['F','C','Dm7','C7'],macio=10,metal=60)
    P['secreta']=dict(bpm=108,ins=i(solo=(12,98,58),solo2=(98,84,78),base=(46,64,40),baixo=(35,94,64),cordas=(97,50,64)),bat='ceu',bx='sinc',cp='arp',A="E5:.5 B5:.5 A#5:.5 F#5:.5 G5:1 E5:1 | D5:.5 A5:.5 G#5:.5 E5:.5 F5:2 | C5:.5 G5:.5 B5:.5 A5:.5 F#5:1 D5:1 | B4:.5 D#5:.5 F#5:.5 A5:.5 B5:2",A2="E5:.5 B5:.5 A#5:.5 F#5:.5 G5:.5 B5:.5 E6:1 | D6:.5 A5:.5 F5:.5 G#5:.5 A5:2 | C6:.5 B5:.5 G5:.5 E5:.5 F#5:.5 A5:.5 C6:1 | B5:.5 A5:.5 F#5:.5 D#5:.5 E5:2",B="G5:1 F#5:.5 E5:.5 B5:2 | A5:1 G5:.5 F5:.5 C5:2 | E5:.5 G5:.5 C6:1 B5:.5 G5:.5 E5:1 | F#5:.5 A5:.5 D#5:.5 F#5:.5 B4:2",hA=['Em7','Dm7','Am7','B7'],hB=['Em7','F','C','B7'],macio=14,metal=63)
    P['bonus']=dict(bpm=152,ins=i(solo=(80,74,58),solo2=(9,96,78),base=(81,34,40),baixo=(36,96,64),cordas=(50,44,64)),bat='dance',bx='oitava',cp='arp',A="C5:.25 E5:.25 G5:.5 C6:.5 G5:.5 A5:.25 B5:.25 A5:.5 G5:1 | F5:.25 A5:.25 C6:.5 A5:.5 F5:.5 G5:.25 A5:.25 G5:.5 E5:1 | D5:.25 F5:.25 A5:.5 F5:.5 D5:.5 E5:.25 F5:.25 E5:.5 C5:1 | D5:.5 G5:.25 A5:.25 B5:.5 D6:.5 C6:2",A2="C5:.25 E5:.25 G5:.5 C6:.5 E6:.5 D6:.25 C6:.25 B5:.5 G5:1 | A5:.25 C6:.25 F6:.5 C6:.5 A5:.5 B5:.25 C6:.25 A5:.5 G5:1 | F5:.25 A5:.25 D6:.5 A5:.5 F5:.5 G5:.25 A5:.25 G5:.5 E5:1 | D5:.5 E5:.25 F5:.25 G5:.5 B5:.5 C6:2",B=TR[0],hA=['C','F','Dm','G7'],hB=['C','F','Dm7','G7'],macio=9,metal=62)
    P['creditos']=dict(bpm=112,ins=i(solo=(21,96,58),solo2=(73,96,78),base=(25,74,40),baixo=(33,100,64),cordas=(48,62,64)),bat='rock',bx='gal',cp='stac',A=TR[0],A2=TR[1],B="E5:1 G5:.5 C6:1 B5:.5 A5:1 | G5:1.5 E5:.5 D5:2 | F5:.5 A5:.5 C6:.5 D6:1 C6:.5 A5:1 | G5:.5 A5:.5 B5:.5 D6:.5 G5:2",hA=['C','F','Dm7','G7'],hB=['Am','Em','F','G7'],macio=0,metal=61)
    P['rickanjo']=dict(bpm=152,intro=True,ins=i(solo=(61,104,58),solo2=(29,86,78),base=(30,70,38),baixo=(34,108,64),cordas=(52,84,64)),bat='rock',bx='gal',cp='pow',A=TR[0],A2=TR[1],B="G5:1 C6:.5 E6:1 D6:.5 C6:1 | A5:1 C6:.5 F6:1 E6:.5 C6:1 | D6:.5 C6:.5 A5:.5 C6:.5 D6:.5 F6:.5 E6:.5 D6:.5 | C6:.5 B5:.5 G5:.5 B5:.5 C6:2",hA=['C','F','Dm','G'],hB=['C','F','Dm','G'],metal=56,alvo=.14)
    P['emocao']=None; P['colinas']=None
    P['agua']=dict(bpm=94,ins=i(solo=(46,98,58),solo2=(73,88,78),base=(11,56,40),baixo=(35,92,64),cordas=(49,56,64)),bat='ceu',bx='raiz',cp='arp',A="E5:.5 G5:.5 B5:1 A5:.5 G5:.5 D5:1 | E5:.5 G5:.5 C6:1 B5:2 | A5:.5 G5:.5 E5:.5 G5:.5 F#5:1 D5:1 | E5:.5 F#5:.5 G5:.5 B4:.5 D5:2",A2="E5:.5 G5:.5 B5:1 D6:.5 B5:.5 G5:1 | A5:.5 C6:.5 E6:1 D6:2 | C6:.5 B5:.5 G5:.5 E5:.5 A5:1 F#5:1 | G5:.5 F#5:.5 E5:.5 D5:.5 G5:2",B="B5:1.5 A5:.5 G5:1 E5:1 | D5:1 G5:1 B5:2 | C6:1 B5:.5 A5:.5 E5:1 G5:1 | F#5:.5 A5:.5 D6:1 A5:2",hA=['GM7','CM7','Am7','D7'],hB=['Em7','G','CM7','D7'],macio=8,metal=60)
    return P
def colinas():
    """a faixa que ja era feita a mao, agora com as duas camadas"""
    import trilha; o=trilha.Mus.salva; H={}
    def pega(s,nome,laco=True,q=5,ganho=.9): H[nome]=s
    trilha.Mus.salva=pega; trilha.colinas(); trilha.vinhetas(); trilha.Mus.salva=o; s=H['m_colinas']; m=M3(s.bpm,s.n*4,3); nm=list(s.vol)
    for k in nm: p,v,pan,rev,cho=s.vol[k]; m.inst(k,p,v,pan,rev,cho,k in('quad',))
    m.inst('metal',61,84,40,40,4,True); m.inst('grave',38,74,64,0,0,True)
    for t,c,n,d,v in s.v: ac=c==9 and n in(36,41,38,45,43,49) or c==s.can['quad']; m.v.append((t,c,n,d,v,ac)); 
    for t,c,n,d,v in s.v:
        if c==9 and n in(36,41): m.v.append((t,9,n,d,int(v*.5),False))
        if c==s.can['baixo']: m.v.append((t,m.can['grave'],n,d,84,True))
    hs=['G','G','C','F','G','F','C','G']
    for b in range(8,40): 
        ch=acorde(hs[b%8],3)[1]; [m.poe('metal',b*4+a,x+(12 if x<55 else 0),.2,80) for a in((1.5,3.5) if b%2 else (.5,2.75)) for x in ch[:3]]
    m.salva('colinas'); return H
def emocao():
    """o Tema do Ricky ao piano, bem devagar: o Pix da mae"""
    m=M3(66,64,4); m.inst('piano',0,104,60,70,6); m.inst('cord',49,66,66,84,16); m.inst('cel',42,84,44,70,8); m.inst('caixa',10,66,88,80,8); L,H=tema(False,0)
    for r in(0,1):
        o=r*32
        for t,n,d in L: m.poe('piano',o+t,n,d*1.05,84 if r==0 else 94,False,.018); (m.poe('caixa',o+t,n+12,d,52,False) if r and t%2==0 else None)
        for i,ch in enumerate(H):
            t=o+i*4; r_,n=acorde(ch,3); [m.poe('piano',t+j*.5,x,1.6,52+(j%4==0)*10,False,.015) for j,x in enumerate([n[0]-12,n[0]-5,n[1],n[2],n[0]+12,n[2],n[1],n[2]])]; [m.poe('cord',t,x+12,3.9,(38 if r==0 and i<4 else 56),False) for x in n[:3]]
            if r or i>=4: m.poe('cel',t,n[0],1.9,66,False); m.poe('cel',t+2,n[1]+(0 if i%2 else 12),1.9,60,False)
    m.salva('emocao',alvo=.09)
def fanfarras():
    for nome,bpm,tx,h,fim in(('vitoria',144,"G4:.5 C5:.5 D5:.5 E5:1 G5:.5 E5:.5 G5:.5 | A5:.5 C6:.5 B5:.5 A5:.5 G5:.5 B5:.5 D6:1 | C6:3",['C','F','C'],12),('vitoria_chefe',138,TR[0].split('|')[0]+"| A5:.75 G5:.25 F5:.5 A5:.5 C6:1 A5:1 | G5:.5 A5:.5 B5:.5 D6:1 C6:.5 B5:.5 D6:.5 | E6:.5 r:.25 E6:.25 E6:.5 D6:.5 C6:3",['C','F','G7','C','C'],20)):
        m=M3(bpm,fim+2,5); m.inst('t1',56,108,54,50,4); m.inst('t2',61,96,76,50,4); m.inst('sax',65,76,40,44,4); m.inst('bx',36,104,64,6,0); m.inst('sino',9,84,84,70,4); m.inst('cord',48,70,64,60,8)
        for t,n,d in mel(tx)[0]:
            ch=h[min(len(h)-1,int(t//4))]; m.poe('t1',t,n,d*.86,108,False); m.poe('t2',t,abaixo(n,ch),d*.86,94,False); m.poe('sax',t,n-12,d*.86,88,False); m.poe('sino',t,n+12,d,74,False)
        for i,ch in enumerate(h): 
            r,n=acorde(ch,3); ul=i>=len(h)-1; [m.poe('cord',i*4,x+12,3.9,74,False) for x in n]; [m.poe('bx',i*4+a,r-12 if r>50 else r,.4 if not ul else 2.4,106,False) for a in((0,1,2,3) if not ul else (0,))]
            for a in range(4 if not ul else 1): m.poe('bat',i*4+a,36,.2,112,False); (m.poe('bat',i*4+a,38,.2,106,False) if a%2 else None); [m.poe('bat',i*4+a+z*.25,42,.1,64-z*6,False) for z in range(4)]
            m.poe('bat',i*4,49,2,104,False)
        [m.poe('bat',(len(h)-1)*4-1+z*.25,(38,48,47,45)[z],.2,96+z*7,False) for z in range(4)]; m.salva(nome,False,.15)
if __name__=='__main__':
    P=livro(); q=sys.argv[1:] or [k for k in P]+['vitoria']
    for k in q:
        if k=='colinas': colinas()
        elif k=='emocao': emocao()
        elif k=='vitoria': fanfarras()
        else: peca(k,**P[k])

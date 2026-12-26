"""Trilha original do Ricky World: melodias escritas à mão, tocadas com o banco FluidR3 GM (licença MIT)."""
import mido,subprocess,numpy as np,random,wave
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; OUT='../jogo/som/'; SR=44100
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nota(s): b=NN[s[0]]; i=1; 
def nota(s):
    b=NN[s[0]]; s2=s[1:]
    while s2[0] in '#b': b+=1 if s2[0]=='#' else -1; s2=s2[1:]
    return b+12*(int(s2)+1)
def mel(txt):
    """'D5:.75 r:.5 | ...' -> [(tempo, nota, duração)]"""
    t=0;o=[]
    for w in txt.replace('|',' ').split():
        n,d=w.split(':'); d=float(d)
        if n!='r': o+=[(t,nota(k),d) for k in n.split('+')]
        t+=d
    return o,t
AC={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'M7':(0,4,7,11),'6':(0,4,7,9),'9':(0,4,10,14),'dim':(0,3,6)}
def acorde(c,oit=4):
    r=c[0]; q=c[1:]; b=NN[r]
    if q[:1] in('#','b') and q[:1]!='': b+=1 if q[0]=='#' else -1; q=q[1:]
    return b+12*(oit+1),[b+12*(oit+1)+i for i in AC[q]]
class Mus:
    def __init__(s,bpm,comp,sem=1): s.bpm=bpm; s.n=comp; s.v=[]; s.r=random.Random(sem); s.can={}; s.vol={}
    def inst(s,nm,prog,vol=100,pan=64,rev=40,cho=10): c=[k for k in range(16) if k!=9][len(s.can)]; s.can[nm]=c; s.vol[nm]=(prog,vol,pan,rev,cho); return s
    def poe(s,nm,t,n,d,v=95,h=.008): c=9 if nm=='bat' else s.can[nm]; s.v.append((max(0,t+s.r.uniform(-h,h)),c,int(n),max(.06,d),int(max(1,min(127,v+s.r.uniform(-6,6))))))
    def linha(s,nm,t0,txt,v=95,leg=.92,tr=0,ac=True):
        o,_=mel(txt)
        for t,n,d in o: s.poe(nm,t0+t,n+tr,d*leg,v+(9 if ac and t%1==0 else 0))
    def salva(s,nome,laco=True,q=5,ganho=.9):
        tot=s.n*4; rep=2 if laco else 1; m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr); ev=[]
        for nm,(p,vol,pan,rev,cho) in s.vol.items():
            c=s.can[nm]; ev+=[(0,0,mido.Message('program_change',channel=c,program=p)),(0,0,mido.Message('control_change',channel=c,control=7,value=vol)),(0,0,mido.Message('control_change',channel=c,control=10,value=pan)),(0,0,mido.Message('control_change',channel=c,control=91,value=rev)),(0,0,mido.Message('control_change',channel=c,control=93,value=cho))]
        ev.append((0,0,mido.Message('control_change',channel=9,control=91,value=28)))
        for k in range(rep):
            for t,c,n,d,v in s.v: a=(t+k*tot)*480; ev+=[(int(a),2,mido.Message('note_on',channel=c,note=n,velocity=v)),(int(a+d*480),1,mido.Message('note_off',channel=c,note=n))]
        ev.sort(key=lambda e:(e[0],e[1])); tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(s.bpm))); u=0
        for a,_,e in ev: tr.append(e.copy(time=a-u)); u=a
        m.save('/tmp/m.mid'); subprocess.run(['fluidsynth','-ni','-q','-g','.55','-r',str(SR),'-F','/tmp/m.wav',SF,'/tmp/m.mid'],check=True,capture_output=True)
        w=wave.open('/tmp/m.wav'); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(np.float32)/32768
        if laco: L=int(round(tot*60/s.bpm*SR)); k=int(.04*SR); f=np.linspace(0,1,k)[:,None]; y=x[L:2*L].copy(); y[-k:]=y[-k:]*(1-f)+x[L-k:L]*f; x=y   # segunda volta: já traz a cauda da primeira, emenda sem clique
        else:
            e=np.abs(x).max(1)>.002; x=x[:len(e)-int(np.argmax(e[::-1]))]
        x=x/np.abs(x).max()*1.5; x=np.tanh(x)*ganho; w=wave.open('/tmp/n.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/n.wav','-c:a','libvorbis','-q:a',str(q),OUT+nome+'.ogg'],check=True); print(nome,round(len(x)/SR,1),'s rms',round(float(np.sqrt((x**2).mean())),3),'emenda',round(float(np.abs(x[0]-x[-1]).max()),4))
def colinas():
    """Baião em sol mixolídio: sanfona, flauta, violão, baixo, zabumba e triângulo."""
    m=Mus(116,40,3); m.inst('sanf',21,96,54,38,20).inst('flauta',73,100,74,55,8).inst('viola',24,84,40,30,8).inst('baixo',33,104,64,12,0).inst('rabeca',40,58,84,50,18).inst('pife',72,62,30,55,8).inst('quad',80,26,64,40,30)
    A1="D5:.75 B4:.25 D5:.5 E5:.5 F5:.75 E5:.25 D5:1 | D5:.75 C5:.25 B4:.5 G4:.5 A4:.25 B4:.25 C5:.25 A4:.25 B4:1 | C5:.75 E5:.25 G5:.5 E5:.5 F5:.75 E5:.25 C5:1 | D5:.5 F5:.25 E5:.25 D5:.5 C5:.5 A4:.5 C5:.25 B4:.25 A4:1"
    A2="D5:.75 B4:.25 D5:.5 E5:.5 F5:.75 E5:.25 D5:1 | D5:.5 E5:.5 F5:.5 G5:.5 A5:.75 G5:.25 F5:.5 D5:.5 | E5:.5 C5:.5 D5:.5 B4:.5 C5:.5 A4:.5 B4:.5 F#4:.5 | G4:.75 B4:.25 D5:.5 G5:1 r:.5 D5:.25 D5:.25 E5:.25 F#5:.25"
    hA=['G','G','C','F','G','F','C','G']; 
    B="r:.5 B5:1 A5:.5 G5:.75 F#5:.25 E5:1 | F#5:1 G5:.5 A5:.5 D5:2 | E5:.5 G5:1 C6:.5 B5:.75 A5:.25 G5:1 | A5:1.5 F#5:.5 D5:.5 E5:.5 F#5:.5 A5:.5 | r:.5 B5:1 C6:.5 D6:.75 B5:.25 G5:1 | E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:.5 E5:.5 | A5:.75 B5:.25 A5:.5 G5:.5 F#5:.75 G5:.25 A5:1 | D5:.5 F#5:.5 A5:.5 C6:.5 B5:.25 A5:.25 F#5:.25 E5:.25 D5:1"
    hB=['Em','Bm','C','D','G','C','Am','D7']
    # C: pergunta e resposta entre pife e sanfona
    C1="G5:.25 G5:.25 A5:.25 B5:.25 D6:.5 B5:.5 r:2 | r:2 G5:.25 F5:.25 D5:.25 F5:.25 G5:.5 D5:.5 | F5:.25 F5:.25 G5:.25 A5:.25 C6:.5 A5:.5 r:2 | r:2 F5:.25 E5:.25 C5:.25 E5:.25 F5:.5 C5:.5"
    hC=['G','G','F','F','G','G','C','D7']; forma=[('A',hA),('A',hA),('B',hB),('C',hC),('A',hA)]
    for s,(k,h) in enumerate(forma):
        o=s*32
        if k=='A': 
            for t0,x in ((0,A1),(16,A2)): m.linha('sanf',o+t0,x,98); m.linha('quad',o+t0,x,60,.7)
            if s: # contracanto em terças e notas longas
                for i,c in enumerate(h): r_,n=acorde(c,4); m.poe('rabeca',o+i*4,n[1]+12,1.9,70); m.poe('rabeca',o+i*4+2,n[2]+12,1.8,66)
            if s==4: m.linha('flauta',o,A1,78,tr=12); m.linha('flauta',o+16,A2,78,tr=12)
        elif k=='B':
            m.linha('flauta',o,B,98)
            for i,c in enumerate(h): r_,n=acorde(c,4); [m.poe('sanf',o+i*4+t,x+12*(x<62),d,58) for t,d in ((.0,.4),(1.5,.4),(2.5,.35),(3.5,.3)) for x in n[:3]]
        else:
            for t0,tr in ((0,0),(16,0)): 
                x=C1 if t0==0 else "G5:.25 G5:.25 A5:.25 B5:.25 D6:.5 G6:.5 r:2 | r:2 D6:.25 B5:.25 G5:.25 A5:.25 B5:.5 G5:.5 | E5:.25 G5:.25 C6:.25 E6:.25 D6:.5 C6:.5 r:2 | r:1 F#5:.25 A5:.25 C6:.25 A5:.25 D6:.25 C6:.25 A5:.25 F#5:.25 D5:1"
                L,_=mel(x)
                for t,n,d in L: m.poe('pife' if (t%8)<4 else 'sanf',o+t0+t,n,d*.9,104 if (t%8)<4 else 98)
        for i,c in enumerate(h):
            t=o+i*4; r_,n=acorde(c,2); q=r_+7; r_=r_ if r_<44 else r_-12; q=r_+7
            for a,p,d in ((0,r_,.65),(.75,r_,.2),(1.5,q,.45),(2,r_,.65),(2.75,r_+12 if i%2 else r_,.2),(3.5,q if i%4!=3 else r_+(10),.4)): m.poe('baixo',t+a,p,d,104 if a in(0,2) else 88)
            _,v=acorde(c,3); v=[x if x>52 else x+12 for x in v]
            for a in (.5,1.25,1.75,2.5,3.25,3.75): [m.poe('viola',t+a+.012*j,x,.22,74 if a%1==.5 else 60) for j,x in enumerate(v[:3])]
            for a in (0,2): m.poe('viola',t+a,v[0]-12,.5,70)
            for b in range(2):
                u=t+b*2; m.poe('bat',u,36,.3,116); m.poe('bat',u+.75,36,.2,92); m.poe('bat',u+1.5,41,.3,88) if (i+b)%2 else m.poe('bat',u+1.5,36,.3,84); m.poe('bat',u+1,37,.1,78); m.poe('bat',u+.5,37,.1,44); m.poe('bat',u+1.75,37,.1,50)
                for z in range(8): a=z*.25; m.poe('bat',u+a,81 if z%4==2 else 80,.2,74 if z%4==2 else (52 if z%2==0 else 38),.004)
            if i==7: [m.poe('bat',t+2+z*.25,x,.2,84+z*4) for z,x in enumerate((38,38,45,45,43,43,41,41))]; 
            if i==0: m.poe('bat',t,49,1,74)
    m.salva('m_colinas')
def menu():
    """Tema de abertura: samba-rock com metais, 128 BPM, dó maior."""
    m=Mus(128,32,5); m.inst('trp',56,96,58,45,6).inst('sax',65,70,78,40,6).inst('trb',57,70,46,40,6).inst('org',17,60,34,35,25).inst('gui',27,66,92,20,10).inst('baixo',36,96,64,8,0).inst('sino',11,56,80,50,10).inst('cord',48,56,64,60,20)
    A=["G4:.5 C5:.5 r:.25 D5:.25 E5:.5 G5:1.5 E5:.5 | F5:.75 E5:.25 D5:.5 A4:1 r:.5 A4:.25 B4:.25 C5:.5 | D5:.5 F5:.5 r:.25 E5:.25 D5:.5 A5:1 G5:.5 F5:.5 | E5:.75 D5:.25 E5:.5 G4:1 r:1.5",
       "G4:.5 C5:.5 r:.25 D5:.25 E5:.5 G5:1.5 A5:.5 | Bb5:.75 A5:.25 G5:.5 E5:1 r:.5 E5:.25 F5:.25 G5:.5 | A5:.5 F5:.5 r:.25 G5:.25 A5:.5 C6:.75 B5:.25 A5:.5 F5:.5 | G5:.5 E5:.25 F5:.25 D5:.5 B4:.5 C5:1 r:1"]
    hA=['C6','Dm7','G7','C6','C6','C7','F6','G7']
    B="A5:1.5 G5:.5 E5:1 C5:1 | B4:.5 D5:.5 G5:1 F5:.5 E5:.5 D5:1 | C5:.5 E5:.5 A5:1 G5:.5 E5:.5 C5:1 | D5:1 F#5:1 A5:1.5 r:.5 | A5:1.5 G5:.5 F5:1 C5:1 | E5:.5 G5:.5 C6:1.5 B5:.5 G5:1 | F5:.5 A5:.5 C6:.5 A5:.5 B5:.5 G5:.5 D5:.5 F5:.5 | G5:.25 G5:.25 r:.25 G5:.25 r:.5 G5:.5 r:.5 G4:.25 A4:.25 B4:.25 D5:.25 F5:.5"
    hB=['Am7','G7','Am7','D7','F6','C6','Dm7','G7']
    for s,h in enumerate((hA,hA,hB,hA)):
        o=s*32
        if s!=2:
            for t0,x in ((0,A[0]),(16,A[1])):
                m.linha('trp',o+t0,x,102,.8)
                if s: m.linha('sax',o+t0,x,84,.8,tr=-12)
                if s==3: m.linha('sino',o+t0,x,84,.9,tr=12)
        else: m.linha('sax',o,B,104,.9); m.linha('sino',o,B,56,.9,tr=12)
        for i,c in enumerate(h):
            t=o+i*4; r_,n=acorde(c,2); r_=r_ if r_<43 else r_-12; tr=n[1]-n[0]
            for a,p,d in ((0,r_,.4),(.75,r_,.2),(1,r_+7,.4),(1.75,r_+12,.2),(2,r_+7,.35),(2.5,r_+tr,.35),(3,r_,.3),(3.5,r_+(10 if '7' in c else 9),.35)): m.poe('baixo',t+a,p,d,106 if a in(0,2) else 90)
            _,v=acorde(c,4); v=[x if x<72 else x-12 for x in v]
            for a in (.5,1.25,1.5,2.75,3.5): [m.poe('gui',t+a,x,.12,82) for x in v[-3:]]
            for a in (0,1.5,2.5): [m.poe('org',t+a,x,.8 if a==0 else .5,62) for x in v]
            if s in(1,3): [m.poe('trb',t+a,x-12,.18,96) for a in ((1.5,1.75,3.5) if i%2 else (3.25,3.5)) for x in v[:3]]
            if s>=2: [m.poe('cord',t,x+(12 if x<64 else 0),3.9,56) for x in v[1:3]]
            for a in (0,.75,1.5,2,2.75,3.5) if i%2 else (0,1.5,2,2.75): m.poe('bat',t+a,36,.2,112 if a in(0,2) else 84)
            for a in (1,3): m.poe('bat',t+a,38,.2,108)
            for a in (.75,2.25): m.poe('bat',t+a,38,.1,34)
            for z in range(16): m.poe('bat',t+z*.25,42 if z%8!=6 else 46,.1,(74,40,58,46)[z%4],.004)
            for a in (0,.5,.75,1.25,1.75,2.25,2.5,3,3.5): m.poe('bat',t+a,76,.1,60)  # tamborim
            for a in (.5,1.5,2.5,3.5): m.poe('bat',t+a,54,.1,50)
            if i==0: m.poe('bat',t,49,1.5,92)
            if i==7: [m.poe('bat',t+2+z*.25,x,.2,86+z*5) for z,x in enumerate((38,38,48,48,45,45,43,38))]
    m.salva('m_menu')
def vinhetas():
    m=Mus(140,5,1); m.inst('trp',56,104,58,50,5).inst('trb',57,90,44,45,5).inst('sax',65,80,80,45,5).inst('baixo',36,100,64,8,0).inst('sino',9,80,70,60,5)
    x="G4:.5 C5:.5 E5:.5 G5:.75 E5:.25 G5:.5 | A5:.5 F5:.5 A5:.5 C6:.75 A5:.25 C6:.5 | B5:.5 G5:.25 A5:.25 B5:.5 D6:.5 C6:3"; m.linha('trp',0,x,108,.85); m.linha('sax',0,x,92,.85,tr=-12); m.linha('sino',0,x,80,.9,tr=12)
    for t,c,d in ((0,'C',2.5),(3,'F',2.5),(6,'G7',1.6),(8,'C6',3)): r_,n=acorde(c,3); [m.poe('trb',t,k+(12 if k<52 else 0),d,92) for k in n]; m.poe('baixo',t,r_-12,d*.8,108); m.poe('bat',t,49 if t in(0,8) else 38,1,104); m.poe('bat',t,36,.3,112)
    for z in range(16): m.poe('bat',z*.5,42,.1,66)
    [m.poe('bat',7+z*.25,38,.1,80+z*9) for z in range(4)]; m.salva('m_vitoria',False)
    m=Mus(104,3,1); m.inst('trb',57,100,58,50,5).inst('tuba',58,100,64,40,0).inst('sax',66,84,76,45,5)
    m.linha('trb',0,"E4:.5 Eb4:.5 D4:.5 Db4:1.25 r:.25 G3:.5 C3:1.5",104,.95); m.linha('sax',0,"G4:.5 F#4:.5 F4:.5 E4:1.25 r:.25 B3:.5 E3:1.5",84,.95); m.linha('tuba',0,"C2:1 G1:.5 C#2:1.25 r:.25 G1:.5 C2:1.5",104)
    for t in (0,1.5,3): m.poe('bat',t,36,.3,104); m.poe('bat',t,45,.3,90)
    m.poe('bat',4,49,1,70); m.salva('m_perdeu',False)
if __name__=='__main__': colinas(); menu(); vinhetas()

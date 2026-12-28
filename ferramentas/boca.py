"""Boca do Ricky no menu: alinha cada letra ao audio (CTC) e escreve 30 bocas por segundo. 0 sorriso 1 fechada 2 E/I 3 A medio 4 A grande 5 O/U"""
import torch,json,re,numpy as np,librosa,sys,unicodedata
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
N='jonatasgrosman/wav2vec2-large-xlsr-53-portuguese'; P=Wav2Vec2Processor.from_pretrained(N); M=Wav2Vec2ForCTC.from_pretrained(N).eval(); torch.set_num_threads(2); V=P.tokenizer.get_vocab(); BL=P.tokenizer.pad_token_id
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
def alinha(lp,tk):
    T,S=len(lp),len(tk); st=[BL]+[z for t in tk for z in (t,BL)]; K=len(st); D=np.full((T,K),-1e9); B=np.zeros((T,K),int); D[0,0]=lp[0,BL]; D[0,1]=lp[0,st[1]]
    for t in range(1,T):
        for k in range(K):
            c=[(D[t-1,k],k)]
            if k>0: c.append((D[t-1,k-1],k-1))
            if k>1 and st[k]!=BL and st[k]!=st[k-2]: c.append((D[t-1,k-2],k-2))
            m=max(c); D[t,k]=m[0]+lp[t,st[k]]; B[t,k]=m[1]
    k=K-1 if D[-1,K-1]>D[-1,K-2] else K-2; r=[]
    for t in range(T-1,-1,-1): r.append(k); k=B[t,k]
    r=r[::-1]; o=[None]*S
    for t,k in enumerate(r):
        if k%2: i=k//2; o[i]=(o[i][0],t) if o[i] else (t,t)
    return o
O={}
FR=["Seja bem-vindo ao Ricky World! Já vamos começar a live!","Vamos continuar de onde paramos?","Tem certeza? Aqui você começa do zero!"]
FAL={0:"seja bem vindo ao riqui uârldi já vamos começar a laivi"}
for n,t in enumerate(FR):
    a,_=librosa.load(f'/home/claude/rw/jogo/som/voz/ricky_{h(t)}.ogg',sr=16000); x=P(a,sampling_rate=16000,return_tensors='pt').input_values
    with torch.inference_mode(): lp=M(x).logits.log_softmax(-1)[0].numpy()
    tx=re.sub(r'[^a-zà-ú ]','',FAL.get(n,t.lower().replace('-',' '))); ls=[c for c in tx if c in V or c==' ']; tk=[V['|'] if c==' ' else V[c] for c in ls]; al=alinha(lp,tk); dt=len(a)/16000/len(lp)
    rms=librosa.feature.rms(y=a,frame_length=1024,hop_length=160)[0]; rms=rms/np.percentile(rms,95); F=int(len(a)/16000*30)+1; ev=[]
    for c,s in zip(ls,al):
        c0=unicodedata.normalize('NFD',c)[0]; v={'a':4,'e':2,'i':2,'o':5,'u':5,'m':1,'b':1,'p':1,'f':1,'v':1}.get(c0)
        if c in 'ãâ': v=3
        if c0 in 'aeiou' or v==1: ev.append((s[0]*dt,v,c))
    b=np.zeros(F,int); ev.append((len(a)/16000,0,''))
    for (t0,v,c),(t1,_,_) in zip(ev,ev[1:]):
        i0=max(0,int(round(t0*30))-1); i1=int(round(t1*30))-1
        if v==1: i1=min(i1,i0+3)
        else: i1=min(i1,i0+9)
        b[i0:max(i1,i0+2)]=v
    for i in range(F): # silencio fecha a boca; fala fraca abre menos
        e=rms[min(len(rms)-1,int(i/30*100))]
        if e<.07: b[i]=0
        elif b[i]==4 and e<.45: b[i]=3
        elif b[i]==0 and e>.25: b[i]=3
    for i in range(1,F-1): # sem piscadas de um quadro
        if b[i]!=b[i-1] and b[i]!=b[i+1] and b[i]!=1: b[i]=b[i-1]
    O[t]=''.join(map(str,b)); print(t,'\n',[(round(s,2),c) for s,_,c in ev]); print(O[t])
json.dump(O,open('/home/claude/rw/jogo/fases/boca.json','w'),ensure_ascii=False)

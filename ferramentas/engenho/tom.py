"""tom do mundo: mede claro/escuro e saturação do cenário que já existe em cada mundo e traz a peça nova para a mesma faixa"""
import json,glob,re,cv2,numpy as np,pickle,os
A='/home/claude/rw/jogo/arte/'
def mede():
    S=json.load(open(A+'sprites.json')); C={}; R={}
    for w in range(1,11):
        N=set()
        for f in glob.glob(f'/home/claude/rw/jogo/fases/{w}-*.txt'):
            h=open(f).read().split('\n---\n')[0]; m=re.search(r'^tema=(.*)$',h,re.M)
            if m: N|={k for k in S if k.startswith('g_'+m.group(1).strip()+'_')}
            m=re.search(r'^marcos=(.*)$',h,re.M); N|=set(m.group(1).split(',')) if m else set()
        P=[]
        for n in N:
            if n not in S: continue
            fo=S[n]['folha']; 
            if fo not in C:
                g=[p for p in (A+fo+'.png',*glob.glob(A+'**/'+fo+'.png',recursive=True)) if os.path.exists(p)]; C[fo]=cv2.imread(g[0],-1) if g else None
            if C[fo] is None: continue
            for q in S[n]['q'][:1]: I=C[fo][q[1]:q[1]+q[3],q[0]:q[0]+q[2]]; P.append(I[I[...,3]>128][::3,:3])
        if not P: print('sem peça',w,sorted(N)[:5]); P=[np.array([[90,90,90]],np.uint8)]
        P=np.concatenate(P)[:,None]; L=cv2.cvtColor(P,cv2.COLOR_BGR2LAB).astype(float)[:,0]; cr=np.hypot(L[:,1]-128,L[:,2]-128); R[w]=dict(L=L[:,0].mean(),dL=L[:,0].std(),C=cr.mean(),p90=np.percentile(L[:,0],92),c90=np.percentile(cr,92),n=len(N))
    return R
T_=None
ALVO={4:(84,34),9:(98,42),10:(104,42)} # mundos de noite: o cenário é pintado claro e escurece no jogo
LUZ={1:(1,1,.98),2:(1.04,.99,.91),3:(.95,.99,1.05),4:(.95,.94,1.07),5:(1.07,.96,.90),6:(1.02,1,.98),7:(.99,.95,1.06),8:(1.05,.98,.90),9:(1.08,.94,.94),10:(.96,.96,1.07)}
def alvo(w):
    global T_
    if w in ALVO: return ALVO[w]
    if T_ is None: T_=mede()
    return T_[w]['L']*.86,min(T_[w]['C'],48)*.92
def curva(I,w,f=.70): # quanto clarear (sem perder o traço escuro) e quanto de cor deixar
    mu,sd,c=medida(I); L,C=alvo(w); q=mu+np.clip(L-mu,-48,52)*f; m=I[...,3]>0; l=cv2.cvtColor(I[...,:3],cv2.COLOR_RGB2LAB).astype(float)[m][:,0]/255; lo,hi=.42,1.9
    for _ in range(24):
        g=(lo+hi)/2
        if (255*l**g).mean()>q: lo=g
        else: hi=g
    return g,1+(np.clip(C/max(c,1),.66,1.04)-1)*f
def afina(I,w,cv=None,f=.70):
    m=I[...,3]>0
    if m.sum()<4: return I
    g,k=cv or curva(I,w,f); L=cv2.cvtColor(I[...,:3],cv2.COLOR_RGB2LAB).astype(float); l=255*(L[...,0]/255)**g; l=np.where(l>215,215+(l-215)*.62,l); O=np.dstack([l,128+(L[...,1]-128)*k,128+(L[...,2]-128)*k]).clip(0,255).astype(np.uint8); O=np.clip(cv2.cvtColor(O,cv2.COLOR_LAB2RGB)*np.array(LUZ[w]),0,255).astype(np.uint8); R=I.copy(); R[...,:3]=np.where(m[...,None],O,I[...,:3]); return R
def medida(I): m=I[...,3]>0; L=cv2.cvtColor(I[...,:3],cv2.COLOR_RGB2LAB).astype(float)[m]; return L[:,0].mean(),L[:,0].std(),np.hypot(L[:,1]-128,L[:,2]-128).mean()
MUNDO_DE={'en_dente':1,'en_semente':1,'en_ampu':2,'en_bola':3,'en_laje':5,'en_polia':5,'en_corrente':5,'en_gru':5,'en_concha':6,'en_coxim':6,'en_seta':6,'en_espelho':7,'en_roda':8,'en_ponte':8,'en_fole':8,'en_nota':9,'en_col':9,'en_troca':10,'en_jato':10}
def tudo(S): # aplica no conjunto: o mesmo ajuste para todos os quadros de uma peça, e corda igual ao apoio dela
    CV={}
    for n,F in S.items():
        if n.startswith(('en_apoio','en_corda')): w=int(''.join(c for c in n if c.isdigit())); ch=f'apoio{w}'; ref=S[f'en_apoio{w}'][0][0]
        else:
            r=next((k for k in sorted(MUNDO_DE,key=len,reverse=True) if n.startswith(k)),None)
            if r is None or n.endswith('x'): continue
            w=MUNDO_DE[r]; ch=r; ref=F[0][0]
        if ch not in CV: CV[ch]=curva(ref,w); print('tom',ch,'mundo',w,'claro %.0f -> alvo %.0f'%(medida(ref)[0],alvo(w)[0]),'curva %.2f cor %.2f'%CV[ch])
        cv=CV[ch]; lev={4:.80,9:.58,10:.84}.get(w,1.) if n.startswith('en_corda') else 1. # o que se agarra fica um pouco mais claro que o apoio: dá para ler no escuro
        S[n]=[(afina(I,w,(cv[0]*lev,cv[1]*(.86 if lev<.7 else 1))),ax,ay) for I,ax,ay in F]
if __name__=='__main__':
    R=mede(); S=json.load(open(A+'sprites.json')); E=cv2.imread(A+'engmundos.png',-1); G=cv2.imread(A+'engenhos.png',-1)
    W={'en_dente':1,'en_ampu':2,'en_bola4':3,'en_laje':5,'en_gru':5,'en_concha':6,'en_coxim':6,'en_espelho':7,'en_roda':8,'en_roda_p':8,'en_ponte':8,'en_fole':8,'en_nota':9,'en_col_m':9,'en_troca_a':10,'en_troca_b':10,**{f'en_apoio{i}':i for i in range(1,11)}}
    for w in R: print(w,{k:round(float(v),1) for k,v in R[w].items()})
    for n,w in W.items():
        if n in S: q=S[n]['q'][0]; X=E if S[n]['folha']=='engmundos' else G; I=X[q[1]:q[1]+q[3],q[0]:q[0]+q[2]][...,[2,1,0,3]]; mu,sd,c=medida(I); print(f"{n:12} m{w} claro {mu:5.0f} (alvo {alvo(w)[0]:.0f})  cor {c:4.0f} (alvo {alvo(w)[1]:.0f})")

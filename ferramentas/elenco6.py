"""Ricky, transformacoes, chefes e inimigos a partir das pranchas do SpriteCook, em resolucao nativa.
Cada item: nome -> (quadros, pivos, k) com k = unidades do jogo por pixel guardado (3x)."""
import cv2,numpy as np,os
FO=['ricky','cabeludo','capa','eletrico','gelo','blindado','ninja','submarino','mineiro','mini','gigante','rickanjo']
U=1.27 # unidades por pixel de arte do Ricky na prancha de 320
def le(p): I=cv2.imread(p,-1); I[I[...,3]<128]=0; I[...,3]=np.where(I[...,3]>0,255,0); return I
def recorta(I,q,cols,lins,cinza=None):
    """I com q quadros lado a lado -> por celula: lista de quadros no mesmo recorte. O dono de cada pedaco vem do primeiro quadro; pedaco que junta dois vizinhos e cortado na cintura entre eles"""
    w=I.shape[1]//q; F=[I[:,i*w:(i+1)*w] for i in range(q)]; H=I.shape[0]; un=np.max([f[...,3] for f in F],0); lin=(un>0).sum(1); topo=int(np.argmax(lin>0)); B=[topo]
    for r in range(1,lins):
        c=topo+int((H-topo)*r/lins); j=int((H-topo)*.13); a=max(B[-1]+8,c-j); seg=lin[a:c+j]; z=np.where(seg==seg.min())[0]; B.append(a+int(z[len(z)//2]))
    B.append(H); R=[]
    for r in range(lins):
        G=[f[B[r]:B[r+1]].copy() for f in F]; cw=w/cols; M=[]
        for t,g in enumerate(G):
            al=(g[...,3]>0).astype(np.uint8); n,l,s,ce=cv2.connectedComponentsWithStats(al,connectivity=8); m=np.full(l.shape,-1,int)
            for j in range(1,n):
                k=l==j; xs=np.where(k)[1]; ar=[int(((xs>=c*cw)&(xs<(c+1)*cw)).sum()) for c in range(cols)]; T=s[j,4]; gr=[c for c in range(cols) if ar[c]>.24*T and ar[c]>380]
                if len(gr)>1:
                    col=k.sum(0); cor=[0]
                    for c in gr[:-1]:
                        x=int((c+1)*cw); d=int(cw*.30); e=col[max(0,x-d):x+d]; z=np.where(e==e.min())[0]; cor.append(max(0,x-d)+int(z[np.argmin(abs(z-d))]))
                    cor.append(w); xx=np.arange(w)[None].repeat(k.shape[0],0)
                    for i,c in enumerate(gr): m[k&(xx>=cor[i])&(xx<cor[i+1])]=c
                elif t==0 or T>380: m[k]=int(np.clip(ce[j][0]//cw,0,cols-1)) if t==0 or max(ar)>.62*T else int(np.argmax([ (k&M0[c]).sum() for c in range(cols)]))
                else: # faisca ou objeto solto: fica com o corpo mais perto
                    m[k]=int(np.argmin([abs(ce[j][0]-CX0[c]) if CX0[c] is not None else 1e9 for c in range(cols)]))
            if t==0: M0=[cv2.dilate((m==c).astype(np.uint8),np.ones((5,5)))>0 for c in range(cols)]; CX0=[float(np.where(m==c)[1].mean()) if (m==c).any() else None for c in range(cols)]
            if cinza and cinza[0]==r: # punho de metal que entrou na celula da direita volta para o dono
                hs=cv2.cvtColor(g[...,:3],cv2.COLOR_BGR2HSV); xx=np.arange(w)[None].repeat(g.shape[0],0); z=((m==cinza[2])&(hs[...,1]<70)&(hs[...,2]<235)&(xx<(cinza[2]+.42)*cw)).astype(np.uint8); z=cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((3,3))); nn,ll,ss,_=cv2.connectedComponentsWithStats(z)
                if nn>1:
                    j=1+int(ss[1:,4].argmax())
                    if ss[j,4]>250: k=cv2.morphologyEx((ll==j).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0; k=(cv2.dilate(k.astype(np.uint8),np.ones((3,3)))>0)&(g[...,3]>0)&((hs[...,1]<90)|(hs[...,2]<60)|k); m[k]=cinza[1]
            M.append(m)
        for c in range(cols):
            C=[]
            for g,m in zip(G,M): z=g.copy(); z[m!=c]=0; C.append(z)
            u=np.max([z[...,3] for z in C],0); yy,xx=np.where(u>0)
            if len(yy)<30: R.append(None); continue
            y0,y1,x0,x1=yy.min(),yy.max()+1,xx.min(),xx.max()+1; C=[z[y0:y1,x0:x1] for z in C]
            for i in range(len(C)): # quadro que falhou repete o vizinho
                if (C[i][...,3]>0).sum()<.45*(C[0][...,3]>0).sum(): C[i]=C[i-1] if i else C[0]
            R.append(C)
    return R
def caixa(f): yy,xx=np.where(f[...,3]>0); return yy.min(),yy.max()+1,xx.min(),xx.max()+1
def pe(f):
    y0,y1,x0,x1=caixa(f); b=f[max(y0,y1-int((y1-y0)*.16)):y1]; xx=np.where(b[...,3].any(0))[0]; c=np.where(f[...,3]>0)[1].mean(); return [float((xx.min()+xx.max()+1)/2*.5+c*.5),y1]
def gira(f,a,e=3):
    g=np.repeat(np.repeat(f,e,0),e,1); h,w=g.shape[:2]; d=int(np.hypot(h,w))+4; M=cv2.getRotationMatrix2D((w/2,h/2),-a,1); M[:,2]+=[d/2-w/2,d/2-h/2]; r=cv2.warpAffine(g,M,(d,d),flags=cv2.INTER_NEAREST)[::e,::e].copy(); r[r[...,3]<128]=0; y0,y1,x0,x1=caixa(r); return r[y0:y1,x0:x1]
def corta(f): y0,y1,x0,x1=caixa(f); return f[y0:y1,x0:x1]
def heroi():
    o={}; base=recorta(le('sc/ricky_formas.png'),1,4,3); alt=[caixa(b[0])[1]-caixa(b[0])[0] for b in base]; an={n:recorta(le(f'sc/r_{n}.png'),q,4,3) for n,q in (('parado',6),('anda',8),('corre',8))}; po={}
    for n in ('pula','cai','bunda','borda','parede','agacha','soco','dano','festa','escada','salto2'): I=le(f'sc/r_{n}.png'); po[n]=(recorta(I,1,4,3),320/I.shape[0])
    for i,f in enumerate(FO):
        u=U*(.74 if f=='mini' else 1.0); k=u/3
        for n in an:
            C=an[n][i]; h0=caixa(C[0])[1]-caixa(C[0])[0]; p=pe(C[0]); o[f'{f}_{n}']=(C,[p]*len(C),k*alt[i]/h0)
        P={n:corta(po[n][0][i][0]) for n in po}; K={n:k*po[n][1] for n in po}
        cx=lambda g:[float(np.where(g[...,3]>0)[1].mean()),g.shape[0]]
        def poe(nm,L,kk,pv=None): o[f'{f}_{nm}']=(L,[pv or cx(g) for g in L] if not isinstance(pv,list) or not pv or not isinstance(pv[0],list) else pv,kk)
        poe('pula',[P['pula']],K['pula']); poe('cai',[P['cai']],K['cai']); poe('dano',[P['dano']],K['dano']); poe('lanca',[P['soco']],K['soco']); poe('soco',[P['soco']]*2,K['soco']); poe('parede',[P['parede']],K['parede'])
        a=P['agacha']; poe('agacha',[a,a,np.vstack([a[:0],a[1:]])],K['agacha']); fe=P['festa']; o[f'{f}_festa']=([fe,fe],[cx(fe),[cx(fe)[0],cx(fe)[1]+4]],K['festa']); e=P['escada']; poe('escada',[e,e[:,::-1].copy()],K['escada'])
        b=P['bunda']; o[f'{f}_bunda']=([b,b,a],[cx(b),cx(b),cx(a)],K['bunda']) if abs(K['bunda']-K['agacha'])<1e-6 else ([b,b,b],[cx(b)]*3,K['bunda'])
        g=P['borda']; topo=(58 if f=='mini' else 116 if f=='gigante' else 84)/(K['borda']*3); o[f'{f}_borda']=([g,g[:,:].copy()],[[cx(g)[0]+3,topo],[cx(g)[0]+3.6,topo]],K['borda']); s=P['salto2']; o[f'{f}_salto2']=([s],[[s.shape[1]/2,s.shape[0]/2]],K['salto2'])
        o[f'{f}_transf']=([fe,P['pula'] if K['pula']==K['festa'] else fe,fe],[cx(fe)]*3,K['festa'])
    for p,nm in (('conversa3_v','fala'),('especial_v','especial'),('morte_v','morte')):
        if not os.path.exists(f'sc/{p}.png'): continue
        I=le(f'sc/{p}.png'); d=I.shape[1]//8; I=I if d<330 else cv2.resize(I,(8*(d//2),I.shape[0]//2),interpolation=cv2.INTER_NEAREST); R=recorta(I,8,4,3)
        for i,f in enumerate(FO):
            if nm=='fala' and not f in ('ricky','rickanjo'): continue
            C=R[i]; h0=caixa(C[0])[1]-caixa(C[0])[0]; p0=pe(C[0]); C=C if nm=='fala' else [C[5],C[7]] if nm=='especial' else C[2:8]; o[f'{f}_{nm}']=(C,[p0]*len(C),U*(.74 if f=='mini' else 1.0)/3*alt[i]/h0)
    P=lambda i,n:corta(po[n][0][i][0]); kp=U/3*po['pula'][1]; meio=lambda g:[g.shape[1]/2,g.shape[0]*.5+27]
    nj=P(6,'soco'); o['ninja_corta']=([nj],[[nj.shape[1]*.42,nj.shape[0]]],U/3)
    mi=[P(8,'festa'),P(8,'soco'),P(8,'agacha'),P(8,'agacha')]; o['mineiro_cava']=(mi,[[g.shape[1]*.45,g.shape[0]] for g in mi],U/3)
    v=lambda i,A:([gira(P(i,'pula'),a) for a in A],None,kp)
    for n,i,A in (('capa_plana',2,(66,70,74,70)),('capa_sobe',2,(12,16,12)),('capa_mergulha',2,(104,108)),('capa_desce',2,(128,)),('submarino_nada',7,(58,66,74,66)),('submarino_rapido',7,(80,86,92,86)),('submarino_sobe',7,(10,20,10,0))): L,_,k=v(i,A); o[n]=(L,[meio(g) for g in L],k)
    return o
CH1=['trollzito','moneycoach','climatico','teorico','ragegamer','haterzinho']; CH2=['guruzinha','botnet','rainha','rainha2','rainha3','rainhaf']
ALT=dict(trollzito=172,moneycoach=146,climatico=150,teorico=144,ragegamer=150,haterzinho=146,guruzinha=160,botnet=172,rainha=160,rainha2=168,rainha3=182,rainhaf=214)
def chefes():
    o={}
    for L,p in ((CH1,'ch1'),(CH2,'ch2')):
        A=recorta(le(f'sc/{p}_anda.png'),8,3,2); T=recorta(le(f'sc/{p}_ataca.png'),8,3,2,(0,1,2) if p=='ch2' else None)
        for i,n in enumerate(L):
            C=A[i]; y0,y1,_,_=caixa(C[0]); k=ALT[n]/(y1-y0)/3; o[n+'_anda']=(C,[pe(C[0])]*8,k); D=T[i]; b0,b1,_,_=caixa(D[0]); oq={'rainha':[1,2,3,7,7,7],'botnet':[1,2,3,5,6,7],'rainhaf':[1,2,3,5,6,7]}.get(n,range(1,8)); o[n+'_ataca']=([D[j] for j in oq],[pe(D[0])]*len(oq),ALT[n]/(b1-b0)/3); m=gira(corta(C[0]),-82); o[n+'_morto']=([m],[[m.shape[1]/2,m.shape[0]]],k)
    if os.path.exists('sc/conversa_v.png'):
        for L,p in ((CH1,'conversa2_v'),(CH2,'conversa_v')):
            I=le(f'sc/{p}.png'); I=I if I.shape[0]<330 else cv2.resize(I,(I.shape[1]//2,I.shape[0]//2),interpolation=cv2.INTER_NEAREST); A=recorta(I,8,3,2)
            for i,n in enumerate(L):
                if n=='rainha2': continue
                C=A[i]; y0,y1,_,_=caixa(C[0]); o[n+'_fala']=(C,[pe(C[0])]*8,ALT[n]/(y1-y0)/3)
    F4=['rainha','rainha2','rainha3','rainhaf']; hh=lambda I:I if I.shape[0]<330 else cv2.resize(I,(I.shape[1]//2,I.shape[0]//2),interpolation=cv2.INTER_NEAREST)
    if os.path.exists('sc/feitataca_v.png'):
        An,At,Fa=[recorta(hh(le(f'sc/feit{k}_v.png')),8,2,2) for k in ('anda','ataca','fala')]; al=dict(rainha=170,rainha2=182,rainha3=200,rainhaf=232)
        for i,n in enumerate(F4):
            for nm,X in (('anda',An if n in ('rainha2','rainha3') else Fa),('ataca',At),('fala',Fa)):
                C=X[i]; y0,y1,_,_=caixa(C[0]); C=C[1:7] if nm=='ataca' else C; o[f'{n}_{nm}']=(C,[pe(X[i][0])]*len(C),al[n]/(y1-y0)/3)
            m=gira(corta(Fa[i][0]),-82); o[n+'_morto']=([m],[[m.shape[1]/2,m.shape[0]]],o[n+'_fala'][2])
    return o
# largura em unidades do jogo
L1=dict(quartzo=80,areia=70,lobo=84,brasa=70,morcego=68,slime=56,escaravelho=72,aranha=68,escorpiao=68,corvo=66,raio=76,lesma=72); L2=dict(pinguim=54,esqueleto=56,cavaleiro=66,patrulha=62,torre=70,olho=56,peixe=66,polvo=62,mimico=68,morcristal=72,planta=56,toupeira=68); L3=dict(cogumelo=48,besouro=64,abelha=54,caranguejo=64,lanterna=44,drone=66,vigia=52,moranguinho=62,morangovoa=66)
L4=dict(sapo=60,ourico=66,balao=68,xbomba=50,bode=74,maoleve=66,pingente=46,camaleao=68,clone=50,ima=54,foguete=80,moderador=76); L5=dict(cacto=62,ventilador=54,boneco=70,foca=78,abobora=62,vulcao=68,cegonha=84,tatu=80,impressora=66,garcom=72,camera=58,panela=74); L6=dict(arbusto=62,mumia=62,iglu=70,chama=62,fantasma=68,coruja=70,rochedo=80,tornado=68,pipa=66,geodo=66,bateria=56,aguaviva=64,elefante=100,sorvete=56,xa=1,xb=1)
def capangas(o):
    if not os.path.exists('sc/capataca_v.png'): return
    hh=lambda I:cv2.resize(I,(8*(I.shape[1]//16),I.shape[0]//2),interpolation=cv2.INTER_NEAREST) if I.shape[1]//8>300 else I
    A,T=[recorta(hh(le(f'sc/{k}_v.png')),8,2,1) for k in ('capanda','capataca')]
    for i,(n,w) in enumerate((('moranguinho',66),('morangovoa',78))):
        for nm,X,q in (('anda',A,range(8)),('ataca',T,(1,2,4))):
            C=X[i]; _,_,x0,x1=caixa(C[0]); p0=pe(C[0]); o[f'{n}_{nm}']=([C[j] for j in q],[[p0[0],caixa(C[0])[1]]]*len(q),w/(x1-x0)/3)
        z=corta(A[i][0]); z=cv2.resize(z,(z.shape[1],int(z.shape[0]*.45)),interpolation=cv2.INTER_NEAREST); o[n+'_morto']=([z],[[z.shape[1]/2,z.shape[0]]],o[n+'_anda'][2])
ATQ={'i1_anim':'ataqueb_v','i2_anim':'ataquea_v','i3_anim':'ataquec_v','inimigosn_v':'ataqued_v','inimigosm_v':'ataquee_v','inimigosr_v':'ataquef_v'}
QA=dict(tatu=(1,2),cegonha=(1,2,3),ventilador=(1,2,3),foguete=(1,),vulcao=(1,2,3),torre=(1,2,3),morcego=(1,2,3)); CA={}
def ataque(n,p):
    a=ATQ[p]
    if not os.path.exists(f'sc/{a}.png'): return None
    if a not in CA:
        I=le(f'sc/{a}.png'); d=I.shape[1]//8; I=I if d<330 else cv2.resize(I,(8*(d//2),I.shape[0]//2),interpolation=cv2.INTER_NEAREST); L,c,l=next((L,c,l) for L,q,c,l in FOLHAS if q==p); CA[a]=dict(zip(L,recorta(I,8,c,l)))
    C=CA[a][n]; w=dict(sum((list(L.items()) for L,*_ in FOLHAS),[]))[n]
    if n in ('lesma','moderador'): C=[g[:,::-1].copy() for g in C]
    _,_,x0,x1=caixa(C[0]); p0=pe(C[0]); yb=caixa(C[0])[1]; q=QA.get(n,(1,2,4)); return ([C[j] for j in q],[[p0[0],yb]]*len(q),w/(x1-x0)/3)
FOLHAS=((L1,'i1_anim',4,3),(L2,'i2_anim',4,3),(L3,'i3_anim',3,3),(L4,'inimigosn_v',4,3),(L5,'inimigosm_v',4,3),(L6,'inimigosr_v',4,4))
def inimigos():
    o={}
    for L,p,c,l in ((L1,'i1_anim',4,3),(L2,'i2_anim',4,3),(L3,'i3_anim',3,3),(L4,'inimigosn_v',4,3),(L5,'inimigosm_v',4,3),(L6,'inimigosr_v',4,4)):
        I=le(f'sc/{p}.png'); d=I.shape[1]//8; I=I if d<330 else cv2.resize(I,(8*(d//2),I.shape[0]//2),interpolation=cv2.INTER_NEAREST); R=recorta(I,8,c,l)
        for (n,w),C in zip(L.items(),R):
            if n in ('xbomba','xa','xb') or C is None: continue
            if n in ('lesma','moderador'): C=[g[:,::-1].copy() for g in C]
            _,_,x0,x1=caixa(C[0]); k=w/(x1-x0)/3; p0=pe(C[0]); yb=max(caixa(g)[1] for g in C[:1]); o[n+'_anda']=(C,[[p0[0],yb]]*8,k); o[n+'_ataca']=ataque(n,p) or ([C[2],C[4]],[[p0[0],yb]]*2,k); z=corta(C[0]); z=cv2.resize(z,(z.shape[1],max(6,int(z.shape[0]*.45))),interpolation=cv2.INTER_NEAREST); o[n+'_morto']=([z],[[z.shape[1]/2,z.shape[0]]],k)
    capangas(o); return o

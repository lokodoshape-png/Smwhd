# apoios: o braço onde a corda amarra (âncora) fica 432 unidades acima do chão e a 192 do pé
def reduz2(I,e,an=(0,0),lim=120,ex=1.):
    H,W=I.shape[:2]; w,h=max(1,round(W*e*ex)),max(1,round(H*e)); F=I.astype(np.float32); F[...,:3]*=F[...,3:]/255; R=cv2.resize(F,(w,h),interpolation=cv2.INTER_AREA); a=R[...,3]; O=np.zeros((h,w,4),np.uint8); m=a>lim; O[m,:3]=np.clip(R[m][:,:3]*255/a[m][:,None],0,255); O[m,3]=255; return O,(an[0]*w/W,an[1]*h/H)
def descontamina(I,verde): # tira o resto da cor do fundo na beirada
    O=I.copy(); m=O[...,3]>0; b=m&(cv2.erode(m.astype(np.uint8),np.ones((11,11)))==0); c=O[...,:3].astype(int); R,G,B=c[...,0],c[...,1],c[...,2]
    if verde: q=b&(G>np.maximum(R,B)+18); O[...,1][q]=np.maximum(R,B)[q]
    else: # sobra da sombra rosa: some quando encosta no fundo
        b2=m&(cv2.erode(m.astype(np.uint8),np.ones((27,27)))==0); q=b2&(np.minimum(R,B)>G+9); lu=c.mean(2); O[q,:3]=np.clip(lu[q][:,None]*np.array([.62,.44,.34]),0,255)
    return O
def chave(n,tol): # fundo verde com folha verde em cima: tira só a cor do fundo, não o matiz
    a=cv2.cvtColor(cv2.imread(n+'.png'),cv2.COLOR_BGR2RGB); f=a.astype(np.float32); H,W=a.shape[:2]; q=np.zeros((H,W),bool); q[:24]=q[-24:]=True; q[:,:24]=q[:,-24:]=True; md=np.median(a[q],0); ok=np.abs(f-md).max(2)<34; bg=cv2.GaussianBlur(f*ok[...,None],(0,0),60)/np.maximum(cv2.GaussianBlur(ok.astype(np.float32),(0,0),60),.02)[...,None]
    m=np.abs(f-bg).max(2)<tol; n_,l=cv2.connectedComponents(m.astype(np.uint8)); ar=np.bincount(l.ravel()); g=ar>60; g[0]=False; m=~g[l]; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); return np.dstack([a,m*255]).astype(np.uint8)
# mundo: arquivo, chão, topo do braço, x do pé, fundo verde?, caixas apagadas
AP={1:('s1_29',1118,562,290,0,[]),2:('s2_29',1098,476,290,1,[]),3:('s3_7',1128,262,275,0,[]),4:('s4_29',1150,506,320,1,[]),5:('s5_7',1122,214,285,0,[]),6:('s6_29',1136,226,220,0,[]),7:('s7_7',1150,182,230,1,[]),8:('s8_7',1142,246,235,0,[(780,312,960,520)]),9:('s9_29',1190,200,255,1,[]),10:('s10_29',1150,220,265,1,[])}
def apoio(w,extra=0):
    n,ch,br,pe,vd,ap=AP[w]; I=chave('bruto9/'+n,30) if vd else abre('bruto9/'+n,38); I=limpo(I,900); I[ch+(6 if w in(1,4) else 2):]=0
    for a,b,c,d in ap: I[b:d,a:c]=0
    I=limpo(descontamina(I,vd) if w!=2 else I,900); I=tapa(I); u=432/(ch-br); return I,u,ch,br,pe
def tapa(I): # furinhos dentro da peça voltam a ser cheios
    m=(I[...,3]>0).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(1-m); O=I.copy()
    for i in range(1,n):
        if st[i,4]<60: O[l==i,3]=255
    return O
# pórtico da balança: o mesmo apoio do vulcão com o braço mais comprido. Âncora: pé, no chão
I,u,ch,br,pe=apoio(5); Z=I[:,400:].copy(); Z[400:]=0; J=np.concatenate([I[:,:760],Z],1); J[500:,520:]=0; O,p=reduz2(J,.50/K,(pe,ch)); add('en_gru',nitido(limpo(O,30)),p[0],p[1]); bb=caixa(O); print('pórtico',bb[2]-bb[0],bb[3]-bb[1],'braço até',round((bb[2]-p[0])*K))
# coluna do palco
I=limpo(abre('bruto8/coluna_29'),400); I=descontamina(I,1); bb=caixa(I); cx=(bb[0]+bb[2])/2; e=.27/K; a=I[...,3]>0; larg=[np.ptp(np.nonzero(a[y])[0])+1 if a[y].any() else 0 for y in range(I.shape[0])]; print('coluna',bb,[larg[y] for y in range(80,1040,60)])
F=I[300:820].astype(float); melhor=min(range(60,240),key=lambda d:np.abs(F[:-d]-F[d:])[:250].mean()); print('período do fuste',melhor)
yc=next(y for y in range(150,400) if larg[y]<min(larg[150:800])*1.25 and larg[y+12]<min(larg[150:800])*1.25); yb=next(y for y in range(1000,500,-1) if larg[y]<min(larg[150:800])*1.25 and larg[y-10]<min(larg[150:800])*1.25); print('capitel até',yc,'base desde',yb)
for n,a0,a1 in(('t',bb[1],yc),('b',yb,bb[3])): O,p=reduz2(I[a0:a1],e,(cx,0 if n=='t' else a1-a0)); add('en_col_'+n,nitido(O),p[0],p[1])
O,p=reduz2(I[yc+10:yc+10+melhor],e,(cx,0)); add('en_col_m',nitido(O),p[0],0)
# jato das placas: bocal parado e chama que pulsa
I=limpo(abre('bruto8/jato_63'),60); I=descontamina(I,1); bb=caixa(I); cx=(bb[0]+bb[2])/2; c=I[...,:3].astype(int); fogo=(c[...,1]>150)&(c[...,2]>170)&(c[...,0]<200)&(I[...,3]>0); yf=np.nonzero(fogo.sum(1)>40)[0].min(); print('jato',bb,'chama desde',yf)
for s in (1.,1.28,.84,1.12):
    A=I[bb[1]:yf,bb[0]:bb[2]]; Bq=I[yf:bb[3],bb[0]:bb[2]]; Bq=cv2.resize(Bq,(Bq.shape[1],int(Bq.shape[0]*s*1.25)),interpolation=cv2.INTER_LINEAR); J=np.concatenate([A,Bq]); O,p=reduz2(J,.085/K,(J.shape[1]/2,(yf-bb[1])*.45)); add('en_jato',nitido(O),p[0],p[1])
# almofada de nuvem da concha: fundo e beirada da frente
I=limpo(abre('bruto8/coxim_29'),900); bb=caixa(I); e=.128/K; cx=(bb[0]+bb[2])/2; O,p=reduz2(I,e,(cx,bb[3])); O=nitido(O); add('en_coxim',O,p[0],p[1]); yl=int((bb[1]+(bb[3]-bb[1])*.45)*O.shape[0]/I.shape[0]); Q=O.copy(); Q[:yl]=0; add('en_coxim',Q,p[0],p[1]); print('almofada',caixa(O))

# motor que segura a ponte
I=limpo(abre('bruto10/fole_63'),900); I=descontamina(I,0); I[548:]=0; bb=caixa(I); e=62/(bb[2]-bb[0])/K; O,p=reduz2(I,e,(390,bb[1])); add('en_fole',nitido(limpo(O,20)),p[0],p[1]); print('motor',caixa(O))

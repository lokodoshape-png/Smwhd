# corda e apoio saem da MESMA pintura: o nó fica na peça parada, a parte que balança é fatiada e desenhada por trás dele
SU=300.; NO_=24.
# mundo: arquivo, chão, topo do braço, pé, corda x, pivô, caixa da corda, fim do trecho de cima (laço, sino...), trecho reto, ponta, apagar, fundo verde
TB={1:('bruto11/t1_7',1135,418,310,548,478,(512,584),478,(500,900),(900,978),[],0),2:('bruto12/u2_29',1168,276,190,515,322,(482,600),560,(560,930),(930,1172),[(380,1135,800,1216)],1),3:('bruto12/u3_29',1142,236,220,510,345,(458,600),640,(645,930),(930,1098),[(395,1090,800,1216)],0),4:('bruto13/u4_29',1172,328,250,530,388,(493,585),388,(400,930),(930,1097),[(430,1140,960,1216)],1),
5:('bruto11/t5_7',1132,200,235,613,314,(532,695),314,(330,640),(640,814),[(480,1060,960,1216)],0),6:('bruto12/u6_7',1124,224,265,560,345,(478,645),522,(522,960),(960,1128),[(420,1085,960,1216)],0),7:('bruto13/u7_7',1140,146,190,613,247,(565,660),247,(258,780),(788,968),[(330,1100,960,1216)],1),8:('bruto12/u8_63',1182,252,195,610,374,(570,655),374,(384,820),(820,1048),[(0,1160,110,1216),(330,1100,960,1216)],0),
9:('bruto13/u9_29',1182,190,190,530,236,(488,585),236,(250,940),(945,1112),[(280,1140,960,1216)],1),10:('bruto12/u10_7',1166,162,170,592,224,(555,630),376,(376,870),(870,1018),[(300,1100,960,1216)],1)}
def junta_corda(C,y0,yt,reto,ponta,total): # em cima como foi pintada, no meio só o necessário, embaixo a ponta inteira
    topo=C[y0:yt]; pt=C[ponta[0]:ponta[1]]; m=int(round(total-len(topo)-len(pt))); a,b=reto; partes=[pt]; resto=m
    F=C.astype(np.float32); F[...,:3]*=F[...,3:]/255; alvo=F[yt-10:yt] if yt>y0+12 else None
    while resto>0:
        t=min(resto,b-a-30); fim=b if len(partes)==1 else None
        if fim is None: # outra volta do mesmo trecho: procura onde emenda
            ini=partes[0][:10].astype(np.float32); ini[...,:3]*=ini[...,3:]/255; fim=min(range(a+t,b-10),key=lambda y:np.abs(F[y:y+10]-ini).mean())
        partes.insert(0,C[fim-t:fim]); resto-=t
    if alvo is not None and len(partes)>1: # encosta o meio no laço onde o desenho combina
        g=partes[0]; melhor=min(range(-26,27),key=lambda d:np.abs(F[max(a,b-len(g)+d)-5:max(a,b-len(g)+d)+5]-alvo[:10]).mean()); k=max(a,b-len(g)+melhor); partes[0]=C[k:k+len(g)]
    return np.concatenate([topo]+partes)
CH2=chave if 'chave' in globals() else None
ci=descontamina(limpo(chave('bruto12/u10_7',30),500),1)[420:720,566:618]; g_=ci[...,:3].astype(float).mean(2); ACO=ci.copy(); ACO[...,:3]=np.clip(np.dstack([g_*1.2+10,g_*1.2+12,g_*1.28+18]),0,255); ACO=cv2.resize(ACO,(44,300),interpolation=cv2.INTER_AREA) # cabo de aço torcido: mesma pintura do cabo do mundo 10, em cinza
for w,(n,ch,br,pe,rx,pv,(bx0,bx1),yt,reto,pt,ap,vd) in TB.items():
    u=432/(ch-br); e=u/K; I=chave(n,30) if vd else abre(n,38); I=limpo(I,500)
    for a,b,c,d in ap: I[b:d,a:c]=0
    if w==7: g7=np.zeros(I.shape[:2],np.uint8); cv2.fillPoly(g7,[np.array([(600,786),(627,786),(657,826),(657,918),(613,968),(570,918),(570,826)],np.int32)],1); yy_,xx_=np.mgrid[:I.shape[0],:I.shape[1]]; I[(yy_>=786)&(xx_>520)&(g7==0)]=0; Z7=cv2.cvtColor(cv2.imread('bruto13/u7_7.png'),cv2.COLOR_BGR2RGB); I[g7>0,:3]=Z7[g7>0]; I[g7>0,3]=255
    if w==3: yy_,xx_=np.mgrid[:I.shape[0],:I.shape[1]]; I[(xx_<163)&(yy_>520)&(yy_<1010)&(I[...,:3].max(2)<150)]=0
    if w==5: bb_=I[...,:3].astype(int); I[(bb_[...,2]>bb_[...,1]*.9)&(bb_[...,0]>130)&(np.mgrid[:I.shape[0],:I.shape[1]][0]>600)&(np.mgrid[:I.shape[0],:I.shape[1]][1]>520)]=0
    C=np.zeros_like(I); C[max(0,pv-int(14/u)):,bx0:bx1]=I[max(0,pv-int(14/u)):,bx0:bx1]; C[pt[1]:]=0
    if w in(2,3): bx0_,bx1_=bx0-38,bx1+22; C[yt:pt[1],bx0_:bx1_]=I[yt:pt[1],bx0_:bx1_]; I[yt:,bx0_:bx1_]=0
    if w in(2,3,6): # a ponta termina em fios de alturas diferentes, com o traço fechado, e não num corte reto
        rs_=np.random.RandomState(w); pf=int(np.nonzero(C[...,3].any(1))[0].max())+1; pt=(pt[0],pf); cs=np.nonzero(C[pf-16:pf,:,3].any(0))[0]; c0,c1=cs.min(),cs.max(); pas=7; alt_=0
        for xx in range(c0,c1+1):
            if (xx-c0)%pas==0: alt_=int(rs_.randint(4,30)+16*abs((xx-c0)/(c1-c0+1)*2-1)**2)
            fim_=pt[1]-alt_-abs((xx-c0)%pas-pas//2)*2; C[fim_:,xx]=0; cb=np.nonzero(C[fim_-9:fim_,xx,3])[0]; C[fim_-4:fim_,xx,:3]=(C[fim_-4:fim_,xx,:3]*.28).astype(np.uint8)
    A=I.copy(); A[pv:,bx0:bx1]=0
    if w in(2,5,7): A[760:,(430 if w==2 else 500):]=0
    if w==1: yy_,xx_=np.mgrid[:I.shape[0],:I.shape[1]]; laco=(yy_<546)&(yy_>=pv)&(xx_<543-(yy_-478)*.44)&(xx_>=bx0); A[laco]=I[laco]; C[laco]=0
    A[ch+4:]=0; A=limpo(A,900)
    C=descontamina(C,vd)
    if w!=2: A=descontamina(A,vd)
    if w==10: g1=C[...,:3].astype(float).mean(2); q1=(np.mgrid[:C.shape[0],:C.shape[1]][0]>376)&(np.mgrid[:C.shape[0],:C.shape[1]][0]<868)&(C[...,3]>0); C[q1,:3]=np.clip(np.dstack([g1*.85+6,g1*1.0+10,g1*1.45+22]),0,255)[q1]
    if w==8: Zc=ACO[:,:]; C[384:816]=0; hh=816-384; C[384:816,rx-Zc.shape[1]//2:rx-Zc.shape[1]//2+Zc.shape[1]]=np.tile(Zc,(int(np.ceil(hh/Zc.shape[0])),1,1))[:hh]
    A=tapa(limpo(A,900)); py=(pv-br)*u; nos=int(round((SU-py)/NO_)); tot=nos*NO_/u; ini=pv-int(14/u); St=junta_corda(C,pv,yt,reto,pt,tot); St=np.concatenate([C[ini:pv],St])
    O,p=reduz2(A,e,(rx,br)); add(f'en_apoio{w}',nitido(limpo(O,30)),p[0],p[1]); META[f'en_apoio{w}']=dict(pe=round((rx-pe)*u,1),py=round(py,1),nos=nos)
    for i in range(nos):
        a0=(pv-ini)+i*NO_/u; y0=int(a0-(14/u if i==0 else 1/u)); y1=int(a0+NO_/u+3/u) if i<nos-1 else len(St); J=St[max(0,y0):y1]; O,p=reduz2(J,e,(rx,a0-max(0,y0))); add(f'en_corda{w}',nitido(O),p[0],p[1])
    print('mundo',w,'u',round(u,3),META[f'en_apoio{w}'])

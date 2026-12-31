"""efeitos, golpes e munições pintados (tools/hf13/ef01..ef09.jpeg) -> arte/efx14.png e metas. Pode repetir: guarda o meta antigo em /tmp só na 1a vez."""
import sys,json,os,cv2,numpy as np
D='/home/claude/rw/tools/hf13/'; A='/home/claude/rw/jogo/arte/'; S=json.load(open(A+'sprites.json'))
V='/home/claude/rw/tools/sprites_antes_efx14.json'
if not os.path.exists(V): json.dump(S,open(V,'w'))
O=json.load(open(V)); IM={}
def folha(n):
    if n in IM: return IM[n]
    I=cv2.imread(D+n+'.jpeg').astype(np.float32); b,g,r=I[...,0],I[...,1],I[...,2]; vd=I[4,4,1]>200; m=np.clip(((g-np.maximum(b,r)) if vd else (np.minimum(b,r)-g))/250,0,1); m=np.clip((m-.15)/.76,0,1); a=1-m; c=(I-m[...,None]*np.array([0,254,0] if vd else [254,0,254]))/np.maximum(a,.06)[...,None]
    if vd: c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2])*1.02+6)
    IM[n]=(np.clip(c,0,255),a,I); return IM[n]
def quadro(n,y0,y1,i,duro=False,nc=8):
    C,a,I=folha(n); T=I.shape[1]; w=T//nc; s=slice(int(y0*T/1000),int(y1*T/1000)),slice(i*w,(i+1)*w); c=C[s].copy(); al=a[s].copy(); al[al<.10]=0
    if duro: al=(al>.55).astype(np.float32); c=np.where(al[...,None]>0,np.where(a[s][...,None]>.97,I[s],c),0)
    k,l,st,_=cv2.connectedComponentsWithStats((al>.3).astype(np.uint8)) # sujeira de compressão
    for z in range(1,k):
        if st[z,4]<12: al[l==z]=0
    return c,al
def reduz(c,al,e,duro):
    N=(max(1,round(al.shape[1]*e)),max(1,round(al.shape[0]*e))); p=cv2.resize(c*al[...,None],N,interpolation=cv2.INTER_AREA); m=cv2.resize(al,N,interpolation=cv2.INTER_AREA); q=p/np.maximum(m,.02)[...,None]
    m=(m>.42)*1. if duro else np.where(m>.72,1,np.where(m>.45,.8,np.where(m>.24,.45,np.where(m>.1,.2,0)))) # poucos degraus de transparência: continua pixel
    return np.dstack([np.clip(q,0,255),m*255]).astype(np.uint8)
P=[] ; M={}
def poe(nome,src,y0,y1,cols,mapa,alvo,lado='h',pe=True,k=1.5,duro=False,cx=None,cy=None,gira=None,ref=None):
    Q=[quadro(src,y0,y1,i,duro) for i in cols]
    if gira: c,a=Q[0]; h,w=a.shape; Q=[(cv2.warpAffine(c*a[...,None],R,(w,h)),cv2.warpAffine(a,R,(w,h))) for R in [cv2.getRotationMatrix2D((w/2 if cx is None else cx,h/2 if cy is None else cy),-360*g/gira,1) for g in range(gira)]]; Q=[(c/np.maximum(a,.02)[...,None],a) for c,a in Q]
    def cx_(a): ys,xs=np.nonzero(a>.3); return (xs.min(),ys.min(),xs.max()+1,ys.max()+1) if len(xs) else (0,0,1,1)
    B=[cx_(a) for _,a in Q]; tam=[(b[2]-b[0]) if lado=='w' else (b[3]-b[1]) for b in B]; e=alvo/(max(tam) if ref is None else tam[ref]); base=max(b[3] for b in B); W=Q[0][1].shape[1]; H=Q[0][1].shape[0]
    X0=W/2 if cx is None else cx; Y0=base if pe else (np.median([(b[1]+b[3])/2 for b in B[:5]]) if cy is None else cy); L=[]
    for c,a in Q:
        F=reduz(c,a,e,duro); ys,xs=np.nonzero(F[...,3])
        if len(xs)==0: P.append(np.zeros((1,1,4),np.uint8)); L.append((len(P)-1,0,0)); continue
        G=F[ys.min():ys.max()+1,xs.min():xs.max()+1]; P.append(G); L.append((len(P)-1,X0*e-xs.min(),Y0*e-ys.min()))
    n=len(O[nome]['q']) if mapa in('uma','volta') and nome in O else len(cols); mp=[i*len(L)//n for i in range(n)] if mapa=='uma' else [i%len(L) for i in range(n)] if mapa=='volta' else mapa
    M[nome]={'k':k,'l':[L[i] for i in mp]}
T=range(8)
# fogo
poe('px_fogo','ef01',2,160,T,'volta',118); 
for nm,al,pe in(('px_brasa',56,True),('px_bum',190,True),('fx_boom',88,True),('fogo_x',52,False)): poe(nm,'ef01',195,320,T,'uma' if nm!='fx_boom' else list(T),al,pe=pe)
poe('sopro_fogo','ef01',195,320,[0,1,2,2,7],[0,1,2,3,4],50,pe=False)
poe('px_coluna','ef01',345,497,T,'uma',150)
# pancadas
poe('px_bate','ef02',25,150,T,'uma',84,pe=False); poe('px_crit','ef02',185,320,T,'uma',104,pe=False); poe('px_poof','ef02',355,485,T,'uma',64); poe('px_corte','ef02',520,645,T,'uma',86,pe=False); poe('fx_corte','ef02',520,645,T,list(T),72,pe=False)
# gelo
poe('px_caco','ef03',30,160,T,[0,0,1,1,2,2,2,3,3,3]+[4]*3+[5]*4+[6]*5+[7]*4,62,ref=2)
for nm,al in(('px_flocos',84),('bola_gelo_x',54)): poe(nm,'ef03',190,320,T,'uma',al,pe=False)
for nm,al in(('px_geada',90),('fx_gelo',84)): poe(nm,'ef03',520,655,T,'uma' if nm=='px_geada' else list(T),al)
# raio
poe('px_raio','ef04',0,268,T,'uma',235)
for nm,al in(('px_zap',86),('fx_raio',90),('bola_raio_x',54)): poe(nm,'ef04',272,405,T,'uma' if nm!='fx_raio' else list(T),al,pe=False)
poe('px_choque','ef04',545,660,T,[i//2%8 for i in range(40)],62,pe=False)
# bolas: 72 px de largura em k .75 = 48 no jogo; centro no miolo da bola
for nm,sr,y0,y1,cx in(('fogo','ef01',540,630,212),('bola_gelo','ef03',375,465,215),('bola_raio','ef04',425,520,205)): poe(nm,sr,y0,y1,T,'volta',66 if nm!='bola_raio' else 72,'w',False,.75,cx=cx)
# terra, ar e água
poe('px_baque','ef05',58,155,T,'uma',200,'w'); poe('px_terra','ef05',185,325,T,'uma',160); poe('fx_terra','ef05',185,325,T,list(T),86); poe('px_tufao','ef05',355,490,T,'volta',139); poe('px_agua','ef05',530,640,T,'volta',54,pe=False)
poe('px_respingo','ef06',45,155,T,'uma',110,'w'); poe('fx_agua','ef06',45,155,T,list(T),92,'w'); poe('px_pilar','ef06',166,325,T,'uma',212); poe('onda','ef06',375,484,[2,3,4,3],[0,1,2,3],32); poe('px_tonto','ef06',555,622,T,'volta',42,'w',False)
poe('vento_capa','ef09',215,315,T,list(T),92,'w',False); poe('puf','ef09',380,474,T,list(T),30,'w'); poe('fx_luz','ef09',530,655,T,list(T),88,pe=False); poe('px_mana','ef09',530,655,T,'uma',76,pe=False)
poe('jato_ponta','ef09',35,160,[2,3,4],[0,1,2],40,'w',False,cx=230)
# munição dos inimigos (4 quadros cada, colunas 0-3 e 4-7)
def t(nm,src,y0,y1,c0,al,lado='w',mapa=(0,1,2,3),**kw): poe(nm,src,y0,y1,[c0+i for i in range(4)] if 'gira' not in kw else [c0],list(mapa) if 'gira' not in kw else list(range(kw['gira'])),al,lado,False,1.5,True,**kw)
t('t_magma','ef07',30,112,0,32,cx=210); t('t_rocha','ef07',30,112,4,23,'h'); t('t_veneno','ef07',160,245,0,30,mapa=(2,3),cx=205); t('t_poca','ef07',180,245,4,42,mapa=(0,1,2,3,2,1)); t('t_raio','ef07',283,392,0,38,'h'); t('t_laser','ef07',305,368,4,32,cx=205)
t('t_olhar','ef07',430,508,0,22,'h',mapa=(0,0,3,3,0,1,2,1)); t('t_neve','ef07',430,508,4,26,cx=170); t('t_espinho','ef07',575,632,0,30); t('t_sopro','ef07',555,645,4,34,mapa=(1,2,3,2))
t('t_osso','ef08',20,118,0,26,'h',gira=8); t('t_faixa','ef08',45,95,4,32); t('t_peixe','ef08',170,235,0,29); t('t_pena','ef08',178,228,4,32); t('t_sorvete','ef08',292,382,0,26,'h'); t('t_caroco','ef08',300,370,4,17,'h',gira=8); t('t_caco','ef08',430,508,0,24,'h'); t('t_bala','ef08',435,500,4,32,cx=195)
# rodada 15: explosões, buraco negro, estrelas, moedas, corações, penas, rastros e jatos
poe('px_bum','ef11',5,130,T,'uma',190); poe('px_nuke','ef11',5,130,T,'uma',214); poe('px_implode','ef11',150,255,T,'uma',150,pe=False); poe('px_buraco','ef11',150,255,T,'uma',100,pe=False); poe('px_nuvem','ef11',285,385,T,'uma',130,pe=False); poe('px_sol','ef11',408,532,T,'uma',96,pe=False); poe('fx_sombra','ef11',548,657,T,list(T),64,pe=False)
poe('px_penas','ef10',20,120,T,'uma',104,pe=False); poe('px_moedas','ef10',155,252,T,'uma',104,pe=False); poe('fx_grito','ef10',275,395,T,list(T),92,pe=False); poe('px_pow','ef10',275,395,T,'uma',84,pe=False); poe('px_amor','ef10',418,520,[0,1,2,3,4],[i%5 for i in range(16)],42,pe=False); poe('px_festa','ef10',548,658,T,'uma',120,pe=False)
poe('fx_fruta','ef12',565,662,[4,5,6,7],[0,1,1,2,2,3],80)
for nm,c0,y0,y1,al in(('fogo_r',0,435,522,30),('bola_gelo_r',4,462,522,26),('bola_raio_r',0,570,650,30)): poe(nm,'ef12',y0,y1,[c0+i for i in range(4)],[0,0,1,1,2,2,3],al,pe=False,k=.75)
# jatos do chão: mesma altura e base em todos os quadros; verde e roxo saem do fogo com outra cor
def tom(nome,novo,h): # troca a cor (matiz) dos quadros já prontos
    L=[]
    for i,ax,ay in M[nome]['l']:
        F=P[i].copy(); H=cv2.cvtColor(F[...,:3],cv2.COLOR_BGR2HSV); H[...,0]=h(H[...,0].astype(int)).astype(np.uint8); F[...,:3]=cv2.cvtColor(H,cv2.COLOR_HSV2BGR); P.append(F); L.append((len(P)-1,ax,ay))
    M[novo]={'k':M[nome]['k'],'l':L}
def jato(nome,y0,y1):
    L=[]
    for i in T:
        c,a=quadro('ef12',y0,y1,i); k,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8)); z=1+np.argmax(st[1:,4]); x0,yy,w,h=st[z,0],st[z,1],st[z,2],st[z,3]; e=(104/h); F=cv2.resize(np.dstack([c*a[...,None],a*255]),None,fx=min(e*1.0,.27),fy=e,interpolation=cv2.INTER_AREA); al=F[...,3]/255; F[...,:3]/=np.maximum(al,.02)[...,None]; F[...,3]=np.where(al>.6,255,np.where(al>.3,150,0)); ys,xs=np.nonzero(F[...,3]); G=np.clip(F[ys.min():ys.max()+1,xs.min():xs.max()+1],0,255).astype(np.uint8); P.append(G); L.append((len(P)-1,(x0+w/2)*min(e,.27)-xs.min(),(yy+h)*e-ys.min()))
    M[nome]={'k':1.5,'l':[L[i//2] for i in range(16)]}
jato('jato_fogo',30,212); jato('jato_gelo',235,418); tom('jato_fogo','jato_verde',lambda h:(h*1.0+48).astype(int)%180); tom('jato_fogo','jato_roxo',lambda h:(150-np.clip(h,0,30)*.5).astype(int)%180)
# colecionáveis: caixa igual em todos os quadros para não pular
def item(nome,src,y0,y1,cols,alt=None,hue=None,sat=1.0,folga=.03,k=.5,b=0):
    o=O[nome]; q=o['q'][0]; alt=alt or q[3]*o['k']; Q=[quadro(src,y0,y1,i,True) for i in cols]; ys,xs=np.nonzero(Q[b][1]>.3); x0,x1,yy,y2=xs.min(),xs.max()+1,ys.min(),ys.max()+1; f=int((y2-yy)*folga); W=Q[0][1].shape[1]; mx=min(x0,W-x1); f2=min(f,mx); e=alt/k/(y2-yy+2*f); L=[]
    for c,a in Q:
        G=np.zeros((y2-yy+2*f,x1-x0+2*f2,4),np.float32); A0=max(0,yy-f); s=slice(A0,min(a.shape[0],y2+f)),slice(x0-f2,x1+f2); G[A0-(yy-f):A0-(yy-f)+s[0].stop-A0,:,:3]=c[s]; G[A0-(yy-f):A0-(yy-f)+s[0].stop-A0,:,3]=a[s]
        F=reduz(G[...,:3],G[...,3],e,True)
        if hue is not None: H=cv2.cvtColor(F[...,:3],cv2.COLOR_BGR2HSV); H[...,0]=np.where(H[...,1]>40,hue+(H[...,0].astype(int)-105)//3,H[...,0])%180; H[...,1]=np.clip(H[...,1]*sat,0,255); F[...,:3]=cv2.cvtColor(H,cv2.COLOR_HSV2BGR)
        P.append(F); L.append((len(P)-1,F.shape[1]/2,F.shape[0]))
    M[nome]={'k':k,'l':L}; S.pop('mi_'+nome,None)
item('moeda','it01',18,110,T); item('ui_moeda','it01',18,110,[0]); item('gema_a','it01',145,232,T); item('gema_v','it01',145,232,T,hue=66); item('gema_l','it01',145,232,T,hue=163,sat=1.05); item('ui_gema','it01',145,232,[0],hue=163,sat=1.05)
item('coracao','it01',262,365,[0,1,0,3,4,5,6,7]); item('ui_coracao','it01',262,365,[0]); item('chave','it01',380,495,T,alt=60); item('ui_chave','it01',380,495,[0]); item('estrela','it01',515,615,T)
for n,y0,y1,c0,al in(('tonico',10,115,0,48),('capa_item',10,115,4,46),('raio_item',145,232,0,44),('floco',135,240,4,48),('armadura',265,365,0,46),('bandana',268,350,4,36),('barbatana',395,485,0,44),('picareta',390,490,4,46),('frasco_mini',505,615,0,48),('halter',520,610,4,40),('nuvem_item',650,725,0,40),('fruta_abacaxi',632,745,4,52)): item(n,'it02',y0,y1,[c0+i for i in range(4)],alt=al,folga=.05,b=3 if n=='nuvem_item' else 0)
# vida: medalha pintada com o rosto do Riky
Z=cv2.imread(A+'itens.png',-1); q=O['ui_ricky']['q'][0]; R=Z[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]; item('vida','it01',632,745,T,alt=54); nl=[]
for i,ax,ay in M['vida']['l']:
    F=P[i].astype(np.float32); h,w=F.shape[:2]; e=.60*w/R.shape[1]; r=cv2.resize(R.astype(np.float32),None,fx=e,fy=e,interpolation=cv2.INTER_AREA); a=(r[...,3:]>120)*1.; y0=(h-r.shape[0])//2; x0=(w-r.shape[1])//2; F[y0:y0+r.shape[0],x0:x0+r.shape[1],:3]=F[y0:y0+r.shape[0],x0:x0+r.shape[1],:3]*(1-a)+r[...,:3]*a; P[i]=F.astype(np.uint8)
# especiais: objetos, tocha (mesmas poses do cabeludo) e braços para o céu
def quad4(n,y0,y1,i): return quadro(n,y0,y1,i,True,4)
def poe4(nome,y0,y1,alvo,lado='w',pe=True,duro=True):
    Q=[quadro('sp01',y0,y1,i,duro,4) for i in range(4)]; B=[]
    for _,a in Q: ys,xs=np.nonzero(a>.3); B.append((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    e=alvo/max((b[2]-b[0]) if lado=='w' else (b[3]-b[1]) for b in B); base=max(b[3] for b in B); L=[]
    for (c,a),b in zip(Q,B):
        F=reduz(c,a,e,duro); ys,xs=np.nonzero(F[...,3]); P.append(F[ys.min():ys.max()+1,xs.min():xs.max()+1]); L.append((len(P)-1,a.shape[1]/2*e-xs.min(),(base if pe else (B[0][1]+B[0][3])/2)*e-ys.min()))
    M[nome]={'k':1.5,'l':L}
poe4('sup_onda',5,120,300); poe4('sup_nuvem',138,240,240,pe=False,duro=False); poe4('sup_dinamite',255,372,34,'h',False); poe4('sup_coracao',383,500,40,'h',False); poe4('sup_rocha',512,615,30,'h',False); poe4('sup_sol',628,750,150,pe=False,duro=False)
C=[('anda',i) for i in range(8)]+[('corre',i) for i in range(5)]+[('pula',i) for i in range(3)]+[('cai',i) for i in range(3)]+[('parado',i) for i in range(4)]+[('pousa',0)]; es=1/(4.461538*2336/2496); TT={}
for z,(n,i) in enumerate(C):
    c,a=quadro('sp02',z//8*250,(z//8+1)*250,z%8,True); q=O['r13_cabeludo_'+n]['q'][i]; F=reduz(c,a,es,True); ys,xs=np.nonzero(F[...,3]); P.append(F[ys.min():ys.max()+1,xs.min():xs.max()+1]); f=2336/2496*es
    TT.setdefault(n,[]).append((len(P)-1,(156-(q[2]*4.461538)//2)*f+q[4]-xs.min(),600*f-q[3]+q[5]-ys.min()))
for n,l in TT.items(): M['r13_tocha_'+n]={'k':O['r13_cabeludo_'+n]['k'],'l':l}
for z,p in enumerate('eletrico gelo submarino nuvem ricky'.split()):
    L=[]; h=O[f'r13_{p}_festa']['q'][0][3]; e=0
    for y in range(4):
        c,a=quadro('sp03',y*250*.75,(y+1)*250*.75,z,True,5); ys,xs=np.nonzero(a>.3); e=e or h/(ys.max()+1-ys.min()); pes=xs[ys>ys.max()-14]; ax=(pes.min()+pes.max())/2; F=reduz(c,a,e,True); by=ys.max()+1; ys,xs=np.nonzero(F[...,3]); P.append(F[ys.min():ys.max()+1,xs.min():xs.max()+1]); L.append((len(P)-1,ax*e-xs.min(),by*e-ys.min()))
    M[f'r13_{p}_ceu']={'k':O[f'r13_{p}_festa']['k'],'l':L}
# empacota em prateleiras
W=2048; ordem=sorted(range(len(P)),key=lambda i:-P[i].shape[0]); x=y=1; hl=0; pos={}
for i in ordem:
    h,w=P[i].shape[:2]
    if x+w+2>W: x=1; y+=hl+2; hl=0
    pos[i]=(x,y); x+=w+2; hl=max(hl,h)
F=np.zeros((y+hl+2,W,4),np.uint8)
for i,(x,y) in pos.items(): h,w=P[i].shape[:2]; F[y:y+h,x:x+w]=P[i]
F[...,:3]*=(F[...,3:]>0); cv2.imwrite(A+'efx14.png',F); print(F.shape)
for nm,m in M.items(): S[nm]={'folha':'efx14','k':m['k'],'q':[[pos[i][0],pos[i][1],P[i].shape[1],P[i].shape[0],round(ax,1),round(ay,1)] for i,ax,ay in m['l']]}
json.dump(S,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False)
# folha de conferência
L=[]
for nm in M:
    q=S[nm]['q']; u=[]; [u.append(z) for z in q if z not in u]; T_=np.full((250,2000,3),(90,130,110),np.uint8); X=4
    for z in u[:9]:
        c=F[z[1]:z[1]+z[3],z[0]:z[0]+z[2]]; bx,by=int(X+110-z[4]),int((200 if S[nm]['k']==1.5 and z[5]>z[3]*.8 else 125)-z[5]); bx=max(0,bx); by=max(0,by); h=min(c.shape[0],250-by); w=min(c.shape[1],2000-bx); a=c[:h,:w,3:]/255.; T_[by:by+h,bx:bx+w]=(T_[by:by+h,bx:bx+w]*(1-a)+c[:h,:w,:3]*a).astype(np.uint8); X+=222
    cv2.putText(T_,nm,(4,16),0,.5,(255,255,255),1); L.append(T_)
hh=[l[:] for l in L]; n=len(hh)
for p in range(0,n,10): cv2.imwrite(f'/tmp/efx{p//10}.png',np.vstack(hh[p:p+10]))
print(n)

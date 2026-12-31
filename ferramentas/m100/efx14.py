"""efeitos, golpes e munições pintados (tools/hf13/ef01..ef09.jpeg) -> arte/efx14.png e metas. Pode repetir: guarda o meta antigo em /tmp só na 1a vez."""
import sys,json,os,cv2,numpy as np
D='/home/claude/rw/tools/hf13/'; A='/home/claude/rw/jogo/arte/'; S=json.load(open(A+'sprites.json'))
V='/home/claude/rw/tools/sprites_antes_efx14.json'
if not os.path.exists(V): json.dump(S,open(V,'w'))
O=json.load(open(V)); IM={}
def folha(n):
    if n in IM: return IM[n]
    I=cv2.imread(D+n+'.jpeg').astype(np.float32); b,g,r=I[...,0],I[...,1],I[...,2]; m=np.clip((np.minimum(b,r)-g)/250,0,1); m=np.clip((m-.15)/.76,0,1); a=1-m; c=(I-m[...,None]*np.array([254,0,254]))/np.maximum(a,.06)[...,None]
    IM[n]=(np.clip(c,0,255),a,I); return IM[n]
def quadro(n,y0,y1,i,duro=False,nc=8):
    C,a,I=folha(n); w=2496//nc; s=slice(int(y0*2.496),int(y1*2.496)),slice(i*w,(i+1)*w); c=C[s].copy(); al=a[s].copy(); al[al<.10]=0
    if duro: al=(al>.55).astype(np.float32); c=np.where(al[...,None]>0,np.where(a[s][...,None]>.85,I[s],c),0)
    k,l,st,_=cv2.connectedComponentsWithStats((al>.3).astype(np.uint8)); # sujeira de compressão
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

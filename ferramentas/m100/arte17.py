"""arte do Labs de 31/12: nado do Submarino, escada+transformacao de 6 formas, gelo do terreno e blocos -> arte/novos17.png + metas"""
import json,os,cv2,numpy as np
D='/home/claude/rw/tools/hf13/'; A='/home/claude/rw/jogo/arte/'; V='/home/claude/rw/tools/sprites_antes_17.json'
if not os.path.exists(V): open(V,'w').write(open(A+'sprites.json').read())
J=json.load(open(V)); S=J.get('meta',J); FO={}
def fo(n): return FO.setdefault(n,cv2.imread(A+n+'.png',-1))
def rec(n,i): z=S[n]; q=z['q'][i]; return fo(z['folha'])[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]
def chave(n):
    I=cv2.imread(D+n+'.jpeg').astype(np.float32); b,g,r=I[...,0],I[...,1],I[...,2]; vd=I[6,6,1]>200; m=np.clip(((g-np.maximum(b,r)) if vd else (np.minimum(b,r)-g))/250,0,1); m=np.clip((m-.12)/.70,0,1); a=1-m
    c=(I-m[...,None]*np.array([0,254,0] if vd else [254,0,254]))/np.maximum(a,.06)[...,None]; return np.clip(c,0,255),a
def reduz(c,a,e,lim=.5,nm=None):
    N=(max(1,round(a.shape[1]*e)),max(1,round(a.shape[0]*e))); p=cv2.resize(c*a[...,None],N,interpolation=cv2.INTER_AREA); m=cv2.resize(a,N,interpolation=cv2.INTER_AREA); q=p/np.maximum(m,.02)[...,None]
    s=cv2.GaussianBlur(q,(0,0),.8); q=np.clip(q+(q-s)*.55,0,255); return np.dstack([q,(m>lim)*255.]).astype(np.uint8)
def celas(n,nc,nl,minimo=60):
    """uma figura por casa, pelos pedaços ligados (quem passa um pouco da linha da grade continua inteiro)"""
    c,a=chave(n); H,W=a.shape; k,l,st,ct=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8)); O=[]
    dono=np.full(k,-1)
    for z in range(1,k):
        if st[z,4]>=minimo: dono[z]=min(nl-1,int(ct[z,1]*nl/H))*nc+min(nc-1,int(ct[z,0]*nc/W))
    mp=dono[l]
    for i in range(nc*nl):
        m=(mp==i).astype(np.float32); m=cv2.dilate(m,np.ones((3,3)))*a*((mp==i)|(mp==-1)); O.append((c,m,(i%nc*W/nc,i//nc*H/nl)))
    return O
def caixa(m,t=.35): ys,xs=np.nonzero(m>t); return xs.min(),ys.min(),xs.max()+1,ys.max()+1
P=[]; M={}
def junta(nome,L,k,extra=None): M[nome]={'k':k,'l':L,**(extra or {})}
def guarda(F,ax,ay): # corta e devolve [indice, ancora]
    ys,xs=np.nonzero(F[...,3]); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; P.append(F[y0:y1,x0:x1]); return (len(P)-1,float(ax-x0),float(ay-y0))
def pe(F): a=F[...,3]>0; ys=np.nonzero(a.any(1))[0]; y1=ys.max(); y0=ys.min(); f=a[int(y1-(y1-y0)*.14):y1+1]; xs=np.nonzero(f)[1]; return (xs.min()+xs.max())/2,y1+1
# ---------- formas
def topo_cab(F): # largura da cabeça: maior largura nos 40% de cima
    a=F[...,3]>0; h=a.shape[0]; return max((np.nonzero(l)[0].max()-np.nonzero(l)[0].min()+1) if l.any() else 0 for l in a[:int(h*.42)])
for f in ['gelo','eletrico','ninja','capa','gigante','mineiro']:
    C,a=chave('s17_'+f); k,l,st,ct=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8)); gr=sorted(sorted(range(1,k),key=lambda z:-st[z,4])[:7],key=lambda z:ct[z,0]); Q=[]
    for z in gr: m=cv2.dilate((l==z).astype(np.uint8),np.ones((3,3)))*a; x0,y0,x1,y1=caixa(m); Q.append((C[y0-3:y1+3,x0-3:x1+3],m[y0-3:y1+3,x0-3:x1+3]))
    ref=rec('r13_%s_parado'%f,1); kr=S['r13_%s_parado'%f]['k']; e=ref.shape[0]/(Q[6][1].shape[0]-6); R=[reduz(c,m,e) for c,m in Q]; print(f,'escala',round(e,3),[r.shape[:2] for r in R])
    L=[]
    for i in (0,1,2): F=R[i]; ys,xs=np.nonzero(F[...,3]); tr=F[int(F.shape[0]*.45):int(F.shape[0]*.7)]; xt=np.nonzero(tr[...,3])[1]; ax=(xt.min()+xt.max())/2; L.append((F,ax,F.shape[0]))
    esc=[guarda(*z) for z in L]+[guarda(F[:,::-1].copy(),F.shape[1]-1-ax,ay) for F,ax,ay in L]; junta('r13_%s_escada'%f,esc,kr)
    T=[]
    for i in (3,4,5,6): F=R[i]; bx,by=pe(F); bx=F.shape[1]/2 if i==5 else bx; T.append(guarda(F,bx,by+(5 if i==5 else 0)))
    junta('r13_%s_transf'%f,T,kr)
# ---------- submarino
CE=celas('s17_sub',8,4); X=[]
def visor(c,m): b,g,r=c[...,0],c[...,1],c[...,2]; v=(m>.6)&(b>r+25)&(b>120)&(g>95); return v
def cap(c,m): # centro do visor: a mancha azul-clara mais pesada na metade da cabeça (as nadadeiras são azuis também)
    v=visor(c,m).astype(np.uint8); v=cv2.morphologyEx(v,cv2.MORPH_CLOSE,np.ones((9,9))); k,l,st,ct=cv2.connectedComponentsWithStats(v); am=((c[...,2]>205)&(c[...,1]>150)&(c[...,0]<120)&(m>.6)).astype(np.float32); vz=cv2.blur(am,(121,121)); return max(((vz[int(ct[z,1]),int(ct[z,0])]*st[z,4]**.5,st[z,4],ct[z]) for z in range(1,k) if st[z,4]>300),key=lambda t:t[0])[1:]
R0=rec('r13_submarino_parado',1); am=(R0[...,2]>150)&(R0[...,1]>90)&(R0[...,0]<130)&(R0[...,3]>0); xs=np.nonzero(am[:R0.shape[0]//2])[1]; 
def casco(c,m,ct): # diametro do capacete: extensao horizontal do amarelo em volta do visor
    x,y=int(ct[0]),int(ct[1]); r=80; s=(m[max(0,y-150):y+120,max(0,x-170):x+130]>.5); return s
for i,(c,m,o) in enumerate(CE): X.append((c,m)+cap(c,m))
areas=[x[2] for x in X]; print('visor',[[round(v) for v in areas[r*8:r*8+8]] for r in range(4)])
json.dump(None,open('/dev/null','w'))
H=[caixa(m) for _,m,_,_ in X]; print('alt',[[int(b[3]-b[1]) for b in H[r*8:r*8+8]] for r in range(4)])
ALV=float(os.environ.get('SUBE','.265'))
for r,(nome,vx,vy) in enumerate([('nada',12,-46),('boia',4,-68),('sobe_n',4,-70),('desce_n',10,-32)]):
    L=[]
    for i in range(8):
        c,m,ar,ct=X[r*8+i]; x0,y0,x1,y1=H[r*8+i]; F=reduz(c[y0-3:y1+3,x0-3:x1+3],m[y0-3:y1+3,x0-3:x1+3],ALV); cx=(ct[0]-x0+3)*ALV; cy=(ct[1]-y0+3)*ALV; g=F[...,:3].astype(np.float32); y=g.mean(2,keepdims=True); F[...,:3]=np.clip((y+(g-y)*.88)*.96,0,255); L.append(guarda(F,cx-vx,cy-vy))
    # bico: por onde sai a água das nadadeiras (ponto mais longe do visor, na direção oposta), em unidades da folha
    junta('r13_submarino_'+nome,L,1.1,{'bico':{'nada':[-40,-30,90],'boia':[-8,-4,0],'sobe_n':[-4,0,0],'desce_n':[-14,-72,180]}[nome]})
# ---------- gelo do terreno: topo sempre em y=0 (é onde se pisa)
G=celas('s17_chao',4,4,8); Wc=2720/4; Hc=1530/4; full=[caixa(G[i][1]) for i in (6,7,8)]; larg=np.mean([b[2]-b[0] for b in full]); e=112/1.5/larg; topo=np.mean([b[1]-Hc for b in full[:2]]); L=[]
for i,(c,m,(ox,oy)) in enumerate(G):
    x0,y0,x1,y1=caixa(m,.2); F=reduz(c[y0-2:y1+2,x0-2:x1+2],m[y0-2:y1+2,x0-2:x1+2],e,.4 if i not in(0,14,15) else .2)
    if not (F[...,3]>0).any(): F[F.shape[0]//2,F.shape[1]//2]=255
    ty=oy+topo if i>=4 else None
    # as fileiras do desenho não têm o topo na mesma altura: usa a borda de cima da laje de cada fileira
    lin=i//4; ref={1:caixa(G[6][1])[1],2:caixa(G[8][1])[1]}.get(lin)
    if lin==0: ref=caixa(G[3][1])[3]-(caixa(G[4][1])[3]-caixa(G[6][1])[1])
    if lin==3: ref=caixa(G[12][1])[1]
    if lin==2: ref=caixa(G[9][1])[1]
    if i<3: ref=(y0+y1)/2
    L.append(guarda(F,(ox+Wc/2-x0+2)*e,(ref-y0+2)*e))
junta('gelo_chao',L,1.5); junta('gelo_quebra',[L[12],L[12],L[13],L[13],L[14],L[14],L[15],L[15]],1.5)
# ---------- blocos: quadrado de 32 + a sobra que enfeita (folhas, espinhos)
B=celas('s17_blocos',10,5); W=['colinas','deserto','gelo','sombra','lava','ceu','cristal','metal','final','cyber']; quad={}
def bloco(i,just=False):
    c,m,(ox,oy)=B[i]; x0,y0,x1,y1=caixa(m); lado=198.0
    # centro da casa pelo desenho: os cheios têm 198 px de lado
    cx,cy=(x0+x1)/2,(y0+y1)/2; e=32/(lado if not just else max(x1-x0,y1-y0)); F=reduz(c[y0:y1,x0:x1],m[y0:y1,x0:x1],e,.45); O=np.zeros((32,32,4),np.uint8); h,w=F.shape[:2]; ya=(32-h)//2; xa=(32-w)//2
    Z=F[max(0,-ya):max(0,-ya)+min(32,h),max(0,-xa):max(0,-xa)+min(32,w)]; O[max(0,ya):max(0,ya)+Z.shape[0],max(0,xa):max(0,xa)+Z.shape[1]]=Z; P.append(O); return (len(P)-1,16.,32.)
print('lados',[int(max(caixa(B[i][1])[2]-caixa(B[i][1])[0],0)) for i in range(41)])
ouro=bloco(39,True); usa=bloco(40,True)
for w,t in enumerate(W): junta('bloco_'+t,[bloco(w),ouro,usa,bloco(10+w,True),bloco(20+w,True)],1.5)
M['bloco_floresta']=M['bloco_colinas']; M['bloco_pedra']={'k':1.5,'l':[M['bloco_metal']['l'][0],ouro,usa,M['bloco_sombra']['l'][3],M['bloco_metal']['l'][4]]}
for i,n in enumerate(['gelo_esp','mato','porta_el','terminal','rachada','terra','fresta','fragil','portao']): junta(n,[bloco(30+i,n!='mato')],1.5)
# ---------- lago congelado: onda de gelo larga (o topo da neve é a linha onde se pisa)
C,a=chave('s17_lago'); S13=2720/1300; b_=np.abs(C-np.array([203,147,72])).max(2)<16; yy=np.arange(1530)[:,None]*np.ones((1,2720)); a=np.where(b_&(yy>341*S13)&(yy<380*S13),0,a); a[int(343*S13):int(380*S13)]=np.where((cv2.blur((a[int(343*S13):int(380*S13)]>.5).astype(np.float32),(9,9))<.45),0,a[int(343*S13):int(380*S13)])
k,l,st,ct=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8)); fx=[(0,25,105,62),(1,25,105,62),(0,115,205,187),(1,115,205,187),(0,206,286,281),(1,206,286,281),(0,252,372,293),(1,252,372,293),(0,374,492,412),(1,374,492,412),(0,495,612,535),(1,495,612,535),(0,615,731,655),(1,615,731,697)]
e=112/(594*S13); FL=[]
gr=set(z for z in range(1,k) if st[z,4]>9000 and 250*S13<ct[z,1]<372*S13 and st[z,1]>=250*S13) # as duas lajes inteiras da 4a fileira
for i,(lad,y0,y1,yt) in enumerate(fx):
    m=a.copy(); m[:int(y0*S13)]=0; m[int(y1*S13):]=0; m[:,:1360]*=(lad==0); m[:,1360:]*=(lad==1)
    if i in(4,5): m[np.isin(l,list(gr))]=0
    if i in(6,7): m[~np.isin(l,list(gr))]=0
    x0=lad*1360; Y0=int(y0*S13); F=reduz(C[Y0:int(y1*S13),x0:x0+1360],m[Y0:int(y1*S13),x0:x0+1360],e,.42 if i not in(0,1,13) else .22); B_=np.zeros((60,130,4),np.uint8); dy=int(round(30-(yt*S13-Y0)*e)); dx=int(round(65-680*e)); 
    for y in range(F.shape[0]):
        for x in range(F.shape[1]):
            if F[y,x,3] and 0<=y+dy<60 and 0<=x+dx<130: B_[y+dy,x+dx]=F[y,x]
    FL.append(B_)
def sobre(b,t): r=b.copy(); v=t[...,3]>0; r[v]=t[v]; return r
L=[FL[0],FL[1],FL[2],FL[3],FL[4],sobre(FL[6],FL[4]),sobre(FL[6],FL[5])]+FL[6:11]
def inteiro(F): P.append(F); return (len(P)-1,65.,30.)
junta('gelo_lago',[inteiro(F) for F in L],1.5); junta('gelo_lago_x',[inteiro(FL[z]) for z in(11,11,12,12,13,13)],1.5)
# ---------- nuvenzinha de tempestade do Riky Nuvem
C,a=chave('s17_nuvinha'); K9=2336/900; e=33/(135*K9)
def peca(c,y0,y1,ax,ay,lim=.45): x0=int(c*584); Y0=int(y0*K9); m=a[Y0:int(y1*K9),x0:x0+584].copy(); m[m<.12]=0; F=reduz(C[Y0:int(y1*K9),x0:x0+584],m,e,lim); return guarda(F,(ax*K9-x0)*e,(ay*K9-Y0)*e)
junta('nuvinha',[peca(c,40,185,ax,113) for c,ax in enumerate((112,340,568,790))],1.5)
junta('nuvinha_z',[peca(c,225,y1,ax,293) for c,(ax,y1) in enumerate(((112,322),(338,322),(562,336),(788,350)))],1.5)
junta('nuvinha_b',[peca(c,y0,442,ax,y0,.3) for c,(ax,y0) in enumerate(((112,322),(338,322),(562,337)))],1.5)
junta('nuvinha_x',[peca(c,480,640,ax,565,.35) for c,ax in enumerate((112,338,562,788))],1.5)
# ---------- voo do Riky Capa: impulso no ar, voo, mergulho e vela
def capacete(c,m): v=((c[...,2]>150)&(c[...,1]<90)&(c[...,0]<90)&(m>.6)).astype(np.uint8); return v
C,a=chave('s17_voo'); V4=2720/1400; Rf=rec('r13_capa_parado',1); lf=max((np.nonzero(l)[0].max()-np.nonzero(l)[0].min()+1) for l in (Rf[4:16,:,3]>0)); 
def cabeca(c,m,x0,x1,y0,y1): # centro e largura do capacete: linha mais larga da parte de cima da cabeça
    return None
linhas=[(20,235),(250,380),(405,555),(562,775)]; HC=[[(97,100),(272,97),(438,89),(612,79),(792,91),(971,98),(1147,103),(1331,115)],[(112,298),(287,298),(467,298),(642,298),(815,298),(990,298),(1165,298),(1338,298)],[(116,475),(289,475),(467,475),(641,475),(817,475),(990,475),(1165,475),(1340,475)],[(94,654),(270,654),(448,654),(621,654),(798,654),(974,654),(1147,654),(1320,654)]]
k,l,st,ct=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8))
def topo(z,yy): # x do meio do capacete pelo topo da cabeça
    return None
e=float(os.environ.get('CAPE','0.53'))/V4
for r,(nm,ox,oy) in enumerate([('capa_impulso',2,None),('capa_voa',13,-37),('capa_merg',13,-32),('capa_vela',3,-56)]):
    L=[]
    for i,(hx,hy) in enumerate(HC[r]):
        z=l[int((hy+4)*V4),int(hx*V4)]; m=cv2.dilate((l==z).astype(np.uint8),np.ones((3,3)))*a; x0,y0,x1,y1=caixa(m); F=reduz(C[y0-3:y1+3,x0-3:x1+3],m[y0-3:y1+3,x0-3:x1+3],e)
        # óculos (pretos com branco dentro do rosto) dão a posição fina da cabeça
        yy0,yy1,xx0,xx1=int((hy-20)*V4),int((hy+30)*V4),int((hx-45)*V4),int((hx+60)*V4); b_=((C[yy0:yy1,xx0:xx1].min(2)>215)&(m[yy0:yy1,xx0:xx1]>.8)); ys,xs=np.nonzero(b_); gx,gy=(xs.mean()+xx0)/V4,(ys.mean()+yy0)/V4
        if r==0: ax=(hx-ox/ .53)*V4; ay=(215-[0,0,0,0,2,8,18,30][i])*V4
        else: ax=(gx-12)*V4-ox/e; ay=(gy-8)*V4-oy/e
        L.append(guarda(F,(ax-x0+3)*e,(ay-y0+3)*e))
    junta(nm,L,1.1)
# ---------- trevas do mapa: fumaça, fumaça virando luz, olhos, espinho, espinho virando flor
C,a=chave('s17_trevas'); lh=[(20,280),(320,600),(690,860),(930,1210),(1240,1515)]
for r,(nm,alt) in enumerate([('tv_fumo',62),('tv_fumo_x',62),('tv_olhos',21),('tv_espinho',62),('tv_flor',62)]):
    y0,y1=lh[r]; H_=[232,232,100,250,245][r]; e=alt/H_; L=[]
    for i in range(8):
        x0=i*340; c=C[y0:y1,x0:x0+340]; m=a[y0:y1,x0:x0+340].copy(); m[m<.12]=0; F=reduz(c,m,e,.3 if r in(1,4) else (.22 if r==2 else .5))
        if not (F[...,3]>0).any(): F[F.shape[0]//2,F.shape[1]//2]=255
        if r==2: # brilho em volta dos olhos fica transparente em degraus
            mm=cv2.resize(m,(F.shape[1],F.shape[0]),interpolation=cv2.INTER_AREA); F[...,3]=np.where(mm>.85,255,np.where(mm>.55,150,np.where(mm>.25,70,0)))
        cy=F.shape[0]/2 if r<3 else (1187-930)*e+0 if r==3 else (1493-1240)*e; L.append(guarda(F,170*e,cy))
    junta(nm,L,1.5)
# ---------- escadas: 64 px de altura = 2 blocos = 3 degraus, emenda na altura do vão entre degraus
C,a=chave('s17_escadas'); per=176.6; e=64/(per*3); y0=int(149+per*1.5)
for w,t in enumerate(W):
    x0=w*272; c=C[y0:y0+int(round(per*3)),x0:x0+272]; m=a[y0:y0+int(round(per*3)),x0:x0+272]; xs=np.nonzero((m>.5).sum(0)>60)[0]; cx=(xs.min()+xs.max())/2; F=reduz(c,m,e,.5); F=cv2.resize(F,(F.shape[1],64),interpolation=0); O=np.zeros((64,32,4),np.uint8); dx=int(round(cx*e-16))
    for x in range(32):
        if 0<=x+dx<F.shape[1]: O[:,x]=F[:,x+dx]
    P.append(O); M[t+'_escada']={'k':1.5,'l':[(len(P)-1,16.,64.)]}
M['floresta_escada']=M['colinas_escada']; M['pedra_escada']=M['metal_escada']
# ---------- folha
LW=2048; x=y=2; lin=0; pos={}
for i in sorted(range(len(P)),key=lambda i:-P[i].shape[0]):
    h,w=P[i].shape[:2]
    if x+w+2>LW: x=2; y+=lin+2; lin=0
    pos[i]=(x,y); x+=w+2; lin=max(lin,h)
O=np.zeros((y+lin+2,LW,4),np.uint8)
for i,(px,py) in pos.items(): O[py:py+P[i].shape[0],px:px+P[i].shape[1]]=P[i]
cv2.imwrite(A+'novos17.png',O)
for n,z in M.items(): S[n]={'folha':'novos17',**({'bico':[z['bico']]} if 'bico' in z else {}),'k':z['k'],'q':[[*pos[i],P[i].shape[1],P[i].shape[0],round(ax,1),round(ay,1)] for i,ax,ay in z['l']]}
json.dump(J,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); print(O.shape,len(P))

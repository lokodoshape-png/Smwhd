"""Riky no mapa: frente, costas, diagonais e lado, andando e correndo, em todas as formas -> arte/mapa/rk_<forma>.png + arte/mapa/rk.json"""
import cv2,numpy as np,json,os,math,sys
from PIL import Image
sys.path.insert(0,'/home/claude/m100'); J='/home/claude/rw/jogo/arte/'
F=('ricky','cabeludo','capa','gelo','eletrico','blindado','ninja','submarino','mineiro','mini','gigante')
# quadril, divisa das pernas, braco esquerdo (x0,x1,y0,y1), braco direito, linha do pescoco
G={'ricky_frente':(49,20,(0,9,33,53),(28,36,33,53),30),'ricky_costas':(50,18,(0,8,34,56),(28,38,34,56),30),
'cabeludo_frente':(54,28,(11,18,42,61),(37,45,42,61),37),'cabeludo_costas':(51,22,(4,10,46,55),(31,41,37,57),30),
'capa_frente':(53,37,(22,29,38,58),(47,55,38,57),33),'capa_costas':(58,29,None,(40,50,33,54),28),
'gelo_frente':(61,22,(0,9,46,66),(33,42,46,65),38),'gelo_costas':(61,29,(0,14,41,59),(43,58,41,59),37),
'eletrico_frente':(58,23,(0,10,44,64),(32,43,44,64),37),'eletrico_costas':(60,28,(5,15,43,60),(39,52,43,60),36),
'blindado_frente':(60,24,(0,11,34,65),(37,45,34,64),30),'blindado_costas':(57,23,(0,9,33,57),(39,48,33,57),29),
'ninja_frente':(56,20,(0,9,38,57),(29,40,38,57),36),'ninja_costas':(56,33,(8,19,42,55),(43,55,34,56),30),
'submarino_frente':(57,22,(0,10,35,60),(36,44,35,60),33),'submarino_costas':(55,21,(0,7,42,55),(32,45,37,56),28),
'mineiro_frente':(59,21,(2,9,46,65),(31,38,46,65),38),'mineiro_costas':(56,17,(0,8,46,60),(30,40,43,61),35),
'gigante_frente':(64,31,(0,14,44,70),(46,60,44,70),34),'gigante_costas':(66,26,(0,11,48,76),(40,52,48,76),31)}
EIXO={'ricky':18,'cabeludo':21,'capa':28,'gelo':None,'eletrico':28,'submarino':21,'mineiro':18,'gigante':25}
def L(n):
    R=np.load(f'/home/claude/m100/{n}.npy')[...,[2,1,0,3]].copy()
    if 'gelo' in n: c=R[...,:3].astype(int); m=(c[...,2]-c[...,0]<48)&(c.sum(2)<420)&(np.arange(len(R))[:,None]>66); R[m]=0
    return R
def reto(f): # de costas de verdade: some o rosto e os pes apontam para longe
    R=L(f'{f}_costas'); h,w=R.shape[:2]; hip,xm,_,_,pe=G[f'{f}_costas']; ax=EIXO.get(f)
    if f=='gelo': # cabelo de gelo por cima de onde aparecia o rosto
        R[22:37,12:23]=R[15:30,27:38]; R[22:31,10:12]=0; R[22:36,11:13]=(40,92,150,255); R[31:38,10:11]=0
    elif f=='ninja':
        cr=np.median(R[6:15,30:40].reshape(-1,4),0).astype(np.uint8)
        for y in range(9,25):
            for x in range(38,46): R[y,x]=cr if x<44 or y>12 else R[y,x]
            if y>12: R[y,46:]=0; R[y,46]=(8,4,16,255)
    elif ax:
        y0=20 if f=='mineiro' else 0
        for y in range(y0,pe):
            for x in range(ax+6,w): xe=2*ax-x; R[y,x]=R[y,xe] if xe>=0 else 0
        if f=='cabeludo': R[17:29,37:]=0
    # perna direita espelha a esquerda
    if f not in ('blindado','capa','gelo'):
        P=R[hip+6:,:xm].copy(); R[hip+6:,xm:]=0
        for x in range(xm):
            xx=2*xm-x+(1 if f!='capa' else 4)
            if xx<w and xx>=xm: R[hip+6:,xx]=P[:,x]
    return R
def sapato(cs,W,H,brilho=None):
    """sapato visto de frente: bico redondo apontando para quem olha"""
    cs=cs[np.argsort(cs.sum(1))]; c=lambda f: cs[int(f*(len(cs)-1))]; esc=c(.06) if brilho is None else np.array(brilho); med=c(.5); med2=c(.36); luz=c(.66); sola=c(.95)
    f=[.52,.66,.80,.90,.96,1,1,.97,.86]; f=[f[min(8,round(i*8/(H-1)))] for i in range(H)]; O=np.zeros((H,W,4),np.uint8); m=(W-1)/2
    for y in range(H):
        for x in range(W):
            d=abs(x-m)/(W/2*f[y])
            if d<=1.0: O[y,x]=(*med,255)
    a=O[...,3]>0; b=a.copy(); b[1:]&=a[:-1]; b[:-1]&=a[1:]; b[:,1:]&=a[:,:-1]; b[:,:-1]&=a[:,1:]; b[0]=False; b[-1]=False; b[:,0]=b[:,-1]=False
    for y in range(H):
        for x in range(W):
            if not a[y,x]: continue
            if not b[y,x]: O[y,x,:3]=esc
            elif y>=H-3: O[y,x,:3]=sola if y==H-2 else med2
            elif ((x-m*.80)/(W*.20))**2+((y-H*.36)/(H*.13))**2<1: O[y,x,:3]=luz
            elif x>m*1.45 or y<=1: O[y,x,:3]=med2
    return O
def pernas(R,g,f,frente):
    """de frente, a perna desce reta embaixo do quadril; o sapato aponta para a frente (ou para a diagonal)"""
    hip,xm,bE,bD,pe=g; h,w=R.shape[:2]; q=h/72; sap=round(9*q); N=R.copy(); yy,xx=np.mgrid[0:h,0:w]; br=np.zeros((h,w),bool)
    for b in (bE,bD):
        if b: br|=(yy>=b[2])&(yy<min(h,b[3]+2))&(xx>=b[0])&(xx<=b[1])
    if f=='capa': br|=xx<22
    leg=(yy>=hip)&~br&(R[...,3]>0); N[leg]=0; ks=[]
    dirS=R[h-sap:,xm:].copy(); ys,xs=np.nonzero(dirS[...,3]); dirS=dirS[:,xs.min():xs.max()+1]
    for lado in (0,1):
        m=leg&((xx<xm) if lado==0 else (xx>=xm)); linhas=[np.nonzero(m[y])[0] for y in range(hip,h-sap+1)]; linhas=[l for l in linhas if len(l)]; topo=linhas[0]; larg=int(np.median([len(l) for l in linhas[-max(3,len(linhas)//2):]])); larg=min(larg,round(12*q)); 
        ini=(topo.min()+topo.max())/2; fim=(xm-1-larg/2-.5) if lado==0 else (xm+larg/2+.5); fim=ini*.35+fim*.65 if abs(ini-fim)<8*q else fim; n=h-sap-hip+2
        for i in range(n):
            y=hip+i; l=np.nonzero(m[y])[0]
            if not len(l): continue
            u=min(1,i/max(1,n*.55)); alvo=ini*(1-u)+fim*u; c=(l.min()+l.max())/2; dx=round(alvo-c); X=l+dx; ok=(X<xm) if lado==0 else (X>=xm); ok&=(X>=0)&(X<w); N[y,X[ok]]=R[y,l[ok]]
            if (~ok).any(): X=X[ok]; ex=X.max() if lado==0 else X.min(); N[y,ex,:3]=R[y,l[-1] if lado==0 else l[0],:3] # contorno de dentro da coxa
        cs=R[h-round(6*q):,:][(leg&(xx<xm))[h-round(6*q):]][:,:3]
        if frente: S=sapato(cs,max(9,larg+2)|1,sap,(255,238,120) if f=='eletrico' else None)
        else: S=dirS
        cx=fim if frente else fim+S.shape[1]*.12; x0=round(cx-S.shape[1]/2); x0=max(0,min(w-S.shape[1],x0)); a=S[...,3]>0; t=N[h-sap:,x0:x0+S.shape[1]]
        lim=np.zeros_like(a); t[a]=S[a]; ks.append((x0,S.shape[1]))
    a=N[...,3]>0; pn=R[hip:h-sap][leg[hip:h-sap]][:,:3]; esc=pn[np.argsort(pn.sum(1))[len(pn)//12]] # furos entre as coxas viram contorno
    for y in range(hip,h-sap):
        l=np.nonzero(a[y])[0]; l=l[(l>xm-14)&(l<xm+14)]
        for p,z in zip(l,l[1:]):
            if 1<z-p<=(6 if y<hip+(h-sap-hip)*.7 else 2): N[y,p+1:z,:3]=esc; N[y,p+1:z,3]=255
    return N
def rig(R,g,modo,per,tipo,i,n,f):
    """um quadro: per = fase; modo = frente/costas; tipo = anda/corre/parado; diag = passo de lado junto"""
    hip,xm,bE,bD,pe=g; h,w=R.shape[:2]; mx,my=14,14; O=np.zeros((h+2*my,w+2*mx,4),np.uint8); fr=modo[0]=='f'; dg=modo.endswith('d'); q=h/72; th=2*math.pi*i/n; cor=tipo=='corre'; an=tipo!='parado'
    esc=R[R[...,3]>0][:,:3]; ct=esc[np.argsort(esc.sum(1))[len(esc)//50]]
    # bracos fora do tronco
    M=np.zeros((h,w),int)
    for k,b in ((1,bE),(2,bD)):
        if b: b=(b[0],b[1],b[2],min(h,b[3]+2)); M[b[2]:b[3],b[0]:b[1]+1]=k; bE,bD=(b,bD) if k==1 else (bE,b)
    if f=='capa' and not fr: M[(R[...,0]>150)&(R[...,1]<90)&(np.arange(w)[None]<39)]=0
    yy=np.arange(h)[:,None]; M[(yy>=hip)&(M==0)]=9
    A=(R[...,3]>0); A0=A.copy()
    if not an:
        d=1 if i in (1,2) else 0 # respira
        T=np.where((M!=9)[...,None],R,0); P=np.where((M==9)[...,None],R,0); pinta(O,P,mx,my); T2=T.copy(); pinta(O,T2,mx,my+d); return O,(mx,my)
    ampy=(3.2 if not cor else 4.6)*q*(.55 if dg else 1); ampx=(4.2 if not cor else 6.5)*q if dg else 0; alt=(4.2 if not cor else 8.5)*q
    sob=(1.2 if not cor else 2.6)*q*abs(math.sin(th)); voo=round(1.6*q*max(0,math.sin(2*th+.6))) if cor else 0; b=round(sob)+voo; gx=0 if dg else round((.9 if not cor else .6)*math.sin(th)); inc=(1 if cor else 0) if dg else 0
    pes=[]
    for lado in (0,1):
        p=(th/(2*math.pi)+.5*lado)%1; st=.5 if not cor else .38
        if p<st: a=1-2*p/st; lf=0
        else: u=(p-st)/(1-st); a=-math.cos(math.pi*u); lf=math.sin(math.pi*u)*alt
        pes.append((a,lf))
    ord_=sorted((0,1),key=lambda z:pes[z][0]*(1 if fr else -1))
    for lado in ord_:
        a,lf=pes[lado]; s=round((a if fr else -a)*ampy-lf)-voo; dx=round(a*ampx); m=(M==9)&((np.arange(w)[None]<xm) if lado==0 else (np.arange(w)[None]>=xm))
        P=np.where(m[...,None],R,0); sap=round(9*q); y1=h-sap; topo=hip-b; base=y1+s; N=max(1,base-topo)
        for y in range(topo,h+s):
            if y>=base: ys=y-s; dd=dx
            else: ys=hip+int((y-topo)*(y1-hip)/N); dd=round(dx*(y-topo)/N)
            if 0<=ys<h: li=P[ys]; xs=np.nonzero(li[:,3])[0]; gg=round(gx*(1-(ys-hip)/max(1,h-hip))); O[y+my,xs+mx+dd+gg]=li[xs] if (a*(1 if fr else -1)>-.35) else np.concatenate([(li[xs][:,:3]*.86).astype(np.uint8),li[xs][:,3:]],1)
    # tronco, com pano e cabelo que balancam
    T=np.where(((M==0))[...,None],R,0); D=np.zeros_like(O)
    ys,xs=np.nonzero(T[...,3]); 
    for y,x in zip(ys,xs):
        dy=dx=0; r,gn,bl=T[y,x,:3]
        if f=='capa' and fr and x<22: k=(22-x)/22; dy=round(2.4*k*math.sin(2*th-x*.28)); 
        elif f=='ninja' and not fr and x<17 and 20<y<43: k=(17-x)/17; dy=round(2.4*k*math.sin(2*th-x*.35))
        elif f=='cabeludo' and y>30 and ((fr and (x<12 or x>42)) or (not fr and x<30 and int(r)>int(bl)+40)): dx=round(1.5*(y-30)/22*math.sin(th))
        elif f=='capa' and not fr and y>34 and int(r)>int(gn)+60 and x<39: dx=round(1.7*(y-34)/24*math.sin(th-.02*y)); dy=round(-1.2*max(0,(y-46)/12)*abs(math.cos(th)))
        cab=y<pe; Y=y-b+dy+my+(1 if cab and cor and math.sin(2*th)<-.5 else 0); X=x+gx+dx+mx+(inc if cab else 0); D[Y,X]=T[y,x]
        if (dx or dy) and Y+1<D.shape[0] and D[Y+1,X,3]==0 and y+1<h and T[y+1,x,3]: D[Y+1,X]=T[y,x]
    m=D[...,3]>0; O[m]=D[m]
    # bracos: o de um lado vai com a perna do outro
    sai=np.zeros(O.shape[:2],bool)
    for k,br in ((1,bE),(2,bD)):
        if not br: continue
        a=-pes[k-1][0]; x0,x1,y0,y1=br; mao=round(8*q); H=y1-y0
        up=round(((1.6+1.8*a) if not cor else (6.5+3.6*a))*q); up=max(0,min(up,H-mao-3)); dn=round(a*(2 if not cor else 3)*q) if dg else (round((1.4 if cor else .6)*max(0,a)*q)*(1 if k==1 else -1) if fr else 0)
        P=np.where((M==k)[...,None],R,0); N=H-mao-up
        for y in range(y0,y1-up):
            t=y-y0; ysr=y0+int(t*(H-mao)/N) if t<N else y+up; dd=round(dn*min(1,t/N)); li=P[ysr]; xs=np.nonzero(li[:,3])[0]; O[y-b+my,xs+mx+gx+dd]=li[xs]
        ys,xs=np.nonzero(P[...,3]); Y,X=ys-b+my,xs+mx+gx; sai[Y,X]|=O[Y,X,3]==0
    # onde o braco saiu, o corpo ganha contorno
    v=np.zeros_like(sai); v[1:]|=sai[:-1]; v[:-1]|=sai[1:]; v[:,1:]|=sai[:,:-1]; v[:,:-1]|=sai[:,1:]; v&=(O[...,3]>0)&(O[...,:3].sum(2)>150); O[v,:3]=ct
    for _ in range(2): # fresta entre o braco e a roupa
        a=O[...,3]>0; g=~a; f2=np.zeros_like(a)
        for p1,p2 in ((1,1),(1,2),(2,1)): f2|=g&np.roll(a,p1,1)&np.roll(a,-p2,1)
        f2[:my+pe+2]=0; f2[my+hip-1:]=0; vz=np.roll(O,1,1); vz[~a]=0; vz2=np.where((np.roll(a,1,1))[...,None],np.roll(O,1,1),np.roll(O,-1,1)); O[f2,:3]=(vz2[f2][:,:3]*.55).astype(np.uint8); O[f2,3]=255
    nc,lc,sc,_=cv2.connectedComponentsWithStats((O[...,3]>0).astype(np.uint8),connectivity=4)
    for z in range(1,nc):
        if sc[z,4]<14 and f not in ('gelo','eletrico') or sc[z,4]<4 or (sc[z,4]<20 and sc[z,1]>my+hip-6): O[lc==z]=0
    return O,(mx,my)
def pinta(O,P,x,y): h,w=P.shape[:2]; m=P[...,3]>0; O[y:y+h,x:x+w][m]=P[m]
def quadros():
    d=json.load(open(J+'sprites.json')); C={}; meta={}; os.makedirs(J+'mapa',exist_ok=True)
    def lado(n,i):
        m=d[n]; f=m.get('folha','heroi')
        if f not in C: C[f]=np.array(Image.open(J+f+'.png').convert('RGBA'))
        a=m['q'][i]; return C[f][a[1]:a[1]+a[3],a[0]:a[0]+a[2]][1::2,1::2].copy(),a[4]/2,a[5]/2
    for f in F:
        S=[]; b='ricky' if f=='mini' else f; hl=lado(f'{f}_parado',0)[0].shape[0]
        for t in ('parado','anda','corre'):
            for i in range(len(d[f'{f}_{t}']['q'])): S.append((f'lado_{t}',*lado(f'{f}_{t}',i),.92))
        for v,modo in (('frente','f'),('frented','fd'),('costas','c'),('costasd','cd')):
            R=reto(b) if v=='costas' else L(b+('_frente' if v[0]=='f' else '_costas')); g=G[b+('_frente' if v[0]=='f' else '_costas')]
            if b=='gelo' and v=='costasd': R=R[:,::-1].copy(); w=R.shape[1]; g=(g[0],w-g[1],(w-1-g[3][1],w-1-g[3][0],*g[3][2:]),(w-1-g[2][1],w-1-g[2][0],*g[2][2:]),g[4])
            if v[0]=='f': R=pernas(R,g,b,v=='frente')
            h=R.shape[0]; k=.92*hl/(h-(5 if b=='eletrico' else 0)); hip,xm=g[0],g[1]; px=np.nonzero(R[h-6:,:,3].any(0))[0]; cx=(px.min()+px.max())/2+.5
            for t,n in (('parado',4),('anda',8),('corre',8)):
                for i in range(n): O,(mx,my)=rig(R,g,modo,0,t,i,n,b); S.append((f'{v}_{t}',O,cx+mx,h+my,k))
        # recorta e empacota
        Q=[]
        for n,I,px,py,k in S:
            ys,xs=np.nonzero(I[...,3]); y0,x0=ys.min(),xs.min(); Q.append((n,I[y0:ys.max()+1,x0:xs.max()+1],px-x0,py-y0,k))
        W=1024; x=y=1; al=0; pos=[]
        for n,I,px,py,k in Q:
            h,w=I.shape[:2]
            if x+w+1>W: x=1; y+=al+1; al=0
            pos.append((x,y)); x+=w+1; al=max(al,h)
        A=np.zeros((y+al+1,W,4),np.uint8); M={}
        for (n,I,px,py,k),(x,y) in zip(Q,pos): h,w=I.shape[:2]; A[y:y+h,x:x+w]=I; M.setdefault(n,{'k':round(k,4),'q':[]})['q'].append([int(x),int(y),int(w),int(h),round(float(px),2),round(float(py),2)])
        Image.fromarray(A).save(J+f'mapa/rk_{f}.png',optimize=True); meta[f]=M; print(f,A.shape,{k:len(v['q']) for k,v in M.items()} if f=='ricky' else '')
    json.dump(meta,open(J+'mapa/rk.json','w'),separators=(',',':'))
def folha(fs,vs,t,arq,z=3):
    m=json.load(open(J+'mapa/rk.json')); li=[]
    for f in fs:
        A=Image.open(J+f'mapa/rk_{f}.png')
        for v in vs:
            o=Image.new('RGBA',(8*66,92),(110,170,120,255))
            for i,q in enumerate(m[f][f'{v}_{t}']['q'][:8]): s=A.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])); o.alpha_composite(s,(max(0,int(i*66+33-q[4])),max(0,int(88-q[5]))))
            li.append(o)
    c=2 if len(li)>4 else 1; r=(len(li)+c-1)//c; O=Image.new('RGB',(c*528,r*92))
    for i,o in enumerate(li): O.paste(o.convert('RGB'),((i%c)*528,(i//c)*92))
    O.resize((O.width*z,O.height*z),0).save(arq)
if __name__=='__main__':
    import sys
    quadros(); folha(('ricky',),('frente','frented','costas','costasd'),'anda','/tmp/p1.png'); folha(('ricky',),('frente','frented','costas','costasd'),'corre','/tmp/p2.png')

    folha(('ricky','cabeludo','capa','gelo'),('frente','frented'),'anda','/tmp/a.png',3); folha(('eletrico','blindado','ninja','submarino','mineiro','gigante'),('frente','frented'),'corre','/tmp/b.png',3)

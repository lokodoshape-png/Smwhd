"""Rickanjo (sem camisa, jaqueta branca aberta, asas douradas), Rainha das Frutas, frutas, Liquidificador dos Anjos e a vitamina."""
import cv2,numpy as np,math,os,sys
from mundo5 import amplia
OU=[(18,70,150),(24,112,214),(40,164,246),(110,216,255),(206,246,255)]; BR=[(150,118,108),(198,176,168),(234,224,218),(255,253,251)]; PE=[(50,92,196),(74,140,236),(108,184,250),(160,218,255)]; ESC=(22,14,24)
CR=cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))
def borda(f,c=ESC): f=cv2.copyMakeBorder(f,1,1,1,1,cv2.BORDER_CONSTANT); g=cv2.dilate(f[...,3],CR); n=(g>0)&(f[...,3]==0); f[n]=c+(255,); return f
# ---------- corpo
def corpo(f):
    f=f.copy(); h,w=f.shape[:2]; yy,xx=np.mgrid[:h,:w].astype(np.float32); op=f[...,3]>0; pol=lambda P:_poli((h,w),P)&op
    q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(int); mao=((q[...,0]<24)&(q[...,1]>70)&(q[...,2]>150))&(((xx<14.5)&(yy>33))|((xx>31)&(yy>33)))|((yy<29)&(q[...,2]>120))
    tr=pol([(13.5,28.2),(31,28.2),(33,33),(32,41),(14.5,41),(14,36)])&~mao; mg=(pol([(15,28.6),(9.5,30),(7.6,34),(13.8,37)])|pol([(29.5,28.6),(34,31),(34.6,35),(31,36)]))&~mao; ed=~(cv2.erode(cv2.copyMakeBorder(op.astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT),CR)[1:-1,1:-1]>0)
    pe=tr&(xx>=16.2)&(xx<=28)&(yy<40.4); ja=(tr|mg)&~pe&~ed
    f[pe]=PE[2]+(255,)
    for x in(19.2,25): f[pe&(np.abs(xx-x)<2.1)&(np.abs(yy-32)<1.4)]=PE[3]+(255,)
    f[pe&(np.abs(yy-34.4)<.6)&(np.abs(xx-22.1)>1.4)]=PE[1]+(255,); f[pe&(np.abs(xx-22)<.6)&(yy>31)&(yy<40)]=PE[1]+(255,); f[pe&(np.abs(yy-37)<.6)&(np.abs(xx-22)<3.6)]=PE[1]+(255,); f[pe&(yy<29.2)]=PE[0]+(255,)
    for x,y in((17,29),(18,30),(19,31),(20,31),(21,32),(22,32),(23,32),(24,31),(25,31),(26,30),(27,29)): f[y,x]=OU[3 if x%2 else 2]+(255,)
    f[33,22]=OU[4]+(255,); L=3.1-np.abs(xx-12)*.045-(yy-29)*.07
    for k in range(4): f[ja&(np.clip(np.round(L),0,3).astype(int)==k)]=BR[k]+(255,)
    for x in(16,28): f[tr&(np.abs(xx-x)<.6)&(yy<40.4)]=OU[2]+(255,)
    f[tr&(yy>=39.5)&~pe]=OU[1]+(255,); f[tr&(yy>=40.4)]=(40,60,110,255); return f
# ---------- asa: penas douradas em leque, raiz embaixo a direita
def asa(a,esc=1.,n=9):
    """a: abertura (-1 baixa .. 1 alta)"""
    W,H=66,74; o=np.zeros((H,W,4),np.uint8); rx,ry=61,46; K=4
    def pena(ang,comp,larg,tom):
        g=np.zeros((H*K,W*K),np.uint8); c=(rx-math.cos(ang)*comp*.5,ry-math.sin(ang)*comp*.5); cv2.ellipse(g,(int(c[0]*K),int(c[1]*K)),(int(comp*.5*K),int(larg*K)),math.degrees(ang),0,360,255,-1); m=cv2.resize(g,(W,H),interpolation=cv2.INTER_AREA)>127
        yy,xx=np.mgrid[:H,:W]; u=((rx-xx)*math.cos(ang)+(ry-yy)*math.sin(ang))/comp; v=(-(rx-xx)*math.sin(ang)+(ry-yy)*math.cos(ang))/larg; i=np.clip(np.round(tom+u*1.5+v*.9),0,4).astype(int)
        b=cv2.dilate(m.astype(np.uint8),CR)>0; o[b&~m]=(14,48,104,255); 
        for k in range(5): o[m&(i==k)]=OU[k]+(255,)
        o[m&(np.abs(v)<.16)&(u>.25)&(u<.9)]=OU[1]+(255,)
    base=math.radians(28+a*30)
    for cam,(nn,cm,lg,t) in enumerate(((n,52,4.6,1.2),(n-1,37,4.4,1.7),(n-3,23,4.2,2.3))):
        for i in range(nn):
            u=i/(nn-1); ang=base+math.radians(-62+u*(112+a*14)); pena(ang,cm*(.58+.42*math.sin((u*.86+.12)*math.pi)**.8)*(1+.10*(u>.6)),lg,t)
    cv2.circle(o,(rx,ry),4,OU[3]+(255,),-1); y,x=np.where(o[...,3]>0); return borda(o)
# ---------- frutas
FR=dict(abacaxi=52578,banana=14653,uva=11522,laranja=26699,melancia=106597,kiwi=37149,cereja=6338)
def frutas():
    p='hfpng/frutas.npz'
    if not os.path.exists(p):
        import pyarrow.parquet as pq; D={}
        for i in('000','001'):
            for r in pq.read_table(f'/home/claude/hf/atlas/{i}.pq').to_pylist():
                for k,v in FR.items():
                    if r['row_id']==v: D[k]=cv2.imdecode(np.frombuffer(r['image']['bytes'],np.uint8),-1)
        np.savez(p,**D)
    Z=np.load(p); return {k:Z[k] for k in FR}
def dobra(f): return np.dstack([amplia(f[...,:3],2,40),np.repeat(np.repeat(f[...,3],2,0),2,1)])
def cola(t,f,cx,cy):
    h,w=f.shape[:2]; x,y=int(cx-w/2),int(cy-h/2); a,b,c,d=max(0,y),min(t.shape[0],y+h),max(0,x),min(t.shape[1],x+w); g=f[a-y:b-y,c-x:d-x]; m=g[...,3]>127; t[a:b,c:d][m]=g[m]
def gira(f,g): 
    n=int(math.hypot(*f.shape[:2]))+2; t=np.zeros((n,n,4),np.uint8); cola(t,f,n/2,n/2); return cv2.warpAffine(t,cv2.getRotationMatrix2D((n/2,n/2),g,1),(n,n),flags=cv2.INTER_NEAREST)
def rainhaf(f,FZ):
    """a Rainha com o vestido virando pomar"""
    h,w=f.shape[:2]; P=26; f=cv2.copyMakeBorder(f,P,2,8,8,cv2.BORDER_CONSTANT); H,W=f.shape[:2]; yy,xx=np.mgrid[:H,:W]; q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV); verm=(f[...,3]>0)&((q[...,0]<9)|(q[...,0]>165))&(q[...,1]>110)&(yy>P+h*.50)
    am=(f[...,3]>0)&(q[...,0]>18)&(q[...,0]<34)&(q[...,1]>90)&(yy<P+h*.18); cx=np.where(am)[1].mean() if am.any() else W*.62; ox=np.where((f[...,3]>0)&(yy>P+h*.55))[1]; x0,x1=ox.min(),ox.max(); u=(xx-x0)/(x1-x0)+.03*np.sin(yy/5.)
    for a,b,hh,s in((-1,.24,142,.85),(.24,.46,13,1.),(.46,.70,None,1),(.70,2,58,.9)):
        if hh is None: continue
        m=verm&(u>=a)&(u<b); q[...,0][m]=hh; q[...,1][m]=np.clip(q[...,1][m]*s,0,255)
    f[verm]=np.dstack([cv2.cvtColor(q,cv2.COLOR_HSV2BGR),f[...,3]])[verm]
    d={k:dobra(v) for k,v in FZ.items()}; X=lambda t:x0+(x1-x0)*t; Y=lambda t:P+h*t
    cola(f,gira(d['banana'],20),X(.20),Y(.30)); cola(f,d['uva'],X(.30),Y(.50)); cola(f,d['cereja'],X(.60),Y(.66)); cola(f,d['melancia'],X(.20),Y(.80)); cola(f,d['kiwi'],X(.80),Y(.80)); cola(f,d['laranja'],X(.50),Y(.90)); cola(f,d['abacaxi'],cx,Y(.02))
    return f
# ---------- liquidificador dos anjos e vitamina
def _poli(sh,P): m=np.zeros(sh,np.uint8); cv2.fillPoly(m,[np.round(np.array(P,float)*16).astype(np.int32)],255,8,4); return m>127
def liquid(k,FZ,cheio=0.):
    """k: quadro do giro (0 parado); cheio: 0 vazio .. 1 vitamina pronta"""
    H,W=118,84; o=np.zeros((H,W,4),np.uint8); yy,xx=np.mgrid[:H,:W].astype(np.float32); cx=42; r=np.random.default_rng(k+5)
    def tinta(m,cs,L): 
        i=np.clip(np.round(L),0,len(cs)-1).astype(int)
        for j,c in enumerate(cs): o[m&(i==j)]=tuple(c)+(255,)
        b=cv2.dilate(m.astype(np.uint8),CR)>0; o[b&~m&(o[...,3]==0)]=ESC+(255,)
    jar=_poli((H,W),[(17,20),(67,20),(61,78),(23,78)]); alca=_poli((H,W),[(66,30),(80,32),(80,62),(63,66),(63,60),(74,57),(74,38),(66,36)]); tinta(alca,BR,2.4-(xx-66)*.08)
    vid=[(150,110,70),(206,168,120),(238,214,180),(255,246,230)]; tinta(jar,vid,1.2+np.sin((yy+xx*.2)*.09)*.5)
    if k or cheio:
        ni=26 if not cheio else 24; suco=jar&(yy>ni+3*np.sin(xx*.22+k*1.7))&(xx>20)&(xx<64); s=np.sin((xx-cx)*.12+(yy*.34)+k*1.9)+.6*np.sin(yy*.16-k*2.3+(xx-cx)*.05); cs=[(96,40,196),(120,70,236),(150,110,255),(190,170,255),(226,220,255)]; i=np.clip(np.round(2+s*1.3),0,4).astype(int)
        for j,c in enumerate(cs): o[suco&(i==j)]=c+(255,)
        o[suco&(yy<ni+5+3*np.sin(xx*.22+k*1.7))]=(240,236,255,255)
        if not cheio:
            L=list(FZ.items()); 
            for j in range(5): f=gira(dobra(L[(j+k)%len(L)][1]),(k*97+j*70)%360); t=np.zeros_like(o); cola(t,f,cx+math.sin(k*1.6+j*1.26)*13,36+j*9); m=(t[...,3]>0)&jar&(xx>21)&(xx<63); o[m]=t[m]
    lam=_poli((H,W),[(30,75),(42,70),(54,75),(42,77)]); tinta(lam,BR,2.5)
    m=jar&(xx>22)&(xx<26)&(yy>27)&(yy<68); o[m]=(255,255,255,255); o[jar&(np.abs(xx-28.5)<.8)&(yy>30)&(yy<52)]=(255,255,255,255)
    tampa=_poli((H,W),[(14,12),(70,12),(70,20),(14,20)])|_poli((H,W),[(34,5),(50,5),(50,12),(34,12)]); tinta(tampa,OU,3.4-(yy-5)*.13-np.abs(xx-34)*.03)
    base=_poli((H,W),[(22,79),(62,79),(71,113),(13,113)]); tinta(base,BR,3.1-np.abs(xx-34)*.045-(yy-80)*.02); faixa=base&(yy>=79)&(yy<84); tinta(faixa,OU,3-np.abs(xx-34)*.05); tinta(base&(yy>108),OU,2.6-np.abs(xx-34)*.05)
    # estrela no botao
    P=[(cx+(9 if i%2==0 else 4)*math.sin(i*math.pi/5),97-(9 if i%2==0 else 4)*math.cos(i*math.pi/5)) for i in range(10)]; e=_poli((H,W),P); b=cv2.dilate(e.astype(np.uint8),CR)>0; o[b]=ESC+(255,); 
    for j in range(5): o[e&(np.clip(np.round(3.2-(yy-90)*.16),0,4)==j)]=OU[j]+(255,)
    return borda(o)
def vitamina(pisca=False):
    H,W=74,46; o=np.zeros((H,W,4),np.uint8); yy,xx=np.mgrid[:H,:W].astype(np.float32); cx=22
    can=_poli((H,W),[(28,2),(41,0),(41,4),(32,6),(29,30),(25,30)]); o[can]=(255,255,255,255); o[can&(((yy+xx*.3)%6)<3)]=(60,60,240,255)
    copo=_poli((H,W),[(6,24),(38,24),(33,66),(11,66)]); cs=[(96,40,196),(120,70,236),(150,110,255),(190,170,255)]; i=np.clip(np.round(2.6-np.abs(xx-16)*.07+.6*np.sin(yy*.3+xx*.15)),0,3).astype(int)
    for j,c in enumerate(cs): o[copo&(i==j)]=c+(255,)
    esp=_poli((H,W),[(4,24),(8,18),(16,20),(22,15),(30,20),(37,18),(40,24),(38,28),(6,28)]); o[esp]=(236,230,255,255); o[esp&(yy<21)]=(255,255,255,255); o[copo&(xx>9)&(xx<12)&(yy>30)&(yy<58)]=(255,250,255,255); pe=_poli((H,W),[(9,66),(35,66),(37,71),(7,71)]); o[pe]=(255,238,214,255)
    cor=_poli((H,W),[(10,17),(8,6),(13,11),(18,3),(23,11),(28,6),(26,17)]); 
    for j in range(5): o[cor&(np.clip(np.round(3.6-(yy-4)*.18),0,4)==j)]=OU[j]+(255,)
    for x in(16,28):
        if pisca: o[42:44,x-3:x+4]=ESC+(255,)
        else: cv2.ellipse(o,(x,42),(4,5),0,0,360,(255,255,255,255),-1); cv2.ellipse(o,(x+1,43),(2,3),0,0,360,ESC+(255,),-1); o[41,x+2]=(255,255,255,255)
    cv2.ellipse(o,(22,53),(4,2 if not pisca else 1),0,0,360,(40,10,90,255),-1); return borda(o)
def moeda():
    """moeda de live: ouro com um coracao de curtida"""
    N=23; o=np.zeros((N,N,4),np.uint8); yy,xx=np.mgrid[:N,:N].astype(np.float32); c=11; d=np.hypot(xx-c,yy-c); m=d<11.2; L=2.2-(xx-c)*.07-(yy-c)*.11
    for j in range(5): o[m&(np.clip(np.round(L),0,4)==j)]=OU[j]+(255,)
    a=(d>8.1)&(d<9.4); o[a&(yy+xx<2*c)]=OU[1]+(255,); o[a&(yy+xx>=2*c)]=OU[4]+(255,)
    X=(xx-c)/6.4; Y=-(yy-c-.6)/6.2; h=(X*X+Y*Y-1)**3-X*X*Y**3<0; b=cv2.dilate(h.astype(np.uint8),CR)>0; o[b]=(20,40,130,255); o[h]=(110,60,250,255); o[h&(yy<c-1)&(xx<c)]=(176,140,255,255); o[8:10,7:9]=(255,255,255,255); o[h&(yy>c+3)]=(80,30,200,255)
    return borda(o)
def portatil(k):
    """videogame de mao retro, com as duas maos segurando; a tela muda a cada quadro"""
    H,W=18,34; o=np.zeros((H,W,4),np.uint8); yy,xx=np.mgrid[:H,:W]; co=(xx>=5)&(xx<=28)&(yy>=2)&(yy<=14)&~(((xx==5)|(xx==28))&((yy==2)|(yy==14))); L=np.clip(3-(yy-2)//4,0,3)
    G=[(96,82,88),(150,134,140),(196,182,188),(232,222,226)]
    for j in range(4): o[co&(L==j)]=G[j]+(255,)
    t=(xx>=10)&(xx<=23)&(yy>=4)&(yy<=12); o[t]=(40,26,20,255); d=(xx>=11)&(xx<=22)&(yy>=5)&(yy<=11); CE=[(230,190,90),(200,120,60),(120,60,150),(70,170,90)][k%4]; o[d]=CE+(255,); o[d&(yy>=10)]=(60,150,70,255) if k%4!=3 else (40,60,170,255)
    px=12+(k*3)%9; py=8-(k%2)*2; o[py:py+2,px:px+2]=(255,255,255,255); o[9,21-(k*2)%8]=(60,60,240,255); o[6,13+(k*5)%8]=(80,220,255,255)
    for x,y in((7,6),(6,7),(7,7),(8,7),(7,8)): o[y,x]=(50,40,44,255)
    for x,y,c in((26,6,(60,60,230)),(25,8,(70,200,90)),(27,8,(230,150,60)),(26,10,(60,210,250))): o[y,x]=c+(255,)
    for cx in(4,29): # maos
        m=((xx-cx)/3.6)**2+((yy-11-(k%2 if cx==4 else (k+1)%2)*.6)/3.6)**2<1; 
        for j,c in enumerate(PE[1:]): o[m&(np.clip((13-yy)//2,0,2)==j)]=c+(255,)
    return borda(o)
def tudo():
    from chefes5 import SETS; FZ=frutas(); R={}
    R['asa']=[asa(a) for a in(.9,.35,-.35,.2)]; R['liquid']=[liquid(0,FZ)]+[liquid(k,FZ) for k in(1,2,3,4)]+[liquid(1,FZ,1.),liquid(2,FZ,1.)]; R['vitamina']=[vitamina(),vitamina(),vitamina(),vitamina(True)]
    # retratos dos chefes na prancha
    A=cv2.imread('/home/claude/pack5/Ricky_World_Atlas_Visual.png')
    for n,(x0,y0,x1,y1) in dict(trollzito=(22,432,100,474),moneycoach=(22,481,100,521),climatico=(22,527,100,563),teorico=(22,571,100,605),ragegamer=(22,611,100,648),guruzinha=(22,653,100,689),haterzinho=(26,693,104,733),botnet=(24,737,102,776),rainha=(72,786,202,860)).items(): R['ret_'+n]=[np.dstack([A[y0:y1,x0:x1],np.full((y1-y0,x1-x0),255,np.uint8)])]
    R['portatil']=[portatil(k) for k in range(8)]; R['moeda']=[moeda()]; R['ui_moeda']=[moeda()]
    p=np.zeros((13,26,4),np.uint8); yy,xx=np.mgrid[:13,:26].astype(np.float32); m=((xx-13)/12.5)**2+((yy-6)/(4.6-.10*np.abs(xx-9)))**2<1
    for j in range(5): p[m&(np.clip(np.round(3.4-(yy-3)*.45+(xx-13)*.05),0,4)==j)]=OU[j]+(255,)
    p[6,2:22]=OU[1]+(255,); p[5:8,22:26]=OU[4]+(255,); R['pena']=[borda(p)]*2
    for k,v in FZ.items(): R['fruta_'+k]=[gira(dobra(v),g) for g in(0,90,180,270)]
    C={'rainhaf_'+a:[rainhaf(f,FZ) for f in SETS['rainha3'][a]] for a in SETS['rainha3']}; return R,C
if __name__=='__main__':
    from ricky5 import F,limpa
    R,C=tudo(); v=np.full((1400,1900,3),(120,95,70),np.uint8); x=5;y=5;mh=0
    L=[(limpa(F[0][1]),7),(corpo(limpa(F[0][1])),7)]+[(f,3) for f in R['asa']]+[(R['liquid'][i],3) for i in(0,1,2,5)]+[(R['vitamina'][i],4) for i in(0,3)]+[(C[k][i],3) for k in C for i in range(min(2,len(C[k])))]+[(R[k][0],3) for k in R if 'fruta' in k]
    for f,k in L:
        f=np.repeat(np.repeat(f,k,0),k,1); h,w=f.shape[:2]
        if x+w>1890: x=5;y+=mh+8;mh=0
        if y+h>1400: break
        v[y:y+h,x:x+w]=np.where(f[...,3:]>0,f[...,:3],v[y:y+h,x:x+w]); x+=w+8; mh=max(mh,h)
    cv2.imwrite('/tmp/a.png',v[:y+mh+8])

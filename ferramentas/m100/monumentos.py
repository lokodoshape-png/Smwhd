"""monumentos de cada mundo: recorta, separa o que gira e grava arte/mapa/monumentos.png + monumentos.json"""
import cv2,math,numpy as np,json
from PIL import Image
J='/home/claude/rw/jogo/arte/mapa/'; TOL={1:60,2:55,3:26,4:55,5:60,6:28,7:55,8:80,9:62,10:66}
def corta(w,c):
    im=cv2.cvtColor(cv2.imread(f'mon/m{w}.webp'),cv2.COLOR_BGR2RGB); x0,y0=(c%2)*640,(c//2)*640; y0+=0 if c<2 else 20; I=im[y0:y0+(660 if c<2 else 620),x0:x0+640].copy(); h,wd=I.shape[:2]; X,Y=np.meshgrid(np.arange(wd)+x0,np.arange(h)+y0); bg=np.median(im[:12].reshape(-1,3),0); lum=I.mean(2)
    if w==9 and c==0: I[X>474]=bg
    if w==9 and c==2: I[(X>258)|((Y>800)&(lum>150))]=bg
    if w==10 and c==3: v_=(Y<866)&(X>990)&(I.min(2)>140)&(np.abs(I.astype(int)-bg).max(2)>16); I[v_&(Y<800)]=bg; I[v_&(Y>=800)]=(94,38,110)
    if w==10 and c==2: I[(X<232)&(Y>1000)&(Y<1130)&(X<200)]=bg
    m=np.zeros((h+2,wd+2),np.uint8); t=TOL[w] if (w,c)!=(8,1) else 34
    for x in range(0,wd,20):
        for y in (0,h-1):
            if not m[y+1,x+1] and np.abs(I[y,x].astype(int)-bg).max()<20: cv2.floodFill(I.copy(),m,(x,y),0,(t,)*3,(t,)*3,4|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE|(255<<8))
    d=np.abs(I.astype(int)-bg).max(2); a=m[1:-1,1:-1]==0; f=(d<(12 if w!=3 else 9)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(f,connectivity=4)
    for z in range(1,n):
        if s[z,4]>(120 if (w,c) in((7,0),(9,2),(9,0)) else 420): a[l==z]=False
    n,l,s,_=cv2.connectedComponentsWithStats(a.astype(np.uint8)); a=(l==1+np.argmax(s[1:,4])) if (w,c)!=(10,1) else np.isin(l,[z for z in range(1,n) if s[z,4]>2500]); a=cv2.erode(a.astype(np.uint8),np.ones((2,2),np.uint8))*255
    ys,xs=np.nonzero(a); y1,y2,x1,x2=ys.min(),ys.max()+1,xs.min(),xs.max()+1; return np.dstack([I,a])[y1:y2,x1:x2],(x1+x0,y1+y0)
def menor(p,k):
    w,h=max(2,round(p.shape[1]*k)),max(2,round(p.shape[0]*k)); f=p.astype(np.float32); f[...,:3]*=f[...,3:]/255; f=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA); a=f[...,3:]; o=np.where(a>0,f[...,:3]*255/np.maximum(a,1),0); return np.dstack([np.clip(o,0,255),np.where(a[...,0]>115,255,0)]).astype(np.uint8)
# (mundo, quadrante): altura na tela, efeitos [(tipo, x, y, forca)] em pixels da prancha; peca que gira: (cx,cy,raio)
MON={(1,0):(150,[('som',355,190,1)]),(1,1):(178,[('balao',973,400,1)]),(1,2):(128,[('gota',345,985,1)]),(1,3):(140,[('luz',838,900,1.1),('luz',1090,960,1.1),('luz',980,785,1.1)]),
(2,0):(140,[('som',265,215,.9)]),(2,1):(160,[('fogo',957,190,1.2)]),(2,2):(160,[('luz',333,762,1.6)]),(2,3):(140,[('agua',875,1000,1),('agua',1022,1000,1)]),
(3,1):(178,[('farol',952,190,1)]),(3,2):(140,[('neve',345,830,1)]),(3,3):(130,[('luz',793,1035,.8),('luz',1133,1035,.8)]),
(4,0):(158,[('luz',134,325,.8),('luz',221,243,.8),('luz',203,368,.8),('luz',392,190,.8),('luz',436,360,.8),('luz',513,322,.8)]),(4,1):(140,[('luz',963,470,1.2),('luz',848,293,.6),('luz',1080,293,.6)]),(4,2):(150,[('som',335,850,.8)]),(4,3):(122,[('fogo',955,1055,.7)]),
(5,0):(148,[('luz',352,270,1),('luz',450,268,.8),('fumaca',400,320,.6)]),(5,1):(140,[('fogo',965,370,1.2),('fumaca',1010,95,.9)]),(5,2):(128,[('lava',340,1020,1.2)]),(5,3):(134,[('fogo',848,800,.9),('fogo',1075,820,.9),('luz',980,955,.9)]),
(6,0):(148,[('som',560,135,1)]),(6,1):(150,[('sino',941,190,1)],('pend',805,188,1080,540,941,196)),(6,2):(152,[],(330,822,166)),(6,3):(146,[('agua',880,1000,.8),('agua',1010,1000,.8),('gota',945,740,1)]),
(7,0):(142,[('som',340,330,.8)]),(7,1):(132,[('luz',950,360,1.8)]),(7,2):(128,[('luz',335,790,1.1),('luz',200,890,.8),('luz',475,930,.8)]),(7,3):(142,[('luz',945,945,1.4)]),
(8,0):(150,[('luz',333,206,.7),('luz',406,197,.7)]),(8,1):(160,[('raio',943,140,1)]),(8,2):(140,[('vapor',345,735,1.1),('vapor',187,805,.7)]),(8,3):(148,[],(816,953,112)),
(9,0):(140,[('feixe',474,270,1),('luz',250,310,.4)]),(9,1):(134,[('luz',870,300,.9),('luz',1055,320,.9)]),(9,2):(168,[('holofote',225,752,1)]),(9,3):(144,[('fogo',841,1125,.45),('fogo',1085,1125,.45)]),
(10,0):(142,[('tela',342,335,1.3)]),(10,1):(138,[('holo',965,430,1)]),(10,2):(140,[('sinal',385,838,1)]),(10,3):(136,[('vapor',1030,860,.9),('luz',780,893,.8),('luz',1130,915,.8),('luz',972,972,.8)])}
def so(p):
    n,l,s,_=cv2.connectedComponentsWithStats((p[...,3]>0).astype(np.uint8)); p=p.copy(); p[l!=1+np.argmax(s[1:,4])]=0; return p
S=[]; meta={}
for (w,c),v in MON.items():
    I,(ox,oy)=corta(w,c); alt=v[0]*1.7; k=alt/I.shape[0]; n=f'mon{w}_{c}'; gira=None
    pend=None
    if len(v)>2 and v[2][0]=='pend':
        x0,y0,x1,y1=v[2][1]-ox,v[2][2]-oy,v[2][3]-ox,v[2][4]-oy; b=I[y0:y1,x0:x1].copy(); yy,xx=np.mgrid[0:b.shape[0],0:b.shape[1]]; f=(xx+x0+ox<v[2][5]-46)&(yy<72)|(xx+x0+ox>v[2][5]+46)&(yy<72); b[f]=0; I[y0:y1,x0:x1][b[...,3]>0]=0; pend=[len(S),round((v[2][5]-ox)*k,1),round((v[2][6]-oy)*k,1),round((v[2][5]-ox-x0)*k,1),round((v[2][6]-oy-y0)*k,1)]; S.append(menor(so(b),k))
    elif len(v)>2:
        cx,cy,r=v[2][0]-ox,v[2][1]-oy,v[2][2]; Y,X=np.mgrid[0:I.shape[0],0:I.shape[1]]; m=np.hypot(X-cx,Y-cy)<=r
        G=np.zeros((2*r+1,2*r+1,4),np.uint8); y0,x0=int(cy-r),int(cx-r); sy0,sx0=max(0,y0),max(0,x0); t=np.where(m[...,None],I,0)[sy0:y0+2*r+1,sx0:x0+2*r+1]; G[sy0-y0:sy0-y0+t.shape[0],sx0-x0:sx0-x0+t.shape[1]]=t
        if w==6: # o cabo do cata-vento sobe ate o meio; a peca nao leva o cabo
            P=I[int(cy+r+8),:].copy(); G[int(r*1.0+95):,int(r-14):int(r+18)]=np.where(G[int(r*1.0+95):,int(r-14):int(r+18),:1]>140,G[int(r*1.0+95):,int(r-14):int(r+18)],0); I[m]=0; I[int(cy):int(cy+r+2)]=np.where((P[...,3]>0)[None,:,None]&(np.abs(np.arange(I.shape[1])-cx)<17)[None,:,None],P[None],I[int(cy):int(cy+r+2)])
        else: I[m]=0
        nn,ll,ss,_=cv2.connectedComponentsWithStats((I[...,3]>0).astype(np.uint8)); I[ll!=1+np.argmax(ss[1:,4])]=0
        g=menor(so(G),k); gira=[len(S),round(cx*k,1),round(cy*k,1),round(r*k,1)]; S.append(g)
    p=menor(I,k); base=np.nonzero(p[int(p.shape[0]*.86):,:,3].any(0))[0]; bx=(base.min()+base.max())/2
    meta[n]={'i':len(S),'px':round(float(bx),1),'py':p.shape[0]-round(p.shape[1]*.10),'l':int(base.max()-base.min()),'fx':[[t,round((x-ox)*k,1),round((y-oy)*k,1),f] for t,x,y,f in v[1]]}
    if gira: meta[n]['gira']=gira
    if pend: meta[n]['pend']=pend
    S.append(p)
# estatua de ouro do Riky na praca
R=np.load("/home/claude/m100/ricky_frente.npy")[...,[2,1,0,3]]
import passos; R=passos.pernas(R,passos.G['ricky_frente'],'ricky',True); L_=R[...,:3]@np.array([.3,.55,.15])/255; r_=np.array([[58,30,10],[150,88,18],[222,150,28],[255,208,64],[255,246,170]],float); u=np.clip(L_**.72,0,1)*4; i_=np.minimum(u.astype(int),3); f_=(u-i_)[...,None]; C=(r_[i_]*(1-f_)+r_[i_+1]*f_).astype(np.uint8); E_=np.dstack([C,R[...,3]]).repeat(3,0).repeat(3,1); ph,pw=84,170; B=np.zeros((E_.shape[0]+ph-22,pw,4),np.uint8); yy,xx=np.mgrid[0:B.shape[0],0:pw]; by=B.shape[0]-26
for rx,ry,al_,cy_,cor_ in ((82,24,22,by,(128,126,146)),(62,18,26,by-24,(158,156,176))):
    lado=(np.abs(xx-85)<=rx)&(yy>=cy_-al_)&(yy<=cy_+ry*np.sqrt(np.maximum(0,1-((xx-85)/rx)**2))); topo=((xx-85)/rx)**2+((yy-(cy_-al_))/ry)**2<=1
    B[lado|topo]=(24,20,36,255); l2=(np.abs(xx-85)<=rx-3)&(yy>=cy_-al_)&(yy<=cy_-3+(ry-1)*np.sqrt(np.maximum(0,1-((xx-85)/(rx-3))**2))); som=1-.45*np.clip((xx-60)/90,0,1); B[l2,:3]=(np.array(cor_)[None,None]*.8*som[...,None])[l2].astype(np.uint8); t2=((xx-85)/(rx-3))**2+((yy-(cy_-al_))/(ry-2.5))**2<=1; B[t2,:3]=cor_
e_=E_; x0=85-e_.shape[1]//2; y0=by-50+10-e_.shape[0]
if y0<0: B=np.concatenate([np.zeros((-y0,pw,4),np.uint8),B]); y0=0
t_=B[y0:y0+e_.shape[0],x0:x0+e_.shape[1]]; m_=e_[...,3]>0; t_[m_]=e_[m_]; ys=np.nonzero(B[...,3].any(1))[0]; B=B[ys.min():ys.max()+1]
meta['mon11_0']={'i':len(S),'px':85.0,'py':B.shape[0]-22,'l':164,'fx':[['brilho',85,60,1],['brilho',60,110,1],['brilho',112,150,1]]}; S.append(B)
# franja de chao que cobre o pe de cada objeto: capim, areia, neve, cinza (cor tirada do proprio mapa; versao viva e versao triste)
import zlib
TR=[(0.66, 0.7, 0.86), (0.84, 0.7, 0.66), (0.56, 0.64, 0.86), (0.74, 0.66, 0.92), (0.86, 0.66, 0.7), (0.66, 0.66, 0.84), (0.62, 0.6, 0.82), (0.72, 0.66, 0.74), (0.86, 0.6, 0.66), (0.62, 0.58, 0.84), (1.0, 1.0, 1.0)]
for w,tipo in {1:'capim',2:'areia',3:'neve',4:'capim',5:'pedra',6:'capim',7:'pedra'}.items():
    im=cv2.cvtColor(cv2.imread(f'/home/claude/m100/orig/{w}.webp'),cv2.COLOR_BGR2RGB)[2::4,2::4].astype(float); gr=np.frombuffer(zlib.decompress(open(f'/home/claude/rw/jogo/fundos/vale_{w}_g.fundo','rb').read()),np.uint8).reshape(288,512); ok=(gr>0)&(gr<128); px=im[ok]; 
    if tipo=='capim': px=px[px[:,1]>px[:,0]+8]
    med=np.median(px,0); rg=np.random.default_rng(w); W_,H_=110,18; F_=np.zeros((H_,W_,4)); 
    for x in range(W_):
        u=abs(x-W_/2)/(W_/2); env=(1-u**2.2)
        if tipo=='capim':
            if rg.random()<.62*env+.12:
                al_=int(rg.integers(3,5)+env*rg.integers(2,8)); c=med*rg.uniform(.72,1.18); lado=rg.choice([-1,0,1])
                for q in range(al_):
                    xx=min(W_-1,max(0,x+(lado*q)//4)); F_[H_-4-q,xx]=(*np.clip(c*(1+.035*q),0,255),255)
        elif tipo in('neve','areia'):
            al_=int(2+env*4.5+1.2*math.sin(x*.33+w)+.8*math.sin(x*.9)) if env>.05 else 0
            for q in range(al_): F_[H_-5-q,x]=(*np.clip(med*(1.06 if q==al_-1 else 1.0),0,255),255)
            if al_>1 and (x%2 or env>.5): F_[H_-4,x]=(*np.clip(med*.97,0,255),200)
        else:
            if rg.random()<.20*env+.03:
                r=int(rg.integers(1,3)); c=med*rg.uniform(.8,1.5)
                for a_ in range(-r,r+1):
                    for b_ in range(-r,1):
                        if a_*a_+b_*b_<=r*r+1 and 0<=x+a_<W_: F_[H_-5+b_,x+a_]=(*np.clip(c*(1.2 if b_==-r else 1),0,255),255)
    for v,nm in ((0,'v'),(1,'t')):
        Q_=F_.copy()
        if v: c_=Q_[...,:3]/255; y_=c_@np.array([.3,.55,.15]); Q_[...,:3]=np.clip((y_[...,None]*.58+c_*.42)*np.array(TR[w-1])*255,0,255)
        meta[f'pe{w}{nm}']={'i':len(S)}; S.append(Q_.astype(np.uint8))
x=y=1; al=0; P=[]
for p in sorted(range(len(S)),key=lambda i:-S[i].shape[0]):
    h,w=S[p].shape[:2]
    if x+w+1>2048: x=1; y+=al+1; al=0
    P.append((p,x,y)); x+=w+1; al=max(al,h)
A=np.zeros((y+al+1,2048,4),np.uint8); Q=[None]*len(S)
for p,x,y in P: h,w=S[p].shape[:2]; A[y:y+h,x:x+w]=S[p]; Q[p]=[x,y,w,h]
for n in meta: meta[n]['q']=Q[meta[n].pop('i')]; 
for n in meta:
    if 'pend' in meta[n]: meta[n]['pend'][0]=Q[meta[n]['pend'][0]]
    if 'gira' in meta[n]: meta[n]['gira'][0]=Q[meta[n]['gira'][0]]
Image.fromarray(A).save(J+'monumentos.png',optimize=True); json.dump(meta,open(J+'monumentos.json','w'),separators=(',',':')); print(A.shape,len(meta))
o=Image.new('RGBA',(A.shape[1],A.shape[0]),(96,140,96,255)); o.alpha_composite(Image.fromarray(A)); o.convert('RGB').save('/tmp/mon.png')

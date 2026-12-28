"""Chefes depois da derrota: ajoelhados, roupa rasgada, olhos caidos e respiracao ofegante. Tudo parte do proprio quadro original de cada um."""
import json,cv2,math,numpy as np
J='/home/claude/rw/jogo/'
def cor(h,a=255): return (int(h[4:],16),int(h[2:4],16),int(h[:2],16),a)
K=cor('15101a')
def gira(I,g,cx,cy,w=None,h=None,ox=0,oy=0):
    """rotacao limpa de pixel art: amplia, gira e volta por maioria"""
    E=6; h0,w0=I.shape[:2]; w=w or w0; h=h or h0; B=cv2.resize(I,None,fx=E,fy=E,interpolation=cv2.INTER_NEAREST); M=cv2.getRotationMatrix2D((cx*E,cy*E),g,1); M[0,2]+=ox*E; M[1,2]+=oy*E; B=cv2.warpAffine(B,M,(w*E,h*E),flags=cv2.INTER_NEAREST); return B[E//2::E,E//2::E].copy()
def poe(T,S,dx=0,dy=0):
    ys,xs=np.nonzero(S[...,3]); y=ys+dy; x=xs+dx; k=(y>=0)&(x>=0)&(y<T.shape[0])&(x<T.shape[1]); T[y[k],x[k]]=S[ys[k],xs[k]]
def borda(T):
    a=(T[...,3]>0).astype(np.uint8); e=cv2.erode(a,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8),borderValue=0); b=(a>0)&(e==0)&(T[...,:3].max(-1)>70); T[b,:3]=(T[b,:3]*.28).astype(np.uint8); return T
def limpa(T,m=14):
    n,l,s,_=cv2.connectedComponentsWithStats((T[...,3]>0).astype(np.uint8),connectivity=8)
    for z in range(1,n):
        if s[z][4]<m: T[l==z]=0
    return T
# chefe: cintura, tipo de perna, caixas das pernas, fim da cabeca (queixo), olhos [(x0,y0,x1,y1)], cor da pele nas palpebras, mascara do tecido (hue) e rasgos
B={
'trollzito':dict(c=88,perna='calca',pes=[(16,100,33,114),(49,100,68,114)],coxa=[(20,36),(45,64)],cab=(16,0,68,52),pesc=(44,54),olhos=[(38,37,45,43),(54,37,60,43)],pele='f2b27c',rasga=[(8,92),(66,88),(40,72),(54,96)],pano='7a1420',coroa=(22,0,60,17)),
'moneycoach':dict(c=75,perna='calca',pes=[(10,86,30,94),(46,86,62,94)],coxa=[(14,34),(38,54)],cab=(10,0,58,44),pesc=(34,46),olhos=None,lente=[(28,15,38,26),(46,15,54,26)],pele='f0b080',rasga=[(20,72),(48,70),(8,58),(36,62)],pano='8a5a14'),
'climatico':dict(c=60,perna='saia',corta=(82,90),pes_y=94,cab=(14,0,66,58),pesc=(40,60),olhos=None,lente=[(36,28,47,35),(53,28,60,35)],pele='e8b48c',rasga=[(24,88),(48,90),(58,72),(34,76)],pano='1c3a6a',solta=(0,8,17,101)),
'teorico':dict(c=58,perna='saia',corta=(68,88),pes_y=92,cab=(16,0,66,48),pesc=(44,50),olhos=[(38,24,45,31),(54,24,59,31)],pele='e8a878',rasga=[(22,86),(50,90),(36,80),(58,74)],pano='2a1840',solta=(0,22,18,43)),
'ragegamer':dict(c=79,perna='calca',pes=[(12,96,25,106),(46,96,67,106)],coxa=[(18,36),(38,58)],cab=(8,0,66,52),pesc=(42,54),olhos=[(38,24,45,30),(54,24,59,30)],pele='f0b080',rasga=[(20,74),(48,74),(36,60),(54,56)],pano='7a1016'),
'guruzinha':dict(c=76,perna='saia',corta=(82,106),pes_y=112,cab=(12,0,64,44),pesc=(44,48),olhos=None,lente=[(39,20,48,28),(53,20,60,28)],pele='a8683c',rasga=[(20,106),(52,108),(60,92),(34,86)],pano='7a3410'),
'haterzinho':dict(c=71,perna='calca',pes=[(6,90,18,99),(37,90,55,99)],coxa=[(12,28),(32,48)],cab=(7,0,58,46),pesc=(34,48),olhos=None,lente=[(27,24,35,31),(43,24,50,31)],pele='e8a878',rasga=[(18,68),(46,68),(28,60),(12,58)],pano='2a1840'),
'botnet':dict(c=95,perna='robo',pes=[(8,128,35,144),(58,128,88,141)],coxa=[(22,42),(54,76)],cab=(20,4,82,56),pesc=(52,58),olhos=None,tela=(42,27,76,53),pele='8a8f9c',rasga=[],pano='2a2c36')}
def olhos_fechados(I,b):
    for n,(x0,y0,x1,y1) in enumerate(b['olhos'] or []):
        p=np.array(cor(b['pele'])); I[y0:y1+1,x0:x1+1]=p; I[y0:y0+2,x0:x1+1]=(p*[.86,.86,.86,1]).astype(np.uint8); m=(y0+y1)//2+1
        for x in range(x0,x1+1): d=abs(x-(x0+x1)/2)/((x1-x0)/2); I[m+1-int(d>.55),x]=K
        I[m+3,x0+1:x1]=(p*[.70,.72,.80,1]).astype(np.uint8)
    for n,(x0,y0,x1,y1) in enumerate(b.get('lente') or []):
        if n==0: # lente rachada
            for k in range(y1-y0+1): I[y0+k,x0+2+(k*3//4+(k%3==1))%(x1-x0-1)]=cor('ffffff'); 
            I[(y0+y1)//2,x0+3:x1]=cor('ffffff')
        else: # lente que caiu: olho cansado atras
            p=np.array(cor(b['pele'])); I[y0+1:y1,x0+1:x1]=p; I[(y0+y1)//2+1,x0+1:x1]=K; I[(y0+y1)//2,x0+1]=K
    if b.get('tela'):
        x0,y0,x1,y1=b['tela']; I[y0:y1+1,x0:x1+1]=cor('120c18')
        for y in range(y0,y1,3): I[y,x0:x1+1]=cor('241626')
        for cx in (x0+8,x1-8):
            for k in range(-4,5): I[y0+9+k,cx+k]=I[y0+9+k,cx-k]=cor('ff6a4a'); I[y0+9+k,cx+k+1]=cor('a82a2a')
        for x in range(x0+7,x1-6): I[y1-5+[0,0,1,1,0,-1,-1][x%7],x]=cor('ff6a4a')
        for a,b_ in (((x0+3,y0),(x0+13,y0+12)),((x0+13,y0+12),(x0+8,y1)),((x0+13,y0+12),(x1,y0+18))): cv2.line(I,a,b_,cor('d8e2f0'),1)
def rasga(I,b,sd):
    g=np.random.default_rng(sd); P=cor(b['pano']); pele=cor(b['pele'])
    for (x,y) in b['rasga']: # talhos: forro escuro, um pouco de pele e fiapos claros
        n=g.integers(5,9); L=g.integers(3,6)
        for k in range(n):
            w=int(L*(1-abs(k-n/2)/(n/2))+1); 
            for z in range(-w,w+1):
                yy,xx=y+k-n//2,x+z+k//2
                if 0<=yy<I.shape[0] and 0<=xx<I.shape[1] and I[yy,xx,3]: I[yy,xx]=K if abs(z)==w else (pele if abs(z)<w-1 and 1<k<n-1 and w>2 else P)
        for z in range(3):
            yy,xx=y+int(g.integers(-4,5)),x+int(g.integers(-6,7))
            if 0<=yy<I.shape[0] and 0<=xx<I.shape[1] and I[yy,xx,3]: I[yy,xx]=cor('e8dcc8')
    a=I[...,3]>0
    for z in range(9): # fuligem
        ys,xs=np.nonzero(a); k=g.integers(len(ys)); yy,xx=np.mgrid[0:I.shape[0],0:I.shape[1]]; m=a&(((xx-xs[k])/g.uniform(2,4.5))**2+((yy-ys[k])/g.uniform(1.2,2.6))**2<1)&((xx+yy)%2==0); I[m,:3]=(I[m,:3]*.62).astype(np.uint8)
def bainha(I,y0,sd):
    """barra da roupa em farrapos"""
    g=np.random.default_rng(sd); a=I[...,3]>0; h=I.shape[0]; x=0
    while x<I.shape[1]:
        w=int(g.integers(3,7)); d=int(g.integers(0,7))
        for xx in range(x,min(x+w,I.shape[1])):
            ys=np.nonzero(a[:,xx])[0]
            if len(ys) and ys.max()>y0: k=max(0,d-abs(xx-x-w//2)*2); I[ys.max()-k+1:ys.max()+1,xx]=0
        x+=w
    return I
def monta(n):
    m=json.load(open(J+'arte/sprites.json')); C=cv2.imread(J+'arte/chefes.png',-1); b=B[n]; o=[]
    q0=m[n+'_fala']['q']; F=[C[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])][::2,::2].copy() for q in q0]; I=F[0]; I[I[...,3]<=100]=0; I[I[...,3]>0,3]=255; h,w=I.shape[:2]; ax=q0[0][4]/2; I0=I.copy()
    solta=None
    if b.get('solta'): x0,y0,x1,y1=b['solta']; solta=limpa(I[y0:y1+1,x0:x1+1].copy(),20); 
    if n=='climatico': I[:58,0:17]=0; I[70:,0:16]=0; I[58:70,0:9]=0
    if n=='teorico': I[22:44,0:20]=0
    olhos_fechados(I,b); rasga(I,b,len(n)*7+3)
    c=b['c']; alto=I.copy(); alto[c+6:]=0; baixo=I.copy(); baixo[:c+1]=0; W_,H_=w+60,h+30; X,Y=30,20; BA=np.zeros((H_,W_,4),np.uint8); chao=Y+h
    if b['perna']=='saia': # manto que assenta no chao
        y0,y1=b['corta']; s=np.concatenate([baixo[c+1:y0],baixo[y1:b['pes_y']+1]]); sh=s.shape[0]; E=np.zeros((sh,W_,4),np.uint8)
        for y in range(sh): # abre para baixo
            e=1+.20*(y/sh)**1.3; xs=np.arange(W_); sx=((xs-X-ax)/e+ax).round().astype(int); k=(sx>=0)&(sx<w); E[y,k]=s[y,sx[k]]
        E=bainha(E,sh-9,len(n)); BA[chao-sh:chao]=E; desce=(h-c-1)-sh
    else:
        rec=9 if b['perna']=='calca' else 13; pesH=0
        for z,((x0,x1),(px0,py0,px1,py1)) in enumerate(zip(b['coxa'],b['pes'])):
            pe=np.zeros((h,w,4),np.uint8); pe[py0:py1+1,px0:px1+1]=baixo[py0:py1+1,px0:px1+1]; ph=py1-py0+1; pw=px1-px0+1
            R=np.rot90(pe[py0:py1+1,px0:px1+1],-1).copy(); R=R[-min(R.shape[0],11):]; 
            cx_=int((x0+x1)/2); poe(BA,R,X+cx_-R.shape[1]-6-(3 if z==0 else 0),chao-R.shape[0]) # sola para tras
            ca=np.zeros_like(I); ca[c+1:c+1+rec+3,x0-3:x1+4]=baixo[c+1:c+1+rec+3,x0-3:x1+4]; t=ca[c+1:c+1+rec+3]; ys=t.shape[0]
            t2=t.copy(); 
            for y in range(ys-3,ys): t2[y,:x0-3+(y-ys+4)*2]=0; t2[y,x1+4-(y-ys+4)*2:]=0
            poe(BA,t2,X+(2 if z else -1),chao-ys)
        desce=(h-c-1)-rec-3
    borda(BA)
    x0,y0,x1,y1=b['cab']; cab=np.zeros_like(alto); cab[y0:y1+1,x0:x1+1]=alto[y0:y1+1,x0:x1+1]
    if n in('trollzito',): 
        cx0,cy0,cx1,cy1=b['coroa']; coroa=cab[cy0:cy1+1,cx0:cx1+1].copy(); cab[cy0:cy1+1,:]=0; coroa=limpa(coroa)
    tr=alto.copy(); px,py=b['pesc']; tr[:py-8]=0
    if n!='botnet': pass
    for f in range(8):
        r=[0,0,1,2,2,2,1,0][f]; T=BA.copy(); top=np.zeros((H_,W_,4),np.uint8); gt=-5 if b['perna']!='robo' else -4
        t3=gira(tr,gt,ax,c,W_,H_,X,Y+desce); poe(top,t3,0,r//2); poe(T,top)
        rad=math.radians(-gt); vx=(px-ax)*math.cos(rad)+(c-py)*math.sin(rad); vy=(py-c)*math.cos(rad)+(px-ax)*math.sin(rad); nx,ny=X+ax+vx,Y+desce+c+vy
        gc=-13-[0,0,1,2,2,1,1,0][f]; hd=gira(cab,gc,px,py,W_,H_,int(round(nx-px))+1,int(round(ny-py))+4+r); poe(T,hd)
        if n=='trollzito': co=gira(coroa,18,coroa.shape[1]/2,coroa.shape[0]/2,coroa.shape[1]+6,coroa.shape[0]+10,2,5); ys=np.nonzero(co[...,3])[0].max(); poe(T,co,X+w-14,chao-ys-1)
        if solta is not None:
            if n=='climatico': s=np.rot90(solta,-1).copy(); s=limpa(s,20); ys=np.nonzero(s[...,3])[0].max(); poe(T,s,X-22,chao-ys-1)
            else: ys=np.nonzero(solta[...,3])[0].max(); poe(T,solta,X-24,chao-ys-1)
        # suor / faisca
        if n!='botnet':
            y=int(ny-28+f*3.4); x=int(nx+24)
            if f<6: T[y:y+3,x:x+2]=cor('9adcff'); T[y-1,x]=cor('e8f8ff'); T[y+3,x:x+2]=cor('3a78b8')
        elif f%3!=2:
            g=np.random.default_rng(f); x,y=X+int(ax)+int(g.integers(-26,26)),int(ny+g.integers(4,26))
            for k in range(6): a=g.uniform(0,6.28); cv2.line(T,(x,y),(int(x+math.cos(a)*6),int(y+math.sin(a)*6)),cor('ffe04a' if k%2 else 'ffffff'),1)
        # curativo na testa
        o.append((limpa(T,3),X+ax,chao))
    return o,m[n+'_fala']['k']*2
if __name__=='__main__':
    R=[]
    for n in B:
        o,k=monta(n); r=[]
        for i in (0,4):
            I=o[i][0]; b=np.full((*I.shape[:2],3),120,np.uint8); a=I[...,3]>0; b[a]=I[a][:,:3]; b=b[-125:]; r.append(cv2.copyMakeBorder(b,125-b.shape[0],0,0,170-b.shape[1],cv2.BORDER_CONSTANT,value=(120,120,120)))
        R.append(np.hstack(r))
    cv2.imwrite('/tmp/ca.png',cv2.resize(np.vstack([np.hstack(R[i:i+2]) for i in range(0,8,2)]),None,fx=2.7,fy=2.7,interpolation=cv2.INTER_NEAREST))

"""Terrenos, objetos e cenários dos 9 mundos, em pixels originais da prancha 'Pacote completo de assets'."""
import cv2,numpy as np
from p5 import P
FAIXA=dict(colinas=[(738,809,145,174),(816,869,145,174),(877,936,146,174)],deserto=[(738,806,212,240),(814,869,212,240),(878,941,214,240)],gelo=[(739,805,277,302),(814,887,277,302)],sombra=[(738,804,338,367),(812,869,338,367),(877,937,339,367)],lava=[(738,806,402,426),(814,867,402,426),(876,918,400,426)],ceu=[(738,810,464,488),(817,889,466,488)],cristal=[(739,804,526,547),(811,857,526,547),(864,910,526,547)],metal=[(740,804,580,599),(892,923,581,599)],final=[(740,779,636,656),(784,836,638,656)])
OBJ=dict(colinas=dict(flor1=(942,974,140,176),flor2=(976,1003,140,176),arvore1=(995,1049,117,176),arvore2=(1046,1094,126,176),cerca=(1096,1155,136,176)),
 deserto=dict(palmeira=(939,984,187,242),cacto=(978,1013,203,242),templo=(1014,1057,194,242),iglu=(1061,1104,209,242),coluna=(1101,1139,189,242),pilar=(1147,1190,192,242),bandeira=(1201,1234,190,242)),
 gelo=dict(arvore=(967,1008,253,304),pedras=(1088,1140,265,303),cogumelo=(1138,1196,253,304),pinheiro=(1194,1238,254,304)),
 sombra=dict(pinheiro=(941,1000,313,369),cipo=(1001,1087,316,369),arvore=(1089,1186,313,369),arco=(1186,1236,318,369),cog=(1090,1130,349,369)),
 lava=dict(fogo=(923,967,392,428),coluna=(962,1004,380,428),dolmen=(1011,1056,391,428),corrente=(1051,1088,380,428),banco=(1089,1141,396,428),rocha=(1205,1239,385,428)),
 ceu=dict(ilha1=(960,1003,446,476),ilha2=(1007,1061,445,491),arco=(1096,1207,443,492)),
 cristal=dict(c1=(916,956,510,549),c2=(959,1026,503,549),c3=(1027,1043,510,549),c4=(1042,1104,499,549),col=(1109,1135,503,549),torre=(1197,1239,503,549)),
 metal=dict(forno=(929,982,561,602),bigorna=(988,1014,564,602),eng=(1018,1064,560,602),eng2=(1080,1123,560,602),mesa=(1124,1190,567,602),cano=(1187,1230,559,602)),
 final=dict(casa1=(888,940,612,658),obelisco=(955,981,611,658),casa2=(980,1029,612,658),torre=(1029,1068,611,658),portal=(1066,1113,610,658),casa3=(1151,1196,609,658)))
CENA=dict(colinas=(119,183),deserto=(189,248),gelo=(254,314),sombra=(320,379),lava=(386,443),ceu=(450,509),cristal=(515,573),metal=(577,655))
def obj(x0,x1,y0,y1,final=False):
    y0+=2; f=P[y0:y1,x0:x1]; h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(int); H,W=f.shape[:2]
    # cor do painel em volta da peça, linha a linha
    if final: b=(h[...,2]<125)&(h[...,0]>136)&(h[...,0]<172)&(h[...,1]>85)
    else:
        B,G,R=[f[...,i].astype(int) for i in (0,1,2)]; b=(B>G+12)&(G>=R-6)&(B<112)&(B>32)&(R<52)|(h[...,0]>104)&(h[...,0]<134)&(h[...,2]<92)&(h[...,2]>30)&(h[...,1]>95)
    n,l,s,_=cv2.connectedComponentsWithStats(b.astype(np.uint8),connectivity=4); g=np.isin(l,[i for i in range(1,n) if s[i,4]>=5 and (s[i,0]==0 or s[i,1]==0 or s[i,0]+s[i,2]==W or s[i,1]+s[i,3]==H) or s[i,4]>=26])
    # come a franja azul-escura que encosta no fundo
    for _ in range(2): g|=(cv2.dilate(g.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&((h[...,2]<100)&(h[...,0]>98)&(h[...,0]<140)&(h[...,1]>70) if not final else (h[...,2]<135)&(h[...,0]>136)&(h[...,0]<172))
    m=(~g).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((3,3))),connectivity=4); l=l*m; M=max(s[1:,4]); ok=[i for i in range(1,n) if s[i,4]==M or (s[i,4]>16 and s[i,0]>0 and s[i,0]+s[i,2]<W and s[i,1]>0 and s[i,3]>3 and s[i,2]>3)]; m=np.isin(l,ok); y,x=np.where(m); return np.dstack([f,(m*255).astype(np.uint8)])[y.min():y.max()+1,x.min():x.max()+1]
def copa(f):
    # a copa encosta na moldura da prancha: arredonda e fecha o contorno
    f=f.copy(); W=np.where(f[0,:,3]>0)[0]; a,b=W.min(),W.max()
    for y,k in enumerate((11,7,4,3,2,1)): f[y,:a+k,3]=0; f[y,b-k+1:,3]=0
    m=f[...,3]>0; bd=m&~(cv2.erode(np.pad(m,1).astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))[1:-1,1:-1]>0); bd[8:]=False; f[bd]=(16,40,14,255); return f
P5={f'{w}_{k}':[obj(*r,w=='final')] for w,d in OBJ.items() for k,r in d.items()}
P5['colinas_arvore1']=[copa(P5['colinas_arvore1'][0])]
def caule(f):
    f=f.copy(); m=f[...,3]>0; vz=[y for y in range(8,f.shape[0]-4) if m[y].sum()<4]; x=int(np.where(m[:12])[1].mean())
    for y in range(min(vz)-2 if vz else 18,f.shape[0]-3):
        if y>=(min(vz) if vz else 18): f[y,x-1:x+3]=[(14,40,12,255),(60,190,70,255),(40,140,48,255),(14,40,12,255)]
    return f
P5['colinas_flor2']=[caule(P5['colinas_flor2'][0])]
def terra():
    from cenario import quilt
    F={};S={}
    for n,L in FAIXA.items():
        t=[P[y0:y1,x0:x1] for x0,x1,y0,y1 in L]; topo={'colinas':12,'sombra':12,'deserto':9,'gelo':11,'lava':9,'ceu':8,'cristal':4,'metal':3,'final':11}[n]
        am=[q[topo:-1] for q in t]; p,o=(12,4) if max(q.shape[0] for q in am)>=12 else (8,2); F[n]=quilt([q for q in am if q.shape[0]>=p],N=96,P=p,O=o)
        q=t[0] if t[0].shape[1]>=64 else np.hstack([t[0],t[0][:, ::-1]]); q=q[:, :64].copy(); h=topo+3; a=np.zeros((h,64),np.uint8)
        for x in range(64): a[:topo+(x*5%7)//2-1,x]=255
        hh=cv2.cvtColor(q[:h],cv2.COLOR_BGR2HSV).astype(int); pn=(hh[...,2]<(175 if n=='ceu' else 95))&(hh[...,0]>100)&(hh[...,0]<172)&(hh[...,1]>80) if n in('ceu','final','gelo') else np.zeros((h,64),bool); a[pn]=0
        S[n]=np.dstack([q[:h],a])
    from cenario import tint
    F['floresta'],S['floresta']=F['colinas'],S['colinas']; F['pedra']=tint(F['metal'],(.8,.8,.85)); S['pedra']=S['metal']
    return F,S
def cena(n):
    if n=='final': y0,y1,x0,x1=784,850,1349,1521
    else: y0,y1=CENA[{'floresta':'colinas','pedra':'metal'}.get(n,n)]; x0,x1=1264,1527
    c=P[y0+3:y1-2,x0:x1].copy()
    if n in('colinas','floresta'): # placas "?" saem: entra paisagem vizinha da própria cena
        f=c.astype(np.float32); s=np.zeros(c.shape[:2],np.float32); s[28:58,141:161]=1; s=cv2.GaussianBlur(cv2.dilate(s,np.ones((5,5))),(0,0),1.6)[...,None]; o=f.copy(); o[25:61,136:166]=f[25:61,106:136][:,::-1]; c=np.clip(f*(1-s)+o*s,0,255).astype(np.uint8)[:,109:]
    return c
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
CEU=dict(colinas=((58,150,240),(176,228,255)),floresta=((40,140,170),(190,236,190)),deserto=((60,150,226),(190,230,250)),gelo=((52,120,214),(200,234,255)),sombra=((24,14,62),(92,50,140)),lava=((44,10,20),(196,60,24)),ceu=((54,140,236),(196,232,255)),cristal=((20,10,56),(74,34,130)),pedra=((14,18,32),(48,56,76)),metal=((14,18,38),(52,58,86)),final=((70,14,84),(226,84,160)))
KF=3; LF,AF=263*KF*2,360
def amplia(f,k,cores=56):
    """amplia a paisagem e volta para poucas cores: continua pixel art, na mesma grade do resto"""
    g=cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).reshape(-1,3).astype(np.float32); a=cv2.resize(f,None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC).reshape(-1,3).astype(np.float32); cv2.setRNGSeed(5); _,_,c=cv2.kmeans(a,cores,None,(3,25,.5),2,cv2.KMEANS_PP_CENTERS); d=np.stack([((g-q)**2).sum(1) for q in c],1).argmin(1); return c[d].reshape(f.shape[0]*k,f.shape[1]*k,3).astype(np.uint8)
def ceu_(n,LF,b,y):
    a=np.array(CEU[n][0][::-1],float); t=np.minimum(1,np.arange(AF)/(y+30.))[:,None]*13+np.tile(BAY,(AF//4+1,LF//4+1))[:AF,:LF]*.9; t=np.floor(t)/13; t=np.minimum(t,1)[...,None]; return (a*(1-t)+b*t).astype(np.uint8)
def cola_(v,f,x,y):
    h,w=f.shape[:2]; 
    for q in (x,x-v.shape[1]):
        a,b=max(0,q),min(v.shape[1],q+w)
        if b>a: g=f[:,a-q:b-q]; yy=max(0,-y); g=g[yy:]; y0=y+yy; g=g[:v.shape[0]-y0]; m=g[...,3]>127; v[y0:y0+g.shape[0],a:b][m]=g[m][:,:v.shape[2]]
def longe(n):
    c=cena(n)
    if n=='floresta': c=np.clip(c*np.array([.74,.94,.72]),0,255).astype(np.uint8)
    if n=='pedra': c=(cv2.cvtColor(cv2.cvtColor(c,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)*np.array([.95,.8,.7])).astype(np.uint8)
    b0=None; q=amplia(c,KF); q=np.hstack([q,q[:,::-1]]); h,LF=q.shape[:2]; LF=LF//4*4; q=q[:,:LF]; y=AF-h-64; r=54; t=c[2:14].reshape(-1,3); lum=t.sum(1); b=np.median(t[(lum>np.percentile(lum,55))] if n in('colinas','floresta','deserto','gelo','ceu') else t,0); b0=b; v=ceu_(n,LF,b,y)
    al=np.linspace(0,1,r)[:,None]>np.tile(BAY,(r//4+1,LF//4+1))[:r,:LF]; m=np.ones((h,LF),bool); m[:r]=al; v[y:y+h][m]=q[m]; b=q[-6:].reshape(-1,3).mean(0); g=np.linspace(1,.55,AF-y-h)[:,None,None]; v[y+h:]=(b*g).astype(np.uint8)
    if n in('colinas','floresta','deserto','gelo','ceu'):
        from nuvens import N
        rr=np.random.default_rng(len(n)); 
        K=max(3,LF//235)
        ne=b0*.5+np.array([255,240,215])*.5; v[:]=(v*.74+ne*.26).astype(np.uint8)
        for i in range(K): f=N[i%len(N)]; f=f if f.shape[2]==4 else None; f=f[:, ::-1] if i%2 else f; cola_(v,f,int(i*LF/K+rr.integers(0,60)),int(18+rr.integers(0,74)))
    else: v[:]=(v*.72).astype(np.uint8)
    return v
PERTO=dict(colinas=['arvore1','cerca','arvore2','flor1','arvore1','arvore2'],floresta=['arvore1','arvore2','arvore1','arvore1','arvore2'],deserto=['palmeira','templo','cacto','pilar','palmeira','iglu'],gelo=['pinheiro','arvore','pinheiro','cogumelo','pedras','pinheiro'],sombra=['pinheiro','cipo','arvore','pinheiro','arco'],lava=['coluna','rocha','dolmen','corrente','rocha'],ceu=[],cristal=['c2','col','c4','c1','torre'],pedra=['dolmen','rocha','coluna'],metal=['eng','forno','mesa','eng2','cano'],final=['casa1','torre','portal','casa2','obelisco'])
def perto(n,F,S):
    v=np.zeros((160,LF,4),np.uint8); w={'floresta':'colinas','pedra':'lava'}.get(n,n); L=PERTO[n]
    if not L: return v
    rr=np.random.default_rng(3); x=10; i=0; base=126
    while x<LF-70:
        f=P5[f'{w}_{L[i%len(L)]}'][0]; f=f[:, ::-1] if rr.random()<.4 else f
        if f.shape[0]>34 and f.shape[0]<62 and n in('colinas','floresta','sombra','gelo','deserto'): f=np.dstack([amplia(f[...,:3],2,40),np.repeat(np.repeat(f[...,3],2,0),2,1)])
        cola_(v,f,x,base-f.shape[0]+2); x+=f.shape[1]+int(rr.integers(14,70)); i+=1
    s=np.tile(S[n],(1,LF//64+1,1))[:,:LF]; g=np.tile(F[n],(1,LF//96+1,1))[:34,:LF]; v[base:,:,:3]=g; v[base:,:,3]=255; m=s[...,3]>127; v[base:base+s.shape[0]][m]=s[m]
    alvo=np.array(CEU[n][1][::-1]); v[...,:3]=(v[...,:3]*.62+alvo*.38*(.9 if n in('colinas','floresta','deserto','gelo') else .5)).clip(0,255); return v
def desfoca(z,s):
    """foco de câmera: borra mantendo a emenda das laterais"""
    p=int(s*4); w=z.shape[1]; f=np.hstack([z[:,-p:],z,z[:,:p]]).astype(np.float32)
    if z.shape[2]==4: al=f[...,3:]/255; f=np.dstack([f[...,:3]*al,f[...,3]])
    f=cv2.GaussianBlur(f,(0,0),s)[:,p:p+w]
    if z.shape[2]==4: f=np.dstack([f[...,:3]/np.maximum(f[...,3:]/255,.004),f[...,3]])
    return f.clip(0,255).astype(np.uint8)
FR=dict(colinas=['arvore2','flor1','cerca','flor2'],floresta=['arvore2','arvore1','flor1'],deserto=['cacto','iglu','palmeira','pilar'],gelo=['pinheiro','pedras','pinheiro'],sombra=['pinheiro','cog','arco'],lava=['rocha','dolmen','coluna'],ceu=[],cristal=['c1','c4','c2'],pedra=['rocha','dolmen'],metal=['eng','mesa','cano','eng2'],final=['obelisco','casa1','torre'])
def frente(n):
    """primeiro plano: silhuetas grandes, escuras e fora de foco, só no pé da tela"""
    v=np.zeros((110,LF,4),np.uint8); w={'floresta':'colinas','pedra':'lava'}.get(n,n); L=FR[n]; rr=np.random.default_rng(8); x=60; i=0
    if n=='ceu':
        from nuvens import N
        while x<LF-150: f=N[i%len(N)]; cola_(v,np.repeat(np.repeat(f,2,0),2,1),x,52); x+=int(rr.integers(420,640)); i+=1
        return desfoca(v,5)
    while x<LF-160:
        f=P5[f'{w}_{L[i%len(L)]}'][0]; k=3 if f.shape[0]>30 else 4; g=np.dstack([amplia(f[...,:3],k,24),np.repeat(np.repeat(f[...,3],k,0),k,1)]); cola_(v,g,x,110-min(100,int(g.shape[0]*.62))); x+=g.shape[1]+int(rr.integers(260,430)); i+=1
    c=np.array(CEU[n][0][::-1],float); v[...,:3]=(v[...,:3]*.26+c*.07).clip(0,255); return desfoca(v,3.2)
if __name__=='__main__':
    v=np.full((200,1500,3),(200,150,90),np.uint8); x=6;y=80
    for k,(f,) in P5.items():
        h,w=f.shape[:2]
        if x+w>1490: x=6;y+=76
        al=f[...,3:]/255; v[y-h:y,x:x+w]=v[y-h:y,x:x+w]*(1-al)+f[...,:3]*al; x+=w+8
    cv2.imwrite('w7.png',np.repeat(np.repeat(v[:170],2,0),2,1)[:,:]); F,S=terra(); L=[]
    for n in CEU: a=longe(n); p=perto(n,F,S); p=p[:,:a.shape[1]]; q=a[AF-160:]; q=q[:,:p.shape[1]]; m=p[...,3]>0; q[m]=p[m][:,:3]; L.append(a[:, :780])
    L.append(L[0]*0); cv2.imwrite('w8.png',np.vstack([np.hstack(L[i:i+3]) for i in range(0,12,3)]))

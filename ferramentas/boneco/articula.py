"""motor de boneco articulado: peças recortadas do próprio desenho, juntas, pé plantado e partes flexíveis.
Serve para qualquer personagem: só muda o cadastro (peças, juntas e medidas)."""
import numpy as np,cv2,math
from PIL import Image,ImageDraw
Z=2; rad=math.radians; W_=2*math.pi
def ss(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t
class Folha:
    """uma folha de desenho com fundo liso"""
    def __init__(s,f,fundo='azul'):
        s.a=np.array(Image.open(f).convert('RGB')).astype(int); R,G,B=s.a[...,0],s.a[...,1],s.a[...,2]
        bg={'azul':(B>140)&(B-np.maximum(R,G)>85),'mg':(R>150)&(B>150)&(np.minimum(R,B)-G>95),'verde':(G>140)&(G-np.maximum(R,B)>85)}[fundo]
        _,l=cv2.connectedComponents(bg.astype(np.uint8)); ar=np.bincount(l.ravel()); g=ar[l]>220; s.al=~(bg&g); s.al=cv2.erode(s.al.astype(np.uint8),np.ones((2,2),np.uint8))>0; s.fundo=fundo
    def peca(s,poly,limpa=True,azul=None,tira=None,apaga=None,todas=False,so=None):
        """azul: caixa onde o azul é do desenho (fora dela é fundo); tira: 'verde'/'vermelho' apaga sobra de outra peça"""
        m=Image.new('L',(s.a.shape[1],s.a.shape[0]),0); ImageDraw.Draw(m).polygon([tuple(p) for p in poly],fill=255); m=(np.array(m)>0)&s.al
        xs=[p[0] for p in poly]; ys=[p[1] for p in poly]; x0,y0,x1,y1=max(0,min(xs)-3),max(0,min(ys)-3),max(xs)+3,max(ys)+3; c=s.a[y0:y1,x0:x1].copy(); mm=m[y0:y1,x0:x1]
        if limpa and s.fundo=='azul':
            be=mm&~(cv2.erode((s.al[y0:y1,x0:x1]).astype(np.uint8),np.ones((5,5),np.uint8))>0); fr=be&(c[...,2]-np.maximum(c[...,0],c[...,1])>10); c[fr]=(14,12,18)
        if s.fundo!='azul': # borda contaminada pela cor do fundo vira traço
            q={'mg':np.minimum(c[...,0],c[...,2])-c[...,1]>70,'verde':c[...,1]-np.maximum(c[...,0],c[...,2])>40}[s.fundo]; be=mm&~(cv2.erode(s.al[y0:y1,x0:x1].astype(np.uint8),np.ones((5,5),np.uint8))>0); c[be&q]=(14,12,18); mm=mm&~{'mg':(np.minimum(c[...,0],c[...,2])-c[...,1]>120)&(c[...,0]>150)&(c[...,2]>150),'verde':c[...,1]-np.maximum(c[...,0],c[...,2])>60}[s.fundo]
        else:
            bl=(c[...,2]-np.maximum(c[...,0],c[...,1])>40)
            if azul: yy,xx=np.mgrid[y0:y1,x0:x1]; bl&=~((xx>=azul[0])&(xx<=azul[2])&(yy>=azul[1])&(yy<=azul[3]))
            mm=mm&~bl
        if tira: k={'verde':c[...,1]-c[...,0]>14,'vermelho':c[...,0]-c[...,1]>40}[tira]; mm=mm&~(cv2.dilate(k.astype(np.uint8),np.ones((3,3),np.uint8))>0)
        if so: mm=mm&so(c[...,0],c[...,1],c[...,2])
        mm=cv2.morphologyEx(mm.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0 # tira fiapo
        n,l,st,_=cv2.connectedComponentsWithStats(mm.astype(np.uint8),connectivity=4)
        for q,cor,*liso in (apaga or []): # cobre com o tecido o braço que estava pintado por cima do corpo
            w=Image.new('L',(x1-x0,y1-y0),0); ImageDraw.Draw(w).polygon([(a-x0,b-y0) for a,b in q],fill=255); w=cv2.GaussianBlur(np.array(w).astype(np.float32)/255,(0,0),.8)[...,None]; yy,xx=np.mgrid[:y1-y0,:x1-x0]; u=(xx-xx[w[...,0]>.5].min())/max(1,np.ptp(xx[w[...,0]>.5])); som=(.78+.34*np.sin(np.pi*(.15+.8*u)))[...,None]*np.array(cor)[None,None]; d=np.abs((u+.06*np.sin(yy*.09))-.62); som=np.where((d<.045)[...,None],som*.62,som) if not liso else np.ones_like(som)*np.array(cor); c=(c*(1-w)+som*w).astype(int); c=np.clip(c,0,255)
        if todas:
            for i in range(1,n):
                if st[i,4]<60: mm[l==i]=False
        elif n>2: mm=(l==1+int(st[1:,4].argmax()))
        return np.dstack([c,mm*255]).astype(np.uint8),(x0,y0)
class Boneco:
    def __init__(s,W,H,GX,GY): s.W,s.H,s.GX,s.GY=W,H,GX,GY; s.P={}; s.J={}; s._ig={}
    def poe(s,nome,folha,poly,a,b=None,espelha=False,**k):
        im,o=folha.peca(poly,**k)
        if espelha: im=im[:,::-1].copy(); f=lambda p:(2*o[0]+im.shape[1]-1-p[0],p[1]); a=f(a); b=f(b) if b else None
        s.P[nome]=(im,o); s.J[nome]=(a,b)
    def tela(s): return np.zeros((s.H*Z,s.W*Z,4),np.float32)
    def _cola(s,M,im,T,tom):
        i=im.astype(np.float32); i[...,:3]*=tom; i[...,:3]*=i[...,3:]/255; w=cv2.warpAffine(i,T,(s.W*Z,s.H*Z),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR); k=w[...,3:]/255; M[:]=w+M*(1-k)
    def gira(s,M,n,pos,ang,tom=1.0,ex=1.0,ey=1.0,im=None):
        """peça n com a junta em pos, girada ang (radianos, horário na tela)"""
        I,o=s.P[n]; I=I if im is None else im; p=s.J[n][0]; c,q=math.cos(ang),math.sin(ang); px,py=p[0]-o[0],p[1]-o[1]
        s._cola(M,I,np.float32([[c*ex*Z,-q*ey*Z,(pos[0]-c*ex*px+q*ey*py)*Z],[q*ex*Z,c*ey*Z,(pos[1]-q*ex*px-c*ey*py)*Z]]),tom)
    def grupo(s,M,desenha,traco=3.0,cor=(14,12,18)):
        """desenha um membro inteiro à parte e contorna a silhueta dele só onde falta traço: as juntas de dentro ficam lisas"""
        T=s.tela(); r=desenha(T); s.traco(T,traco,cor); k=T[...,3:]/255; M[:]=T+M*(1-k); return r
    def traco(s,T,traco=3.0,cor=(14,12,18)):
        al=T[...,3]>127; cl=al&(T[...,:3].max(2)>62); q=int(round(traco*Z)); e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*q+1,2*q+1)); o=(cv2.dilate(cl.astype(np.uint8),e)>0).astype(np.float32); o=cv2.GaussianBlur(o,(0,0),.7)*255; k=T[...,3:]/255; U=np.dstack([np.full(o.shape,c,np.float32)*o/255 for c in cor]+[o]); T[:]=T+U*(1-k)
    def tapa(s,M,area=260,cor=(26,20,26)):
        """fecha buraquinho cercado pelo corpo; vão grande (entre braço e barriga) continua aberto"""
        v=(M[...,3]<200).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(v,connectivity=4); b=np.zeros(v.shape,bool)
        for i in range(1,n):
            if st[i,4]<area*Z*Z: b|=l==i
        b=cv2.dilate(b.astype(np.uint8),np.ones((3,3),np.uint8))>0; k=(1-M[...,3:]/255)*b[...,None]; M[:]=M+np.dstack([np.full(v.shape,c,np.float32) for c in cor+(255,)])*k
    def iguais(s,a,b):
        """0 a 1: quanto dois desenhos são o mesmo (testa também espelhado)"""
        if a==b: return 1.0
        k=tuple(sorted((a,b)))
        if k not in s._ig:
            def n(x): I=s.P[x][0].astype(np.float32); I=cv2.resize(I[...,:3]*(I[...,3:]/255),(48,48),interpolation=cv2.INTER_AREA).mean(2); I-=I.mean(); return I/(np.linalg.norm(I)+1e-6)
            A,C=n(a),n(b); s._ig[k]=float(max((A*C).sum(),(A*C[:,::-1]).sum()))
        return s._ig[k]
    def confere_bracos(s,perto,longe,pp,pl,onde=''):
        """regra de raiz: braço de trás nunca é cópia do da frente, nem no desenho nem na pose. perto/longe: nomes das peças; pp/pl: ângulos"""
        for a,b in zip(perto,longe):
            if s.iguais(a,b)>.93: raise ValueError(f'{onde}: braço de trás usa o mesmo desenho do da frente ({a} e {b})')
        if sum(abs(x-y) for x,y in zip(pp,pl))<8: raise ValueError(f'{onde}: os dois braços estão na mesma pose {pp} {pl}')
    def osso(s,M,n,pos,fim,tom=1.0,esp=1.0):
        """peça n esticada de pos até fim: nunca sobra vão na junta"""
        p,q=s.J[n]; L=math.hypot(q[0]-p[0],q[1]-p[1]); a0=math.atan2(q[1]-p[1],q[0]-p[0]); a1=math.atan2(fim[1]-pos[1],fim[0]-pos[0]); s.gira(M,n,pos,a1-a0,tom)
    def comp(s,n): p,q=s.J[n]; return math.hypot(q[0]-p[0],q[1]-p[1])
    def onda(s,n,f,forca,eixo=1.45):
        """parte mole (capa, cabelo, saia, tentáculo): balança mais na ponta e com atraso, sem rasgar"""
        I,o=s.P[n]; p=s.J[n][0]; h,w=I.shape[:2]; mg=int(abs(forca)+10); A=np.zeros((h+2*mg,w+2*mg,4),np.uint8); A[mg:mg+h,mg:mg+w]=I; yy,xx=np.mgrid[:A.shape[0],:A.shape[1]].astype(np.float32); d=np.hypot(xx-mg-(p[0]-o[0]),yy-mg-(p[1]-o[1])); d/=max(1,d[A[...,3]>0].max()); u=d**eixo
        dx=forca*u*np.sin(2*np.pi*f-d*2.2); dy=abs(forca)*.28*u*np.cos(2*np.pi*f-d*2.2); mx,my=xx-dx,yy-dy
        for _ in range(2): mx=xx-cv2.remap(dx.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE); my=yy-cv2.remap(dy.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
        pm=A.astype(np.float32); pm[...,:3]*=pm[...,3:]/255; R=cv2.remap(pm,mx.astype(np.float32),my.astype(np.float32),1); k=np.maximum(R[...,3:],1)/255; R[...,:3]=R[...,:3]/k; return np.clip(R,0,255).astype(np.uint8),mg
    def mole(s,M,n,pos,ang,f,forca,tom=1.0,ex=1.0,ey=1.0):
        I,mg=s.onda(n,f,forca); o=s.P[n][1]; p=s.J[n][0]; c,q=math.cos(ang),math.sin(ang); px,py=p[0]-o[0]+mg,p[1]-o[1]+mg
        s._cola(M,I,np.float32([[c*ex*Z,-q*ey*Z,(pos[0]-c*ex*px+q*ey*py)*Z],[q*ex*Z,c*ey*Z,(pos[1]-q*ex*px-c*ey*py)*Z]]),tom)
    def dobra(s,M,n,pts,f=0.,forca=0.,tom=1.0,larg=1.0):
        """peça mole (saia, manto) que segue uma linha: sentar dobra o quadril e o joelho sem recortar o tecido"""
        from scipy.spatial import cKDTree
        I,o=s.P[n]; p=s.J[n][0]; h,w=I.shape[:2]; P=np.array(pts,float); q=[P[0]]
        for a,b in zip(P[:-1],P[1:]): L=max(1,int(np.hypot(*(b-a)))); q+=[a+(b-a)*t/L for t in range(1,L+1)]
        q=np.array(q); k=9; qq=np.vstack([np.repeat(q[:1],k,0),q,np.repeat(q[-1:],k,0)]); q=np.stack([np.convolve(qq[:,i],np.ones(2*k+1)/(2*k+1),'valid') for i in(0,1)],1)[:len(q)]; q[0]=P[0]
        sg=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; tg=np.gradient(q,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9
        yy,xx=np.mgrid[:s.H*Z,:s.W*Z]; xy=np.c_[xx.ravel(),yy.ravel()]/Z; _,i=cKDTree(q).query(xy); v=xy-q[i]; lat=v[:,0]*tg[i,1]-v[:,1]*tg[i,0]; lon=(v*tg[i]).sum(1); u=(sg[i]+lon)/sg[-1]
        py=p[1]-o[1]; sy=py+u*(h-4-py); sx=(p[0]-o[0])+lat/larg+forca*np.clip(u,0,1)**1.5*np.sin(W_*(f)-u*2.2); pm=I.astype(np.float32); pm[...,:3]*=pm[...,3:]/255*tom; R=cv2.remap(pm,sx.reshape(xx.shape).astype(np.float32),sy.reshape(xx.shape).astype(np.float32),1,borderValue=(0,0,0,0)); a=R[...,3:]/255; M[:]=R+M*(1-a)
    def braco(s,M,om,A,nb,n,tom=1.,chao=14,antes=None,traco=3.0,cor=(14,12,18),frente=False):
        """braço completo: A=(ângulo do ombro, dobra do cotovelo) em graus; devolve mão e direção"""
        L=s.comp(n); LB=s.comp(nb); g0=rad(A[1])
        for _ in range(40):
            b=math.pi/2-rad(A[0]); cot=(om[0]+LB*math.cos(b),om[1]+LB*math.sin(b)); g=b-g0; m=(cot[0]+L*math.cos(g),cot[1]+L*math.sin(g))
            if m[1]+chao*max(0,math.sin(g))<=s.GY+1: break
            g0+=.05
        def d(T):
            if antes: antes(T,m,g)
            if frente: s.osso(T,nb,om,cot,tom); s.osso(T,n,cot,m,tom)
            else: s.osso(T,n,cot,m,tom); s.osso(T,nb,om,cot,tom)
        s.grupo(M,d,traco,cor); return m,g
    def perna(s,M,quad,tor,pang,tom=1.0,suf='',frente=1):
        """joelho para a frente; se o pé está longe demais ele encosta até onde a perna alcança"""
        L1,L2=s.comp('coxa'+suf),s.comp('canela'+suf); dx,dy=tor[0]-quad[0],tor[1]-quad[1]; D=min(math.hypot(dx,dy),L1+L2-.4); D=max(D,abs(L1-L2)+3); b=math.atan2(dy,dx); c=math.acos(np.clip((L1*L1+D*D-L2*L2)/(2*L1*D),-1,1))*frente; j=(quad[0]+L1*math.cos(b-c),quad[1]+L1*math.sin(b-c)); t=(quad[0]+D*math.cos(b),quad[1]+D*math.sin(b))
        s.gira(M,'pe'+suf,t,pang,tom); s.osso(M,'canela'+suf,j,t,tom); s.osso(M,'coxa'+suf,quad,j,tom); return t
def passo(f,S,alt,duty,pa=.26,pc=.6):
    """pé no andar: apoio anda para trás na velocidade do chão; depois voa para a frente"""
    f%=1
    if f<duty: u=f/duty; return S*(1-2*u),0,(-pa*(1-u/.16) if u<.16 else (0 if u<.66 else pc*ss((u-.66)/.34)))
    u=(f-duty)/(1-duty); return -S+2*S*ss(u),-alt*math.sin(u*math.pi)**.9,(pc*(1-ss(u/.45)) if u<.45 else -pa*ss((u-.45)/.55))
def reduz(M,esc,nit=.5,clareia=False):
    h,w=M.shape[:2]; w,h=round(w/Z*esc),round(h/Z*esc); q=cv2.resize(M,(w,h),interpolation=cv2.INTER_AREA); k=q[...,3]/255; c=np.where(k[...,None]>.05,q[...,:3]/np.maximum(k[...,None],.05),0); b=cv2.GaussianBlur(c,(0,0),.8); c=np.clip(c+(c-b)*nit,0,255); m=(k>.5).astype(np.uint8)
    if clareia: # corpo quase preto em fase escura: sobe só o preenchimento, o traço fica
        lu=c.mean(2); g=1+1.35*np.clip((lu-13)/13,0,1)*np.clip((88-lu)/34,0,1)*np.clip(1.25-1.5*(c.max(2)-c.min(2))/np.maximum(c.max(2),1),0,1); c=np.clip(c*g[...,None]*np.array([1.04,.97,1.0]),0,255); den=cv2.erode(m,np.ones((5,5),np.uint8))>0; e=den&(c.mean(2)<40); c[e]=c[e]*.45+np.array([40,29,34])*.9
    n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8) # tira pontinho solto
    for i in range(1,n):
        if st[i,4]<14: m[l==i]=0
    return np.dstack([c,m*255]).astype(np.uint8)

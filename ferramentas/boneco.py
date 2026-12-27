"""Animações do Ricky e das formas: peças (tronco, braços, pernas) cortadas dos pixels da prancha e movidas na grade."""
import cv2,numpy as np,math
from ricky5 import R,F,NM,NF,limpa
from careca import careca
W,H,CX,CH=120,112,60,96
# por forma: perna da frente (x0,x1), linha do quadril, braço esquerdo e direito (x0,x1,y0,y1), em coordenadas da folha x2.png (chão=71, margem 2)
PAR=dict(ricky=((23,41),57,(2,18,45,62),(32,43,46,62)),cabeludo=((31,49),57,(10,26,45,62),(40,51,46,62)),capa=((35,54),57,(18,35,46,61),(48,63,43,58)),gelo=((30,46),58,(2,20,45,62),(38,51,44,62)),
 eletrico=((29,48),59,(6,24,44,63),(40,49,46,61)),blindado=((27,45),59,(2,20,45,64),(36,49,47,63)),ninja=((34,49),60,(16,32,44,61),(43,57,46,62)),submarino=((26,41),59,(2,18,44,61),(35,49,45,61)),
 mineiro=((22,41),57,(2,17,45,61),(33,44,46,62)),mini=((15,28),65,(3,14,50,63),(20,31,50,63)),gigante=((34,55),53,(2,24,32,57),(41,65,32,57)))
def tela(): return np.zeros((H,W,4),np.uint8)
def poe(t,f,x,y):
    x,y=int(round(x)),int(round(y)); h,w=f.shape[:2]; a,b,c,d=max(0,y),min(H,y+h),max(0,x),min(W,x+w)
    if b<=a or d<=c: return
    g=f[a-y:b-y,c-x:d-x]; m=g[...,3]>127; t[a:b,c:d][m]=g[m]
def corta(f): y,x=np.where(f[...,3]>0); return f[y.min():y.max()+1,x.min():x.max()+1]
def gira(f,ang,px,py):
    """gira na grade (amplia 4x por vizinho, gira, amostra o centro): devolve imagem quadrada com o pivô no centro"""
    N=2*int(math.hypot(*f.shape[:2]))+4; g=np.zeros((N,N,4),np.uint8); M=cv2.getRotationMatrix2D((px,py),-ang,1); M[0,2]+=N//2-px; M[1,2]+=N//2-py
    K=4; b=np.repeat(np.repeat(f,K,0),K,1).astype(np.float32); al=b[...,3:]/255; b=np.dstack([b[...,:3]*al,b[...,3]]); A=np.vstack([M,[0,0,1]])@np.diag([1/K,1/K,1]); q=cv2.warpAffine(b,(np.diag([2,2,1])@A)[:2],(N*2,N*2),flags=cv2.INTER_NEAREST)
    q=q.reshape(N,2,N,2,4).transpose(0,2,1,3,4).reshape(N,N,4,4); c=q[...,3].sum(2)/255; s=q[...,:3].sum(2)/np.maximum(c,1)[...,None]; # cor da amostra mais próxima da média: sem borrar
    d=((q[...,:3]-s[:,:,None])**2).sum(3)+(q[...,3]<128)*1e9; i=d.argmin(2); r=np.take_along_axis(q,i[...,None,None],2)[:,:,0]; r[...,3]=(c>=2)*255; return r.astype(np.uint8)
def inclina(f,n):
    """inclina o tronco n pixels no topo, linha por linha"""
    h,w=f.shape[:2]; o=np.zeros((h,w+2*abs(n)+2,4),np.uint8); s=abs(n)+1
    for y in range(h): d=round(n*(1-(y+1)/h)); o[y,s+d:s+d+w]=f[y]
    return o,s
def folha80(f,nm=''):
    f=careca(limpa(f),nm); c=np.zeros((80,90,4),np.uint8); h,w=f.shape[:2]; c[79-h:79,2:2+w]=f; return c
B={}
def prepara(nm,f):
    (x0,x1),q,be,bd=PAR[nm]; c=folha80(f,nm); tras=None
    if nm=='cabeludo':
        import cabeludo; f,z=cabeludo.faz(limpa(F[0][1])); h_,w_=f.shape[:2]; c=np.zeros((80,90,4),np.uint8); tras=c.copy(); c[79-h_:79,2:2+w_]=f; tras[79-h_:79,2:2+w_]=z
    o=8; q+=o; L=c[q:79,x0:x1].copy(); esc=np.array([26,18,20,255] if tras is None else [198,176,168,255],np.uint8)
    if nm=='rickanjo':
        import rickanjo; f=rickanjo.corpo(limpa(f)); h_,w_=f.shape[:2]; c=np.zeros((80,90,4),np.uint8); c[79-h_:79,2:2+w_]=f; esc=np.array([198,176,168,255],np.uint8)
    # perna: só a maior peça
    n,l,s,_=cv2.connectedComponentsWithStats((L[...,3]>0).astype(np.uint8),connectivity=4); L[l!=1+np.argmax(s[1:,4])]=0
    lum=L[...,:3].max(2); h=cv2.cvtColor(L[...,:3],cv2.COLOR_BGR2HSV); 
    if nm not in('gelo',): # sobra branca da borda no vão das pernas
        m=(h[...,1]<60)&(h[...,2]>120); m[:, L.shape[1]//3:]=False; L[m]=0
    h=cv2.cvtColor(L[...,:3].copy(),cv2.COLOR_BGR2HSV); hl=h[L[...,3]>0]
    if ((hl[:,0]>95)&(hl[:,0]<125)&(hl[:,1]>120)).mean()>.2: z=(h[...,0]<30)&(h[...,1]>50)&(L[...,3]>0); z[-7:]=False; L[z]=0
    br=[]; b=c.copy(); tx=(be[1]-2,bd[0]+3)
    for i,(a0,a1,y0,y1) in enumerate((be,bd)):
        y0+=o;y1+=o; yy,xx=np.mgrid[y0:y1,a0:a1]; el=((xx-(a0+a1-1)/2)/((a1-a0)/2+.6))**2+((yy-(y0+y1-1)/2)/((y1-y0)/2+.6))**2<=1.12
        p=c[y0:y1,a0:a1].copy(); p[~el]=0
        br.append((p,a0,y0)); z=b[y0:y1,a0:a1]; sel=el&(z[...,3]>0); dentro=(xx>=tx[0]-1)&(xx<=tx[1]) if i==0 else (xx<=tx[1]-2); z[sel&dentro]=esc; z[sel&~dentro]=0
    qd=4 if nm not in('mini',) else 2; pel=b[q:q+qd].copy(); T=b.copy(); T[q+qd:]=0; m=T[q:q+qd]; m[:, :max(be[1]-3,tx[0])]=0; m[:, x1-5:]=0
    hl=h[L[...,3]>0]; azul=((hl[:,0]>95)&(hl[:,0]<125)&(hl[:,1]>120)).mean()>.2; hm=cv2.cvtColor(m[...,:3].copy(),cv2.COLOR_BGR2HSV); 
    if azul: m[(hm[...,0]<28)&(hm[...,1]>60)&(hm[...,2]>60)&(m[...,3]>0)]=0
    n,l,s,_=cv2.connectedComponentsWithStats((T[...,3]>0).astype(np.uint8)); T[np.isin(l,[i for i in range(1,n) if s[i,4]<6])]=0
    xs=np.where((T[q-1:q+qd,:,3]>0).any(0))[0]; meio=(max(xs.min(),be[0]+6)+min(xs.max(),x1))/2
    e=L.copy(); e[...,:3]=(L[...,:3]*.66).astype(np.uint8)
    lx=np.where(L[0:3,:,3].any(0))[0]; B[nm]=dict(T=T,br=br,L=L,E=e,q=q,meio=meio,hp=(lx.min()+lx.max())/2 if len(lx) else L.shape[1]/2,alt=79-q,orig=c,tras=tras)
def cabelo(t,b,X,y,vai=0):
    """cabelo comprido atras do corpo; as pontas vao para tras conforme a corrida"""
    if b.get('tras') is None: return
    c=b['tras']; o=np.zeros((80,90+24,4),np.uint8)
    for l in range(80): k=12-int(round(vai*max(0,(l-40)/36.)**1.5)); o[l,k:k+90]=c[l]
    poe(t,o,X-12,y)
def quadro(nm,perto=(0,0),longe=(0,0),be=(0,0),bd=(0,0),lean=0,sobe=0,chao=True,aberto=3,tronco=None,atras=False):
    """perto/longe: (ângulo, subida) das pernas; be/bd: deslocamento dos braços"""
    b=B[tronco or nm]; t=tela(); X=CX-b['meio']; 
    def perna(I,p,dx):
        # p = (ângulo, subida, passo): o passo desloca o pé linha a linha e deixa a sola reta
        d=p[2] if len(p)>2 else 0; h,w=I.shape[:2]; e=abs(int(d))+2; J=np.zeros((h,w+2*e,4),np.uint8); alt=h-6
        for y in range(h): k=e+round(d*min(1,y/max(1,alt))); J[y,k:k+w]=I[y]
        g=gira(J,p[0],b['hp']+e,1) if p[0] else None
        if g is None: return J,CX+dx-b['hp']-e,CH-b['alt']-p[1]
        N=g.shape[0]//2; return g,CX+dx-N,CH-b['alt']-N+1-p[1]
    pr=[perna(b['E'],longe,aberto),perna(b['L'],perto,-aberto)]; fundo=max(y+np.where(g[...,3].any(1))[0].max()+1 for g,x,y in pr); dy=(CH-fundo if chao else 0)-sobe
    cabelo(t,b,X+round(lean*.8),CH-79+dy,abs(lean)*1.1+(perto[1] if chao else -2)*.5+math.sin(math.radians(perto[0])*2)*2)
    poe(t,pr[0][0],pr[0][1],pr[0][2]+dy); T=b['T'][:b['q']+5]; I,s=inclina(T,lean); y0=CH-79+dy
    def braco(i,d):
        p,ax,ay=b['br'][i]; k=round(lean*(1-(ay+8)/T.shape[0])); dx=d[0]
        if i==1 and dx>1: m=p.shape[1]//2; p=np.hstack([p[:,:m],np.repeat(p[:,m:m+1],int(round(dx)),1),p[:,m:]]); dx=0
        poe(t,p,X+ax+dx+k,y0+ay+d[1])
    if atras: braco(1,bd)
    poe(t,I,X-s,y0); poe(t,pr[1][0],pr[1][1],pr[1][2]+dy)
    # a barra da camisa e os braços ficam por cima da coxa
    cam=I.copy(); cam[b['q']-0:]=0; poe(t,cam,X-s,y0)
    if not atras: braco(1,bd)
    braco(0,be); return t
def real(i,nm=None):
    f=limpa(R[NM.index(i)][1]) if nm is None else limpa(F[NF.index(nm)][1])
    if i=='pula':
        v=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(int); xx=np.arange(f.shape[1])[None]; yy=np.arange(f.shape[0])[:,None]; topo=yy<12; esc=(v[...,2]<100)&((v[...,0]>95)&(v[...,0]<160)|(v[...,2]<45)|(v[...,1]<70)); f[topo&~(esc&(xx>22)&(xx<51))]=0; n,l,s,_=cv2.connectedComponentsWithStats((f[...,3]>0).astype(np.uint8),connectivity=4); f[l!=1+np.argmax(s[1:,4])]=0; f=corta(f)
    f=careca(f,nm or i)
    t=tela(); h,w=f.shape[:2]; y,x=np.where(f[...,3]>0); poe(t,f,CX-(x.mean()*.6+w/2*.4),CH-h); return t
def rodado(t,a,dx=0,dy=0,cy=30): g=gira(t,a,CX,CH-cy); N=g.shape[0]//2; o=tela(); poe(o,g,CX-N+dx,CH-cy-N+dy); return o
for n,(_,f) in zip(NF,F): prepara(n,f)
NF=list(NF)+['rickanjo']; PAR['rickanjo']=PAR['ricky']; prepara('rickanjo',F[0][1])
prepara_corre=None
def ciclo(nm,A,Lv,K,lean,br,n=8,ar=0):
    """A: passada (px); Lv: altura do pé; K: quanto a perna dobra para trás ao sair do chão"""
    r=[]; e=B[nm]['alt']/14; z=B[nm]['L']; base=np.where(z[-3:,:,3].any(0))[0].mean()-B[nm]['hp']
    def pe(p): s,c=math.sin(p),math.cos(p); return (K*max(0,math.cos(p+.95)),max(0,c)*Lv*e,s*A*e-base*.55)
    for k in range(n):
        p=2*math.pi*k/n; s=math.sin(p); r.append(quadro(nm,pe(p),pe(p+math.pi),(br*s,-abs(s)*br*.35),(-br*s,-abs(s)*br*.35),lean,ar*max(0,math.cos(2*p+2.4))*e,True,1.5))
    return r
S={}
def monta():
    for nm in NF:
        G=1.6 if nm=='gigante' else .6 if nm=='mini' else 1; g=lambda v:round(v*G)
        P=quadro(nm,aberto=5); S[nm+'_parado']=[quadro(nm,(4,0),(24,0),aberto=g(5)) if False else P0(nm,k) for k in (0,1,2,1)]
        S[nm+'_anda']=ciclo(nm,7,3,30,g(1),2 if nm!='mini' else 1); S[nm+'_corre']=ciclo(nm,11,4,46,g(5),{'mini':1,'gigante':2}.get(nm,3),ar=3)
        S[nm+'_pula']=[quadro(nm,(-22,6*G,2),(48,1,-6),(-2,-3),(2,-6),g(2),0,False),quadro(nm,(-12,4*G,2),(40,0,-6),(-2,-4),(2,-5),g(1),0,False),quadro(nm,(0,2,1),(26,1,-8),(-2,-3),(2,-3),0,0,False)]
        S[nm+'_cai']=[quadro(nm,(0,1,0),(30,2,-8),(-2,-5),(2,-5),0,0,False),quadro(nm,(0,2,1),(38,2,-7),(-3,-4),(2,-6),0,0,False)]
        S[nm+'_agacha']=[abaixa(nm,g(v)) for v in (4,8,8)]; S[nm+'_dano']=[quadro(nm,(-34,2),(-10,0),(-2,-6),(3,-6),-g(5),0,False)]
        S[nm+'_festa']=[quadro(nm,(0,0,-2),(0,0,-11),(-1,-g(9)),(1,-g(9)),0,0),quadro(nm,(-22,1),(22,1),(-1,-g(12)),(1,-g(12)),0,g(3))]
        S[nm+'_lanca']=[quadro(nm,(0,0,-1),(0,0,-13),(-3,0),(g(6),-3),g(3))]; S[nm+'_soco']=[quadro(nm,(0,0,1),(0,0,-16),(-4,0),(g(9),-2),g(6)),quadro(nm,(0,0,-1),(0,0,-13),(g(2),0),(g(4),0),g(3))]
        S[nm+'_transf']=[quadro(nm,(0,0,-1),(0,0,-12),(-1,-g(4)),(1,-g(4)),0,1),quadro(nm,(-18,0),(20,0),(-2,-g(8)),(2,-g(8)),0,3),quadro(nm,(0,0,-1),(0,0,-12),(-1,-g(5)),(1,-g(5)),0,1)]
        S[nm+'_escada']=[quadro(nm,(-6,4),(6,0),(2,-g(6)),(0,-g(2)),0,0,False,atras=True),quadro(nm,(6,0),(-6,4),(0,-g(1)),(0,-g(7)),0,0,False,atras=True)]
    # poses inteiras da prancha para o Ricky sem poder
    S['ricky_pula']=[real('pula')]*2+[S['ricky_pula'][2]]; S['ricky_agacha']=[S['ricky_agacha'][0],real('agacha'),real('agacha')]; S['ricky_dano']=[real('dano')]; S['ricky_morte']=[real('morte')]; S['ricky_soco']=[real('ataque'),S['ricky_soco'][1]]
    voa=lambda a,s,k:rodado(quadro('capa',(38+6*math.sin(k*1.57),0),(52-6*math.sin(k*1.57),0),(-2,-2+k%2),(6,-3),4,0,False),a)
    S['capa_plana']=[voa(38,0,k) for k in range(4)]; S['capa_sobe']=[voa(8,0,k) for k in range(3)]; S['capa_mergulha']=[voa(74,0,k) for k in range(2)]; S['capa_desce']=[voa(100,0,0)]
    nada=lambda a,k,A:rodado(quadro('submarino',(40+A*math.sin(k*1.57),0),(40-A*math.sin(k*1.57),0),(-3*math.cos(k*1.57),0),(5+2*math.cos(k*1.57),-3),2,0,False),a)
    S['submarino_nada']=[nada(50,k,16) for k in range(4)]; S['submarino_rapido']=[nada(64,k,28) for k in range(4)]; S['submarino_sobe']=[nada(6,k,16) for k in range(4)]
    S['ninja_corta']=[quadro('ninja',(0,0,1),(0,0,-17),(-4,-2),(8,-4),7)]
    S['mineiro_cava']=[quadro('mineiro',(0,0,-1),(0,0,-13),(4,a),(1,b),l) for a,b,l in ((-10,-12,-2),(-4,-6,1),(2,2,4),(0,0,2))]
def P0(nm,k):
    """parado: a pose original, com a respiração de 1 pixel acima da cintura"""
    b=B[nm]; t=tela(); c=b['orig']; X=CX-b['meio']; q=b['q']-2; cabelo(t,b,X,CH-79+(1 if k==2 else 0),(k%2)*.8); poe(t,c[q:],X,CH-79+q); top=c[:q]; poe(t,top,X,CH-79+(1 if k==2 else 0)); 
    return t
def abaixa(nm,n):
    """agachado: o tronco desce na frente das pernas abertas"""
    b=B[nm]; n=min(n,b['alt']-5); o=b['orig']; t=tela(); X=CX-b['meio']; q=b['q']; cabelo(t,b,X,CH-79+n); poe(t,o[q:],X,CH-79+q); T=o[:q].copy(); 
    for p,ax,ay in b['br']: h,w=p.shape[:2]; z=np.zeros_like(o); z[ay:ay+h,ax:ax+w]=p; z[:q]=0; m=z[...,3]>0; T=np.vstack([T,np.zeros((o.shape[0]-T.shape[0],o.shape[1],4),np.uint8)]) if T.shape[0]<o.shape[0] else T; T[m]=z[m]
    poe(t,T,X,CH-79+n); t[CH:]=0; return t
monta()
def ver(nms,acts,arq,k=4,cols=9):
    q=[S[n+'_'+a][i] for n in nms for a in acts for i in range(len(S.get(n+'_'+a,[])))]; v=[]
    for f in q:
        g=f[14:104,16:106]; c=np.full((90,90,3),(210,170,110),np.uint8); c[82:]=(90,150,70); c=np.where(g[...,3:]>0,g[...,:3],c); v.append(np.repeat(np.repeat(c,k,0),k,1))
    while len(v)%cols: v.append(v[0]*0)
    cv2.imwrite(arq,np.vstack([np.hstack(v[i:i+cols]) for i in range(0,len(v),cols)]))
if __name__=='__main__':
    ver(['ricky'],['anda','corre','pula','cai','agacha','dano','festa','lanca','soco','escada','morte'],'y1.png',4,8)
    ver(['capa','cabeludo','gigante','submarino'],['corre','plana','sobe','mergulha','nada','rapido','agacha'],'y2.png',3,10)

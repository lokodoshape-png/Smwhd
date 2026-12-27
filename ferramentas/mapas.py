"""Terreno do mapa de cada mundo: relevo em níveis, penhascos, rios, cachoeiras, estrada e objetos. Exporta imagem e dados (nós, trilhas, água)."""
import cv2,numpy as np,json,sys
from kitmapa import O,TX,R,red,grab
from cenario import quilt
import mundo5
from mundo5 import P5,amplia
W,D,HZ,OY,ALT=1240,330,24,34,372
NOS={1:(70,205),2:(165,165),3:(270,222),14:(275,122),4:(385,178),5:(490,228),11:(492,116),6:(600,180),7:(712,222),12:(815,128),8:(818,232),9:(930,186),13:(935,96),10:(1085,160)}
ARE=[(1,2),(2,3),(2,14),(3,4),(14,4),(4,5),(5,6),(4,11),(11,6),(6,7),(7,8),(8,9),(7,12),(12,13),(12,9),(9,10)]; SEC={(4,11),(7,12),(11,6),(12,13),(12,9)}
def tex(ps,N,P=14,O_=5): return quilt([red(np.dstack([p,np.full(p.shape[:2],255,np.uint8)]))[...,:3] for p in ps],N=N,P=P,O=O_)
def grama(N=248):
    """tufos de grama em pixel art, sem emenda"""
    r=np.random.default_rng(5); g=np.zeros((N,N),np.float32)
    for c,p in((31,.5),(62,.3),(124,.2)): n=r.random((N//(N//c) if 0 else c//4,c//4)).astype(np.float32); n=np.tile(n,(3,3)); n=cv2.resize(n,(N*3,N*3),interpolation=cv2.INTER_CUBIC)[N:2*N,N:2*N]; g+=p*n
    g=(g-g.min())/(g.max()-g.min()); g=.42+.17*g; g=np.round(g*22)/22
    for _ in range(620):
        x,y=r.integers(N),r.integers(N); v=.20 if r.random()<.55 else -.20
        for dx,dy in((0,0),(1,-1),(-1,-1),(0,-1)) if r.random()<.6 else ((0,0),(1,0),(2,-1)): g[(y+dy)%N,(x+dx)%N]+=v*(1 if dy else .7)
    return np.repeat((g.clip(0,1)*255)[...,None],3,2).astype(np.uint8)
GR=grama(); PA=tex([R[600:690,690:790],R[335:400,1530:1630],R[560:640,150:300],R[640:720,585:690]],96,16,6); AG=tex([R[660:716,470:555],R[560:600,545:640]],90,12,4); QU=tex([R[540:620,1010:1090],R[350:440,780:830]],96,16,6)
def rampa(t,cs):
    """troca as cores pela rampa do mundo, mantendo o desenho da textura"""
    g=t.astype(np.float32).mean(2); a,b=(np.percentile(g,[3,97]) if g.std()>30 else (40.,205.)); u=np.clip((g-a)/(b-a),0,1)*(len(cs)-1); i=np.minimum(u.astype(int),len(cs)-2); f=(u-i)[...,None]; c=np.array([q[::-1] for q in cs],np.float32); return (c[i]*(1-f)+c[i+1]*f).astype(np.uint8)
VERDE=dict(g=[(28,112,34),(62,160,44),(118,204,58),(186,238,90)])
T=[None,
 dict(g=[(176,112,44),(222,164,78),(248,206,120),(255,236,170)],p=[(84,38,26),(150,76,44),(196,116,66),(228,160,98)],a=[(16,104,132),(24,152,170),(60,198,204),(190,246,236)],e=(255,240,190),ce=(-12,.9,1.05),r=[(214,120,60),(236,150,84)]),
 dict(g=[(150,190,232),(196,224,248),(232,246,255),(255,255,255)],p=[(26,50,104),(52,96,164),(98,152,214),(168,212,244)],a=[(22,70,150),(40,116,204),(98,178,240),(214,242,255)],e=(150,120,92),ce=(105,.7,1.1),r=None),
 dict(g=[(22,54,44),(38,88,58),(62,122,70),(112,160,86)],p=[(28,18,44),(58,42,78),(92,72,112),(132,112,146)],a=[(16,40,44),(28,72,66),(54,116,88),(142,196,122)],e=(150,118,84),ce=(125,.55,.72),r=None),
 dict(g=[(52,30,40),(84,46,50),(118,62,56),(164,88,62)],p=[(18,12,22),(42,28,40),(72,46,56),(108,68,68)],a=[(180,30,12),(236,84,16),(255,150,40),(255,236,140)],e=(206,150,110),ce=(-4,1.0,.72),r=None),
 dict(g=[(66,150,84),(104,190,96),(156,220,116),(214,246,160)],p=[(120,96,120),(168,140,140),(214,190,168),(246,232,206)],a=[(120,170,236),(168,206,250),(214,234,255),(255,255,255)],e=(255,232,170),ce=(20,.55,1.18),r=None),
 dict(g=[(66,34,122),(104,58,176),(150,92,218),(206,150,250)],p=[(24,14,60),(52,30,104),(86,54,150),(130,92,196)],a=[(18,60,150),(30,120,214),(70,196,244),(210,250,255)],e=(236,190,255),ce=(135,.9,.95),r=None),
 dict(g=[(62,70,92),(92,102,126),(130,140,162),(182,190,206)],p=[(48,28,26),(98,56,40),(150,90,54),(204,138,82)],a=[(18,26,44),(30,48,76),(52,84,120),(120,170,200)],e=(236,178,70),ce=(0,.25,.85),r=None),
 dict(g=[(170,62,122),(214,96,152),(242,142,186),(255,206,226)],p=[(52,18,66),(96,34,96),(146,58,128),(200,100,160)],a=[(36,14,84),(66,30,136),(112,62,190),(200,150,246)],e=(255,232,190),ce=(-18,1.1,1.0),r=None)]
def ajusta(f,ce):
    h,s,v=ce; q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(np.float32); fogo=(q[...,0]>12)&(q[...,0]<34)&(q[...,2]>190); q[...,0]=np.where(fogo,q[...,0],(q[...,0]+h)%180); q[...,1]=np.clip(q[...,1]*s,0,255); q[...,2]=np.where(fogo,q[...,2],np.clip(q[...,2]*v,0,255)); return np.dstack([cv2.cvtColor(q.astype(np.uint8),cv2.COLOR_HSV2BGR),f[...,3]])
OBJ=[['K:arv1','K:arv2','K:arv3','K:arv3','colinas_flor1','colinas_flor2','K:cogum','K:pedra','K:ruina'],['deserto_palmeira','deserto_palmeira','deserto_cacto','deserto_pilar','deserto_iglu','deserto_templo','g_deserto_palmeira','deserto_cacto'],['gelo_pinheiro','g_gelo_pinheiro','gelo_pinheiro','gelo_arvore','gelo_pedras','g_gelo_cogumelo'],['g_sombra_pinheiro','sombra_pinheiro','sombra_cog','sombra_arco','sombra_cipo','sombra_pinheiro','g_sombra_cog'],['lava_rocha','g_lava_rocha','lava_dolmen','lava_corrente','lava_rocha','g_lava_corrente'],['K:arv3','K:arv2','colinas_flor1','deserto_coluna','colinas_flor2','K:arv3','g_deserto_coluna'],['cristal_c1','g_cristal_c4','cristal_c2','g_cristal_c1','cristal_col','cristal_c4'],['metal_eng','metal_forno','metal_mesa','g_metal_eng','metal_cano','metal_bigorna'],['final_casa1','final_torre','final_obelisco','final_casa2','g_final_torre','final_portal']]
def pega(n):
    if n.startswith('K:'): return O[n[2:]]
    if n.startswith('g_'): f=P5[n[2:]][0]; return np.dstack([amplia(f[...,:3],2,40),np.repeat(np.repeat(f[...,3],2,0),2,1)])
    return P5[n][0]
def ruido(rr,s,h=D,w=W):
    n=np.zeros((h,w),np.float32); a=1
    for k in range(3): n+=a*cv2.resize(rr.random((max(2,int(h/s*2**k))+2,max(2,int(w/s*2**k))+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); a*=.5
    return (n-n.min())/(n.max()-n.min())
def curva(a,b,i,rr):
    a,b=np.array(a,float),np.array(b,float); d=b-a; p=np.array([-d[1],d[0]])/np.linalg.norm(d); s=rr.choice([-1,1])*rr.uniform(8,17); t=np.linspace(0,1,40)[:,None]; c1=a+d*.33+p*s; c2=a+d*.67-p*s; return (1-t)**3*a+3*(1-t)**2*t*c1+3*(1-t)*t**2*c2+t**3*b
def mundo(w):
    rr=np.random.default_rng(40+w); nos={k:(x+rr.uniform(-9,9)*(k not in(1,10)),(y if w%2==0 or k==10 else 338-y)+rr.uniform(-7,7)) for k,(x,y) in NOS.items()}
    cur={e:curva(nos[e[0]],nos[e[1]],0,rr) for e in ARE}; p=T[w]
    def mapa_d(es): m=np.full((D,W),255,np.uint8); [cv2.polylines(m,[np.round(cur[e]).astype(np.int32)],False,0,1) for e in es]; return cv2.distanceTransform(m,cv2.DIST_L2,5)
    dt=mapa_d(ARE); dv=mapa_d([e for e in ARE if e not in SEC]); [None for _ in ()]
    n1,n2,n3=ruido(rr,70),ruido(rr,95),ruido(rr,30); X,Y=np.meshgrid(np.arange(W),np.arange(D)); py=np.array([min([c[np.abs(c[:,0]-x).argmin(),1] for e,c in cur.items() if c[:,0].min()-4<=x<=c[:,0].max()+4] or [165]) for x in range(W)]); pm=np.array([max([c[np.abs(c[:,0]-x).argmin(),1] for e,c in cur.items() if c[:,0].min()-4<=x<=c[:,0].max()+4] or [165]) for x in range(W)]); py=cv2.GaussianBlur(py[None].astype(np.float32),(0,0),14)[0]; pm=cv2.GaussianBlur(pm[None].astype(np.float32),(0,0),14)[0]
    z=np.zeros((D,W),np.float32); tr=Y<py[None]; fr=Y>pm[None]; meio=~tr&~fr
    z[(dt<24+20*n1)|(tr&(Y>56+24*n2))|(meio&(n1>.30))]=2
    z[tr&(dt>30+14*n3)&(n2>.42)&(Y>50+20*n1)]=3; z[tr&(dt>46)&(n2>.62)&(Y>46+14*n1)]=4
    z[(z==0)&fr&(dt<58+58*n2)&(n1>.30)]=1
    # lagos no meio das bifurcações
    z[(z==2)&meio&(dt>21+9*n3)]=1.55; ag=(z==1.55)
    # rios que descem de trás para a frente
    for x0 in ([325,765] if w%2==0 else [215,660,985]):
        rx=x0+16*np.sin(np.arange(D)/38+w)+8*np.sin(np.arange(D)/15); m=np.abs(X-rx[:,None])<12+4*n3; q=m&(z>0); z[q]=np.where(z[q]==1.55,1.55,z[q]-.45); ag|=q
    # castelo sobre um platô atrás do último nó
    cx,cy=nos[10]; m=((X-cx-6)/128)**2+((Y-(cy-58))/34)**2<1+.25*(n3-.5); z[m]=2.6; ag&=~m
    ag|=z==0; z=np.where(z==0,0,z)
    g=rampa(GR,(p or VERDE)['g']); pa=PA if p is None else rampa(PA,p['p']); a_=AG if p is None else rampa(AG,p['a']); qd=QU if p is None else rampa(QU,p['a']); t2=lambda t:np.tile(t,(D//t.shape[0]+2,W//t.shape[1]+2,1))
    G,PP,AA,QQ=[t2(t)[:ALT+200,:W] if False else np.tile(t,((ALT+200)//t.shape[0]+1,W//t.shape[1]+1,1))[:ALT+200,:W] for t in(g,pa,a_,qd)]
    G=np.clip(G.astype(np.float32)*(1.06-.05*0),0,255)
    top=np.where(ag[...,None],AA[:D],G[:D]*(.86+.07*np.clip(z,0,4))[...,None]).astype(np.float32)
    # estrada
    es=(255,214,92) if p is None else p['e']; es=np.array(es[::-1],np.float32); ro=(dv<6.2)&~ag; bo=(dv<8.2)&~ag&~ro; top[bo]=es*.52; top[ro]=es*(.94+.10*n3[ro][:,None]); top[(dv<8.2)&(dv>=6.2)&~ag&(n3>.5)]=es*.62
    # sombra projetada pelos degraus de trás
    zb=np.vstack([z[:1],z[:-1]]); 
    im=np.zeros((ALT,W,3),np.float32); cob=np.zeros((ALT,W),bool); sx=np.arange(W); fall=[]; brilho=[]
    obj=[]; lst=OBJ[w]; ult=[]
    for k in range(2600):
        x,y=int(rr.integers(10,W-10)),int(rr.integers(46,D-4))
        if ag[y,x] or dt[y,x]<17 or z[max(0,y-3):y+4,max(0,x-9):x+10].min()!=z[y,x] or abs(x-cx-6)<118 and y<cy+4: continue
        n=lst[rr.integers(len(lst))]; f=pega(n); tam=f.shape[0]
        # nada alto na frente da estrada
        if y>pm[x]-2 and tam>30: f=red(f,min(1,(24+rr.integers(0,9))/tam)); tam=f.shape[0]
        sob=dt[max(0,y-tam-2):max(1,y-3),max(0,x-f.shape[1]//3):x+f.shape[1]//3]
        if sob.size and sob.min()<8: continue
        if any(e_ for e_ in ult if abs(e_[0]-x)<(e_[2]+f.shape[1])*.36 and abs(e_[1]-y)<(12 if y<pm[x] else 20)): continue
        if any(abs(nx-x)<f.shape[1]*.5+12 and 0<y-ny<tam+8 for nx,ny in nos.values()): continue
        ult.append((x,y,f.shape[1])); obj.append((y,x,n,f)); 
        if len(obj)>(92 if w in(0,2,3) else 70): break
    if w in(0,5,6): 
        for y in range(int(pm[440 if w!=6 else 640]+70),D-4,3):
            x=440 if w!=6 else 640
            if z[y,x]>=1 and not ag[y,x]: obj=[o for o in obj if abs(o[1]-x)>82 or abs(o[0]-y)>40]; obj.append((y,x,'cav',O['caverna'])); break
    ca=ajusta(O['castelo'],p['ce']) if p else O['castelo']; obj.append((int(cy-30),int(cx+6),'cas',ca)); bd=O['bandeira']; obj.append((int(nos[1][1]-8),int(nos[1][0]-34),'ban',bd)); obj.sort(key=lambda o:o[0]); oi=0
    def topo_y(x,y): return int(round(OY+y-z[min(D-1,max(0,y)),min(W-1,max(0,x))]*HZ))
    for y in range(D):
        sy=np.round(OY+y-z[y]*HZ).astype(int); ok=(sy>=0)&(sy<ALT); c=top[y].copy(); alto=np.max([np.roll(z,k,0)[y] if y-k>=0 else z[y] for k in(1,2,3,4,5)],0) if y>5 else z[y]; som=(alto>z[y]+.5); c[som]*=.66
        im[sy[ok],sx[ok]]=c[ok]; cob[sy[ok],sx[ok]]=True
        zn=z[y+1] if y+1<D else np.zeros(W); dz=np.round((z[y]-zn)*HZ).astype(int); 
        for x in np.where(dz>1)[0]:
            a0=sy[x]+1; b0=min(ALT,a0+dz[x]); 
            if b0<=a0 or a0<0: continue
            k=np.arange(b0-a0); 
            if ag[y,x]: im[a0:b0,x]=QQ[a0+8+int(6*np.sin(x*.9)):a0+8+int(6*np.sin(x*.9))+len(k),x]*(1.12-.25*k[:,None]/max(1,dz[x])); fall.append((x,a0,b0)) if x%2==0 else None
            else:
                col=PP[a0:b0,x]*(1.10-.50*k[:,None]/max(20,dz[x])); fr_=3+int(5*n3[y,(x*7)%W]*2)%6; col[:fr_]=G[a0:a0+len(col[:fr_]),x]*.70; col[fr_:fr_+1]*=.45; im[a0:b0,x]=col
            cob[a0:b0,x]=True
        # contorno onde o vizinho é mais baixo
        for s in(1,-1): v=np.roll(z[y],s); q=(z[y]-v>.6)&ok&~ag[y]; im[sy[q],sx[q]]*=.45
        q=(zb[y]<z[y]-.6)&ok&~ag[y]; im[sy[q],sx[q]]*=1.18
        while oi<len(obj) and obj[oi][0]<=y:
            _,x,n,f=obj[oi]; oi+=1; h,wf=f.shape[:2]; b=topo_y(x,y)+2; x0=x-wf//2
            if b<8 or b>ALT+60: continue
            if n!='cas': yy,xx=np.ogrid[-4:5,-wf//2:wf//2+1]; e_=(yy/4.2)**2+(xx/(wf*.42))**2<1; a0,b1,c0,d1=max(0,b-4),min(ALT,b+5),max(0,x0),min(W,x0+wf+1); e_=e_[a0-(b-4):b1-(b-4),c0-x0:d1-x0]; im[a0:b1,c0:c0+e_.shape[1]][e_]*=.62
            a0,b1,c0,d1=max(0,b-h),min(ALT,b),max(0,x0),min(W,x0+wf); q=f[a0-(b-h):b1-(b-h),c0-x0:d1-x0]; m=q[...,3]>127; im[a0:b1,c0:d1][m]=q[m][:,:3]; cob[a0:b1,c0:d1]|=m
            if n in('cas',): brilho.append([int(x),int(b-24),2])
            elif any(t in n for t in('lava_','cristal_','cog','forno','casa','cav')): brilho.append([int(x),int(b-f.shape[0]//2),1])
    # horizonte
    nm=['colinas','deserto','gelo','sombra','lava','ceu','cristal','metal','final'][w]; l=mundo5.longe(nm); l=np.hstack([l,l,l])[:, :W]; fy=ALT-0; hz=np.zeros((ALT,W,3),np.uint8); s0=116 if w not in(7,) else 90; hz[:]=l[s0-60:s0-60+ALT] if l.shape[0]>=s0-60+ALT else np.vstack([l[s0-60:],np.repeat(l[-1:],ALT,0)])[:ALT]
    hz=cv2.GaussianBlur(hz,(0,0),1.1)
    if w in(0,5,8): il=O['ilha'] if not p else ajusta(O['ilha'],p['ce']); [hz.__setitem__((slice(y_,y_+il.shape[0]),slice(x_,x_+il.shape[1])),np.where(il[...,3:]>0,(il[...,:3]*.8+np.array([240,200,150])*.2).astype(np.uint8),hz[y_:y_+il.shape[0],x_:x_+il.shape[1]])) for x_,y_ in((590,18),(880,34) if w!=0 else (590,18))]
    out=np.where(cob[...,None],im,hz).clip(0,255).astype(np.uint8)
    # pontes onde a estrada cruza o rio
    pts=[]
    for e in ARE:
        if e in SEC: continue
        c=cur[e]; q=[i for i in range(len(c)) if ag[int(c[i][1]),int(c[i][0])]]
        if q:
            a,b=c[max(0,q[0]-2)],c[min(39,q[-1]+2)]; n=max(3,int(abs(b[0]-a[0])/3)); 
            for i in range(n+1):
                x,y=a+(b-a)*i/n; sx_,sy_=int(x),int(OY+y-2*HZ+2*np.sin(np.pi*i/n)); cv2.rectangle(out,(sx_-1,sy_-7),(sx_+1,sy_+7),(38,74,122) if i%2 else (62,112,170),-1); cv2.line(out,(sx_-1,sy_+7),(sx_+1,sy_+7),(18,34,58),1)
            for o_ in(-8,8): cv2.line(out,(int(a[0]),int(OY+a[1]-2*HZ+o_-3)),(int(b[0]),int(OY+b[1]-2*HZ+o_-3)),(30,58,96),2); [cv2.rectangle(out,(int(x_)-1,int(y_)+o_-7),(int(x_)+1,int(y_)+o_),(52,100,156),-1) for x_,y_ in((a[0],OY+a[1]-2*HZ),(b[0],OY+b[1]-2*HZ))]
    from nuvens import N
    if w in(0,1,2,5):
        for i,(x,y) in enumerate(((-30,336),(1130,330),(520,352),(1010,350),(120,356))): f=N[i%len(N)]; f=np.repeat(np.repeat(f,2,0),2,1); h,wf=f.shape[:2]; a0,b1,c0,d1=max(0,y-20),min(ALT,y-20+h),max(0,x),min(W,x+wf); q=f[a0-(y-20):b1-(y-20),c0-x:d1-x]; m=q[...,3]>127; out[a0:b1,c0:d1][m]=(q[m][:,:3]*.9+out[a0:b1,c0:d1][m]*.1).astype(np.uint8)
    s_=lambda q:[round(float(q[0]),1),round(float(OY+q[1]-2*HZ),1)]
    ys,xs=np.where(ag); i=rr.choice(len(ys),150,replace=False); agua=[[int(xs[k]),topo_y(xs[k],ys[k])] for k in i]; agua=[q for q in agua if 0<=q[1]<ALT]
    dados=dict(nos={str(k):s_(v) for k,v in nos.items()},trilhas=[dict(a=a,b=b,p=[s_(q) for q in cur[(a,b)][::3]]+[s_(cur[(a,b)][-1])]) for a,b in ARE],agua=agua,quedas=[[int(a),int(b),int(c)] for a,b,c in fall if c-b>12][:900:3],luz=brilho)
    return out,dados
if __name__=='__main__':
    al=[int(a) for a in sys.argv[1:]] or range(9); d={}
    try: d=json.load(open('../jogo/fases/mapas.json'))
    except Exception: pass
    for w in al: o,j=mundo(w); d[str(w)]=j; cv2.imwrite(f'mp{w}.png',o); cv2.imwrite('/tmp/z.webp',np.repeat(np.repeat(o,2,0),2,1),[cv2.IMWRITE_WEBP_QUALITY,90]); open(f'../jogo/fundos/mapa_{w+1}.fundo','wb').write(open('/tmp/z.webp','rb').read())
    json.dump(d,open('../jogo/fases/mapas.json','w'))

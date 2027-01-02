"""Riky na corda, nas 12 formas: dobra o desenho original (em alta) pelo quadril e pelos ombros. Nenhum traço novo: rosto, roupa e cores são os da prancha."""
import pickle,sys,os,cv2,numpy as np,json,math; sys.argv=['x']; sys.path.insert(0,'/home/claude/m100'); exec([l for l in open('/home/claude/rw/engenho/celas_r.py') if 'sys.path' in l][0].split('import riky13')[0]); import atelie as T
from scipy.interpolate import griddata
O=pickle.load(open('/home/claude/rw/engenho/celas_r.pkl','rb')); KU=1.1; PT=64
# forma: quadro, x da mão, ombro, quadril, joelho, virilha (y no desenho em alta), x do eixo no quadril
F={'ricky':(0,20,92,146,182,40),'capa':(6,66,86,138,178,76),'ninja':(6,58,92,142,184,66),'gelo':(6,22,96,146,190,42),'eletrico':(6,20,104,148,196,44),'gigante':(6,24,92,152,194,56),'mineiro':(7,54,84,136,178,60),'nuvem':(4,62,84,140,176,66),'submarino':(4,54,84,142,178,64),'blindado':(4,62,84,140,176,66),'cabeludo':(5,58,82,124,152,62),'rickanjo':(4,62,84,140,176,66)}
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def camada(Zp,f,H,corpo,perna,abre,joelho,encolhe,pad,P=5): # dobra uma camada só: assim a perna que sobe passa por trás do rosto, sem amassar
    _,mx,om,qu,jo,px=f; Hp,Wp=Zp.shape[:2]; ss=np.arange(0,H+40,1.); eixo=lambda s:mx+(px-mx)*np.clip(s/qu,0,1)
    def curva(lado):
        th=np.radians(corpo*sm(ss,om*.55,om*1.15)+(perna+lado*abre)*sm(ss,qu-16,qu+22)+joelho*(1 if lado<=0 else .6)*sm(ss,jo-12,jo+14)); ds=1-encolhe*sm(ss,qu,qu+20); dx0=(px-mx)/qu*(ss<qu); return th,mx+np.cumsum(np.sin(th)*ds+dx0*np.cos(th)),np.cumsum(np.cos(th)*ds-dx0*np.sin(th))
    C={l:curva(l) for l in(-1,1)}; V=[];U=[]; A=cv2.dilate((Zp[...,3]>0).astype(np.uint8),np.ones((15,15)))>0
    for y in range(-PT+P,H+P,P):
        i=max(0,min(y,len(ss)-1)); cx=eixo(max(0,y))
        for X0 in range(0,Wp,P):
            x=X0-pad
            if y+PT>=Hp or not A[y+PT,X0]: continue
            d=x-cx; w=.5+.5*math.tanh((x-(px+8))/9.) if y>qu-10 else .5; a,b=C[-1],C[1]; th=a[0][i]*(1-w)+b[0][i]*w; X=a[1][i]*(1-w)+b[1][i]*w; Y=a[2][i]*(1-w)+b[2][i]*w; V.append((X0,y+PT)); U.append((X+math.cos(th)*d+pad,Y-math.sin(th)*d+PT+min(0,y)))
    if len(V)<4: return np.zeros(Zp.shape,np.float32)
    V=np.array(V,float);U=np.array(U); gx,gy=np.meshgrid(np.arange(0,Wp,2),np.arange(0,Hp,2)); M=griddata(U,V,(gx,gy),method='linear',fill_value=-500).astype(np.float32); m=cv2.resize(M,(Wp,Hp),interpolation=cv2.INTER_LINEAR); F_=Zp.astype(np.float32); F_[...,:3]*=F_[...,3:]/255; return cv2.remap(F_,m[...,0],m[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
CAPA={'capa':lambda c,y,x:(c[...,2]>95)&(c[...,1]<62)&(c[...,0]<72)&(y>70)&(y<183)&(x<80)&((x<58)|(y<176)),'ninja':lambda c,y,x:(c[...,2]>150)&(c[...,1]<110)&(c[...,0]>70)&(x<47)&(y>85)&(y<160)}
def mascara_capa(b,Z,px):
    yy,xx=np.mgrid[:Z.shape[0],:Z.shape[1]]; cp=CAPA[b](Z[...,:3].astype(int),yy,xx)&(Z[...,3]>0); n,l,s,_c=cv2.connectedComponentsWithStats(cp.astype(np.uint8)); cp=np.isin(l,[i for i in range(1,n) if s[i,4]>150]); cp=cv2.morphologyEx(cp.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0; cp=(cv2.dilate(cp.astype(np.uint8),np.ones((9,9)))>0)&((Z[...,:3].max(2)<60)|cp)&(xx<(74 if b=='capa' else 46))&(yy<(190 if b=='capa' else 162))&(Z[...,3]>0); return cp
BR={'ricky':[(0,0),(41,0),(41,22),(34,32),(34,80),(3,80),(2,22)],'capa':[(35,0),(78,0),(78,20),(71,38),(71,76),(40,76),(40,38),(35,20)],'ninja':[(34,0),(74,0),(74,20),(69,28),(69,80),(38,80),(38,26),(34,20)],'gelo':[(0,0),(40,0),(40,24),(38,60),(38,86),(2,86),(0,24)],'eletrico':[(0,0),(41,0),(41,24),(40,94),(13,94),(10,40),(0,24)],'gigante':[(2,0),(54,0),(54,24),(47,40),(46,82),(0,82),(0,36)],
'mineiro':[(29,0),(70,0),(70,16),(61,30),(60,74),(36,74),(35,26),(29,18)],'nuvem':[(37,0),(78,0),(78,16),(70,28),(64,62),(43,62),(43,24),(37,18)],'submarino':[(35,0),(76,0),(76,14),(64,28),(63,74),(41,74),(41,28),(35,16)],'blindado':[(37,0),(77,0),(77,16),(69,28),(68,72),(43,72),(43,28),(37,18)],'cabeludo':[(27,0),(69,0),(69,16),(58,28),(56,70),(33,70),(33,26),(27,18)],'rickanjo':[(41,0),(85,0),(85,16),(77,26),(76,72),(47,72),(47,26),(41,18)]} # contorno do braço, marcado à mão em cada forma
def braco(b,Z): m=np.zeros(Z.shape[:2],np.uint8); cv2.fillPoly(m,[np.array(BR[b],np.int32)],1); return (m>0)&(Z[...,3]>100),{'capa':38,'eletrico':38,'gigante':36}.get(b,28)
def outra(b,Z,E,mx,om,pad):
    m,hp=braco(b,Z); Q=Z.copy(); Q[~m]=0; Q[...,:3]=(Q[...,:3]*.84).astype(np.uint8); k3=np.ones((3,3),np.uint8); bo=(m&(cv2.erode(m.astype(np.uint8),k3,iterations=2)==0)&(np.mgrid[:Z.shape[0],:Z.shape[1]][0]<hp+40)); Q[bo,:3]=(Q[bo,:3]*.35).astype(np.uint8); R=E(Q); c=mx+pad; return cv2.warpAffine(R,np.float32([[-1,0,2*c+7],[0,1,-max(27,hp-5)]]),(R.shape[1],R.shape[0]))
def dobra(b,Z,f,corpo,perna,abre,joelho,encolhe=0.): # ângulos em graus: o corpo gira no ombro, as pernas no quadril, uma para cada lado, e o joelho
    _,mx,om,qu,jo,px=f; H,W=Z.shape[:2]; pad=90; yy,xx=np.mgrid[:H,:W]; cp=np.zeros((H,W),bool)
    if b in CAPA: cp=mascara_capa(b,Z,px)
    r2=-1; r=None; E=lambda q:cv2.copyMakeBorder(q,PT,pad,pad,pad,cv2.BORDER_CONSTANT)
    b2=outra(b,Z,E,mx,om,pad)
    for m,an in((cp,(corpo*1.1-perna*.10,perna*.42,0,-perna*.25,0.)),((yy>=qu-20)&~cp,(corpo,perna,abre,joelho,encolhe)),((yy<qu+3)&((xx<px+12)|(yy<qu-16))&~cp,(corpo,perna*.16,0,0,0.))):
        Q=Z.copy(); Q[~m]=0; L=camada(E(Q),f,H,*an,pad); r=L if r is None else L+r*(1-L[...,3:]/255)
        if b2 is not None and r2<0: # a outra mão agarra logo acima: braço de trás, espelhado, mais escuro
            L=camada(b2,f,H,corpo*.6,0,0,0,0.,pad); r=L+r*(1-L[...,3:]/255); r2=1
    al=r[...,3:]; r[...,:3]=np.where(al>8,r[...,:3]*255/np.maximum(al,1),0); return r.clip(0,255).astype(np.uint8),(mx+pad,PT)
def limpa_g(G): # nenhum caco solto em volta: só o corpo e peças grandes (auréola, lenço)
    n,l,s,_=cv2.connectedComponentsWithStats((G[...,3]>0).astype(np.uint8),connectivity=8); G=G.copy(); mx_=s[1:,4].max()
    for i in range(1,n):
        if s[i,4]<max(26,mx_*.02): G[l==i]=0
    m=(G[...,3]>0).astype(np.uint8); viz=cv2.filter2D(m,-1,np.ones((3,3),np.uint8),borderType=cv2.BORDER_CONSTANT); G[(m>0)&(viz<=3)]=0; return G
def pose(Z,esc,an): # o mesmo acabamento de pixel das outras pranchas
    ys,xs=np.nonzero(Z[...,3]>100); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; G=T.pixel(Z[y0:y1,x0:x1],max(6,(y1-y0)*esc),36,True); k=G.shape[0]/(y1-y0); G=limpa_g(G); return G,(an[0]-x0)*k,(an[1]-y0)*k+3
# nove quadros do embalo: pernas para trás (0) até pernas para a frente (8); e três da saída
EMB=[(-6+12*t, -40+84*t, 16*abs(2*t-1)**1.5+2, (26*(1-t)-20*t)) for t in np.linspace(0,1,9)]
SAI=[(10,58,12,-16,0.),(17,46,4,-32,0.),(21,52,2,-26,0.)]
if __name__=='__main__':
    so=os.environ.get('SO','').split(',') if os.environ.get('SO') else list(F); R={}
    for b in so:
        Z,esc=O[(b,'pendura',F[b][0])]; R[b]=dict(corda=[pose(*(lambda q:(q[0],esc,q[1]))(dobra(b,Z,F[b],*p))) for p in EMB],larga=[pose(*(lambda q:(q[0],esc,q[1]))(dobra(b,Z,F[b],*p))) for p in SAI]); print(b,[g[0].shape[:2] for g in R[b]['corda']][::4])
    pickle.dump(R,open('/home/claude/rw/engenho/riky_corda.pkl','wb'))
    # confere quadro a quadro: peça solta, área que some e mão fora do lugar
    for b,D in R.items():
        ar=[(g[0][...,3]>0).sum() for g in D['corda']]; co=[cv2.connectedComponents((g[0][...,3]>0).astype(np.uint8),connectivity=8)[0]-1 for g in D['corda']+D['larga']]; print('CONFERE',b,'área %.2f a %.2f do quadro do meio'%(min(ar)/ar[4],max(ar)/ar[4]),'peças',max(co))
    L=[]
    for b,D in R.items():
        K=np.full((118,12*100,3),(120,110,96),np.uint8); cv2.putText(K,b,(2,11),0,.4,(255,255,255),1)
        for i,(G,ax,ay) in enumerate(D['corda']+D['larga']):
            x0,y0=int(i*100+46-ax),int(24-ay+3); h,w=G.shape[:2]
            for yy,xx in zip(*np.nonzero(G[...,3])):
                if 0<=y0+yy<118 and 0<=x0+xx<1200: K[y0+yy,x0+xx]=G[yy,xx,:3]
        L.append(K)
    cv2.imwrite('/tmp/rc.png',cv2.resize(np.vstack(L),None,fx=1.6,fy=1.6,interpolation=0)); K=np.vstack(L); cv2.imwrite('/tmp/rcz.png',cv2.resize(np.vstack([K[i*118:i*118+118,:1200:][:, :900] for i in range(len(L))])[:118*6],None,fx=2,fy=2,interpolation=0))

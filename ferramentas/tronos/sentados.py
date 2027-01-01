"""poses sentadas de verdade: o quadril dobra, a coxa vai para a frente e a canela cai do assento. 8 quadros: respira e mexe o pé"""
import sys; sys.path.insert(0,'/home/claude/m100'); sys.path.insert(0,'/home/claude/rw/boneco'); sys.path.insert(0,'/home/claude/rw/tronos')
_a=sys.argv; sys.argv=['x']
from arte18 import *; import math,cv2,rage as r,pickle; from PIL import ImageDraw; from scipy.spatial import cKDTree
from hf import camadas,G as GH; NOMES=list(GH)
sys.argv=_a; S_={}; CW,CH,OX,OY=220,230,90,150 # quadro de trabalho; o quadril fica em (OX,OY)
def quad(n,i=0):
    m=M[n]; f=m['folha']; S_.setdefault(f,Image.open(J+f+'.png').convert('RGBA')); q=m['q'][i]; return np.array(S_[f].crop((q[0],q[1],q[0]+q[2],q[1]+q[3])))
def sel(a,poly,fora=False):
    m=Image.new('L',(a.shape[1],a.shape[0]),0); ImageDraw.Draw(m).polygon(poly,fill=255); m=np.array(m)>0; o=a.copy(); o[m if fora else ~m,3]=0; return o
def cola(T,a,dx,dy):
    im=Image.fromarray(a); T.alpha_composite(im,(max(0,int(round(dx))),max(0,int(round(dy)))),(max(0,-int(round(dx))),max(0,-int(round(dy)))))
DESCE=11
def curva_(hip,coxa,canela,raio=9,tilt=0):
    """linha do meio da perna: quadril -> joelho -> pé, com o joelho arredondado"""
    P=[]; x,y=hip
    for t in np.linspace(0,1,60): P.append((x+coxa*t,y+DESCE*t))
    k=(x+coxa,y+DESCE)
    for a in np.linspace(0,math.pi/2,24)[1:]: P.append((k[0]+raio*math.sin(a),k[1]+raio*(1-math.cos(a))))
    b=P[-1]
    for t in np.linspace(0,1,70)[1:]: P.append((b[0]+tilt*t,b[1]+canela*t))
    return np.array(P)
def dobra(a,y0,cx,linha,dsc=1.0,cx1=None):
    """leva a parte de baixo (da linha y0 para baixo, em volta de cx) para cima da linha dobrada"""
    ys=np.nonzero(a[...,3].any(1))[0]; y1=ys.max(); cx1=cx if cx1 is None else cx1; seg=np.r_[0,np.cumsum(np.hypot(*np.diff(linha,axis=0).T))]; L=seg[-1]
    tg=np.gradient(linha,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9; tr=cKDTree(linha); yy,xx=np.mgrid[:CH,:CW]; d,i=tr.query(np.c_[xx.ravel()+.0,yy.ravel()+.0]); v=np.c_[xx.ravel(),yy.ravel()]-linha[i]; lat=v[:,0]*tg[i,1]-v[:,1]*tg[i,0]; lon=v[:,0]*tg[i,0]+v[:,1]*tg[i,1]; s=seg[i]+lon
    sy=y0+s/L*(y1-y0); sx=cx+(cx1-cx)*s/L+lat/dsc; ix,iy=np.round(sx).astype(int),np.round(sy).astype(int); ok=(ix>=0)&(iy>=int(y0)-1)&(ix<a.shape[1])&(iy<a.shape[0]); o=np.zeros((CH*CW,4),np.uint8); o[ok]=a[np.maximum(iy[ok],0),ix[ok]]; return o.reshape(CH,CW,4)
def perna_lisa(T,linha,l,cor,tr=(24,14,18)):
    D=ImageDraw.Draw(T); P=[tuple(p) for p in linha]
    for w,c in((l+4,tr),(l,cor[0]),(l-5,cor[1])):
        Q=P if w!=l-5 else [(x+1,y-2) for x,y in P]; D.line(Q,fill=c+(255,),width=int(w),joint='curve')
def quadros(n):
    F=[]
    for k in range(8):
        t=k/8*2*math.pi; re=math.sin(t); up=round(1.2*re); tap=3.0*max(0,math.sin(t*2)); T=Image.new('RGBA',(CW,CH))
        if n=='guruzinha':
            a=quad('guruzinha_anda',[5,5,5,4,4,5,5,5][k] if 0 else 5); saia=sel(a,[(34,82),(62,79),(70,104),(74,134),(18,134),(26,108)]); lin=curva_((OX,OY),24,37,10,tap)
            cola(T,dobra(saia,82,47,lin,.92,50),0,0); c=sel(a,[(0,0),(86,0),(86,80),(64,84),(36,90),(36,100),(0,100)]); cola(T,c,OX-47,OY-80-up)
        elif n=='rainha':
            a=quad('rainha_anda',0); bast=sel(a,[(70,0),(105,0),(105,60),(92,72),(92,149),(78,149),(78,46),(70,46)]); saia=sel(a,[(38,88),(66,86),(77,120),(78,149),(0,149),(0,136),(28,104)]); lin=curva_((OX,OY),25,40,11,tap*.6)
            cola(T,dobra(saia,87,53,lin,.66,42),0,0); c=sel(a,[(0,0),(72,0),(72,56),(77,64),(74,74),(66,88),(40,92),(0,96)]); cola(T,c,OX-53,OY-86-up); cola(T,bast,OX-53+6,OY-86+2)
        elif n=='haterzinho':
            a=quad('haterzinho_anda',2); manto=sel(a,[(24,84),(78,80),(78,125),(8,125),(12,104)]); lin=curva_((OX,OY),20,44,10,tap*2); cola(T,dobra(manto,84,48,lin,.8,44),0,0); cola(T,sel(a,[(0,0),(80,0),(80,84),(40,92),(0,102)]),OX-46,OY-84-up*1.6)
        elif n=='teorico':
            a=quad('teorico_anda',6); corpo=sel(a,[(0,0),(92,0),(92,84),(78,84),(78,130),(44,130),(44,100),(36,110),(0,118)]); cola(T,corpo,OX-44,OY-92-up*.5)
        elif n=='trollzito':
            a=quad('trollzito_anda',2); pe=sel(a,[(86,84),(108,84),(109,118),(84,118)]); 
            for dy in(34+tap*.0,17): cola(T,pe,OX-52+4,OY-104+dy)
            cola(T,sel(a,[(0,0),(139,0),(139,90),(112,104),(84,100),(84,108),(20,117),(0,110)]),OX-52,OY-104-up)
        elif n=='tiktreta':
            a=quad('tt1_anda',0); per=sel(a,[(72,92),(92,92),(97,145),(72,145)]); 
            for o,(lx,tm) in enumerate(((12,.72),(0,1))):
                p=per.copy(); p[...,:3]=(p[...,:3]*tm).astype(np.uint8); cola(T,dobra(p,93,82,curva_((OX+lx*.6,OY-o*0),24+lx*.3,37,9,tap*(1-o)),1.05,86),0,0)
            cola(T,sel(a,[(0,0),(114,0),(114,106),(97,106),(94,96),(60,96),(58,104),(30,106),(24,134),(0,140)]),OX-76,OY-94-up)
        elif n=='moneycoach':
            a=quad('moneycoach_anda',0); cor=[(214,140,18),(250,196,34)]
            for lx,dk in((9,1),(0,0)):
                lin=curva_((OX-2+lx,OY),24,32,8,tap*(0 if dk else 1)); perna_lisa(T,lin,12,[tuple(int(v*(.7 if dk else 1)) for v in c) for c in cor]); e=lin[-1]; D=ImageDraw.Draw(T); D.ellipse([e[0]-7,e[1]-4,e[0]+15,e[1]+7],fill=(16,12,18,255)); D.ellipse([e[0]-3,e[1]-2,e[0]+9,e[1]+2],fill=(70,62,76,255))
            cola(T,sel(a,[(20,0),(82,0),(82,62),(56,61),(52,57),(30,58),(18,50)]),OX-42,OY-56-up)
        elif n=='climatico': a=quad('climatico_anda',[0,1,2,3,4,5,6,7][k]); cola(T,a,OX-44,OY-102+round(2*re))
        elif n=='botnet': a=quad('botnet_anda',0); cola(T,a,OX-50,OY-98-up)
        elif n=='ragegamer':
            import importlib.util as iu; z=r.z; sp=iu.spec_from_file_location('st','/tmp/senta.py'); md=iu.module_from_spec(sp); ar=sys.argv; sys.argv=['x']; sp.loader.exec_module(md); sys.argv=ar; m_,cab=md.sentado(k/8); im=Image.fromarray(r.reduz(m_,r.ESC)); qx,qy=(r.GX-14)*r.ESC,(r.GY-58)*r.ESC
            G=pickle.load(open('/tmp/rage.pkl','rb'))['G']; fg=Image.fromarray(G[k]); px,py=round(OX-qx),round(OY-qy); T.alpha_composite(fg,(px+round(cab[0]*r.ESC-80*r.ESC),py+round(cab[1]*r.ESC-92*r.ESC))); T.alpha_composite(im,(px,py))
        F.append(T)
    return F
AJ={'climatico':(2,0),'botnet':(0,2),'trollzito':(0,6),'teorico':(-2,2),'haterzinho':(0,0),'ragegamer':(-4,2)}
if __name__=='__main__':
    V=Image.new('RGBA',(5*250,2*270),(84,96,124,255)); O={}
    for i,n in enumerate(NOMES):
        F=quadros(n); t,f,h,pe=camadas(n); O[n]=(F,t,f,h,pe); ox,oy=i%5*250+30,i//5*270+50; V.alpha_composite(t,(ox,oy)); b=F[2].transpose(Image.FLIP_LEFT_RIGHT); dx,dy=AJ.get(n,(0,0)); bx,by=round(ox+h[0]-(CW-1-OX)+dx),round(oy+h[1]-OY+dy)
        V.alpha_composite(b,(max(0,bx),max(0,by)),(max(0,-bx),max(0,-by))); V.alpha_composite(f,(ox,oy))
    pickle.dump((O,AJ,OX,OY),open('/home/claude/rw/tronos/sentados.pkl','wb')); V.resize((V.width*3//2,V.height*3//2),0).convert('RGB').save('/tmp/st.png')

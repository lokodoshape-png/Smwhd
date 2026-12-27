"""Recortes do kit de mapa-múndi (referência do Rafael): objetos soltos, texturas de terreno e cartões."""
import cv2,numpy as np
K='/home/claude/pack7/Ricky_World_WorldMap_Kit/'; R=cv2.imread(K+'01_REFERENCIA_COMPLETA/Ricky_World_World_Map_Completo.png'); E=.48
def grab(x0,y0,x1,y1,fg=(),bg=(),pol=None,it=6,m0=8):
    a=R[max(0,y0-m0):y1+m0,max(0,x0-m0):x1+m0].copy(); h,w=a.shape[:2]; m=np.full((h,w),cv2.GC_PR_FGD if pol is None else cv2.GC_PR_BGD,np.uint8); ox,oy=max(0,x0-m0),max(0,y0-m0)
    if pol is not None: cv2.fillPoly(m,[np.array(pol,np.int32)-[ox,oy]],cv2.GC_PR_FGD)
    m[:m0//2]=m[-m0//2:]=0; m[:,:m0//2]=0; m[:,-m0//2:]=0
    for q in bg: cv2.rectangle(m,(q[0]-ox,q[1]-oy),(q[2]-ox,q[3]-oy),0,-1)
    for q in fg: cv2.rectangle(m,(q[0]-ox,q[1]-oy),(q[2]-ox,q[3]-oy),1,-1)
    cv2.setRNGSeed(1); cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK); k=((m==1)|(m==3)).astype(np.uint8); k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((3,3))); n,l,s,_=cv2.connectedComponentsWithStats(k); k=np.isin(l,[i for i in range(1,n) if s[i,4]>s[1:,4].max()*.04]).astype(np.uint8); inv=1-k; n,l,s,_=cv2.connectedComponentsWithStats(inv); k[np.isin(l,[i for i in range(1,n) if s[i,4]<60])]=1
    return np.dstack([a,k*255])
def red(f,e=E):
    g=f.astype(np.float32); al=g[...,3:]/255; w,h=round(f.shape[1]*e),round(f.shape[0]*e); p=cv2.resize(np.dstack([g[...,:3]*al,g[...,3]]),(w,h),interpolation=cv2.INTER_AREA); c=p[...,:3]/(np.maximum(p[...,3:],1)/255); c=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),1.))*.4,0,255); o=np.dstack([c,(p[...,3]>125)*255]).astype(np.uint8); y,x=np.where(o[...,3]>0); return o[y.min():y.max()+1,x.min():x.max()+1]
O=dict(
 castelo=red(grab(1125,103,1603,330,fg=[(1210,215,1560,300),(1340,180,1420,300)],bg=[(1125,103,1180,175),(1600,103,1611,200)],pol=[(1130,240),(1180,215),(1185,180),(1240,180),(1290,125),(1330,190),(1345,150),(1378,104),(1430,115),(1425,160),(1450,190),(1480,130),(1530,140),(1520,215),(1550,175),(1600,180),(1585,215),(1590,245),(1590,320),(1140,322)])),
 arv1=red(grab(86,262,320,425,pol=[(90,340),(130,280),(200,262),(260,280),(318,320),(312,370),(245,385),(240,425),(165,425),(165,385),(95,375)])),
 arv2=red(grab(494,173,712,358,pol=[(495,250),(520,195),(600,175),(680,195),(712,240),(700,290),(655,300),(650,325),(680,355),(560,355),(600,330),(590,300),(505,290)])),
 arv3=red(grab(1345,448,1476,606,pol=[(1345,490),(1380,455),(1450,455),(1476,490),(1465,525),(1435,530),(1430,580),(1450,605),(1385,605),(1395,560),(1385,530),(1350,520)])),
 ruina=red(grab(404,278,502,360,pol=[(405,300),(440,280),(500,285),(498,358),(406,358)])),
 cogum=red(grab(396,494,480,562,pol=[(398,520),(440,494),(480,520),(478,545),(460,560),(420,560),(418,545),(398,540)])),
 ilha=red(grab(803,103,967,246,pol=[(805,165),(830,120),(880,103),(935,120),(966,170),(930,215),(885,246),(850,215),(806,185)])),
 caverna=red(grab(1118,478,1395,640,fg=[(1210,520,1310,600)],pol=[(1120,600),(1150,560),(1190,500),(1240,480),(1300,480),(1345,520),(1390,575),(1392,625),(1330,635),(1180,610),(1130,620)])),
 bandeira=red(grab(94,420,202,540,pol=[(112,424),(134,424),(136,432),(200,432),(198,480),(136,482),(136,515),(152,520),(152,538),(97,538),(97,520),(114,515)])),
 ponte=red(grab(574,476,672,522,pol=[(575,480),(672,478),(672,520),(575,522)])),
 pedra=red(grab(466,592,553,656,pol=[(468,640),(480,610),(520,595),(552,620),(550,650),(480,655)])))
TX=dict(grama=R[498:560,900:1000],grama2=R[395:440,280:330],parede=R[590:720,275:400],agua=R[600:700,470:560],queda=R[345:455,775:850],queda2=R[540:640,1005:1095])
def disco():
    f=R[402:450,441:528].copy(); yy,xx=np.mgrid[:48,:87]; m=((xx-43)/40.)**2+((yy-24)/22.5)**2<1; return red(np.dstack([f,(m*255).astype(np.uint8)]),.62)
def tinge(f,h,s=1.,v=1.):
    q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(np.float32); q[...,0]=(q[...,0]+h)%180; q[...,1]=np.clip(q[...,1]*s,0,255); q[...,2]=np.clip(q[...,2]*v,0,255); return np.dstack([cv2.cvtColor(q.astype(np.uint8),cv2.COLOR_HSV2BGR),f[...,3]])
def caveira(): f=R[326:392,1334:1428].copy(); yy,xx=np.mgrid[:66,:94]; m=((xx-47)/45.)**2+((yy-34)/31.)**2<1; return red(np.dstack([f,(m*255).astype(np.uint8)]),.62)
def placa():
    f=grab(38,132,462,264,pol=[(60,170),(150,165),(155,135),(335,135),(340,165),(440,150),(460,190),(440,255),(60,258),(40,200)]); g=f.copy(); o=(38-8,132-8)
    x0,y0,x1,y1=94-o[0],180-o[1],406-o[0],236-o[1]; tab=f[y0:y1,82-o[0]:90-o[0],:3]; col=np.median(tab.reshape(-1,3),0); rr=np.random.default_rng(2); g[y0:y1,x0:x1,:3]=np.clip(col*(1+.10*np.sin(np.arange(y1-y0)/3.1)[:,None,None]+rr.normal(0,.03,(y1-y0,(x1-x0),1))),0,255); g[y0:y1,x0:x1,3]=255
    x0,y0,x1,y1=172-o[0],147-o[1],318-o[0],176-o[1]; g[y0:y1,x0:x1,:3]=(120,28,92); return red(g,.62)
def coroa(): return red(grab(1154,328,1224,378,pol=[(1156,345),(1190,328),(1222,345),(1214,376),(1164,376)]),.62)
def logo(): return grab(186,2,536,116,pol=[(188,20),(300,8),(420,10),(440,30),(470,20),(534,60),(500,96),(440,106),(250,114),(240,70),(200,70)])
CART=[cv2.imread(K+f'02_FRAMES_MUNDOS/frame_mundo_0{i}.png')[...,:3] for i in range(1,10)]
def exporta():
    A='../jogo/arte/ui/'; x=lambda f,k=3:np.repeat(np.repeat(f,k,0),k,1); d=disco(); cz=tinge(d,0,.0,.62)
    for n,f in dict(no_verm=d,no_azul=tinge(d,105,1.,1.1),no_cinza=cz,no_roxo=tinge(d,140,.9,1.),no_verde=tinge(d,62,.9,1.),no_chefe=caveira(),no_chefe_c=tinge(caveira(),0,.0,.6),coroa=coroa(),placa=placa()).items(): cv2.imwrite(A+n+'.png',x(f,2))
    for i,c in enumerate(CART): h,w=c.shape[:2]; m=(w-142)//2; f=c[10:78,m:m+142]; cv2.imwrite(A+f'cartao_{i+1}.png',f)
    cv2.imwrite(A+'logo_m.png',logo())
if __name__=='__main__':
    exporta(); import glob; L=[cv2.imread(f,-1) for f in sorted(glob.glob('../jogo/arte/ui/*.png')) if any(t in f for t in('no_','coroa','placa','cartao','logo_m'))]; v=np.full((420,1500,3),(150,140,110),np.uint8); x=6;y=190
    for f in L:
        h,w=f.shape[:2]
        if x+w>1490: x=6;y+=140
        if f.shape[2]==3: f=np.dstack([f,np.full((h,w),255,np.uint8)])
        h=min(h,y); f=f[:h]; al=f[...,3:]//255; v[y-h:y,x:x+w]=np.where(al,f[...,:3],v[y-h:y,x:x+w]); x+=w+8
    cv2.imwrite('k1.png',v)

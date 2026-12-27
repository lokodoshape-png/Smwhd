"""Mapa-mundi dos 9 mundos a partir da arte do kit do Ricky: separa materiais (chao, encosta, ceu, agua, arvores) e recolore cada um."""
import cv2,numpy as np,json,sys
import mundo5; P5=mundo5.P5
from rotas import ROTAS,CONEX,caminho,estrada
B=cv2.imread('base_mapa2.png'); H,W=B.shape[:2]; q=cv2.cvtColor(B,cv2.COLOR_BGR2HSV); h,s,v=[q[...,i].astype(int) for i in range(3)]
CAM=[(247,432),(300,418),(345,405),(385,380),(405,345),(440,322),(484,315),(550,320),(582,346),(592,378),(660,380),(676,352),(725,343),(775,354),(800,386),(838,404),(900,392),(960,396),(985,360),(1002,328),(1035,315),(1110,327),(1150,306),(1197,283),(1280,286),(1330,268),(1380,248)]
NO={1:(247,432),2:(386,376),3:(484,315),4:(584,350),5:(725,343),6:(900,392),7:(1035,315),8:(1197,283),9:(1291,284),10:(1380,248),14:(345,290),11:(783,143),12:(1265,513),13:(1470,500)}
po=lambda *p:cv2.fillPoly(np.zeros((H,W),np.uint8),[np.array(p,np.int32)],1)>0
el=lambda L:np.any([((np.mgrid[0:H,0:W][1]-x)/a)**2+((np.mgrid[0:H,0:W][0]-y)/b)**2<1 for x,y,a,b in L],0)
CAST=po((1120,215),(1120,130),(1180,60),(1240,20),(1380,-5),(1520,20),(1600,60),(1625,215)); AGP=po((690,300),(745,215),(850,190),(1095,180),(1095,250),(1080,420),(1115,430),(1110,520),(1180,604),(1400,604),(440,604),(400,500),(500,455),(585,400),(600,345)); ILHA=po((800,0),(968,0),(968,75),(885,140),(800,60))
pt=np.zeros((H,W),np.uint8); cv2.polylines(pt,[np.array(CAM,np.int32)],False,255,40); cv2.ellipse(pt,(247,432),(68,36),0,0,360,255,-1)
CAMI=(pt>0)&(h>14)&(h<33)&(s>120)&(v>140)&~((h>30)&(s<200))
ARV=el([(205,215,122,66),(605,128,114,70),(365,236,44,32),(1411,374,68,40),(1532,376,58,34)])
verde=(h>=30)&(h<86)&(s>70)&~CAMI; fol=verde&ARV; gr=verde&~ARV&~(CAST&(np.mgrid[0:H,0:W][0]<150))
azul=(h>=84)&(h<130)&(s>45); agua=(azul|((s<=60)&(v>150)))&AGP; rest=~(verde|CAMI|CAST|agua)
disc=el([(x,y,46,28) for x,y in((484,315),(725,343),(900,392),(1035,315),(1197,283),(1380,248),(247,432))]); BAND=po((85,455),(85,300),(200,315),(200,370),(160,380),(160,455))|el([(438,418,44,38),(362,447,36,28),(1470,263,26,18),(1472,458,24,18)])|po((1215,500),(1215,410),(1320,410),(1320,500))
nuv=rest&(s<75)&(v>150)&~BAND&~disc&((np.mgrid[0:H,0:W][0]<170)|(np.mgrid[0:H,0:W][1]<190)|((np.mgrid[0:H,0:W][0]>505)&(np.mgrid[0:H,0:W][1]<330))|(np.mgrid[0:H,0:W][1]>1390))
enc=rest&(h<30)&(s>50)&~BAND&~disc&~nuv&~ILHA; CEUC=azul&(CAST|BAND|ILHA)&(h>96)&(h<124)&(s>105)&(np.mgrid[0:H,0:W][0]<330); ceu=(rest&azul&~nuv&~BAND&~disc)|CEUC
def hx(c): return np.array([int(c[i:i+2],16) for i in(4,2,0)],np.float32)
def rampa(o,m,cs,f=1.):
    if not m.any(): return
    g=B0[m].astype(np.float32)@np.array([.114,.587,.299],np.float32); a,b=np.percentile(g,[2,98]); t=np.clip((g-a)/(b-a+1),0,1); C=np.array([hx(c) for c in cs]); u=t*(len(cs)-1); i=np.clip(u.astype(int),0,len(cs)-2); r=(u-i)[:,None]; o[m]=np.clip(C[i]*(1-r)+C[i+1]*r,0,255)
T=[None,
 dict(gr=['8a5220','c98a3a','eec26a','fff0b4'],enc=['4a1f14','8a3f22','c8713a','f0a860'],ceu=['b0502e','e88a4a','ffc070','ffe8b0'],agua=['0a6a70','1aa8a4','58dcc8','f0fff8'],nuv='ffe6c0',fol=None,cam=None,luz=(1,1,1)),
 dict(gr=['4a86c8','8ec4ee','d2ecfc','ffffff'],enc=['1a2f6a','3560a8','6a9ad8','a8d4f4'],ceu=['2a5aa8','5a9ae0','a0d0f8','e4f6ff'],agua=['123a90','2a72d8','6abcf8','f4fdff'],nuv='f0f8ff',fol=['2a5a9a','6aaade','c8e8fb','ffffff'],cam=['6a4020','b88850','e8c890'],luz=(1.03,1,.97)),
 dict(gr=['0c2a22','1c5238','3c8a4a','86c860'],enc=['140c26','32244e','5a4680','8a74b0'],ceu=['0c0824','241a50','46347c','7a62b4'],agua=['082a30','12544e','2a8a70','a8f0b8'],nuv='7a6cb0',fol=['26103e','5a2484','9a3cc0','e080f0'],cam=['3a2a28','8a6a50','c8a878'],luz=(.82,.68,.70)),
 dict(gr=['1a0e12','3c2024','6a3a34','b06a4a'],enc=['0e080c','2a1418','54282a','8a4a3a'],ceu=['200610','5a1018','a82e1c','f0803a'],agua=['a01c06','e85010','ffa020','fff6a0'],nuv='8a4a48',fol=['4a0e10','a02c14','f0701c','ffd050'],cam=['5a3424','b87a4a','f0c080'],luz=(.72,.78,1.)),
 dict(gr=['2a8a5a','5ec878','a8ec90','eaffc0'],enc=['6a5a60','a8948a','dccab0','fff4dc'],ceu=['3a80d8','70b4f4','b0dcff','f4fbff'],agua=['78a8e8','a8d0fa','dcf0ff','ffffff'],nuv='ffffff',fol=['a03070','e868a0','ffa8cc','ffe8f4'],cam=None,luz=(1.02,1.02,1.02)),
 dict(gr=['2c1670','5a34b4','9468ec','dcc0ff'],enc=['160c3c','34206e','5c3ca4','9470dc'],ceu=['100a34','2a1a68','503098','9060dc'],agua=['0a4a9a','1a90d8','6adcf8','f0ffff'],nuv='9a80e0',fol=['0e4a8a','2090d0','70dcf4','f0ffff'],cam=['6a50a0','c0a8f0','f4ecff'],luz=(1.,.76,.84)),
 dict(gr=['1e2838','465468','8494a8','d0dce8'],enc=['26140e','5a3220','985c34','d89850'],ceu=['0c1222','26324c','4c5e80','8494b4'],agua=['06181e','14444e','2e7c84','a0e8e0'],nuv='8894ac',fol=['4a2a0a','a06a14','e8b030','fff0a0'],cam=None,luz=(.86,.80,.80)),
 dict(gr=['7a1c50','c84484','f58ab8','ffdcec'],enc=['300c30','6a2458','a84888','e080b4'],ceu=['24062c','681a5c','b83c8a','ff90b8'],agua=['26106a','5a34c0','a07cf4','f4e8ff'],nuv='f0a0c8',fol=['5a0a20','b01c38','f04a5c','ffb0a8'],cam=['a87830','f0c860','fff4b8'],luz=(.96,.84,1.))]
# a estrada pintada na arte original sai: o gramado cobre o lugar dela
APAGA=cv2.dilate((CAMI|disc|el([(247,432,66,34),(484,322,46,34),(725,352,50,36),(1197,292,50,40)])).astype(np.uint8),np.ones((5,5)))>0; APAGA&=~po((572,372),(668,372),(668,412),(572,412)); _g=B[420:456,770:890]; _t=np.tile(np.vstack([np.hstack([_g,_g[:,::-1]])]*2),(H//72+2,W//240+2,1))[:H,:W]
B0=B.copy(); B0[APAGA]=_t[APAGA]; gr0=gr|APAGA
N9=['colinas','deserto','gelo','floresta','lava','ceu','cristal','metal','final']
SEC=(1,3,5,7) # estes vem espelhados
def faz(w):
    o=B0.astype(np.float32).copy(); p=T[w]
    if p:
        rampa(o,gr0,p['gr']); rampa(o,enc,p['enc']); rampa(o,ceu,p['ceu']); rampa(o,agua,p['agua'])
        if p['fol']: rampa(o,fol,p['fol'])
        o[nuv]=o[nuv]*hx(p['nuv'])/255; m=(CAST|ILHA|BAND)&~CEUC&~gr0; o[m]=np.clip(o[m]*np.array(p['luz']),0,255)
    o=o.astype(np.uint8)
    p=p or {}; firme=cv2.erode(gr0.astype(np.uint8),np.ones((5,5)))>0; estrada(o,w,firme,[hx(c) for c in(p.get('cam') or ['a06a18','f0b428','ffe684'])],[hx(c) for c in(p.get('enc') or ['5a3018','8a5028','c07a3c','e0a860'])][:3])
    if w: # marcos do mundo
        L=[f[0] for k,f in P5.items() if k.startswith(N9[w]+'_') and f[0].shape[0]>18]; L.sort(key=lambda f:-f.shape[0]); r=np.random.default_rng(w)
        for i,(x,y,alt) in enumerate(((455,250,92),(437,452,74),(1500,215,0),(640,572,86),(1190,214,0),(362,474,50),(545,245,60),(1590,500,64),(120+45,470,52),(1010,190,58),(740,480,48))):
            if not alt or not L: continue
            f=L[(i*3+w)%len(L)]; k=alt/f.shape[0]; f=cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST); hh,ww=f.shape[:2]; x0=x-ww//2; y0=y-hh
            if x0<0 or x0+ww>W or y0<0 or any(x0-26<nx<x0+ww+26 and y0-6<ny<y+34 for nx,ny in ROTAS[w]['n'].values()) or any(x0-12<qx<x0+ww+12 and y0-4<qy<y+12 for q in CONEX for qx,qy in caminho(w,*q)): continue
            cv2.ellipse(o,(x,y-2),(ww//2,5),0,0,360,(o[y-3,x]*.55).astype(int).tolist(),-1); z=o[y0:y,x0:x0+ww]; z[:]=np.where(f[...,3:]>120,f[...,:3],z)
    if w in SEC:
        o=o[:,::-1].copy()
        for x0,y0,x1,y1 in((1208,112,1262,190),(1510,112,1564,190),(128,318,200,372)): z=o[y0:y1,W-x1:W-x0]; z[:]=z[:,::-1].copy()
    return o
def dados(w):
    F=(lambda x:W-1-x) if w in SEC else (lambda x:x); NO=ROTAS[w]['n']; R=[(a,b,caminho(w,a,b)) for a,b in CONEX]
    r=np.random.default_rng(3); ys,xs=np.where(agua&(np.mgrid[0:H,0:W][0]>395)&~((np.mgrid[0:H,0:W][1]>985)&(np.mgrid[0:H,0:W][1]<1120)&(np.mgrid[0:H,0:W][0]<540))); k=r.choice(len(ys),150,False)
    Q=[(int(x),y0,y1) for x0,x1,y0,y1 in((768,832,232,335),(1008,1088,428,535),(965,1090,215,300)) for x in r.integers(x0,x1,16)]
    return dict(nos={str(k):[F(x),y] for k,(x,y) in NO.items()},trilhas=[dict(a=a,b=b,p=[[round(float(F(x)),1),round(float(y),1)] for x,y in p]) for a,b,p in R],agua=[[int(F(xs[i])),int(ys[i])] for i in k],quedas=[[F(x),a,b] for x,a,b in Q],luz=[[F(1297),158],[F(1463),158],[F(1380),185],[F(1265),470]],esp=w in SEC)
def previa():
    for w in range(9):
        o=cv2.imread(f'mk{w}.png'); F=(lambda x:W-1-x) if w in SEC else (lambda x:x)
        for k,(x,y) in ROTAS[w]['n'].items(): cv2.circle(o,(F(x),y),15,(40,40,220) if k<=10 else ((40,180,40) if k!=14 else (200,120,20)),-1); cv2.putText(o,str(k),(F(x)-10,y+6),0,.55,(255,255,255),2)
        yield cv2.resize(o,(1000,361),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    D={}
    for w in range(9):
        o=faz(w); cv2.imwrite(f'mk{w}.png',o); cv2.imwrite(f'/tmp/mk.webp',o,[cv2.IMWRITE_WEBP_QUALITY,96]); open(f'../jogo/fundos/mapa_{w+1}.fundo','wb').write(open('/tmp/mk.webp','rb').read()); D[str(w)]=dados(w)
    json.dump(D,open('../jogo/fases/mapas.json','w'),separators=(',',':')); L=list(previa()); L.append(L[0]*0); cv2.imwrite('/tmp/a.png',np.vstack([np.hstack(L[i:i+2]) for i in range(0,10,2)]))

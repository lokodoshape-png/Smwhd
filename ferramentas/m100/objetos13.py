"""objetos altos do mapa viram peças separadas: dá para passar por trás, e só o pé deles bloqueia.
caixa (x0,y0,x1,y1) em 1536x864 ; pé: (cx, cy, rx, ry) elipse sólida; modo: 'obj' passa por trás"""
import cv2,zlib,json,os,numpy as np,sys
J='/home/claude/rw/jogo/'; B='/home/claude/rw/tools/chao_antes13/'; os.makedirs(B,exist_ok=True)
O={1:{'arv1':(622,8,722,112),'arv2':(566,64,662,174),'arv3':(680,64,776,174),'arv4':(1334,30,1494,196),'arv5':(1290,674,1456,854),'arv6':(0,306,70,414),'farol':(900,684,984,850)},
2:{'cq1':(408,284,480,373),'cq2':(558,222,632,304),'cq3':(648,206,722,285),'cq4':(498,392,582,488),'cq5':(1056,310,1130,394),'cq6':(0,664,60,772),'tenda':(46,712,250,862)},
3:{'gelo':(352,362,536,530),'cabana':(136,566,292,740),'pin1':(0,532,84,828),'pin2':(72,680,170,852)},
4:{'lamp':(796,332,832,398),'poco':(534,432,656,542),'cog1':(958,592,1150,804),'cog2':(1136,538,1382,804),'cog3':(818,704,896,780),'cog4':(942,710,1008,784),'cog5':(1108,698,1188,798),'cog6':(1294,690,1394,798),'mansao':(474,14,728,278)},
5:{'dino':(182,538,380,714),'estatua':(268,122,302,168),'poste':(930,582,948,648)},
6:{'a1':(556,346,612,410),'a2':(716,346,774,410),'a3':(1296,294,1374,390),'r1':(76,550,166,642),'r2':(146,498,234,588),'r3':(874,548,962,640),'r4':(920,582,1010,676),'templo':(890,10,1066,238),'fonte':(600,372,716,476)},
7:{'vagao':(466,398,668,478),'pote':(1298,576,1400,664)},
8:{'rel':(98,0,288,350),'cupula':(68,556,330,792),'fabrica':(832,66,1106,312),'m1':(466,662,524,714),'m2':(804,332,850,372),'m3':(1322,196,1368,248),'m4':(1338,652,1386,708),'caixa':(1392,172,1484,298)},
10:{'torre':(924,20,1010,428),'mini':(738,462,782,580)}}
LOTE='lote' # lápides, uma peça por pedra
for y0,xs in((582,(100,148,198,248,290)),(640,(100,148,198,248,300)),(700,(100,150,198,248,300))):
    for x in xs: O[4][f'lap{x}_{y0}']=(x-2,y0,x+34,y0+46)
for x,y in((388,642),(384,696),(568,698),(616,698),(664,698),(712,698)): O[4][f'lap{x}_{y}']=(x-2,y,x+40,y+50 if y!=642 else y+44)
def corta(a,bx,mundo):
    x0,y0,x1,y1=[v*2 for v in bx]; h,w=a.shape[:2]; p=16; X0,Y0,X1,Y1=max(0,x0-p),max(0,y0-p),min(w,x1+p),min(h,y1+p); R=a[Y0:Y1,X0:X1]; m=np.full(R.shape[:2],cv2.GC_BGD,np.uint8); m[y0-Y0:y1-Y0,x0-X0:x1-X0]=cv2.GC_PR_FGD
    if x0==0: m[:,:]=np.where(np.indices(m.shape)[1]<x1-X0,m,m); m[y0-Y0:y1-Y0,0:x1-X0]=cv2.GC_PR_FGD
    b=np.zeros((1,65)); f=np.zeros((1,65)); cv2.grabCut(R,m,None,b,f,7,cv2.GC_INIT_WITH_MASK); M=((m==1)|(m==3)).astype(np.uint8); M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((7,7))); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3))); n,l,s,_=cv2.connectedComponentsWithStats(M); g=[k for k in range(1,n) if s[k,4]>.04*s[1:,4].max()] if n>1 else []; return X0,Y0,R,np.isin(l,g)
FAIXA={'tenda':.42,'cabana':.42,'farol':.24,'mansao':.42,'templo':.42,'rel':.24,'cupula':.5,'fabrica':.42,'caixa':.4,'dino':.22,'fonte':.66,'poco':.55,'gelo':.34,'vagao':.42,'pote':.5,'estatua':.35,'poste':.1,'lamp':.14}
faixa=lambda k:FAIXA.get(k,.34 if k.startswith('lap') else (.5 if k[0]=='m' and k[1:].isdigit() else .11))
if __name__=='__main__':
    META={}; pan=[]
    for w,D in O.items():
        a=cv2.imdecode(np.frombuffer(open(J+f'fundos/vale_{w}.fundo','rb').read(),np.uint8),1); H,W=a.shape[:2]; f=J+f'fundos/vale_{w}_g.fundo'; b=B+f'vale_{w}_g.fundo'
        if not os.path.exists(b): open(b,'wb').write(open(f,'rb').read())
        G=np.frombuffer(zlib.decompress(open(b,'rb').read()),np.uint8).reshape(288,512).copy(); G0=G.copy(); S=np.zeros((H,W),bool); pe=np.zeros((288,512),np.uint8); area=np.zeros((288,512),bool); C=[]
        for k,bx in D.items():
            X,Y,R,M=corta(a,bx,w)
            if not M.any(): print('vazio',w,k); continue
            if k=='cq1': M[:,:]=M&~((np.indices(M.shape)[1]<34)&(np.indices(M.shape)[0]>M.shape[0]*.62))
            if k in('arv1','r1'): M[int(M.shape[0]*.60):,int(M.shape[1]*.66):]=False
            if k=='r3': M[int(M.shape[0]*.52):,int(M.shape[1]*.62):]=False
            ys,xs=np.nonzero(M); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; Z=np.dstack([R,(M*255).astype(np.uint8)])[y0:y1,x0:x1]; C.append((k,X+x0,Y+y0,Z)); m=np.zeros((H,W),np.uint8); m[Y+y0:Y+y1,X+x0:X+x1]=Z[...,3]; S|=m>0
            if w!=10:
                q=m.copy(); q[:int(Y+y1-(y1-y0)*faixa(k))]=0; q=cv2.resize(q,(512,288),interpolation=cv2.INTER_AREA)>70; pe|=cv2.dilate(q.astype(np.uint8),np.ones((3,3),np.uint8)); c=[int(v/3) for v in bx]; area[max(0,c[1]-6):c[3]+7,max(0,c[0]-6):c[2]+7]=True
        if w!=10:
            s_=cv2.resize(S.astype(np.uint8)*255,(512,288),interpolation=cv2.INTER_AREA)>40; pq=cv2.resize(a,(512,288),interpolation=cv2.INTER_AREA).astype(np.float32); v=((G>0)&~s_).astype(np.float32); n=cv2.blur(v,(41,41))+1e-4; med=np.dstack([cv2.blur(pq[...,q]*v,(41,41))/n for q in range(3)]); chao=(np.abs(pq-med).max(-1)<34)&(n>.03)&~s_ | (G>0)&~s_
            fora=(~s_).astype(np.uint8); d,l=cv2.distanceTransformWithLabels(1-fora,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); L=np.zeros(l.max()+1,bool); ys,xs=np.nonzero(fora); L[l[ys,xs]]=chao[ys,xs]; bom=L[l]; val=(G>0).astype(np.uint8); d,l=cv2.distanceTransformWithLabels(1-val,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); L=np.zeros(l.max()+1,np.uint8); ys,xs=np.nonzero(val); L[l[ys,xs]]=G[ys,xs]; perto=L[l]
            bom=cv2.morphologyEx(bom.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0; yy,xx=np.mgrid[0:288,0:512]; area=area&(((xx-290/3)/(128/3))**2+((yy-675/3)/(72/3))**2<1) if w==5 else area; z=area&bom&(G==0); G[z]=perto[z]&127; G[pe>0]=0; n,l,st,_=cv2.connectedComponentsWithStats((G>0).astype(np.uint8),connectivity=4); k=1+np.argmax(st[1:,4]); G[l!=k]=0
        vj=json.load(open(J+'fases/vales.json')); nos=vj[str(w)]['nos']; ruim=[q for q,p in nos.items() if q!='99' and not G[min(287,int(p[1]/4)),int(p[0]/4)] and G0[min(287,int(p[1]/4)),int(p[0]/4)]]
        print(w,'peças',len(C),'abriu',int(((G>0)&(G0==0)).sum()),'fechou',int(((G==0)&(G0>0)).sum()),'portal tapado',ruim); open(f,'wb').write(zlib.compress(G.tobytes(),9))
        LW=2048; x=y=1; lin=0; pos=[]
        for k,X,Y,Z in sorted(C,key=lambda c:-c[3].shape[0]):
            h,q=Z.shape[:2]
            if x+q+1>LW: x=1; y+=lin+1; lin=0
            pos.append((k,X,Y,x,y,Z)); x+=q+1; lin=max(lin,h)
        A=np.zeros((y+lin+1,max(p[3]+p[5].shape[1] for p in pos)+1,4),np.uint8); META[w]=[]
        for k,X,Y,x,y,Z in pos:
            h,q=Z.shape[:2]; A[y:y+h,x:x+q]=Z; g=cv2.resize(Z[...,3],(max(1,q//12),max(1,h//12)),interpolation=cv2.INTER_AREA)>110; base=(Y+h-h*min(.16,faixa(k)*.5))/1.5; META[w].append(dict(n=k,x=round(X/1.5,1),y=round(Y/1.5,1),w=round(q/1.5,1),h=round(h/1.5,1),b=round(base,1),q=[x,y,q,h],g=[''.join('1' if c else '0' for c in r) for r in g]))
        cv2.imwrite(J+f'arte/mapa/obj_{w}.png',A)
        t=cv2.resize(a,(1024,576)); mm=cv2.resize((G>0).astype(np.uint8),(1024,576),interpolation=0); t[mm>0]=(t[mm>0]*.7+np.array([0,255,0])*.3).astype(np.uint8); nv=cv2.resize(((G>0)&(G0==0)).astype(np.uint8),(1024,576),interpolation=0); t[nv>0]=(t[nv>0]*.6+np.array([255,160,0])*.4).astype(np.uint8); cv2.imwrite(f'/tmp/g{w}.png',t)
    json.dump(META,open(J+'arte/mapa/objetos.json','w'),separators=(',',':'))

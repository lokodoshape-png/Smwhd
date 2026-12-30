"""abre os vales: afasta as fases dentro do proprio terreno, espalha vida entre elas e mede tudo -> fases/vales.json"""
import json,zlib,math,heapq,numpy as np,cv2
J='/home/claude/rw/jogo/'; V=json.load(open('/home/claude/m100/vales_antes.json')); M=json.load(open(J+'arte/sprites.json')); LG,AG=512,288; U=1/1.75 # um portal ocupa isto no mapa novo
def abre(n): return np.frombuffer(zlib.decompress(open(J+f'fundos/{n}.fundo','rb').read()) if True else b'',np.uint8)
VIDA={1:[('colinas_deco',0),('colinas_flor1',0),('colinas_flor2',0),('colinas_samambaia',0)],2:[('deserto_cacto',1),('deserto_deco',0)],3:[('gelo_pinheiro',1),('gelo_pinheiro',1),('gelo_pedra',1),('gelo_deco',0),('gelo_deco',0)],4:[('sombra_cog',0),('sombra_cog',0),('sombra_deco',1)],5:[('lava_deco',0),('pedra_deco',0)],6:[('colinas_flor2',0),('colinas_flor1',0),('ceu_deco',0)],7:[('cristal_deco',0),('sombra_cog',0)],8:[('',0)],9:[('',0)],10:[('',0)],11:[]} # so o que nasce no lugar; objeto so entra em cena com dono
from cenas import C as CENA,LUGAR,LMON
from scipy.optimize import linear_sum_assignment
MOLE={'colinas_deco','colinas_flor1','colinas_flor2','colinas_samambaia','sombra_cog','ceu_deco','deserto_deco','gelo_deco','cristal_deco','lava_deco','sombra_abobora','pedra_deco'}
QT={1:26,2:15,3:20,4:20,5:9,6:14,7:14,8:5,9:5,10:5,11:0} # limpo, mas nao vazio
def rota(ok,a,b):
    A=(int(a[0]/8),int(a[1]/8)); B=(int(b[0]/8),int(b[1]/8)); H,W=ok.shape; D={A:0}; P={}; q=[(0,A)]
    while q:
        d,c=heapq.heappop(q)
        if c==B: break
        if d>D[c]: continue
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                n=(c[0]+dx,c[1]+dy)
                if (dx or dy) and 0<=n[0]<W and 0<=n[1]<H and (ok[n[1],n[0]] or n==B): 
                    nd=d+math.hypot(dx,dy)
                    if nd<D.get(n,1e9): D[n]=nd; P[n]=c; heapq.heappush(q,(nd,n))
    r=[]; c=B
    while c in P: r.append((c[0]*8+4,c[1]*8+4)); c=P[c]
    return r
ORD={1:['mon1_1','mon1_0','mon1_3','mon1_2'],2:['mon2_0','mon2_3','mon2_1','mon2_2'],3:['mon3_1','mon3_3','mon3_2'],4:['mon4_1','mon4_0','mon4_3','mon4_2'],5:['mon5_2','mon5_0','mon5_3','mon5_1'],6:['mon6_2','mon6_1','mon6_0','mon6_3'],7:['mon7_3','mon7_1','mon7_0','mon7_2'],8:['mon8_0','mon8_1','mon8_3','mon8_2'],9:['mon9_3','mon9_0','mon9_2','mon9_1'],10:['mon10_1','mon10_0','mon10_3','mon10_2'],11:[]}
rel=[]
for w in range(1,12):
    m=V[str(w)]; g0=abre(f'vale_{w}_g').reshape(AG,LG); g=g0&127; gelo=g0>127; n={int(k):list(v) for k,v in m['nos'].items()}; fixo={22,23,24,99}; liv=(g>0).astype(np.uint8)
    dist=cv2.distanceTransform(liv,cv2.DIST_L2,5)*4 # folga ate o que nao se pisa, em unidades
    # chao limpo: longe de coisas pintadas (esqueleto, trilho, tumulo, poco)
    im=cv2.imdecode(np.fromfile((f'/home/claude/m100/orig/{w}.webp' if __import__('os').path.exists(f'/home/claude/m100/orig/{w}.webp') else J+f'fundos/vale_{w}.fundo'),np.uint8),0).astype(np.float32); im=cv2.GaussianBlur(im,(0,0),1.5); mu=cv2.blur(im,(45,31)); sd=np.sqrt(np.maximum(cv2.blur(im*im,(45,31))-mu*mu,0))[2::4,2::4]; lm=np.percentile(sd[liv>0],58); limpo=sd<=lm
    cor=cv2.GaussianBlur(cv2.imdecode(np.fromfile((f'/home/claude/m100/orig/{w}.webp' if __import__('os').path.exists(f'/home/claude/m100/orig/{w}.webp') else J+f'fundos/vale_{w}.fundo'),np.uint8),1),(0,0),6)[2::4,2::4].astype(int); verde=cv2.erode((cor[...,1]>cor[...,2]+12).astype(np.uint8),np.ones((11,15),np.uint8))>0
    antes=min((math.dist(n[a],n[b]) for a in n for b in n if a<b and a!=24 and b!=24))
    if w<11:
        for _ in range(60):
            pior=sorted((math.dist(n[a],n[b]),a,b) for a in n for b in n if a<b and 24 not in(a,b) and not(a in fixo and b in fixo)); mexeu=False
            for d,a,b in pior[:8]:
                if d>300: break
                for k in sorted((a,b),key=lambda k:(k in fixo,k!=14 and k!=21)):
                    if k in fixo: continue
                    ks=[k] if (g==k).any() else [int(g[int(n[k][1]/4),int(n[k][0]/4)])]
                    ys,xs=np.nonzero((np.isin(g,ks))&(dist>(62 if k==21 else 34)))
                    if not len(xs): ys,xs=np.nonzero((np.isin(g,ks))&(dist>26))
                    if not len(xs): continue
                    X,Y=xs*4+2,ys*4+2; ot=np.array([n[j] for j in n if j!=k and (j!=24 or k==21)]); D=np.sqrt(((X[:,None]-ot[:,0])**2)+((Y[:,None]-ot[:,1])*1.15)**2).min(1); D=np.minimum(D,330)-.10*np.hypot(X-V[str(w)]['nos'][str(k)][0],Y-V[str(w)]['nos'][str(k)][1]); D-=np.where(limpo[ys,xs],0,55); D[(Y<110)|(Y>1120)|(X<140)|(X>1908)]=-1
                    i=D.argmax(); at=min(math.dist(n[k],o) for o in ot)
                    p=[int(X[i]),int(Y[i])]; nv=min(math.dist(p,o) for o in ot)
                    if nv>at+12: n[k]=p; mexeu=True; break
                if mexeu: break
            if not mexeu: break
    dep=min((math.dist(n[a],n[b]) for a in n for b in n if a<b and a!=24 and b!=24))
    # enfeites que brotam: perto da fase deles, sem encostar em portal
    ef=[]; YY,XX=np.mgrid[0:AG,0:LG]; XX=XX*4+2; YY=YY*4+2
    for e in m['enf']:
        i=e[0]; tx,ty=LUGAR[w].get(i,(e[1],e[2])); gel=(w,i)==(3,6); ok_=(liv>0)&(dist>15)&(gelo if gel else ~gelo)&(YY<1120)
        for p in n.values(): ok_&=~((np.abs(XX-p[0])<62)&(YY-p[1]>-96)&(YY-p[1]<42))&~((np.abs(XX-p[0])<56)&(p[1]-YY<14)&(p[1]-YY>-30))
        for f in ef: ok_&=np.hypot(XX-f[1],(YY-f[2])*1.2)>66
        c=np.where(ok_,np.hypot(XX-tx,YY-ty),1e9); j=np.unravel_index(c.argmin(),c.shape); ef.append([i,int(XX[j]),int(YY[j]),0]); 
        if c[j]>190: print('   longe do lugar',w,i,round(c[j]))
    ks=[e[3] for e in m['enf']]; CU=np.array([[math.hypot(f[1]-n[k][0],f[2]-n[k][1]) for k in ks] for f in ef]); r_,c_=linear_sum_assignment(CU**1.5) if len(ef) else ([],[])
    for q_,z_ in zip(r_,c_): ef[q_][3]=ks[z_]
    m['nos']={str(k):v for k,v in n.items()}; m['enf']=ef
    # caminho livre entre uma fase e a seguinte
    ok=liv.reshape(AG//2,2,LG//2,2).min((1,3)); cam=np.zeros((AG,LG),np.uint8); seq=[23]+[k for k in range(1,11) if k in n]+[22]; lig=[(a,b) for a,b in zip(seq,seq[1:]) if a in n and b in n]+[(a,21) for a in(2,) if 21 in n]+[(b,min((k for k in range(1,11) if k in n),key=lambda k:math.dist(n[k],n[b]))) for b in(11,12,13,14,21) if b in n]
    comp=[]
    if w<11:
        for a,b in lig:
            r=rota(ok,n[a],n[b]); comp.append((len(r)*8,a,b))
            for x,y in r: cv2.circle(cam,(x//4,y//4),10,1,-1)
    # monumentos: poucos e grandes, cada um com respiro em volta, sem tampar portal nem caminho
    MO=json.load(open(J+'arte/mapa/monumentos.json')); mon=[]; cand=[k for k in ORD.get(w,[])]; YY,XX=np.mgrid[0:AG,0:LG]; XX=XX*4+2; YY=YY*4+2
    for nome in cand:
        q=MO[nome]; meia=q['l']/1.7/1.47/2+8; alt=q['q'][3]/1.7/1.47
        for folga,dn,dm in ((1.0,125,430),(.8,105,330),(.62,90,250),(.45,80,200)) if nome not in LMON else ((.9,112,190),(.7,95,170),(.5,80,150)):
            ok_=(liv>0)&(dist>meia*folga)&(~gelo)&((cv2.erode(limpo.astype(np.uint8),np.ones((9,max(3,int(meia*folga/3)|1)),np.uint8))>0) if folga>.7 else limpo|(folga<.5))&(YY>alt+30)&(YY<1110)&(XX>110)&(XX<1940)
            if w==1: ok_&=cv2.erode(verde.astype(np.uint8),np.ones((9,int(meia/2)|1),np.uint8))>0
            lc=cv2.distanceTransform(1-cam,cv2.DIST_L2,5)*4; ok_&=lc>meia*folga*.8+8
            for p in n.values(): ok_&=(np.hypot(XX-p[0],(YY-p[1])*1.1)>dn)&~((np.abs(XX-p[0])<meia+48)&(YY>p[1])&(YY-p[1]<alt+20))
            for e in ef: ok_&=(np.hypot(XX-e[1],(YY-e[2])*1.2)>78)&~((np.abs(XX-e[1])<meia+30)&(YY>e[2])&(YY-e[2]<alt+20))
            for o in mon: ok_&=np.hypot(XX-o[1],(YY-o[2])*1.2)>dm
            ys,xs=np.nonzero(ok_)
            if len(xs):
                X,Y=xs*4+2,ys*4+2; ot=np.array([list(p) for p in n.values()]+[e[1:3] for e in ef]+[o[1:3] for o in mon]+[o[1:3] for o in mon]); D=np.sqrt((X[:,None]-ot[:,0])**2+(Y[:,None]-ot[:,1])**2).min(1); j=(np.minimum(D,300) if nome not in LMON else np.minimum(D,120)*.4-np.hypot(X-LMON[nome][0],Y-LMON[nome][1])).argmax(); mon.append([nome,int(X[j]),int(Y[j])]); break
        if len(mon)>=(2 if w==5 else 3): break
    if w==11: mon=[['mon11_0',790,700]]
    m['mon']=mon
    for o in mon: q=MO[o[0]]; cv2.ellipse(cam,(o[1]//4,o[2]//4),(int(q['l']/1.7/1.47/2/4)+13,12),0,0,360,1,-1)
    # cenas: objetos com motivo e moradores com rotina, espelhando o lado quando falta chao
    mor=[]; obj=[]; T_=1/1.47
    def cabe(x,y,f=6): gx,gy=int(x/4),int(y/4); return 0<=gx<LG and 0<=gy<AG and liv[gy,gx] and dist[gy,gx]>f and not any(abs(x-p[0])<34 and -72<y-p[1]<16 for p in n.values())
    for nome,mx,my in mon:
        ob,mo=CENA.get(nome,([],[]))
        for t,al,pas,fase in mo:
            for m_,z_ in ((1,1),(-1,1),(1,.72),(-1,.72),(1,.5),(-1,.5)):
                P_=[(mx+p[1]*m_*z_*T_,my+max(p[2]*z_,p[2]-14)*T_) for p in pas if p[0]=='v' and len(p)<5]
                if w==11 or all(cabe(x,y) for x,y in P_): break
            else: print('   sem chao',nome,t); continue
            ps=[]
            for p in pas:
                if p[0]=='v': ps.append(['v',round(p[1]*m_*z_,1),round(max(p[2]*z_,p[2]-14),1),p[3],p[4] if len(p)>4 else 0])
                elif p[0]=='f': ps.append(['f',p[1],p[2],(p[3] if len(p)>3 else 0)*m_,p[4] if len(p)>4 else ''])
                else: ps.append(p)
            q=M[t+'_anda']['q'][0]; mor.append([t+'_anda',mx,my,round(al/(q[3]*M[t+'_anda']['k']*.913),3),ps,fase,nome])
        esp=1
        if mo and 'm_' in dir(): esp=m_
        for t,dx,dy in ob:
            x,y=mx+dx*esp*z_*T_,my+dy*T_
            if cabe(x,y,4): obj.append([t,int(x),int(y),1 if not 'flor' in t else 0,0,0])
            else: print('   sem chao p/ objeto',nome,t)
    m['mor']=mor
    for o in mor:
        for p in o[4]:
            if p[0]=='v': cv2.circle(cam,(int((o[1]+p[1]*T_)//4),int((o[2]+p[2]*T_)//4)),5,1,-1)
    rg=np.random.default_rng(900+w*7); mat=[]; mat+=obj; sem=[]; tipos=VIDA[w]; qt=QT[w]; dl=dist; longe=cv2.distanceTransform(1-cam,cv2.DIST_L2,5)*4
    ys,xs=np.nonzero((liv>0)&(dl>14)&(dl<95)&(cam==0)); tent=0
    while len(mat)<qt+len(obj) and tent<9000 and len(xs):
        tent+=1
        pai=None; viv=[z for z in sem if z[2]<(6 if w in(1,3,4) else 4)]
        if viv and rg.random()<(.62 if w in(1,3,4,7) else .4): pai=viv[rg.integers(len(viv))]; x=pai[0]+rg.normal(0,46); y=pai[1]+rg.normal(0,30) # moitas em grupo
        else: j=rg.integers(len(xs)); x,y=xs[j]*4+2,ys[j]*4+2
        x,y=int(x),int(y); gx,gy=x//4,y//4
        if not(0<=gx<LG and 0<=gy<AG) or cam[gy,gx] or not limpo[gy,gx] or dl[gy,gx]<14 or not liv[gy,gx]: continue
        if any(abs(x-o[1])<MO[o[0]]['l']/1.7/1.47/2+22 and -6<o[2]-y<MO[o[0]]['q'][3]/1.7/1.47+26 for o in mon) or any(abs(x-p[0])<40 and 0<p[1]-y<96 for p in n.values()): continue
        t,sol=tipos[rg.integers(len(tipos))]
        if any(math.hypot(x-p[0],(y-p[1])*1.2)<78 for p in n.values()) or any(math.hypot(x-e[1],(y-e[2])*1.3)<62 for e in ef) or any(math.hypot(x-q[1],(y-q[2])*1.4)<(38 if sol or q[3] else 25) for q in mat): continue
        if (sol and dl[gy,gx]<34) or gelo[gy,gx]: continue
        mat.append([t,x,y,sol,0,0])
        if pai: pai[2]+=1
        else: sem.append([x,y,0])
    # achados: cinco moitas longe da trilha e longe umas das outras escondem moedas
    ach=[]; mo=[i for i,q in enumerate(mat) if not q[3] and i>=len(obj)]
    while len(ach)<5 and mo:
        i=max(mo,key=lambda i:min([longe[mat[i][2]//4,mat[i][1]//4]*1.5]+[math.hypot(mat[i][1]-mat[j][1],mat[i][2]-mat[j][2])*.6 for j in ach])); ach.append(i); mo.remove(i); mat[i][5]=len(ach)
    m['mat']=mat; rel.append((w,round(antes),round(dep),round(antes*.84),round(dep*1.47),len(mat),len(ach),round(np.mean([c[0] for c in comp])*1.47) if comp else 0)); print([o[0][3:] for o in mon],'mundo',w,'menor distancia na tela: antes',rel[-1][3],'px, agora',rel[-1][4],'px | vida',len(mat),'achados',len(ach),'moradores',len(mor),'| caminho medio entre fases',rel[-1][7],'px')
    I=cv2.imdecode(np.fromfile((f'/home/claude/m100/orig/{w}.webp' if __import__('os').path.exists(f'/home/claude/m100/orig/{w}.webp') else J+f'fundos/vale_{w}.fundo'),np.uint8),1)
    for o in mon: cv2.circle(I,(o[1],o[2]),34,(0,0,0),-1); cv2.putText(I,'M',(o[1]-22,o[2]+16),0,1.6,(0,255,255),5)
    for q in mat: cv2.circle(I,(q[1],q[2]),12,(0,0,255) if q[3] else (0,255,255) if q[5] else (255,0,255),-1)
    for k,p in n.items(): cv2.rectangle(I,(int(p[0]-26),int(p[1]-70)),(int(p[0]+26),int(p[1])),(255,255,255),-1); cv2.putText(I,str(k),(p[0]-18,p[1]-25),0,.9,(0,0,0),2)
    for e in ef: cv2.circle(I,(e[1],e[2]),16,(255,120,0),4)
    cv2.imwrite(f'/tmp/es_{w}.jpg',cv2.resize(I,(1024,576)))
json.dump(V,open(J+'fases/vales.json','w'),separators=(',',':'))

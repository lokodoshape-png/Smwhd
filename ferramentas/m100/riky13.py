"""Riky redesenhado (ChatGPT). riky-<forma>-1: parado, andar, correr, pulo; -2: golpe, embaixo, nado, dano/festa; -3: nado para cima, para baixo, escada, pendurado; -4: fala, susto, jogo, lança. 4 linhas x 8."""
import sys,cv2,json,os,numpy as np; sys.path.insert(0,'/home/claude/m100'); sys.path.insert(0,'/home/claude/sk/atelie-de-sprites/scripts'); import atelie as T, chefe13 as C
D=C.D; A=C.A; KU=1.1; ALT={'gigante':1.27,'nuvem':1.06,'submarino':1.02,'mineiro':1.04}; BASE=84.0
MAG={'cabeludo','eletrico'}
def celas(I):
    c=I[3,3].astype(int)
    if c[1]>150 and c[0]<90 and c[2]<90: J=I[...,[1,0,2]].copy(); FU=C.fundo(J); vd=1
    elif c[0]>150 and c[2]>150: FU=C.fundo_m(I); vd=2
    else: FU=C.fundo(I); vd=0
    M=cv2.morphologyEx((~FU).astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); n,l,s,c=cv2.connectedComponentsWithStats(M)
    for i in range(1,n): # dois desenhos encostados: corta na linha (ou coluna) mais fina entre eles
        x,y,w,h,a=s[i]
        for lado,tam,lim in((1,h,I.shape[0]/4*1.35),(0,w,I.shape[1]/8*1.45)):
            if tam>lim and a>9000:
                pr=(l[y:y+h,x:x+w]==i).sum(axis=lado); m0,m1=int(tam*.35),int(tam*.65); k=m0+int(np.argmin(pr[m0:m1])); print('   separa',x,y,w,h,'espessura',pr[k])
                if lado: M[y+k-1:y+k+1,x:x+w][l[y+k-1:y+k+1,x:x+w]==i]=0
                else: M[y:y+h,x+k-1:x+k+1][l[y:y+h,x+k-1:x+k+1]==i]=0
    n,l,s,c=cv2.connectedComponentsWithStats(M); gr=sorted(range(1,n),key=lambda i:-s[i,4])[:32]
    H=I.shape[0]; ys=sorted(gr,key=lambda i:c[i,1]); L=[sorted(ys[q*8:q*8+8],key=lambda i:c[i,0]) for q in range(4)]; ch=[g for z in L for g in z]; dono=np.zeros(n,int)-1
    for i in range(1,n):
        if i in ch: dono[i]=ch.index(i); continue
        if s[i,4]<14: continue
        b=s[i]; d=[max(0,s[g,0]-(b[0]+b[2]),b[0]-(s[g,0]+s[g,2]))+1.6*max(0,s[g,1]-(b[1]+b[3]),b[1]-(s[g,1]+s[g,3])) for g in ch]; k=int(np.argmin(d)); dono[i]=k if d[k]<40 else -1
    print('   corpos',s[ch][:,4].min(),s[ch][:,4].max())
    O=[]
    for q in range(32):
        Z=np.dstack([I[...,:3],(np.isin(l,[i for i in range(1,n) if dono[i]==q])*255).astype(np.uint8)]); O.append((C.tira_verde(Z) if vd==1 else (C.tira_mag(Z) if vd==2 else Z),s[ch[q]]))
    return [O[r*8:r*8+8] for r in range(4)]
# pose: (folha, linha, quadros, âncora). pe=pé no chão, mc=centro do corpo e pé, bola=centro, agua=meio do corpo, mao=mão no alto
P={'parado':(1,0,range(8),'pe'),'anda':(1,1,range(8),'mc'),'corre':(1,2,range(8),'mc'),'pula':(1,3,(1,2,3),'ar'),'cai':(1,3,(4,5,6),'ar'),'pousa':(1,3,(7,0),'pe'),
 'combo':(2,0,range(8),'pe'),'agacha':(2,1,(0,1,2,3),'mc'),'desliza':(2,1,(4,5),'mc'),'bunda':(2,1,(6,7),'mc'),'nada':(2,2,range(8),'agua'),'dano':(2,3,(0,1),'mc'),'morte':(2,3,range(6),'mc'),'festa':(2,3,(6,7),'mc'),
 'sobe_n':(3,0,range(8),'agua'),'desce_n':(3,1,range(8),'agua'),'escada':(3,2,range(8),'mc'),'pendura':(3,3,range(6),'mao'),'parede':(3,3,(6,),'mc'),'salto2':(3,3,(7,7),'bola'),
 'fala':(4,0,range(8),'pe'),'susto':(4,1,range(8),'pe'),'joga':(4,2,range(8),'pe'),'lanca':(4,3,range(4),'pe'),'transf':(4,3,range(4,8),'pe')}
# transformações: tudo em duas folhas. A: 3 parado + embaixo / andar / correr / pulo. B: golpe da forma / nado / nado para cima / dano, queda, festa, beirada, parede
PF={'parado':(1,0,(0,1,2,1),'pe'),'agacha':(1,0,(3,3,4,5),'mc'),'desliza':(1,0,(6,6),'mc'),'bunda':(1,0,(7,7),'mc'),'anda':(1,1,range(8),'mc'),'corre':(1,2,range(8),'mc'),'pula':(1,3,(1,2,3),'ar'),'cai':(1,3,(4,5,6),'ar'),'pousa':(1,3,(7,0),'pe'),'salto2':(1,3,(3,3),'bola'),
 'golpe':(2,0,range(8),'pe'),'nada':(2,1,range(8),'agua'),'sobe_n':(2,2,range(8),'agua'),'dano':(2,3,(0,1),'mc'),'morte':(2,3,(0,1,2,2,3,3),'mc'),'festa':(2,3,(4,5),'mc'),'pendura':(2,3,(6,)*6,'mao'),'parede':(2,3,(7,),'mc')}
# formas pelo Gemini com as poses do Riky como guia (guia13.py): gm-<forma>-A/B/C
PG={'parado':(1,0,(0,1,2,1),'pe'),'agacha':(1,0,(3,3,4,5),'mc'),'desliza':(1,0,(6,6),'mc'),'bunda':(1,0,(7,7),'mc'),'anda':(1,1,range(8),'mc'),'corre':(1,2,range(5),'mc'),'salto2':(1,2,(5,5),'bola'),'parede':(1,2,(6,),'mc'),
 'pula':(1,3,(1,2,3),'ar'),'cai':(1,3,(4,5,6),'ar'),'pousa':(1,3,(7,0),'pe'),'nada':(2,0,range(8),'agua'),'sobe_n':(2,1,range(8),'agua'),'desce_n':(2,2,range(8),'agua'),'dano':(2,3,(0,1),'mc'),'morte':(2,3,range(6),'mc'),'festa':(2,3,(6,7),'mc'),
 'combo':(3,0,range(8),'pe'),'escada':(3,1,range(8),'mc'),'pendura':(3,1,(4,5,6,4,7,7),'mao'),'lanca':(3,2,range(4),'pe'),'transf':(3,2,range(4,8),'pe'),'fala':(3,3,range(8),'pe')}
GM={'nuvem','submarino','blindado','cabeludo','rickanjo','mineiro'}
def le_gm(b,f):
    p=D+f'gm-{b}-{"ABC"[f-1]}.jpeg'
    return cv2.resize(cv2.imread(p),(1536,1024),interpolation=cv2.INTER_CUBIC) if f<4 and os.path.exists(p) else None
if __name__=='__main__':
    J=json.load(open(A+'sprites.json')); V=[]
    for b in sys.argv[1:]:
        S={}
        for f in(1,2,3) if b in GM else ():
            I=le_gm(b,f)
            if I is not None: print(b,'gemini',f); S[f]=celas(I)
        if b=='mineiro' and os.path.exists(D+'riky-mineiro-2.png'): S[5]=celas(T.le(D+'riky-mineiro-2.png')); PG['golpe']=(5,0,range(8),'pe')
        elif b=='blindado': PG['golpe']=(3,0,(0,0,2,2,2,3,1,7),'pe')
        else: PG.pop('golpe',None)
        for f in(1,2,3,4) if b not in GM else ():
            p=D+f'riky-{b}-{f}.png'
            if os.path.exists(p): print(b,f); S[f]=celas(T.le(p))
        ref=np.median([q[3] for _,q in S[1][0][:8 if b=='ricky' else 3]]); esc=BASE*ALT.get(b,1)/ref/KU; CC=[]; X=Y=2; lin=0; LW=2048; cache={}; res={}
        for nome,(f,r,qs,an) in (P if b=='ricky' else (PG if b in GM else PF)).items():
            if nome=='pendura' and b in GM and 3 not in S: f,r,qs=1,2,(7,)*6
            if f not in S: continue
            chao=max(q[1]+q[3] for _,q in S[f][r]); Q=[]
            for i in (qs if not (b=='gigante' and nome=='cai') else (5,5,6)):
                Z,q=S[f][r][i]
                if nome=='escada' and i>3: Z,q=S[f][r][i-4]; Z=Z[:,::-1].copy(); q=np.array([Z.shape[1]-q[0]-q[2],*q[1:]]) # a outra metade do ciclo é o espelho: troca de mão e de perna
                if nome=='salto2' or b in GM and nome=='corre' or b=='gigante' and nome=='cai': Z=Z.copy(); fora=np.ones(Z.shape[:2],bool); fora[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]=False; Z[fora,3]=0
                ys,xs=np.nonzero(Z[...,3]); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; a=Z[...,3]>0; co=np.zeros_like(a); co[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]=a[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]
                ck=(f,r,i,nome=='escada')
                if ck not in cache:
                    G=T.pixel(Z[y0:y1,x0:x1],max(6,(y1-y0)*esc),36,True); h,w=G.shape[:2]
                    if X+w+2>LW: X=2; Y+=lin+2; lin=0
                    cache[ck]=(X,Y,w,h); CC.append((X,Y,G)); X+=w+2; lin=max(lin,h)
                gx,gy,w,h=cache[ck]; k=h/(y1-y0); py=q[1]+q[3]; mc=np.nonzero(co)[1].mean()
                if an=='pe': t=int(q[1]+q[3]*.9); fx=np.nonzero(co[t:q[1]+q[3]])[1]; cx=(fx.min()+fx.max())/2; cx=mc if chao-py>14 else cx; py=chao if chao-py>14 else py
                else: cx=mc
                if an=='mc' and chao-py>10: py=chao
                ay=(py-y0)*k; ax=(cx-x0)*k
                if an=='bola': ay=h/2; ax=w/2
                if an=='agua': ay=h/2+46/KU
                if an=='ar': ay=max(ay,h/2+40/KU)
                if an=='mao': tp=np.nonzero(co[q[1]:q[1]+6])[1]; ax=(tp.mean()-x0)*k; ay=3
                Q.append([gx,gy,w,h,round(float(ax),1),round(float(ay),1)])
            res[nome]=Q
        O=np.zeros((Y+lin+2,LW,4),np.uint8)
        for x,y,Z in CC: O[y:y+Z.shape[0],x:x+Z.shape[1]]=Z
        fo='riky13_'+b; cv2.imwrite(A+fo+'.png',O); print(O.shape)
        ORD={'ricky':(1,5,0,2,3),'capa':(0,7,2,4,3),'ninja':(7,5,4,2,3),'gelo':(7,5,0,2,3),'eletrico':(2,6,0,3,4),'gigante':(6,5,0,2,3),'mineiro':(2,0,6,3)} # a corrida que veio repetia o apoio: chega, apoia, empurra, voa, voa
        if b in ORD and b not in GM and len(res.get('corre',[]))==8: res['corre']=[res['corre'][i] for i in ORD[b]]
        if b=='mineiro' and b not in GM and 'nada' in res: res['nada']=[res['nada'][i] for i in(1,2,3,3,4,5,6,0)]; res['sobe_n']=[res['sobe_n'][i] for i in(2,3,3,4,5,5,0,1)] # folha do Gemini: os quadros vieram fora de ordem
        for k_ in [k_ for k_ in J if k_.startswith(f'r13_{b}_') and k_!='r13_capa_giro' and k_[len(b)+5:] not in res]: del J[k_] # folha refeita: nada pode apontar para o desenho antigo
        for nome,Q in res.items():
            J[f'r13_{b}_{nome}']={'folha':fo,'k':KU,'q':Q}
            if b=='ricky': J['r13_mini_'+nome]={'folha':fo,'k':KU*.56,'q':Q}
            if b=='ricky' and nome in('parado','anda','corre','festa','fala','susto','joga','pula','cai'): J['ricky_'+nome]={'folha':fo,'k':KU,'q':Q}
        cel=120; R=np.full((cel*len(res),cel*8,3),(110,80,70),np.uint8)
        for n,(k,Q) in enumerate(res.items()):
            for i,a in enumerate(Q):
                Z=O[a[1]:a[1]+a[3],a[0]:a[0]+a[2]]; x=int(i*cel+cel/2-a[4]); y=int(n*cel+cel-14-a[5]) if k not in('pendura','salto2') else int(n*cel+20 if k=='pendura' else n*cel+cel/2-a[5])
                for yy,xx in zip(*np.nonzero(Z[...,3])):
                    if 0<=y+yy<R.shape[0] and 0<=x+xx<R.shape[1]: R[y+yy,x+xx]=Z[yy,xx,:3]
            R[n*cel+cel-14]=(170,150,140); R[n*cel:n*cel+cel,60::cel]=R[n*cel:n*cel+cel,60::cel]//4*3+40; cv2.putText(R,k,(2,n*cel+12),0,.4,(0,255,255),1)
        V.append(R)
    json.dump(J,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); cv2.imwrite('/tmp/k.png',np.hstack([cv2.copyMakeBorder(v,0,max(z.shape[0] for z in V)-v.shape[0],0,8,0) for v in V]))

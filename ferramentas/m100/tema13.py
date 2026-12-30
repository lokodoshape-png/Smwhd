"""obstáculos com a cara de cada mundo: líquido mortal animado, espinhos, chão que corre, blocos que piscam, canhões e munição"""
import numpy as np,cv2,json,glob,os
A='/home/claude/rw/jogo/arte/'; W=json.load(open(A+'mundos.json')); he=lambda s:np.array([int(s[i:i+2],16) for i in (4,2,0)],np.uint8); TAU=2*np.pi
def corpo(m): x,y,_,_=W[str(m)]['corpo']; return cv2.imread(A+f'mundo_{m}.png')[y*3:y*3+192,x*3:x*3+288][1::3,1::3]
# paleta: fundo, sombra, meio, claro, brilho, fio da crista
LIQ={1:('lama','2e1a10 4a2c18 6a4224 8c5c34 b08048 d8b078'),2:('areia','8a5018 b06c24 d08c34 e8ac4c f6cc74 ffeaa8'),3:('agua','0a2050 123c7c 1c62a8 3a94d0 8cd4f0 f4ffff'),4:('pantano','102410 1c4418 34701c 5ca420 9cdc34 e4ff9c'),
     5:('lava','5a0c08 a02008 dc4a08 fc8414 ffc030 fff4a0'),6:('nuvem','2a2450 40386c 5c5490 827cb8 b0b0e0 f4f4ff'),7:('cristal','30084c 641080 a820a8 e044c8 ff94e8 e4ffff'),8:('metal','40180c 7c2c10 c85818 f49430 ffd070 fffce0'),
     9:('lava','30040c 680818 a81020 e02c30 ff6c4c ffd0a0'),10:('neon','060a30 0c1c60 1040a0 1488d8 30dcf4 e0ffff')}
FR=12; LW=64
def onda(x,t,k): a={'areia':.8,'lama':1.0,'neon':1.5,'nuvem':2.2}.get(k,2.0); return np.round(a*np.sin(TAU*(x/64*1+t))+a*.7*np.sin(TAU*(x/64*3-t*2)+1.3)).astype(int)
def campo(k,h,t,y0=0):
    y,x=np.mgrid[y0:y0+h,0:LW].astype(float); X=TAU*x/64; Y=TAU*y/64; T=TAU*t
    if k in('areia','lama'): # correntes deitadas que se dobram e somem para baixo
        v=np.sin(Y*5+1.2*np.sin(X+T)+.8*np.sin(2*X-T))+.55*np.sin(3*Y+2*X+1.4*np.sin(X-T))
    elif k=='neon': v=1.5*np.sin(X*4+.6*np.sin(Y*2+T))*np.sin(Y*4-2*T)
    elif k=='nuvem': v=1.1*np.sin(X*2+1.3*np.sin(Y+T))+1.0*np.sin(Y*2+1.2*np.sin(X*2-T))
    else: # massa viva: veias claras que se torcem e derivam para o lado
        a=X+.9*np.sin(2*Y+T)+.5*np.sin(X*2-T); b=2*Y+1.1*np.sin(X+T)+.6*np.sin(3*X+Y); v=2.0-2.6*np.abs(np.sin(a*1.0+.9*np.sin(b)))-.9*np.abs(np.sin(b+1.1*np.cos(a)))+.25*np.sin(4*X+2*Y+T)
    return v
def pinta(v,k,P,dep):
    q=np.digitize(v-dep,[-1.05,-.15,.75,1.35] if k not in('neon',) else [-.6,.1,.75,1.25]); return P[np.clip(q,0,4)]
def liquido(m):
    k,ps=LIQ[m]; P=np.stack([he(c) for c in ps.split()]); O=[]; g=np.random.default_rng(m)
    bo=[(int(g.integers(5,59)),int(g.integers(9,24)),float(g.random()),int(g.integers(2,5))) for _ in range(5)]
    for f in range(FR):
        t=f/FR; h=onda(np.arange(LW),t,k)+6; topo=np.zeros((32,LW,4),np.uint8); y=np.mgrid[0:32,0:LW][0]
        body=pinta(campo(k,32,t),k,P,-.55+.02*y); S=topo; S[...,:3]=body; S[...,3]=255
        for x in range(LW):
            c=h[x]; S[:c,x]=0; S[c:c+5,x,:3]=P[4] if k!='neon' else P[4]; S[c:c+2,x,:3]=P[5]; S[c+5:c+7,x,:3]=P[3]
            if k in('areia','lama') : S[c+1:c+3,x,:3]=P[4]; S[c+3:c+6,x,:3]=P[3]
            if (x+f*3)%23<5 and k not in('areia',): S[c+2:c+4,x,:3]=P[5]
        if k=='agua': # placas de gelo boiando
            for cx,wd in ((14,11),(45,8)):
                for x in range(cx-wd,cx+wd):
                    c=h[x%64]-2; e=abs(x-cx)/wd; d=int(6*(1-e*e))+1; S[c:c+d+1,x%64]=[*he('1c4c84'),255]; S[c:c+d,x%64]=[*he('c4ecfc'),255]; S[c:c+2,x%64]=[*he('ffffff'),255]
        for bx,by,fa,r in bo: # bolhas: incham, furam a crista e estouram
            u=(t+fa)%1; yy=int(by+8-u*(by+8-h[bx])); R=max(1,int(round(r*min(1,u*1.6)))) if u<.86 else r
            if k in('neon','nuvem'): continue
            if u<.86: cv2.circle(S,(bx,yy),R,[int(z) for z in P[1]]+[255],-1); cv2.circle(S,(bx,yy),max(0,R-1),[int(z) for z in P[3 if k in('areia','lama') else 4]]+[255],-1); S[yy-R//2,bx-R//2]=[*P[5],255]
            else:
                w=int((u-.86)*60)
                for s in(-1,1): S[max(0,h[bx]-1-w//2),(bx+s*(2+w))%64]=[*P[5],255]; S[max(0,h[bx]-w//2),(bx+s*(2+w))%64]=[*P[4],255]
        if k=='nuvem' and f in(3,4,8): # clarão do raio
            x=[12,12,44][[3,4,8].index(f)]; yy=9
            while yy<31: S[yy:yy+3,x:x+2]=[255,255,255,255]; S[yy:yy+3,x+2]=[*he('fff08c'),255]; yy+=3; x=(x+int(g.integers(-3,4)))%61
        if k=='neon':
            for x in range(f%8,64,8): S[12:32:4,x]=[*P[4],255]
        cor=np.zeros((64,LW,4),np.uint8); yy=np.mgrid[0:64,0:LW][0]; cor[...,:3]=pinta(campo(k,64,t,32),k,P,.15); cor[...,3]=255; O.append((topo,cor))
    return O
def tri(S,cx,b,alt,meia,cs,torto=0,oc=None): # um espinho: contorno, luz à esquerda e sombra à direita
    esc,som,mei,luz=cs
    for i in range(alt+1):
        u=i/alt; w=meia*(1-u); x=cx+torto*u*u; y=b-i; a,z=int(round(x-w)),int(round(x+w)); S[y,max(0,a-1):min(S.shape[1],z+2)]=[*esc,255]
        if i<alt:
            for q in range(max(0,a),min(S.shape[1],z+1)): S[y,q]=[*(luz if q<=x-w*.35 else (mei if q<=x+w*.3 else som)),255]
ESP={1:('estaca','2a160c 6a3c1c 9c6430 d09c58'),2:('osso','4a2c14 a88454 dcc090 fff4d4'),3:('gelo','0c2c64 2c78bc 7cc8ec f4ffff'),4:('raiz','0c0818 2c1c48 54347c 9060c0'),5:('obs','0c0608 241820 443444 8c7888'),
     6:('ouro','3c2408 a86c14 e8b430 fff4a4'),7:('gema','28083c 7c1c98 cc44d8 ffc4fc'),8:('aco','14141c 484c60 888ea8 dce4f4'),9:('ferro','14040a 3c1018 7c1c28 f05050'),10:('neon','060a28 0c4c98 14b4e4 d4ffff')}
def espinho(m,v):
    k,ps=ESP[m]; cs=[he(c) for c in ps.split()]; S=np.zeros((28,32,4),np.uint8); g=np.random.default_rng(m*7+v); T=corpo(m)
    hs=[[19,23,20,17],[22,18,24,19],[18,24,19,22]][v]
    for i,hh in enumerate(hs):
        cx=4+i*8; tor=0
        if k in('osso','raiz'): tor=[3,-3,2,-2][i]
        if k in('gelo','gema'): hh-=int(g.integers(0,5)); 
        tri(S,cx,26,hh,3.2 if k not in('gelo','gema','estaca') else 3.8,cs,tor)
        if k=='obs': 
            for y in range(26-hh+2,26-hh+8): 
                L=np.nonzero(S[y,cx-3:cx+4,3])[0]
                if len(L): S[y,cx]=[*he('ff7c14' if y%3 else 'ffd040'),255]
        if k=='estaca': S[18:20,max(0,cx-3):cx+4][S[18:20,max(0,cx-3):cx+4,3]>0]=[*he('4a2c14'),255]
        if k=='ferro': S[26-hh:26-hh+5][:,max(0,cx-3):cx+4][S[26-hh:26-hh+5][:,max(0,cx-3):cx+4,3]>0]=[*he('ff5c4c'),255]
    # base: a própria terra do mundo, com contorno
    S[24:28]=[*cs[0],255]; S[25:28,:,:3]=(T[10:13,:32]*.9).astype(np.uint8)
    if k in('aco','ouro','ferro','neon'): S[24:28,:,:3]=cs[1]; S[24,:,:3]=cs[3]; S[27,:,:3]=cs[0]; S[25:27,3::8,:3]=cs[2]
    return S
EST={1:('tora','2a160c 5a3418 8c5a2c c08c4c e8c480'),2:('areia','7c4414 b87428 dc9c3c f4c464 fff0b0'),3:('neve','1c4c84 5ca0d4 a8dcf4 dcf4ff ffffff'),4:('raiz','0c0818 24183c 443064 7450a0 a884d8'),5:('placa','100808 2c1c20 503840 fc7c14 ffd850'),
     6:('nuvem','5068a0 90b0dc c4dcf4 ecf8ff ffffff'),7:('gema','1c0830 481c70 8038b0 58dcf0 e8ffff'),8:('aco','14141c 383c50 646c88 a8b0c8 fcc030'),9:('tapete','1c0408 6c0c18 b01c28 e84040 fcc850'),10:('neon','060a28 14205c 2838a0 14c8ec f83ca8')}
def esteira(m,f): # corre para a direita; 8 quadros, 2 px por quadro num ciclo de 16
    k,ps=EST[m]; P=[he(c) for c in ps.split()]; T=corpo(m); S=np.zeros((32,32,3),np.uint8); S[:]=(T[8:40,:32]*.62).astype(np.uint8); s=f*2; x=np.arange(32)
    if k=='tora': # toras de madeira que giram lado a lado
        for i in range(2):
            c=(8+i*16,8); yy,xx=np.mgrid[0:32,0:32]; d=np.hypot(xx-c[0]+.5,yy-c[1]+.5); S[d<8.2]=P[0]; S[d<7.2]=P[2]; S[(d<5.4)&(d>=4.2)]=P[1]; S[(d<3)&(d>=1.8)]=P[1]; S[d<1.8]=P[0]
            a=TAU*f/8+i; S[(d<7.2)&(np.cos(np.arctan2(yy-c[1]+.5,xx-c[0]+.5)-a)>.93)]=P[4]; S[(d<7.2)&(d>5.8)&(yy<c[1]-2)]=P[3]
        S[16:18]=P[0]
    else:
        S[:13]=P[2]; S[0:2]=P[4] if k in('neve','nuvem','areia') else P[3]; S[12:14]=P[0]
        if k in('areia','neve','nuvem'): # ondas de vento correndo na superfície
            for y in range(2,12):
                L=(x-s+int(3*np.sin(y*.9)))%16; S[y,L<3]=P[4]; S[y,(L>=3)&(L<7)]=P[3]; S[y,(L>=12)]=P[1]
            for q in range(4): S[13+(q*5+f)%9,(q*9+s)%32]=P[3]; S[14+(q*5+f)%9,(q*9+s)%32]=P[2]
        elif k=='raiz':
            for y in range(2,12):
                L=(x-s+int(4*np.sin(y*.7)))%16; S[y]=P[1]; S[y,L<6]=P[2]; S[y,(L<4)&(L>1)]=P[3]; S[y,L==2]=P[4]
        elif k in('placa','gema'):
            for y in range(2,12):
                L=(x-s+y//2)%16; S[y]=P[2]; S[y,L<2]=P[3]; S[y,L==0]=P[4]; S[y,L==15]=P[0]
        else:
            for y in range(2,12):
                L=(x-s+abs(y-6))%16; S[y]=P[1] if k!='tapete' else P[2]; S[y,L<4]=P[4] if k!='aco' else P[4]; S[y,(L==4)]=P[0]
            if k=='tapete': S[2]=P[4]; S[11]=P[4]
        if k in('aco','neon'): 
            for i in range(2):
                c=(8+i*16,22); yy,xx=np.mgrid[0:32,0:32]; d=np.hypot(xx-c[0]+.5,yy-c[1]+.5); S[d<6.5]=P[0]; S[d<5.5]=P[2]; S[d<2]=P[0]; a=TAU*f/8; S[(d<5.5)&(np.abs(np.sin(np.arctan2(yy-c[1]+.5,xx-c[0]+.5)-a))<.28)]=P[3]
    return np.dstack([S,np.full((32,32),255,np.uint8)])
CHN={1:'24140c 40260f 5c3a1c 7c5028 a87844 e0bc88',2:'5c3410 84501c a86c28 c88c3c e0ac58 f8dc98',3:'184878 3080b8 64b4e0 9cdcf4 d0f4ff ffffff',4:'0c0a18 1c1830 40385c 8c84a8 c8c4dc ffffff',5:'0c0608 1c1216 30222a 4c3a44 e85010 ffc840',6:'6078b0 90acdc bcd4f4 dcecfc f4faff ffffff',7:'1c0838 40146c 7030b0 a85ce0 70e4f8 f4ffff'}
def natural(m,f): # chão vivo: ponta redonda (32) + meio que emenda (96) + 3 pontas direitas (32 cada, uma para cada fase do meio); 8 px acima da linha onde se pisa
    P=np.stack([he(c) for c in CHN[m].split()]); L=224; H=40; T0=8; S=np.zeros((H,L,4),np.uint8); y,x=np.mgrid[0:H,0:L].astype(float); u=(x-32)%96; X=TAU*u/96; t=TAU*f/8; Y=y-T0
    per=lambda c:(u-c+48)%96-48
    # silhueta: gomos em cima e embaixo, pontas em meia-lua
    G={1:[(6,9,1),(24,11,2),(44,10,0),(63,12,2),(83,10,1)],2:[(10,14,1),(40,17,2),(74,16,1)],3:[(12,15,0),(42,17,0),(76,17,0)],4:[(8,10,2),(27,11,1),(48,11,3),(68,10,1),(86,11,2)],5:[(9,10,1),(28,11,1),(48,10,1),(68,11,1),(87,10,1)],6:[(7,10,5),(24,12,7),(43,10,4),(61,12,6),(80,11,5)],7:[(14,16,0),(47,17,0),(80,16,0)]}[m]
    cima=np.zeros(L); baixo=np.zeros(L)+9
    for i,(c,r,al) in enumerate(G):
        d=np.abs(per(c)[0])/r; g=np.sqrt(np.clip(1-d*d,0,1)); rs=(.5*np.sin(t+i*1.9) if m in(1,6) else (.35*np.sin(t+i*2.3) if m==2 else 0)); cima=np.maximum(cima,g*(al+rs)); baixo=np.maximum(baixo,8+g*[0,7,6,7,6,7,7,7][m]+(.6*np.sin(t+i*2) if m in(1,6) else 0))
    e=np.clip(np.where(x[0]<128,x[0]+.5,32-(x[0]%32)-.5)/15.0,0,1); arc=np.sqrt(1-(1-e)**2); meio=5.0; topo=meio-(meio+cima)*arc; fim=meio+(baixo-meio)*arc
    M=(Y>=np.round(topo))&(Y<np.round(fim)); k=Y-np.round(topo); kb=np.round(fim)-Y
    def bola(cx,cy,rx,ry): return np.hypot(per(cx)/rx,(Y-cy)/ry)
    C=np.zeros((H,L),int)
    if m==1:
        v=np.sin(X*2+Y*.5+.6*np.sin(X-t))+.5*np.sin(X*5-Y*.35+t); C[:]=np.digitize(v,[-.9,.2,1.15])+1; C[k<4]=3; C[(k>=1)&(k<2.5)]=4; C[(k>=1)&(k<2)&(np.sin(X*3+t*.5)>.55)]=5
        for i,(cx,cy) in enumerate(((16,7),(52,8),(77,6))):
            q=(f+i*3)%8; r=[1.6,2.4,3.2,3.8,4.2,4.2,0,0][q]
            if r: d=bola(cx,cy-(q*.5),r,r); C[d<1.35]=0; C[d<1]=3; C[(d<1)&(per(cx)+(Y-cy)>r*.4)]=2; C[(d<.55)&(per(cx)<0)&(Y<cy-q*.5)]=5
            elif q==6: C[bola(cx,cy-3,6,2.6)<1]=4; C[bola(cx,cy-3,4,1.5)<1]=1
    elif m==2:
        C[:]=3; C[k<3]=4; C[k<1.6]=5; C[kb<4]=2
        for i,(cx,cy,rx) in enumerate(((20,6.5,13),(52,7.5,14),(82,6.5,12))):
            d=bola(cx,cy,rx,5.8); a=np.arctan2((Y-cy)*2.2,per(cx)); w=np.sin(d*8.5+a+t); I=(d<1)&(k>2); C[I]=np.where(w>.45,4,np.where(w>-.45,3,2))[I]; C[(d<.3)]=1; C[(d<.14)]=0
        for i in range(8): cx=(i*29+7)%96; q=(f/8+i*.31)%1; C[(np.abs(per(cx)-3*np.sin(q*6))<.6)&(np.abs(Y-(3+q*9))<.6)]=5
    elif m==3:
        C[:]=2; C[k>7]=1; C[kb<3]=1; C[k<4.5]=3
        for cx,r in((14,10),(47,13),(78,9)): d=bola(cx,1,r,9); C[(d<1)&(d>.8)&(per(cx)<2)]=4; C[(d<.62)&(d>.5)&(per(cx)<0)]=4
        for cx,cy,r in((30,8,2),(62,6,1.6),(90,9,1.8),(36,5,1.1)): d=bola(cx,cy,r,r); C[(d<1.2)&(d>.6)]=4
        C[k<2]=5; b=np.abs(((u-12*f)+48)%96-48+Y*.8); C[(b<3)&(k>1.5)&(kb>2)]=4; C[(b<1.2)&(kb>2)]=5
    elif m==4:
        C[:]=2; C[kb<4]=1; 
        for i,(c,r,al) in enumerate(G):
            d=bola(c,3-al*.3,r,9); C[(d<1)]=3; C[(d<.72)&(per(c)+(Y-3)*1.2<2)]=4; C[(d<.38)&(per(c)<1)&(Y<3)]=5
        for i in(0,1,2): z=4+i*4+(2.2+.5*np.sin(t+i))*np.abs(np.sin(X*2.5)); C[np.abs(Y-z)<.55]=5 if i==0 else 4
        C[k<1.2]=5
    elif m==5:
        br=.5+.5*np.sin(t); C[:]=4; C[np.sin(X*4+Y*.9-t)>(.6-.9*br)]=5
        for cx,cy,rx,ry in((9,1,9.4,5.2),(28,2,9,5.6),(48,1,9.6,5),(68,2,9.2,5.6),(87,1,9,5.2),(18.5,9.5,7.6,3.6),(38,10,8.2,3.8),(58,9.6,8,3.6),(77.5,10,7.8,3.8),(0,10,7,3.8)):
            d=bola(cx,cy,rx,ry); C[d<1]=0; C[d<.88]=2; C[(d<.72)&(per(cx)+(Y-cy)*1.6<1)]=3; C[(d<.8)&(per(cx)*.5+(Y-cy)>ry*.45)]=1
    elif m==6:
        C[:]=3; C[kb<4]=2; C[kb<2]=1
        for i,(c,r,al) in enumerate(G):
            d=bola(c,r*.72-al-.5*np.sin(t+i*1.9),r,r); C[(d<1)]=4; C[(d<1)&(d>.86)&(per(c)>0)]=2; C[(d<.86)&(per(c)*.8+(Y-4)>r*.42)]=3; C[(d<.6)&(per(c)+(Y-2)<0)]=5
    else:
        C[:]=2
        for cx,cy,rx,ry in((12,5,12,10),(36,6,13,11),(61,5,12,10),(85,6,13,11)):
            d=bola(cx,cy,rx,ry); C[d<1]=2; C[(d<.9)&(per(cx)+(Y-cy)<2)]=3; C[(d<1)&(d>.9)]=1; C[(d<.5)&(per(cx)*1.1+(Y-cy)<-1)]=4
        C[kb<3]=1; b=((u+Y-12*f)+48)%96-48; C[(np.abs(b)<4)&(k>1)&(kb>2)]=4; C[(np.abs(b)<1.6)&(kb>2)]=5; C[k<2]=4; C[(k<1)]=5
    S[M,:3]=P[C][M]; S[M,3]=255; er=cv2.erode(M.astype(np.uint8),np.ones((3,3),np.uint8),borderValue=0)>0; borda=M&~er&((k>=1) if m!=6 else (Y>-9)); borda[:, :]&=(k>=1)|(x<14)|((x>=128)&(x%32>17))
    S[borda,:3]=P[0]
    if m in(1,4,5): # pingos que escorrem e caem
        for i,cx in enumerate((26,51,79)):
            q=((f+i*3)%8)/8; yb=int(np.round(fim[32+cx]))+T0; cor_=P[3] if m==1 else (he('9cdc34') if m==4 else P[4]); y1=yb-1+int(q*8)
            for w_,z in((1,0),(1,1),(0,-1)): S[min(H-1,y1+z),32+cx-0:32+cx+w_+1]=[*cor_,255]
    return S
def pisca(m,rosa): # pedra do mundo lapidada, com a runa acesa: losango rosa ou círculo azul
    T=corpo(m); S=np.zeros((32,32,4),np.uint8); S[...,3]=255; S[1:31,1:31,:3]=np.clip(T[6:36,3:33]*1.12,0,255); C=[he(c) for c in (('6c0c3c','e03088','ff7cc0','ffe0f4') if rosa else ('0c2c6c','1c84e0','64ccff','e4fcff'))]
    S[1:3,1:31,:3]=np.clip(S[1:3,1:31,:3]*1.5+30,0,255); S[1:31,1:3,:3]=np.clip(S[1:31,1:3,:3]*1.3+15,0,255); S[29:31,1:31,:3]=(S[29:31,1:31,:3]*.55); S[1:31,29:31,:3]=(S[1:31,29:31,:3]*.65)
    yy,xx=np.mgrid[0:32,0:32]; d=(np.abs(xx-15.5)+np.abs(yy-15.5))*.78 if rosa else np.hypot(xx-15.5,yy-15.5)
    S[d<10.5,:3]=(12,8,16); S[d<9.4,:3]=C[0]; S[d<8,:3]=C[1]; S[d<5.6,:3]=C[2]; S[d<2.8,:3]=C[3]; S[(d<8)&(xx+yy<24),:3]=C[2]; S[0]=S[31]=(12,8,16,255); S[:,0]=S[:,31]=(12,8,16,255); return S
def canhao(m,f):
    I=cv2.imread(f); b=I[4:40,4:40].reshape(-1,3).mean(0); D=np.abs(I.astype(int)-b).max(2); H=cv2.cvtColor(I,cv2.COLOR_BGR2HSV).astype(int); hb=cv2.cvtColor(np.uint8([[b]]),cv2.COLOR_BGR2HSV)[0,0].astype(int)
    dh=np.abs(H[...,0]-hb[0]); dh=np.minimum(dh,180-dh); fundo=(D<40)|((dh<9)&(H[...,1]>85)) # sombra no chão tem o mesmo tom do fundo
    mk=np.uint8(~fundo); ff=np.zeros((1026,1026),np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(mk); mk=np.uint8(l==1+np.argmax(s[1:,4]))
    # furos internos voltam a ser desenho
    inv=1-mk; n,l,s,_=cv2.connectedComponentsWithStats(inv); bd=set(np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]])); 
    for i in range(1,n):
        if i not in bd: mk[l==i]=1
    if m==5: mk[:, :315][380:520]=0
    ys,xs=np.nonzero(mk); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; e=46/max(x1-x0,(y1-y0)*.92); w,h=int(round((x1-x0)*e)),int(round((y1-y0)*e)); O=np.zeros((h,w,4),np.uint8)
    for y in range(h):
        for x in range(w):
            a=I[int(y0+(y+.3)/e):int(y0+(y+.7)/e)+1,int(x0+(x+.3)/e):int(x0+(x+.7)/e)+1]; k=mk[int(y0+(y+.5)/e),int(x0+(x+.5)/e)]
            if k: O[y,x,:3]=np.median(a.reshape(-1,3),0); O[y,x,3]=255
    al=O[...,3]>0; bdr=al&(cv2.erode(al.astype(np.uint8),np.uint8([[0,1,0],[1,1,1],[0,1,0]]),borderValue=0)==0); O[bdr,:3]=(O[bdr,:3]*.35).astype(np.uint8); return O
BOL={1:'3a2010 6c4420 a06c34 d4a45c',2:'5a3410 a06c28 d89c44 fce08c',3:'2c64a4 8cc8ec d8f4ff ffffff',4:'1c0838 50208c 9c4ce0 e4b4ff',5:'3c0808 c03408 fc8c1c fff08c',6:'3c3c84 7c84d0 c4d0fc fff48c',7:'400c64 a42cc8 f07cec e4ffff',8:'14141c 40445c 787e98 d8e0f0',9:'2c0408 8c1020 e83c3c ffc4a0',10:'08103c 1450b0 20c8f0 e8ffff'}
def bola(m,f):
    P=[he(c) for c in BOL[m].split()]; S=np.zeros((24,24,4),np.uint8); yy,xx=np.mgrid[0:24,0:24]; d=np.hypot(xx-11.5,yy-11.5); a=np.arctan2(yy-11.5,xx-11.5)+TAU*f/8
    r=10.5+(np.sign(np.sin(a*4))*.9 if m in(1,4,5,7) else 0); k=d<r; S[k]=[*P[0],255]; S[d<r-1.4]=[*P[1],255]; S[(d<r-1.4)&(xx+yy<27)]=[*P[2],255]
    u=(np.sin(a*3)*np.cos(d*.7)); S[(d<r-2.5)&(u>.55)]=[*P[0 if m in(1,2,8) else 3],255]
    if m in(5,6,7,9,10): S[d<3.6]=[*P[3],255]
    S[(np.hypot(xx-7.5,yy-7.5)<2)]=[*P[3],255]; return S
if __name__=='__main__':
    B='/tmp/claude-tool-results/a599e9eb-7da4-5d85-bb52-58e0d90239e1/'; fs=sorted(glob.glob(B+'*.webp'),key=os.path.getmtime); fs=fs[-10:]; ordem=[2,1,3,4,5,6,7,8,9,10]
    guarda='/home/claude/rw/tools/canhoes13/'; os.makedirs(guarda,exist_ok=True)
    if len(os.listdir(guarda))<10:
        for f,m in zip(fs,ordem): cv2.imwrite(guarda+f'{m:02d}.png',cv2.imread(f))
    M=json.load(open(A+'sprites.json')); S=np.zeros((2600,1000,4),np.uint8); x=y=2; hl=0
    def poe(n,L,ax=None):
        global x,y,hl
        qs=[]
        for q in L:
            h,w=q.shape[:2]
            if x+w+3>1000: x=2; y+=hl+3; hl=0
            S[y:y+h,x:x+w]=q; qs.append([x,y,w,h,float(ax[0] if ax else 0),float(ax[1] if ax else 0)]); x+=w+3; hl=max(hl,h)
        M[n]=dict(folha='tema13',q=qs,k=1.5)
    for m in range(1,11):
        L=liquido(m); poe(f'liq_t{m}',[a for a,_ in L]); poe(f'liq_c{m}',[c for _,c in L]); poe(f'esp_{m}',[espinho(m,v) for v in range(3)]); poe(f'est_{m}',[(natural if m<8 else esteira)(m,f) for f in range(8)]); poe(f'pis_a{m}',[pisca(m,True)]); poe(f'pis_e{m}',[pisca(m,False)])
        c=canhao(m,guarda+f'{m:02d}.png'); poe(f'can_{m}',[c],(c.shape[1]-16,c.shape[0])); poe(f'bola_{m}',[bola(m,f) for f in range(8)],(12,12))
    cv2.imwrite(A+'tema13.png',S[:y+hl+2]); json.dump(M,open(A+'sprites.json','w'),ensure_ascii=False); print(y+hl)
    # prancha para conferir
    V=np.zeros((10*150,1500,3),np.uint8); V[:]=(150,130,110)
    for m in range(1,11):
        X=8; Y=(m-1)*150+4
        def d(I,e=3):
            global X
        for I,e in [(liquido(m)[2][0],2),(liquido(m)[2][1][:40],2),(espinho(m,0),3),(espinho(m,1),3),(esteira(m,1),3),(esteira(m,3),3),(pisca(m,1),2),(pisca(m,0),2),(canhao(m,guarda+f'{m:02d}.png'),3),(bola(m,0),3)]:
            I=cv2.resize(I,None,fx=e,fy=e,interpolation=0); h,w=I.shape[:2]; h=min(h,146); I=I[:h]; k=I[...,3]>0
            if X+w<1500: V[Y:Y+h,X:X+w][k]=I[...,:3][k]
            X+=w+8
    cv2.imwrite('/tmp/b.png',V)

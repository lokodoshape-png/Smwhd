"""inimigos redesenhados no Gemini (gi-NN.jpeg: 2 por folha, andar+ataque 8x4). Grava arte/gemini13.png e as metas *_anda/_ataca. Pode repetir."""
import sys,os,json,cv2,numpy as np; ARG=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/home/claude/m100'); sys.path.insert(0,'/home/claude/sk/atelie-de-sprites/scripts')
import atelie as T, guiainim as G, riky13 as R
D='/home/claude/rw/tools/hf13/'; A='/home/claude/rw/jogo/arte/'; KU=1.1; OP='/home/claude/rw/tools/gi_original.json'
VOA={'abelha','coruja','drone','morcristal','foguete','morcego','pipa','balao','cegonha','fantasma','aguaviva','morangovoa','cbdrone','cbcaveira','olho','lanterna','peixe'}; LARG={'bode','besouro','foguete','drone','toupeira','camaleao','foca','cbrato','cbcao','cbdrone','iglu','elefante'}
def corpo(a):
    n,l,s,c=cv2.connectedComponentsWithStats(a.astype(np.uint8)); i=1+int(np.argmax(s[1:,4])); return s[i]
def so_borda(Z,b,I):
    """devolve a cor original no miolo; a limpeza do fundo só vale perto do contorno (senão some lenço verde, lança verde...)"""
    d=cv2.distanceTransform((Z[...,3]>20).astype(np.uint8),cv2.DIST_L2,3)[...,None]; w=np.clip((d-3)/2,0,1); O=Z.copy(); O[...,:3]=(Z[...,:3]*(1-w)+I[...,:3]*w).astype(np.uint8); c=I[4,4,:3].astype(int); v=np.abs(I[...,:3].astype(int)-c).sum(2)<150; v=cv2.dilate(v.astype(np.uint8),np.ones((3,3)))>0; f=v&(d[...,0]>0); O[...,:3][f]=Z[...,:3][f]; O[...,3][np.abs(I[...,:3].astype(int)-c).sum(2)<130]=0; return O,b
if __name__=='__main__':
    S=json.load(open(A+'sprites.json')); ks=[k for p in G.P for k in p if k]
    if not os.path.exists(OP): json.dump({k+t:S[k+t] for k in ks for t in('_anda','_ataca') if k+t in S},open(OP,'w'))
    O=json.load(open(OP)); C=[]; X=Y=2; lin=0; LW=4096; REC=[]
    for n,g in enumerate(G.P):
        p=D+f'gi-{n+1:02d}.jpeg'
        if not os.path.exists(p): continue
        I=cv2.imread(p); I=cv2.resize(I,(2304,1536),interpolation=cv2.INTER_AREA); print(n+1,g); I=cv2.resize(I,(1536,1024),interpolation=cv2.INTER_AREA); ce=[so_borda(z,b,I) for l_ in R.celas(I) for z,b in l_]
        for r,k in enumerate(g):
            if not k: continue
            m=O[k+'_anda']; q0=[int(z) for z in m['q'][0][:4]]; F=G.folha(m['folha'])[q0[1]:q0[1]+q0[3],q0[0]:q0[0]+q0[2]]; b0=corpo(F[...,3]>60); d=2 if k in LARG else 3; alvo=b0[d]*m['k']
            L=[ce[r*16:r*16+8],ce[r*16+8:r*16+16]]; med=float(np.median([b[d] for _,b in L[0]])); e=alvo/med/KU; pe0=float(m['q'][0][5])*m['k']-(b0[1]+b0[3])*m['k'] # quanto o pe original fica acima da ancora
            alt=float(np.median([b[3] for _,b in L[0]]))
            for t,(tp,Lz) in enumerate(zip(('_anda','_ataca'),L)):
                chao=float(np.median([b[1]+b[3] for _,b in Lz])); q=[]; f2=1.
                if t==1: # mesmo tamanho nas duas linhas
                    w1=float(np.median([b[2] for _,b in L[0]])); h2=float(np.median([Lz[i][1][2] for i in(0,1,7)])); f2=w1/h2 if abs(w1/h2-1)>.07 else 1.
                for i,(Z,b) in enumerate(Lz):
                    a=Z[...,3]>20; ys,xs=np.nonzero(a); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; P=T.pixel(Z[y0:y1,x0:x1],max(4,(y1-y0)*e*f2),36,True); f=P.shape[0]/(y1-y0)
                    if t==0 or k in VOA: cx=b[0]+b[2]/2
                    else: ps=int(b[1]+b[3]*.88); fx=np.nonzero(a[ps:b[1]+b[3],b[0]:b[0]+b[2]])[1]; cx=b[0]+(fx.min()+fx.max())/2
                    py=chao if k not in VOA else (b[1]+b[3]/2+alt/2 if t==0 else float(np.median([z[1]+z[3]/2 for _,z in Lz]))+alt/2/f2)
                    if t==0 and k not in VOA: py=max(chao,b[1]+b[3])
                    h,w=P.shape[:2]
                    if X+w+2>LW: X=2; Y+=lin+2; lin=0
                    C.append((X,Y,P)); q.append([int(X),int(Y),int(w),int(h),round(float((cx-x0)*f),1),round(float((py-y0)*f+pe0/KU),1)]); X+=w+2; lin=max(lin,h)
                S[k+tp]={'folha':'gemini13','k':KU,'q':q}; REC.append((k+tp,q))
    W=np.zeros((Y+lin+2,LW,4),np.uint8)
    for a,b,Z in C: W[b:b+Z.shape[0],a:a+Z.shape[1]]=Z
    for a in S['coruja_ataca']['q']+S['coruja_anda']['q']: # o brilho da lanterna vinha esverdeado do fundo
        z=W[a[1]:a[1]+a[3],a[0]:a[0]+a[2]].astype(int); q=(z[...,1]>z[...,2]+6)&(z[...,1]>z[...,0]+20); z[...,2][q]=np.minimum(255,z[...,1][q]*1.05); z[...,1][q]=z[...,1][q]*.84; W[a[1]:a[1]+a[3],a[0]:a[0]+a[2]]=z
    cv2.imwrite(A+'gemini13.png',W); json.dump(S,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); print(W.shape)
    cel=120; V=np.full((cel*((len(REC)+1)//2),cel*16+20,3),(110,80,70),np.uint8)
    for n,(k,q) in enumerate(REC):
        for i,a in enumerate(q):
            Z=W[a[1]:a[1]+a[3],a[0]:a[0]+a[2]]; u=int((n%2)*(cel*8+20)+i*cel+cel/2-a[4]); v=int((n//2+1)*cel-8-a[5]); 
            for yy in range(max(0,-v),min(Z.shape[0],V.shape[0]-v)):
                xs=slice(max(0,-u),min(Z.shape[1],V.shape[1]-u)); al=Z[yy,xs,3:]/255.; V[v+yy,u+xs.start:u+xs.stop]=V[v+yy,u+xs.start:u+xs.stop]*(1-al)+Z[yy,xs,:3]*al
        cv2.putText(V,k,((n%2)*(cel*8+20)+2,(n//2)*cel+12),0,.4,(0,255,255),1)
    cv2.imwrite('/tmp/g13.png',V)

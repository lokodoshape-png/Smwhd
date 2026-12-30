"""folhas de animação completas (ChatGPT do Rafael, com os nossos sprites de referência): 3 inimigos por folha, 8 quadros redesenhados.
anim-N = ataque, anda-N = andar. Escala fixa por personagem, pé sempre no mesmo ponto. Rodar por último."""
import sys,cv2,json,os,numpy as np; sys.path.insert(0,'/home/claude/m100'); sys.path.insert(0,'/home/claude/sk/atelie-de-sprites/scripts'); import ataca13 as Q, atelie as T, gpt13 as G13
D=G13.D; A=Q.A; KU=1.1
GR=[('esqueleto','mumia','sorvete'),('pinguim','boneco','planta'),('cavaleiro','lobo','brasa'),('escorpiao','caranguejo','polvo'),('slime','corvo','aranha'),('escaravelho','lesma','tatu'),('geodo','bateria','pingente'),('patrulha','torre','ventilador')]
MODO={k:'w' for k in('lobo','caranguejo','lesma','escaravelho','slime','aranha','tatu','escorpiao')}; VOA={'corvo','aranha'}
FATOR={}
def mascara(I):
    B=I[...,:3].astype(int); bg=(B[...,0]-np.maximum(B[...,1],B[...,2])>95)&(B[...,1]<75)&(B[...,2]<75)|(B[...,0]>150)&(B[...,1]<60)&(B[...,2]<60); return cv2.morphologyEx((~bg).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
def celas(I):
    M=mascara(I); n,l,s,c=cv2.connectedComponentsWithStats(M); gr=sorted(range(1,n),key=lambda i:-s[i,4])[:24]; H=I.shape[0]; lin=[[],[],[]]
    ys=sorted(gr,key=lambda i:s[i,1]+s[i,3]); 
    for q in range(3): lin[q]=sorted(ys[q*8:q*8+8],key=lambda i:c[i,0])
    ch=[g for L in lin for g in L]; dono=np.zeros(n,int)-1
    for i in range(1,n):
        if i in ch: dono[i]=ch.index(i); continue
        if s[i,4]<20: continue
        b=s[i]; d=[max(0,s[g,0]-(b[0]+b[2]),b[0]-(s[g,0]+s[g,2]))+1.6*max(0,s[g,1]-(b[1]+b[3]),b[1]-(s[g,1]+s[g,3])) for g in ch]; k=int(np.argmin(d)); dono[i]=k if d[k]<46 else -1
    O=[]
    for q in range(24): O.append((np.dstack([I[...,:3],(np.isin(l,[i for i in range(1,n) if dono[i]==q])*255).astype(np.uint8)]),s[ch[q]]))
    men=min(s[g,4] for g in ch); mai=max(s[g,4] for g in ch); print('   menor/maior corpo',men,mai,'| fora',s[25:,4].max() if n>25 else 0); return O
def original(k):
    if k=='pinguim': m=json.load(open('/home/claude/rw/tools/pinguim_original.json'))
    else: m=ORIG[k+'_anda']
    f=m['folha']; I=Q.IM.setdefault(f,cv2.imread(Q.FO[f],-1)); q=m['q'][0]; return I[q[1]:q[1]+q[3],q[0]:q[0]+q[2]],q[4],q[5],m['k']
if __name__=='__main__':
    op='/home/claude/rw/tools/anda_original.json'
    J=json.load(open(A+'sprites.json')); Q.J=J
    if not os.path.exists(op): json.dump({k+'_anda':J[k+'_anda'] for g in GR for k in g},open(op,'w'))
    ORIG=json.load(open(op)); C=[]; X=Y=2; lin=0; LW=4096; REC=[]; esc={}
    for tipo in('anim','anda'):
        for n,g in enumerate(GR):
            p=D+f'{tipo}-{n+1}.png'
            if not os.path.exists(p): continue
            print(tipo,n+1,g); I=T.le(p); ce=celas(I)
            for r,k in enumerate(g):
                S,ax,ay,kk=original(k); L=ce[r*8:r*8+8]; ref=T.justo(L[0][0]); m=MODO.get(k,'h'); alvo=(S.shape[0] if m=='h' else S.shape[1])*kk
                if tipo=='anda' and k in esc: # mesma altura do ataque
                    e=esc[k][0]*esc[k][1]/np.median([T.justo(z).shape[0 if m=='h' else 1] for z,_ in L])
                else: e=alvo/ref.shape[0 if m=='h' else 1]/KU*FATOR.get(k,1); esc[k]=(e,ref.shape[0 if m=='h' else 1])
                chao=max(b[1]+b[3] for _,b in L) if tipo=='anda' else L[0][1][1]+L[0][1][3]; q=[]; cx0=None
                for i,(Z,b) in enumerate(L):
                    ys,xs=np.nonzero(Z[...,3]>20); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; Zj=Z[y0:y1,x0:x1]; P=T.pixel(Zj,max(4,Zj.shape[0]*e),30,True); f=P.shape[0]/Zj.shape[0]
                    a=Z[...,3]>20; corpo=np.zeros_like(a); corpo[b[1]:b[1]+b[3],b[0]:b[0]+b[2]]=a[b[1]:b[1]+b[3],b[0]:b[0]+b[2]]
                    if k in VOA or tipo=='anda' or k in('slime','lobo'): cx=b[0]+b[2]/2 if k!='lobo' else np.nonzero(corpo)[1].mean() # no ar: centro do corpo
                    else: ps=int(b[1]+b[3]-b[3]*.10); fx=np.nonzero(corpo[ps:b[1]+b[3]])[1]; cx=(fx.min()+fx.max())/2 # no chão: entre os pés
                    py=chao if tipo=='anim' and k in('slime','lobo') else (b[1]+b[3] if k not in VOA else (L[0][1][1]+L[0][1][3]/2)+L[0][1][3]/2)
                    if k in VOA: py=b[1]+b[3]/2+ref.shape[0]/2
                    aj=(ax-Q_base(S))*kk/KU if False else 0
                    h,w=P.shape[:2]
                    if X+w+2>LW: X=2; Y+=lin+2; lin=0
                    C.append((X,Y,P)); q.append([int(X),int(Y),int(w),int(h),round(float((cx-x0)*f+aj),1),round(float((py-y0)*f),1)]); X+=w+2; lin=max(lin,h)
                J[k+('_ataca' if tipo=='anim' else '_anda')]={'folha':'anim13','k':KU,'q':q}; REC.append((k,tipo,q))
                if k=='pinguim' and tipo=='anim' and not os.path.exists(D+'anda-2.png'): J['pinguim_anda']={'folha':'anim13','k':KU,'q':[q[z] for z in(0,0,7,7,0,0,7,7)]}
    O=np.zeros((Y+lin+2,LW,4),np.uint8)
    for a,b,Z in C: O[b:b+Z.shape[0],a:a+Z.shape[1]]=Z
    cv2.imwrite(A+'anim13.png',O); json.dump(J,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); print(O.shape)
    cel=130; V=np.full((cel*((len(REC)+1)//2),cel*16+20,3),(110,80,70),np.uint8)
    for n,(k,tp,q) in enumerate(REC):
        for i,a in enumerate(q):
            Z=O[a[1]:a[1]+a[3],a[0]:a[0]+a[2]]; x=int((n%2)*(cel*8+20)+i*cel+cel/2-a[4]); y=int(n//2*cel+cel-12-a[5]); 
            for yy,xx in zip(*np.nonzero(Z[...,3])):
                if 0<=y+yy<V.shape[0] and 0<=x+xx<V.shape[1]: V[y+yy,x+xx]=Z[yy,xx,:3]
        cv2.putText(V,k,((n%2)*(cel*8+20)+2,n//2*cel+12),0,.4,(0,255,255),1)
    for r in range(V.shape[0]//cel): V[r*cel+cel-12]=V[r*cel+cel-12]//2+60
    cv2.imwrite('/tmp/a.png',V)

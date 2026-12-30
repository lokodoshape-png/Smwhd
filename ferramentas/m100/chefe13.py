"""chefes redesenhados (ChatGPT, com os nossos como referência). chefe-<id>-1: andar, ataque, especial; chefe-<id>-2: queda, derrotado, falando. 8 quadros por linha."""
import sys,cv2,json,os,numpy as np; sys.path.insert(0,'/home/claude/m100'); sys.path.insert(0,'/home/claude/sk/atelie-de-sprites/scripts'); import atelie as T
D='/home/claude/rw/tools/hf13/'; A='/home/claude/rw/jogo/arte/'; KU=1.24; OP='/home/claude/rw/tools/chefes_original.json'
IDS=['trollzito','moneycoach','climatico','teorico','ragegamer','haterzinho','botnet','guruzinha','rainha','rainha2','rainha3','rainhaf','tt1','tt2','tt3','tt4','tt5']
VOA={'climatico','haterzinho'}
def fundo(I):
    "azul puro: a partir da borda e dos furos grandes; azul do desenho (teclas, tela) fica"
    B=I[...,:3].astype(int); puro=((B[...,0]>200)&(B[...,1]<48)&(B[...,2]<48)).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(puro,connectivity=4); ok=np.zeros(n,bool); ok[1:]=s[1:,4]>90; bg=ok[l]
    fr=(B[...,0]-np.maximum(B[...,1],B[...,2])>70)&(cv2.dilate(bg.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)>0) # franja azulada colada no fundo
    # bolsões escuros de azul (sombra que sobrou entre as pernas)
    az=((B[...,0]>85)&(B[...,1]<70)&(B[...,2]<70)&~bg).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(az,connectivity=4)
    for i in range(1,n):
        if s[i,4]>=44:
            m=B[l==i]
            if np.median(m[:,1])<=9 and np.median(m[:,2])<=9 and np.percentile(m[:,1:],95)<49: bg|=l==i
    return bg|fr
def fundo_m(I):
    B=I[...,:3].astype(int); puro=((B[...,0]>190)&(B[...,2]>190)&(B[...,1]<70)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(puro,connectivity=4); ok=np.zeros(n,bool); ok[1:]=s[1:,4]>30; bg=ok[l]
    fr=(np.minimum(B[...,0],B[...,2])-B[...,1]>60)&(np.abs(B[...,0]-B[...,2])<70)&(cv2.dilate(bg.astype(np.uint8),np.ones((3,3),np.uint8),iterations=2)>0); return bg|fr
def tira_mag(I):
    I=I.copy(); B=I[...,:3].astype(int); mn=np.minimum(B[...,0],B[...,2]); m=(mn-B[...,1]>42)&(np.abs(B[...,0]-B[...,2])<95); g=mn[m]; I[m,0]=(g*.50).astype(np.uint8); I[m,1]=(g*.28).astype(np.uint8); I[m,2]=(g*.24).astype(np.uint8); return I
def tira_verde(Z):
    Z=Z.copy(); B=Z[...,:3].astype(int); mx=np.maximum(B[...,0],B[...,2]); m=(B[...,1]-mx>26); Z[m,1]=np.clip(mx[m]*.95,0,255).astype(np.uint8); return Z
def tira_azul(I):
    "sobras pequenas de azul puro viram cinza-ardósia (teclas, contorno)"
    I=I.copy(); B=I[...,:3].astype(int); m=(B[...,0]>85)&(B[...,1]<75)&(B[...,2]<75)&(B[...,0]-np.maximum(B[...,1],B[...,2])>60); g=B[...,0][m]; I[m,0]=(g*.36).astype(np.uint8); I[m,1]=(g*.27).astype(np.uint8); I[m,2]=(g*.26).astype(np.uint8); return I
def celas(I,azul=False,mg=False):
    FU=fundo_m(I) if mg else fundo(I)
    M=cv2.morphologyEx((~FU).astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); n,l,s,c=cv2.connectedComponentsWithStats(M); gr=sorted(range(1,n),key=lambda i:-s[i,4])[:24]
    ys=sorted(gr,key=lambda i:c[i,1]); L=[sorted(ys[q*8:q*8+8],key=lambda i:c[i,0]) for q in range(3)]; ch=[g for z in L for g in z]; dono=np.zeros(n,int)-1; fora=0
    for i in range(1,n):
        if i in ch: dono[i]=ch.index(i); continue
        if s[i,4]<14: continue
        b=s[i]; d=[max(0,s[g,0]-(b[0]+b[2]),b[0]-(s[g,0]+s[g,2]))+1.6*max(0,s[g,1]-(b[1]+b[3]),b[1]-(s[g,1]+s[g,3])) for g in ch]; k=int(np.argmin(d)); dono[i]=k if d[k]<60 else -1; fora+=d[k]>=60
    print('   corpos',s[ch[0:]][:,4].min(),s[ch][:,4].max(),'soltos fora',fora)
    I=tira_mag(I) if mg else (I if azul else tira_azul(I))
    return [(np.dstack([I[...,:3],(np.isin(l,[i for i in range(1,n) if dono[i]==q])*255).astype(np.uint8)]),s[ch[q]]) for q in range(24)]
if __name__=='__main__':
    J=json.load(open(A+'sprites.json'))
    if not os.path.exists(OP): json.dump({k:v for k,v in J.items() if any(k.startswith(i+'_') for i in IDS)},open(OP,'w'))
    OR=json.load(open(OP)); so=sys.argv[1:] or IDS; V=[]
    for b in so:
        if not os.path.exists(D+f'chefe-{b}-1.png'): continue
        m0=OR[b+'_anda']; h0=np.median([a[5] for a in m0['q']])*m0['k']; C=[]; X=Y=2; lin=0; LW=2048; res={}; esc=None
        for f in(1,2):
            p=D+f'chefe-{b}-{f}.png'
            if not os.path.exists(p): continue
            print(b,f); I=T.le(p); mg=I[3,3,2]>150 and I[3,3,0]>150; vd=I[3,3,1]>150 and I[3,3,0]<90 and I[3,3,2]<90; ce=[(tira_verde(Z[...,[1,0,2,3]]),q) for Z,q in celas(I[...,[1,0,2]].copy())] if vd else celas(I,mg,mg); LI=[ce[r*8:r*8+8] for r in range(3)]
            if esc is None: esc=h0/np.median([z[1][3] for z in LI[0]])/KU; ref=np.median([z[1][3] for z in LI[0]])
            elif f==2: esc=esc*ref/np.median([z[1][3] for z in LI[2]]) # falando em pé = mesma altura do andar
            for r,L in enumerate(LI):
                chao=np.median([q[1]+q[3] for _,q in L]); Q=[]
                for i,(Z,q) in enumerate(L):
                    ys,xs=np.nonzero(Z[...,3]); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; P=T.pixel(Z[y0:y1,x0:x1],max(8,(y1-y0)*esc),44,True); k=P.shape[0]/(y1-y0)
                    a=Z[...,3]>0; co=np.zeros_like(a); co[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]=a[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]
                    if b in VOA: cx=np.nonzero(co)[1].mean()
                    else: t=int(q[1]+q[3]*.86); fx=np.nonzero(co[t:q[1]+q[3]])[1]; cx=(np.percentile(fx,4)+np.percentile(fx,96))/2*.55+np.nonzero(co)[1].mean()*.45
                    py=q[1]+q[3] if abs(q[1]+q[3]-chao)<9 or q[1]+q[3]>chao else chao
                    h,w=P.shape[:2]
                    if X+w+2>LW: X=2; Y+=lin+2; lin=0
                    C.append((X,Y,P)); Q.append([X,Y,w,h,round(float((cx-x0)*k),1),round(float((py-y0)*k),1)]); X+=w+2; lin=max(lin,h)
                res[(f,r)]=Q
        O=np.zeros((Y+lin+2,LW,4),np.uint8)
        for x,y,P in C: O[y:y+P.shape[0],x:x+P.shape[1]]=P
        fo=f'mestres/{b}13'; cv2.imwrite(A+fo+'.png',O); fa=lambda q:{'folha':fo,'k':KU,'q':q}
        J[b+'_anda']=fa(res[(1,0)]); J[b+'_ataca']=fa(res[(1,1)])
        if b+'_especial' in OR: J[b+'_especial']=fa(res[(1,2)][:5]); J[b+'_esp_l']=fa(res[(1,2)][4:])
        elif b+'_fala' in OR: J[b+'_fala']=fa(res[(1,2)])
        else: J[b+'_golpe2']=fa(res[(1,2)])
        if (2,0) in res:
            J[b+'_cai']=fa(res[(2,0)]); J[b+'_caido']=fa(res[(2,1)]); J[b+'_fala']=fa(res[(2,2)])
            if b+'_morto' in OR: J[b+'_morto']=fa(res[(2,1)][:1])
        cel=210; R=np.full((cel*len(res),cel*8,3),(110,80,70),np.uint8)
        for n,(k,Q) in enumerate(sorted(res.items())):
            for i,a in enumerate(Q):
                Z=O[a[1]:a[1]+a[3],a[0]:a[0]+a[2]]; x=int(i*cel+cel/2-a[4]); y=int(n*cel+cel-10-a[5])
                for yy,xx in zip(*np.nonzero(Z[...,3])):
                    if 0<=y+yy<R.shape[0] and 0<=x+xx<R.shape[1]: R[y+yy,x+xx]=Z[yy,xx,:3]
            R[n*cel+cel-10]=(170,150,140)
        V.append(R)
    json.dump(J,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); cv2.imwrite('/tmp/c.png',np.vstack(V))

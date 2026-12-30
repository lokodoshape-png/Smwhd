"""poses de ataque desenhadas pelo ChatGPT do Rafael (referência: os nossos sprites), viram 8 quadros: arma 0-4, golpe 5-6, volta 7. Rodar depois de ataca13.py"""
import sys,cv2,json,numpy as np; sys.path.insert(0,'/home/claude/m100'); sys.path.insert(0,'/home/claude/sk/atelie-de-sprites/scripts'); import ataca13 as Q, atelie as T
D='/home/claude/rw/tools/hf13/'; A=Q.A; KU=1.1
L={'gpt-02-poses':[('esqueleto','h',288),('mumia','h',288),('sorvete','h',303),('pinguim','h',310),('boneco','h',288),('planta','h',293)],
'gpt-03-poses':[('cavaleiro','h',280),('lobo','w',300),('brasa','h',290),('caranguejo','w',282),('lesma','w',300),('polvo','h',285)],
'gpt-04-poses':[('escaravelho','w',345),('slime','w',272),('corvo','h',263),('escorpiao','h',308),('ventilador','h',280),('aranha','w',298)],
'gpt-05-poses':[('patrulha','h',280),('torre','h',255),('tatu','h',250),('pingente','h',278),('geodo','h',273),('bateria','h',237)]}
def celas(I,k):
    B=I[...,:3].astype(int); bg=((B[...,0]-np.maximum(B[...,1],B[...,2])>95)&(B[...,1]<75)&(B[...,2]<75)); bg|=(B[...,0]>150)&(B[...,1]<60)&(B[...,2]<60); M=(~bg).astype(np.uint8); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    if k=='gpt-02-poses': v=(B[...,1]-B[...,2]>50)&(B[...,1]-B[...,0]>70); v[:480]=0; v[590:]=0; v[:,:2004]=0; M[cv2.dilate(v.astype(np.uint8),np.ones((5,5)))>0]=0; M[480:590,2056:]=0; M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,l,s,c=cv2.connectedComponentsWithStats(M); gr=sorted(range(1,n),key=lambda i:-s[i,4])[:12]; gr=sorted(gr,key=lambda i:(c[i,1]>362,c[i,0])); assert len(gr)==12; dono=np.zeros(n,int)-1
    for i in range(1,n):
        if i in gr: dono[i]=gr.index(i); continue
        if s[i,4]<24: continue
        b=s[i]; d=[max(0,max(s[g,0]-(b[0]+b[2]),b[0]-(s[g,0]+s[g,2])))+max(0,max(s[g,1]-(b[1]+b[3]),b[1]-(s[g,1]+s[g,3]))) + abs(c[i,0]-c[g,0])*.05 for g in gr]; dono[i]=int(np.argmin(d))
    O=[]
    for q in range(12): m=np.isin(l,[i for i in range(1,n) if dono[i]==q]); O.append(np.dstack([I[...,:3],(m*255).astype(np.uint8)]))
    return O
def base(S): # x médio do pé e linha de baixo
    a=S[...,3]>20; ys=np.nonzero(a.any(1))[0]; y1=ys.max(); y0=ys.min(); f=a[int(y1-(y1-y0)*.13):y1+1]; xs=np.nonzero(f)[1]; return (xs.min()+xs.max())/2,y1+1
if __name__=='__main__':
    J=json.load(open(A+'sprites.json')); Q.J=J; C=[]; LW=2048; X=Y=2; lin=0; REC=[]
    for arq,fam in L.items():
        I=T.le(D+arq+'.png'); ce=celas(I,arq)
        for c,(k,modo,ref) in enumerate(fam):
            S,ax,ay,kk=Q.pega(k+'_anda',0) if k!='pinguim' else (lambda m:(cv2.imread(Q.FO[m['folha']],-1)[m['q'][0][1]:m['q'][0][1]+m['q'][0][3],m['q'][0][0]:m['q'][0][0]+m['q'][0][2]],m['q'][0][4],m['q'][0][5],m['k']))(json.load(open('/home/claude/rw/tools/pinguim_original.json')))
            alvo=(S.shape[0] if modo=='h' else S.shape[1])*kk; e=alvo/ref/KU; dx=(ax-base(S)[0])*kk/KU; P=[]
            for r in (0,6):
                Z=ce[c+r]; Zj=T.justo(Z); Zp=T.pixel(Zj,Zj.shape[0]*e,30,True); bx,by=base(Zp); P.append((Zp,bx+dx,by))
            if k=='lobo': P[1]=(P[1][0],P[1][1],P[1][2]+6)
            if k in('corvo','slime'): P[1]=(P[1][0],P[1][0].shape[1]/2,P[0][2]*.5+P[1][0].shape[0]*.5)
            R=[]
            for i,le_,sq,emp in((0,.03,.98,1),(0,0,1,0),(0,-.03,.98,-1),(0,-.06,.955,-2),(0,-.04,.97,-1),(1,.05,1.02,3),(1,.02,1.0,1),(1,-.03,.99,-1)):
                Zp,bx,by=P[i]; F,xx,yy=Q.quadro(Zp,bx,by); R.append((Q.dobra(F,xx,yy,le_,sq,emp,Zp.shape[0]),xx,yy))
            q=[]
            for F,xx,yy in R:
                a=F[...,3]>20; ys,xs=np.nonzero(a); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; Z=F[y0:y1,x0:x1]; h,w=Z.shape[:2]
                if X+w+2>LW: X=2; Y+=lin+2; lin=0
                C.append((X,Y,Z)); q.append([int(X),int(Y),int(w),int(h),round(float(xx-x0),1),round(float(yy-y0),1)]); X+=w+2; lin=max(lin,h)
            J[k+'_ataca']={'folha':'golpe13','k':KU,'q':q}
            if k=='pinguim': J['pinguim_anda']={'folha':'golpe13','k':KU,'q':[q[z] for z in(1,2,3,2,1,0,0,1)]}
            REC.append((k,S,kk,[q[1],q[5]]))
    O=np.zeros((Y+lin+2,LW,4),np.uint8)
    for a,b,Z in C: O[b:b+Z.shape[0],a:a+Z.shape[1]]=Z
    cv2.imwrite(A+'golpe13.png',O); json.dump(J,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); print(O.shape)
    V=np.full((8*140,3*560,3),(110,80,70),np.uint8)
    for n,(k,S,kk,q) in enumerate(REC):
        x=n%3*560+90; y=n//3*140+130
        for im,ax,ay,kz in [(S,S.shape[1]/2,S.shape[0],kk)]+[(O[a[1]:a[1]+a[3],a[0]:a[0]+a[2]],a[4],a[5],KU) for a in q]:
            z=cv2.resize(im,None,fx=kz*1.4,fy=kz*1.4,interpolation=cv2.INTER_AREA if kz<1 else 0); u=int(x-ax*kz*1.4); v=int(y-ay*kz*1.4); 
            for yy in range(z.shape[0]):
                for xx in range(z.shape[1]):
                    if z[yy,xx,3]>100 and 0<=v+yy<V.shape[0] and 0<=u+xx<V.shape[1]: V[v+yy,u+xx]=z[yy,xx,:3]
            x+=180
    cv2.imwrite('/tmp/a.png',V)

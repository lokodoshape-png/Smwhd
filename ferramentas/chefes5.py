"""Chefes: 8 da prancha 'Pacote completo de assets' e a Rainha Morangona da prancha própria dela."""
import cv2,numpy as np,itens5
from ricky5 import limpa
Q=cv2.imread('/home/claude/pack3/Ricky_World_Pacote_Unico_Chefes_Arenas_Audio/01_REFERENCIAS_VISUAIS/rainha_morangona_tres_fases.png')
R0=cv2.imread('/home/claude/pack3/Ricky_World_Pacote_Unico_Chefes_Arenas_Audio/01_REFERENCIAS_VISUAIS/atlas_chefes_streamers.png')
def escuro(I,x0,y0,x1,y1,lim=34,minimo=120,fecha=3):
    f=I[y0:y1,x0:x1]; b=(f.max(2)<lim).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(b,connectivity=4); H,W=b.shape; fora=np.isin(l,[i for i in range(1,n) if s[i,0]==0 or s[i,1]==0 or s[i,0]+s[i,2]==W or s[i,1]+s[i,3]==H]); m=(~fora).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((fecha,fecha)))); r=[]
    for i in sorted(range(1,n),key=lambda i:s[i,0]):
        x,y,w,h,_=s[i]; mm=((l==i)&(m>0))[y:y+h,x:x+w]
        if mm.sum()<minimo: continue
        yy,xx=np.where(mm); g=np.dstack([f[y:y+h,x:x+w],(mm*255).astype(np.uint8)])[yy.min():yy.max()+1,xx.min():xx.max()+1]; r.append(((x+x0,y+y0,w,h),g))
    return r
L=dict(q1=[escuro(Q,*c) for c in ((608,28,840,96),(850,28,1096,96),(1104,28,1520,96),(320,116,728,194),(740,116,1054,194),(1064,116,1520,194))],q2=[escuro(Q,*c) for c in ((606,242,842,310),(852,242,1152,310),(1164,242,1520,310),(292,334,660,408),(672,334,1012,408),(1024,334,1206,408),(1220,334,1518,410))],q3=[escuro(Q,*c) for c in ((624,458,870,532),(880,458,1200,532),(1212,458,1520,532),(308,558,660,640),(672,558,1020,642),(1034,558,1230,642),(1240,558,1520,642))],mi=[escuro(Q,24,708,516,790)],fx=[escuro(Q,544,702,1068,806)],gr=[escuro(Q,1096,696,1518,812)])
def folha():
    v=np.full((1500,1700,3),(200,160,100),np.uint8); y=80
    def lin(G,nm):
        nonlocal y; x=30; cv2.putText(v,nm,(0,y-30),0,.35,(0,0,0),1)
        for i,(b,f) in enumerate(G):
            h,w=f.shape[:2]
            if x+w>1690 or h>120: continue
            a=f[...,3:]//255; h=min(h,y); f=f[-h:]; a=a[-h:]; v[y-h:y,x:x+w]=np.where(a,f[...,:3],v[y-h:y,x:x+w]); cv2.putText(v,str(i),(x,y+10),0,.35,(0,0,0),1); x+=w+8
        y+=92 if nm!='gr' else 130
    for k in ('q1','q2','q3'): lin(sum(L[k],[]),k)
    for k in ('mi','fx','gr'): lin(L[k][0],k)
    for r in range(8): lin([(b,limpa(f)) for b,f in sorted(itens5.I,key=lambda q:q[0][0]) if int((b[1]+b[3]/2-432)/43.4)==r],f'b{r+1}'); y-=30
    cv2.imwrite('c1.png',v[:y])
T=[escuro(R0,240,108,500,157,58,160),escuro(R0,256,184,500,217,58,160),escuro(R0,1252,108,1526,156,58,160),escuro(R0,1266,176,1526,217,58,160),escuro(R0,1272,354,1526,396,58,160),escuro(R0,1272,422,1526,461,58,160),escuro(R0,1236,8,1268,52,70,60)]
B=[[(b,limpa(f)) for b,f in sorted(itens5.I,key=lambda q:q[0][0]) if int((b[1]+b[3]/2-432)/43.4)==r] for r in range(8)]
def separa(L):
    """quadros vizinhos que vieram grudados num recorte so"""
    o=[]
    for b,f in L:
        if f.shape[1]<100 or f.shape[0]>60: o.append((b,f)); continue
        c=(f[...,3]>0).sum(0)>0; x=0
        while x<len(c):
            if not c[x]: x+=1; continue
            e=x
            while e<len(c) and c[max(0,e-1):e+3].any(): e+=1
            q=f[:,x:e]; r=np.where((q[...,3]>0).any(1))[0]; q=q[r[0]:r[-1]+1]
            if q.shape[0]>8 and e-x>8: o.append(((b[0]+x,b[1]+r[0],e-x,q.shape[0]),q))
            x=e
    return o
B=[separa(r) if k in(4,6) else r for k,r in enumerate(B)]
def cresce(f,k,cores=40):
    """aumenta mantendo poucas cores e borda seca: continua pixel art na mesma grade"""
    f=cv2.copyMakeBorder(f,1,1,1,1,cv2.BORDER_CONSTANT,value=(0,0,0,0)); c=f[...,:3].copy(); m=(f[...,3]==0).astype(np.uint8); c=cv2.inpaint(c,m,2,cv2.INPAINT_TELEA); w,h=round(f.shape[1]*k),round(f.shape[0]*k); g=cv2.resize(c,(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32); g=np.clip(g+(g-cv2.GaussianBlur(g,(0,0),1.3))*.7,0,255); a=cv2.resize(f[...,3].astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)>128
    p=g[a]; cv2.setRNGSeed(3); _,l,q=cv2.kmeans(p.astype(np.float32),min(cores,len(p)),None,(3,20,.5),1,cv2.KMEANS_PP_CENTERS); o=np.zeros((h,w,4),np.uint8); o[a,:3]=q[l[:,0]].astype(np.uint8); o[a,3]=255
    b=a&~(cv2.erode(np.pad(a,1).astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))[1:-1,1:-1]>0); o[b,:3]=(o[b,:3]*.35).astype(np.uint8); return o
def corpo(f):
    """só a maior peça (tira projétil e estrela grudados no recorte)"""
    n,l,s,_=cv2.connectedComponentsWithStats((f[...,3]>0).astype(np.uint8),connectivity=4); W=f.shape[1]; c=[i for i in range(1,n) if s[i,0]<W*.3] or range(1,n); i=max(c,key=lambda i:s[i,4]); x,y,w,h,_=s[i]; g=f[y:y+h,x:x+w].copy(); g[l[y:y+h,x:x+w]!=i]=0; return g
def faz(anda,ataca,morto,k): return dict(anda=[cresce(corpo(f),k) for f in anda],ataca=[cresce(corpo(f),k) for f in ataca],morto=[cresce(corpo(f),k) for f in morto])
g=lambda L,*i:[L[j][1] for j in i]
q1,q2,q3=[sum(L[k],[]) for k in('q1','q2','q3')]
def alt(L,h0): return [(b,f) for b,f in L if f.shape[0]>=h0]
G1,D1,G2,D2,G5,D5=[alt(T[i],22) for i in range(6)]
SETS=dict(
 trollzito=faz(g(G1,0,1,2,1),g(G1,3),g(D1,2),1.9), moneycoach=faz(g(G2,0,1,2,1),g(G2,3),g(D2,2),1.9), climatico=faz(g(B[2],1,2,3,4),g(B[2],6,7),g(B[2],7),2.3),
 teorico=faz(g(B[3],1,2,3,4),g(B[3],6),g(B[3],0),2.25), ragegamer=faz([f for b,f in B[4] if 24<f.shape[0]<42 and f.shape[1]<40][:4],[f for b,f in B[4] if 24<f.shape[0]<42 and f.shape[1]>24][5:6],[f for b,f in B[4] if 24<f.shape[0]<42 and f.shape[1]<40][2:3],2.3), guruzinha=faz(g(B[5],0,1,2,3) if 0 else [f for b,f in B[5] if 24<f.shape[0]<40 and f.shape[1]<40][:4],[f for b,f in B[5] if 24<f.shape[0]<40 and f.shape[1]<40][3:4],[f for b,f in B[5] if 24<f.shape[0]<40 and f.shape[1]<40][1:2],2.4),
 haterzinho=faz(g(B[6],4,5,3,5),g(B[6],0,1),g(B[6],4),2.3), botnet=faz(g(B[7],0,1,2,3),g(B[7],4,6),g(B[7],5),2.3),
 rainha=faz([f for _,f in q1[3:7]],[q1[10][1],q1[7][1]],[q1[23][1]],1.35), rainha2=faz([f for _,f in q2[0:4]],[f for _,f in q2[21:26] if f.shape[0]>40],[q1[22][1]],1.5), rainha3=faz([f for _,f in q3[1:5]],[q3[11][1],q3[6][1]],[q1[23][1]],1.9))
def ef(f,k=1.): return cresce(f,k) if k>1 else f
MIC=T[6][0][1]; FX=L['fx'][0]; MI=[f for _,f in L['mi'][0]]
red_q=[f for b,f in itens5.I if False] or limpa(next(f for b,f in itens5.I if b[2]>25 and b[2]<60 and int((b[1]+b[3]/2-432)/43.4)==6 and b[0]>470 and b[0]<540)); ruido=0
TIROS=dict(grito=[ef(limpa(B[0][-1][1]),1.4)],mic=[MIC],nota=[limpa(B[1][-3][1]),limpa(B[1][-2][1])],cristal_gelo=[cresce([f for b,f in B[2] if f.shape[1]>60][0][:,-46:-10],1.0)],olho_t=[f for b,f in B[3] if abs(f.shape[0]-f.shape[1])<8 and f.shape[0]>22 and f[...,2][f[...,3]>0].mean()>150][:1],orbe_r=[f for b,f in B[3] if 18<f.shape[0]<34 and abs(f.shape[0]-f.shape[1])<5][-1:],furia_p=[cresce(f,1.7) for b,f in B[4] if 14<f.shape[1]<34 and f.shape[0]<22][:1],orbe_h=[f for b,f in B[5] if f.shape[0]>24 and f.shape[1]>24 and abs(f.shape[0]-f.shape[1])<6 and f[...,1][f[...,3]>0].mean()<130][-1:],hate=[red_q],cometa=[B[6][-1][1]],nucleo=[B[7][-1][1]],morango=[FX[1][1]],geleia=[FX[11][1]],semente=[q3[20][1]],onda_g=[FX[7][1]],onda=None)
TIROS={k:v for k,v in TIROS.items() if v}
if __name__=='__main__':
    v=np.full((1700,1700,3),(200,160,100),np.uint8); y=220
    x=6
    for nm,S in SETS.items():
        for k in S:
            for f in S[k]:
                h,w=f.shape[:2]
                if x+w>1690: x=6;y+=170
                a=f[...,3:]//255; v[y-h:y,x:x+w]=np.where(a,f[...,:3],v[y-h:y,x:x+w]); x+=w+6
        cv2.putText(v,nm,(x-60,y+12),0,.4,(0,0,0),1)
    y+=120;x=6
    for k,S in list(TIROS.items())+[('mi',MI)]:
        for f in S:
            h,w=f.shape[:2]; 
            if x+w>1690: x=6;y+=80
            a=f[...,3:]//255; v[y-h:y,x:x+w]=np.where(a,f[...,:3],v[y-h:y,x:x+w]); cv2.putText(v,k,(x,y+12),0,.35,(0,0,0),1); x+=max(w,40)+8
    cv2.imwrite('c1.png',v[:y+30])

"""lojistas novos (tools/hf13/loj1..4.jpeg) -> arte/loj13.png + metas npg_* (balcão, 8 quadros) e np_* (mapa, com pausas, piscada e gesto). A Bee deu lugar à Kyra e fica de fora."""
import sys,json,cv2,numpy as np; sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']
import gente13 as G0
from guialoj import P
A='/home/claude/rw/jogo/arte/'; S=json.load(open(A+'sprites.json')); L=np.zeros((2200,2048,4),np.uint8); X=2; Y=2; al=0; PV=[]
MAPA=[0]*9+[3]+[0]*8+[5]*7+[0]*7+[3]+[0]*6+[4]*6
def poe(F):
    global X,Y,al; h,w=F.shape[:2]
    if X+w+3>2048: X=2; Y+=al+3; al=0
    L[Y:Y+h,X:X+w]=F; q=[X,Y,w,h]; X+=w+3; al=max(al,h); return q
for i,p in enumerate(P):
    Z=G0.limpa(G0.chave(cv2.imread(f'/home/claude/rw/tools/hf13/loj{i+1}.jpeg'),i==3),40); n,l,s,c=cv2.connectedComponentsWithStats((Z[...,3]>0).astype(np.uint8))
    for r,nome in enumerate(p):
        if nome=='bee': continue
        F=[]
        for k in range(8):
            m=np.isin(l,[q for q in range(1,n) if int(c[q][0]//312)==k and int(c[q][1]//832)==r]); G=Z.copy(); G[...,3]*=m; G[...,:3]*=m[...,None]; ys,xs=np.nonzero(m); H=ys.max()-ys.min(); t=ys<ys.min()+H*.38; F.append((G,ys.min(),ys.max()+1,xs.min(),xs.max()+1,np.median(xs[t])))
        base=int(np.median([f[2] for f in F[:4]])); alt=base-F[0][1]; dx=F[0][5]-(F[0][3]+F[0][4])/2
        for id_,h,k,un in(('npg_',150,189,1),('np_',84,57,0)):
            e=h/alt; Q=[]
            for G,y0,y1,x0,x1,cx in F: R=G0.reduz(G[y0:y1,x0:x1],e); Q.append(poe(R)+[round((cx-dx-x0)*e,1),round((base-y0)*e,1)])
            S[id_+nome]={'folha':'loj13','k':round(k/h,3),'q':Q if un else [Q[j] for j in MAPA]}
            if un: PV.append(Q)
        print(nome,alt)
S['np_kyra']['q']=None; a=S['npg_kyra']; S['np_kyra']={'folha':'kyra13','k':round(57/80,3),'q':[a['q'][j] for j in MAPA]}
L=L[:Y+al+2]; cv2.imwrite(A+'loj13.png',L); json.dump(S,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); print(L.shape)

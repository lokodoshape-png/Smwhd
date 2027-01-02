"""põe as poses da corda na folha do jogo e cria subir/descer com os quadros de escada que já existem (sem desenho novo: só a mão como apoio)"""
import pickle,json,os,cv2,numpy as np
R=pickle.load(open('/home/claude/rw/engenho/riky_corda.pkl','rb')); A='/home/claude/rw/jogo/arte/'; S=json.load(open(A+'sprites.json')); IT=[(b,n,i,*g) for b,D in R.items() for n,F in D.items() for i,g in enumerate(F)]; T=np.zeros((2048,1024,4),np.uint8); x=y=1; h=0
for k in [k for k in S if k.startswith('r13_') and k.rsplit('_',1)[1] in('corda','larga','cipo')]: del S[k]
for b,n,i,G,ax,ay in sorted(IT,key=lambda t:-t[3].shape[0]):
    H,W=G.shape[:2]
    if x+W+1>1024: x=1; y+=h+2; h=0
    T[y:y+H,x:x+W]=G; S.setdefault(f'r13_{b}_{n}',{'folha':'riky13_corda','k':1.1,'q':[None]*len(R[b][n])})['q'][i]=[x,y,W,H,round(float(ax),1),round(float(ay),1)]; x+=W+2; h=max(h,H)
T=T[:y+h+1]; cv2.imwrite(A+'riky13_corda.png',T,[cv2.IMWRITE_PNG_COMPRESSION,9]); print('folha',T.shape,os.path.getsize(A+'riky13_corda.png')//1024,'KB')
for b in R: # subir e descer: a mão erguida fica na corda e troca de lado
    e=S[f'r13_{b}_escada']; f=cv2.imread(A+e['folha']+'.png',-1); Q=[]; hx=[]
    for q in e['q']: I=f[q[1]:q[1]+q[3],q[0]:q[0]+q[2],3]>0; top=np.nonzero(I[:7].any(0))[0]; hx.append((top.min()+top.max())/2); 
    alt=max(q[5] for q in e['q'])
    for i,q in enumerate(e['q']): mx=hx[i] if i%3 else q[2]/2; mx=q[4]+(mx-q[4])*.8; Q.append([*q[:4],round(float(mx),1),round(float(q[5]-alt+4),1)])
    S[f'r13_{b}_cipo']={'folha':e['folha'],'k':e['k'],'q':Q}
for n in('corda','larga','cipo'): z=S[f'r13_ricky_{n}']; S[f'r13_mini_{n}']={**z,'k':z['k']*.56}
t=json.dumps(S,ensure_ascii=False,separators=(',',':')); json.loads(t); open(A+'sprites.json.novo','w').write(t); os.replace(A+'sprites.json.novo',A+'sprites.json')

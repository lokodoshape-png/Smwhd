# folha-guia dos enfeites de cada mundo: 2 linhas x 4 colunas, na ordem p0..p7
import json,cv2,numpy as np
A='/home/claude/rw/jogo/arte/'; J=json.load(open(A+'mundos.json')); T=[]
for w in range(1,11):
    a=J[str(w)]; P=sorted([k for k in a if k[0]=='p' and k[1:].isdigit()],key=lambda k:int(k[1:])); I=cv2.imread(A+f'mundo_{w}.png',-1); B=(255,0,255) if w not in(4,7,10,9) else (0,255,0)
    G=np.full((1024,1536,3),B,np.uint8); print(w,len(P),[(k,a[k][2:4]) for k in P])
    for i,k in enumerate(P[:8]):
        x,y,cw,ch=[int(v*3) for v in a[k][:4]]; Z=I[y:y+ch,x:x+cw]; e=min(340/cw,460/ch,1.3); Z=cv2.resize(Z,(int(cw*e),int(ch*e)),interpolation=cv2.INTER_NEAREST); r,c=divmod(i,4); X=c*384+192-Z.shape[1]//2; Y=r*512+490-Z.shape[0]; m=Z[...,3:]>128; S=G[Y:Y+Z.shape[0],X:X+Z.shape[1]]; S[:]=np.where(m,Z[...,:3],S)
    cv2.imwrite(f'/home/claude/rwgit/ferramentas/guias/enf{w:02d}.png',G); T.append(cv2.resize(G,(480,320)))
T+=[T[0]*0]*2; cv2.imwrite('/tmp/enf.png',np.vstack([np.hstack(T[i:i+4]) for i in range(0,12,4)]))

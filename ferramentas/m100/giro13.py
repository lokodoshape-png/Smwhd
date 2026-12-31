"""giro de 360 graus da capa (gm-capa-giro): 16 quadros, 22,5 graus cada, preso pelo centro do corpo e pelos pés."""
import sys; ARG=sys.argv[1:]; sys.argv=['x']
import riky13 as R,cv2,json,numpy as np
I=cv2.resize(cv2.imread(R.D+'gm-capa-giro.jpeg'),(1536,1024),interpolation=cv2.INTER_CUBIC); FU=R.C.fundo(I[...,[1,0,2]].copy())
M=cv2.morphologyEx((~FU).astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); n,l,s,c=cv2.connectedComponentsWithStats(M); g=sorted(range(1,n),key=lambda i:-s[i,4])[:16]; ys=sorted(g,key=lambda i:c[i,1]); L=[sorted(ys[k:k+8],key=lambda i:c[i,0]) for k in(0,8)]
print([[int(s[i,3]) for i in r] for r in L]); alt=np.median([s[i,3] for r in L for i in r]); e=84.0/1.1/alt; X=2; C=[]; Q=[]; H=0
for r in L:
    ch=max(s[i,1]+s[i,3] for i in r)
    for i in r:
        x,y,w,h=s[i,:4]; Z=R.C.tira_verde(np.dstack([I,(l==i).astype(np.uint8)*255]))[y:y+h,x:x+w]; G=R.T.pixel(Z,h*e,36,True); k=G.shape[0]/h; f=(l==i)[y+int(h*.93):y+h,x:x+w]; fx=np.nonzero(f)[1]; cab=np.nonzero((l==i)[y:y+int(h*.35),x:x+w])[1]
        ax=(cab.min()+cab.max())/2; Q.append([X,2,G.shape[1],G.shape[0],round(float(ax*k),1),round(float(h*k),1)]); C.append((X,G)); X+=G.shape[1]+2; H=max(H,G.shape[0])
O=np.zeros((H+4,X,4),np.uint8)
for x,G in C: O[2:2+G.shape[0],x:x+G.shape[1]]=G
cv2.imwrite(R.A+'riky13_capagiro.png',O); J=json.load(open(R.A+'sprites.json')); J['r13_capa_giro']={'folha':'riky13_capagiro','k':1.1,'q':Q}; json.dump(J,open(R.A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False)
F=O[...,:3]*(O[...,3:]>0)+90*(O[...,3:]==0); cv2.imwrite('/tmp/c.png',cv2.resize(F.astype(np.uint8),None,fx=1.4,fy=1.4,interpolation=0))

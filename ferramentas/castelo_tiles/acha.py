import cv2,numpy as np
V=[]
for w in range(1,11):
    I=cv2.imread(f'movel/{w}.webp'); b=np.median(np.vstack([I[:12].reshape(-1,3),I[-12:].reshape(-1,3),I[:,:12].reshape(-1,3)]),0)
    d=np.abs(I.astype(int)-b).sum(2); m=(d>90).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)));
    n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((7,7))),connectivity=8); r=[s[i] for i in range(1,n) if s[i,4]>2500]
    O=I.copy()
    for i,(x,y,a,h,_) in enumerate(r): cv2.rectangle(O,(x,y),(x+a,y+h),(0,0,0),3); cv2.putText(O,f'{i}',(x+6,y+44),0,1.5,(255,255,255),5); cv2.putText(O,f'{i}',(x+6,y+44),0,1.5,(0,0,255),3)
    print(w,b,[(i,)+tuple(int(v) for v in q[:4]) for i,q in enumerate(r)]); V.append(cv2.resize(O,(768,512)))
cv2.imwrite('/tmp/ac.jpg',np.vstack([np.hstack(V[i:i+2]) for i in range(0,10,2)]))

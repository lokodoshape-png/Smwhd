import cv2,numpy as np,sys
N=dict(abmarcha=16,abselfie=24,abencosta=24,abcorre=24,absusto=24,abheroi=24,abescorrega=16,abave=16,abmao=16)
R=[]
for n in sys.argv[1:]:
    I=cv2.imread(f'/home/claude/rw/tools/sc/{n}_v.png',-1); print(n,I.shape); k=N[n]; w=I.shape[1]//k if I.shape[1]//k>200 else 0
    if not w: print('grade?'); continue
    r=[]
    for i in range(0,k,k//8):
        c=I[:,i*w:(i+1)*w]; c=cv2.resize(c,(240,240*c.shape[0]//w)); 
        if c.shape[2]==4: a=c[...,3:]/255.; c=(c[...,:3]*a+np.array([150,130,110])*(1-a)).astype(np.uint8)
        c=c[:310]; c=np.vstack([c,np.zeros((310-c.shape[0],240,3),np.uint8)]); r.append(c)
    R.append(np.hstack(r[:8]))
cv2.imwrite('/tmp/b.jpg',np.vstack(R))

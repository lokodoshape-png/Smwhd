import cv2,json,numpy as np
J=json.load(open('/home/claude/rw/tools/enf_original/mundos.json'))['10']; M=cv2.imread('/home/claude/rw/tools/enf_original/mundo_10.png',-1)[1::3,1::3]
C=np.zeros((1024,1536,3),np.uint8); C[:]=(0,255,0)
def poe(k,x,y,z,w=None,cx=0):
    a=J[k]; P=M[a[1]:a[1]+a[3],a[0]+cx:a[0]+(cx+w if w else a[2])]; P=cv2.resize(P,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST); h,q=P.shape[:2]; al=P[...,3:]/255.; S=C[y:y+h,x:x+q]; P=P[:,:S.shape[1]]; al=al[:,:S.shape[1]]; S[:]=S*(1-al)+P[...,:3]*al; print(k,x,y,q,h)
print({k:v for k,v in J.items() if k[0]!='p' or k in('pe','pm','pd','pi')})
poe('meio',0,40,6); poe('pi',108,330,6); poe('corpo',40,640,5,96); poe('le',560,640,5); poe('ld',660,640,5); poe('esq',780,660,6); poe('dir',1080,660,6)
cv2.imwrite('/tmp/ter10.png',C)

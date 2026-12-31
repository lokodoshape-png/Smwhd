import cv2,json,numpy as np
J0=json.load(open('/home/claude/rw/tools/enf_original/mundos.json')); L={'meio':(0,10,6),'pi':(0,262,5),'le':(850,560,5),'ld':(930,560,5),'esq':(1040,600,5),'dir':(1280,600,5)}; BL=(20,500,4)
if __name__=='__main__':
    for w in range(1,10):
        J=J0[str(w)]; M=cv2.imread(f'/home/claude/rw/tools/enf_original/mundo_{w}.png',-1)[1::3,1::3]; mg=w in(1,2,3,5,6,8); C=np.zeros((1024,1536,3),np.uint8); C[:]=(255,0,255) if mg else (0,255,0)
        def poe(P,x,y,z): P=cv2.resize(P,None,fx=z,fy=z,interpolation=0)[:1024-y,:1536-x]; h,q=P.shape[:2]; a=P[...,3:]/255.; S=C[y:y+h,x:x+q]; S[:]=S*(1-a)+P[...,:3]*a
        for k,(x,y,z) in L.items(): a=J[k]; poe(M[a[1]:a[1]+a[3],a[0]:a[0]+a[2]],x+(200 if k=='pi' else 0),y,z)
        a=J['corpo']; b=M[a[1]:a[1]+64,a[0]:a[0]+96]; T=np.tile(b,(3,3,1))[:128,:200]; poe(T,*BL); cv2.imwrite(f'/home/claude/rwgit/ferramentas/guias/ter{w:02d}.png',C)
        print(w,[J[k][2:] for k in L])

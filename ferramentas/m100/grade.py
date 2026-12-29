import cv2,numpy as np,sys
def grade(I):
    I=I.astype(np.int16); r=[]
    for ax in (0,1):
        g=np.abs(np.diff(I,axis=ax)).sum(2).sum(1-ax).astype(float); g=np.minimum(g,np.percentile(g,99)); x=np.arange(len(g)); b=(-1,0,0)
        for p in np.arange(9.,14.5,.02):
            c=(g*np.exp(-2j*np.pi*(x+1)/p)).sum(); s=abs(c)/g.sum()
            if s>b[0]: b=(s,p,(-np.angle(c)/(2*np.pi)*p)%p)
        r.append(b)
    return r
def pega(n):
    I=cv2.imread(f'/home/claude/m100/src/{n}.webp'); fundo=np.median(I[:40].reshape(-1,3),0); (sy,py,oy),(sx,px,ox)=grade(I)
    p=py if sy>sx else px; 
    if abs(py-px)<.12: p=(py+px)/2
    ys=np.arange(oy,1024-p,p); xs=np.arange(ox,1024-p,p); m=p*.28; O=np.zeros((len(ys),len(xs),3),np.uint8)
    for j,y in enumerate(ys):
        for i,x in enumerate(xs): a,b,c,d=int(round(y+m)),int(round(y+p-m)),int(round(x+m)),int(round(x+p-m)); O[j,i]=np.median(I[a:max(a+1,b),c:max(c+1,d)].reshape(-1,3),0)
    D=np.abs(O.astype(int)-fundo).max(2); cin=(O.max(2).astype(int)-O.min(2)<18)
    lim=22; f=D<lim
    # sombra cinza no chao: neutra, no pe da figura
    H=len(ys); lum=O.mean(2); sb=cin&(lum<fundo.mean()-20)&(lum>60)&(np.arange(H)[:,None]>H*.83)&(np.arange(H)[:,None]>0)
    if 'blindado' in n: sb&=lum>130
    f=(f|sb).astype(np.uint8); nn,l=cv2.connectedComponents(f,connectivity=4); bo=set(l[0])|set(l[-1])|set(l[:,0])|set(l[:,-1]); a=~np.isin(l,[z for z in range(1,nn) if z in bo or (l==z).sum()>=6 and D[l==z].max()<14])|(f==0)
    a=a.astype(np.uint8); nn,l,s,_=cv2.connectedComponentsWithStats(a,connectivity=8); a=l==1+np.argmax(s[1:,4])
    y,x=np.nonzero(a); R=np.dstack([O,a.astype(np.uint8)*255])[y.min():y.max()+1,x.min():x.max()+1]; R[R[...,3]==0]=0; return R,round(p,2),(round(sy,2),round(sx,2),round(py,2),round(px,2))
F=('ricky','cabeludo','capa','gelo','eletrico','blindado','ninja','submarino','mineiro','gigante')
if __name__=='__main__':
    L=[]
    for f in F:
        for v in ('frente','costas'): R,p,q=pega(f'{f}_{v}'); print(f,v,R.shape,p,q); np.save(f'/home/claude/m100/{f}_{v}.npy',R); L.append(R)
    z=5; W=80; H=84; C=np.full((4*H*z,5*W*z,3),(110,170,120),np.uint8)
    for i,R in enumerate(L):
        y0=(i//5)*H*z; x0=(i%5)*W*z; h,w=R.shape[:2]; B=cv2.resize(R,None,fx=z,fy=z,interpolation=0)[:H*z,:W*z]; t=C[y0:y0+B.shape[0],x0:x0+B.shape[1]]; m=B[...,3]>0; t[m]=B[m][:,:3]
        for k in range(0,80,10): cv2.putText(C,str(k),(x0+k*z,y0+H*z-3),0,.35,(0,0,255)); cv2.line(C,(x0+k*z,y0),(x0+k*z,y0+H*z),(90,150,100) if k else (0,0,0),1); cv2.line(C,(x0,y0+k*z),(x0+W*z,y0+k*z),(90,150,100),1); cv2.putText(C,str(k),(x0+W*z-18,y0+k*z+10),0,.35,(0,0,255))
        cv2.imwrite(f'/tmp/gr{i//10}.png',C[(i//10)*2*H*z:(i//10+1)*2*H*z])

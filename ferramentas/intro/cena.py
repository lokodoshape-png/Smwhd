import cv2,numpy as np,json,math,sys,subprocess,random
J='/home/claude/rw/jogo/'; W,H=1280,720; FPS=30; M=json.load(open(J+'arte/sprites.json')); MD=json.load(open(J+'fases/abertura.json')); F={}
rd=lambda p:cv2.imread(p,cv2.IMREAD_UNCHANGED)
def folha(n):
    if n not in F: F[n]=rd(J+f'arte/{n}.png')
    return F[n]
def spr(n,i,h):
    m=M[n]; q=m['q'][i%len(m['q'])]; s=folha(m['folha'])[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])]; k=h/ (m['q'][0][3]); return cv2.resize(s,None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST),(q[4]*k,q[5]*k)
ab={}
def tira(n,k):
    if n not in ab:
        open(f'/tmp/{n}.webp','wb').write(open(J+f'fundos/ab_{n}.fundo','rb').read()); ab[n]=rd(f'/tmp/{n}.webp')
    a=MD[n]; k%=int(a[1]); x=int(k%a[0]*a[2]); y=int(k//a[0]*a[3]); return ab[n][y:y+int(a[3]),x:x+int(a[2])],(a[4],a[5])
def cola(b,s,cx,cy,rot=0,esc=(1,1),op=1,tom=None,add=False,piv=None):
    """cola a figura com o pivo em cx,cy"""
    h,w=s.shape[:2]; piv=piv or (w/2,h); c,sn=math.cos(rot),math.sin(rot); A=np.float32([[c*esc[0],-sn*esc[1],0],[sn*esc[0],c*esc[1],0]]); A[0,2]=cx-(A[0,0]*piv[0]+A[0,1]*piv[1]); A[1,2]=cy-(A[1,0]*piv[0]+A[1,1]*piv[1])
    if s.shape[2]==3: s=np.dstack([s,np.full(s.shape[:2],255,np.uint8)])
    co=np.float32([[0,0,1],[w,0,1],[0,h,1],[w,h,1]])@A.T; x0,y0=np.floor(co.min(0)).astype(int)-1; x1,y1=np.ceil(co.max(0)).astype(int)+1; x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0: return
    B=A.copy(); B[0,2]-=x0; B[1,2]-=y0; p=s.astype(np.float32); p[...,:3]*=p[...,3:]/255; r=cv2.warpAffine(p,B,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); a=r[...,3:]/255*op; rgb=r[...,:3]*op
    if tom is not None: rgb=rgb*np.float32(tom)[::-1]
    z=b[y0:y1,x0:x1]; b[y0:y1,x0:x1]=(z+rgb) if add else z*(1-a)+rgb
def cam(im,z=1.0,cx=.5,cy=.5,dx=0,dy=0,rot=0):
    h,w=im.shape[:2]; e=max(W/w,H/h)*z; px=min(max(cx*w,W/2/e),w-W/2/e); py=min(max(cy*h,H/2/e),h-H/2/e); A=cv2.getRotationMatrix2D((px,py),rot,e); A[0,2]+=W/2-px+dx; A[1,2]+=H/2-py+dy
    return cv2.warpAffine(im,A,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)[...,:3]
def shake(t,f): return (math.sin(t*97)*f+math.sin(t*53)*f*.4, math.cos(t*83)*f)
def cor(c): return np.float32(c[::-1])
def veu(b,c,a): b*=1-a; b+=cor(c)*a
def brilho(b,x,y,r,c,a):
    x0,y0,x1,y1=int(max(0,x-r)),int(max(0,y-r)),int(min(W,x+r)),int(min(H,y+r))
    if x1<=x0 or y1<=y0: return
    yy,xx=np.mgrid[y0:y1,x0:x1]; d=1-np.sqrt((xx-x)**2+(yy-y)**2)/r; d=np.clip(d,0,1)**2; b[y0:y1,x0:x1]+=d[...,None]*cor(c)*a
def anel(b,x,y,r,g,c,a):
    o=np.zeros((H,W),np.uint8); cv2.circle(o,(int(x),int(y)),max(1,int(r)),255,max(1,int(g)),cv2.LINE_AA); b+=(o[...,None]/255.)*cor(c)*a
def brasas(b,t,n,c,vx=30,vy=-120,s=4,sem=0):
    R=random.Random(sem)
    for k in range(n):
        x=(R.random()*W+vx*t*(.5+R.random()))%W; y=(R.random()*H+vy*t*(.5+R.random()))%H; q=int(s*(.6+R.random())); a=.5+.5*math.sin(t*6+k); cv2.rectangle(b,(int(x),int(y)),(int(x)+q,int(y)+q),tuple(float(v) for v in c[::-1]),-1) if a>.3 else None
def riscos(b,t,a,ang=0,c=(255,255,255),n=26,v=2600):
    o=np.zeros((H,W,3),np.float32)
    for k in range(n):
        y=(k*83.7)%H; L=220+k%4*90; x=W*1.2-((t*v*(1+k%3*.25)+k*331)%(W*1.7)); cv2.line(o,(int(x),int(y)),(int(x+L),int(y)),tuple(float(q) for q in c[::-1]),2+k%2*2)
    b+=o*a
def raios(b,cx,cy,t,c1,c2,n=14):
    b[:]=cor(c1); o=b.copy()
    for k in range(n):
        a=k*2*math.pi/n+t*.6; p=np.int32([[cx,cy],[cx+math.cos(a-.12)*2000,cy+math.sin(a-.12)*2000],[cx+math.cos(a+.12)*2000,cy+math.sin(a+.12)*2000]]); cv2.fillPoly(o,[p],tuple(float(v) for v in c2[::-1]),cv2.LINE_AA)
    b[:]=o
def raio(b,p,q,sem,c=(200,230,255),g=4):
    R=random.Random(sem); pts=[p]; n=12
    for k in range(1,n): u=k/n; pts.append((p[0]+(q[0]-p[0])*u+R.uniform(-26,26),p[1]+(q[1]-p[1])*u+R.uniform(-26,26)))
    pts=np.int32(pts+[q]); o=np.zeros((H,W,3),np.float32); cv2.polylines(o,[pts],False,tuple(float(v) for v in c[::-1]),g*3,cv2.LINE_AA); o=cv2.GaussianBlur(o,(0,0),6); cv2.polylines(o,[pts],False,(255.,255.,255.),g,cv2.LINE_AA); b+=o
def vinheta():
    yy,xx=np.mgrid[:H,:W]; d=np.sqrt(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.72))**2); return np.clip(1.12-d**3*.42,.5,1)[...,None].astype(np.float32)
VI=vinheta(); clip={}
def cl(n,t):
    i=max(1,int(t*FPS)+1); 
    while True:
        p=cv2.imread(f'v/{n}/{i:03d}.jpg')
        if p is not None: return p
        i-=1
s01=lambda a,b,t: (lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
from PIL import Image,ImageDraw,ImageFont
_tx={}
def texto(b,s,x,y,tam,c=(255,255,255),op=1,esc=1.0,borda=8):
    k=(s,tam,c)
    if k not in _tx:
        f=ImageFont.truetype(J+'arte/fonte.ttf',tam); d=ImageDraw.Draw(Image.new('L',(1,1))); bb=d.textbbox((0,0),s,font=f,stroke_width=borda); im=Image.new('RGBA',(bb[2]-bb[0]+8,bb[3]-bb[1]+8)); ImageDraw.Draw(im).text((4-bb[0],4-bb[1]),s,font=f,fill=c+(255,),stroke_width=borda,stroke_fill=(20,8,34,255)); _tx[k]=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGBA2BGRA)
    s=_tx[k]; cola(b,s,x,y,esc=(esc,esc),op=op,piv=(s.shape[1]/2,s.shape[0]/2))

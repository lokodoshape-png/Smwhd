"""pedra do número: cada portal ganha, na própria pintura, uma peça do material dele (pedra com musgo, arenito, gelo, tábua...) onde o número da fase é gravado"""
import cv2,json,numpy as np
J='/home/claude/rw/jogo/'; M=json.load(open(J+'arte/sprites.json')); I=cv2.imread('/home/claude/rw/tools/portais/n99_antes.png',-1); G=3
hx=lambda s:[int(s[i:i+2],16) for i in (4,2,0)]+[255]
# contorno, sombra, corpo, claro, brilho | altura do centro (fração) | forma
P={1:('2c3530 555f58 717c74 8f9a90 b3bdb0',.235,'pedra'),2:('6b3410 b56a1e dc9330 f2b850 ffe08c',.262,'cartucho'),3:('1f5fa8 3f9fe0 6cc8f6 a6e6ff f2fdff',.250,'gelo'),4:('30140c 5e2a18 84402204 a3562e c47a44'.replace('84402204','844022'),.170,'tabua'),5:('0c0a12 221f2c 34313f 4c4858 6f6a7c',.150,'rocha'),
 6:('7f93c4 b4c6ea dfe9fb f7faff ffffff',.165,'nuvem'),7:('5a1a78 a03cc0 d65ee0 f49cf0 ffe2ff',.165,'cristal'),8:('4a2408 9a5a14 c98a22 eebc48 fff0a0',.225,'latao'),9:('08080e 1c1e28 2c303c 454b5a 7a8294',.095,'ferro'),10:('10206a 16307c 1c3c94 58e6ff c8fbff',.200,'neon')}
def peca(n,pal,f):
    W,H=31,15; T=np.full((H,W),-1); yy,xx=np.mgrid[:H,:W]; r=np.random.default_rng(n); X=np.minimum(xx,W-1-xx); Y=np.minimum(yy,H-1-yy)
    m={'pedra':(X+Y>1),'cartucho':(((np.maximum(0,7-X))/7.)**2+((yy-7)/7.4)**2<=1.02),'gelo':(X+Y>4),'tabua':(X>=r.integers(0,2,H)[:,None]),'rocha':(X+Y*1.2>3.4)&~((X+Y<6)&((xx*3+yy*5)%7==0)),
       'cristal':(X>=np.abs(yy-7)*.75),'latao':(X+Y>1),'ferro':(X+Y>2),'neon':(X+Y>3)}.get(f)
    if f=='nuvem':
        m=np.zeros((H,W),bool)
        for x,y,q in((5,8,5),(11,6,5.6),(17,5,5.2),(22,7,5.4),(26,8.5,4.4),(15,9,5.6),(9,10,4.4),(21,10,4.6)): m|=(xx-x)**2+(yy-y)**2<=q*q
    d=np.pad(m,1); viz=lambda a,b: np.roll(d,(a,b),(0,1))[1:-1,1:-1]; borda=m&~(viz(1,0)&viz(-1,0)&viz(0,1)&viz(0,-1)); T[m]=2; T[m&(yy>=H-4)]=1; T[m&(yy<=2)]=3
    if f=='pedra': T[m&(r.random((H,W))<.05)]=1; T[m&(yy==1)&(xx%7!=0)]=4; T[(xx==25)&(yy>8)&m]=0; T[(xx==24)&(yy>10)&m]=0
    if f=='cartucho': T[m&(yy<=2)]=4; e=(((np.maximum(0,7-X))/5.4)**2+((yy-7)/5.4)**2); T[m&(e>.86)&(e<1.18)]=1
    if f=='gelo': T[m&((xx-yy)%15<4)&(yy<11)]=3; T[m&((xx-yy)%15==1)&(yy<9)]=4
    if f=='tabua': T[m&((yy==5)|(yy==10))&(r.random((H,W))<.55)]=1; T[m&(yy==1)]=4; [T.__setitem__((7,x),4) or T.__setitem__((8,x),0) for x in (3,27)]
    if f=='rocha': T[m&(r.random((H,W))<.08)]=1
    if f=='nuvem': T[m&(yy>=10)]=1; T[m&(yy<=6)]=4
    if f=='cristal': T[m&(yy<5)]=3; T[m&(yy<5)&(xx+yy<15)]=4; T[m&(yy>9)]=1
    if f in('latao','ferro'): [T.__setitem__((y,x),4) or T.__setitem__((y+1,x),0) for x in (3,27) for y in (3,10)]; T[m&(yy==1)]=4 if f=='latao' else 3
    if f=='neon': T[m]=2; T[m&(yy>9)]=1; T[m&(X+Y==5)|(m&(X==1))|(m&(Y==1))]=3
    T[borda]=0; c=np.array([hx(z) for z in pal.split()]+[[0,0,0,0]],np.uint8); return c[T]
for n,(pal,cy,f) in P.items():
    m=M[f'pt_{n}']; q=[int(v) for v in m['q'][0]]; s=I[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]; o=s.copy(); p=cv2.resize(peca(n,pal,f),None,fx=G,fy=G,interpolation=0); h,w=p.shape[:2]; x=int((m['vao'][0]+m['vao'][2]/2)*q[2]-w/2); y=max(0,int(cy*q[3]-h/2)); a=p[...,3]>0
    s[y:y+h,x:x+w][a]=p[a]; b,g,r_,al=[o[...,i].astype(int) for i in range(4)]
    if n==1: # as folhas passam por cima da pedra, só na beirada de cima e nos cantos
        v=(g>b+35)&(g>r_+12)&(al>200); z=np.zeros_like(v); z[y:y+7,x:x+w]=1; z[y:y+36,x:x+7]=1; z[y:y+36,x+w-7:x+w]=1; s[v&z]=o[v&z]
    if n==2: v=(al>200)&(r_>225)&(g>150)&(b<90); z=np.zeros_like(v); z[y:y+7]=1; s[v&z]=o[v&z]
    if n==5: # veios de lava
        for X0,Y0,D in((x+9,y+3,1),(x+w-14,y+h-20,-1)): 
            for k in range(5): s[Y0+k*3:Y0+k*3+3,X0+D*(k//2)*3:X0+D*(k//2)*3+3]=hx('ff8a1e' if k%2 else 'ffc84a')
    m['num']=[round((x+w/2)/q[2],4),round((y+h/2)/q[3],4)]
cv2.imwrite(J+'arte/n99.png',I); json.dump(M,open(J+'arte/sprites.json','w'),ensure_ascii=False,separators=(',',':'))
R=[]
for i in P:
    q=[int(v) for v in M[f'pt_{i}']['q'][0]]; s=I[q[1]:q[1]+q[3],q[0]:q[0]+q[2]]; a=s[...,3:]/255.; o=(s[...,:3]*a+np.array([120,150,110])*(1-a)).astype(np.uint8); o=cv2.resize(o,None,fx=1.6,fy=1.6,interpolation=0); c=np.zeros((384,400,3),np.uint8); c[:o.shape[0],:o.shape[1]]=o; R.append(c)
cv2.imwrite('/tmp/pt.jpg',np.vstack([np.hstack(R[i:i+5]) for i in (0,5)]))

import cv2,json,numpy as np,subprocess,math
from PIL import Image,ImageDraw,ImageFont
import sys,io
A='/home/claude/rw/jogo/'; J=json.load(open(A+'arte/sprites.json')); SS={f:cv2.imread(A+f'arte/riky13_{f}.png',-1) for f in('ricky','capa','ninja','gelo','eletrico','gigante','mineiro')}; FO='ricky'; W,H=1280,720; E=4; CH=600
def bg(n):
    im=np.array(Image.open(io.BytesIO(open(A+f'fundos/{n}.fundo','rb').read())).convert('RGB'))[...,::-1]; h=H; return cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h),interpolation=3)
T=cv2.imread('/tmp/ui/tutorial.png')[432:580,0:640]; T=cv2.resize(T,None,fx=1.0,fy=1.0); T=np.hstack([T,T[:,::-1]])
FT=ImageFont.truetype(sys.argv[1],40)
def quad(n,i,ay=0): m=J[f'r13_{FO}_{n}']; S=SS[FO]; a=m['q'][i%len(m['q'])]; return cv2.resize(S[a[1]:a[1]+a[3],a[0]:a[0]+a[2]],None,fx=E,fy=E,interpolation=0),a[4]*E,a[5]*E
def cola(F,P,x,y):
    x,y=int(x),int(y); h,w=P.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    p=P[y0-y:y1-y,x0-x:x1-x]; a=p[...,3:]/255.; F[y0:y1,x0:x1]=F[y0:y1,x0:x1]*(1-a)+p[...,:3]*a
B=bg('1_a'); B=np.hstack([B,B[:,::-1]]); B2=np.hstack([B]*3)
def R(n,k,fp,v=0,rep=1): fp*=2; v/=2; return [(n,i,v,0) for _ in range(rep) for i in range(k) for _ in range(fp)]
def pulo():
    o=[('agacha',0,2,0)]*10; N=52
    for t in range(N):
        u=t/N; y=-150*4*u*(1-u); f=('pula',min(2,int(u*6))) if u<.5 else ('cai',min(2,int((u-.5)*6))); o.append((f[0],f[1],3,y))
    return o+[('pousa',0,2,0)]*8+[('pousa',1,1,0)]*8
def corre(f): z=len(J[f'r13_{f}_corre']['q']); return [('corre',int(t*400/60/(128/z)),24,0) for t in range(80)]
def duplo(f):
    o=pulo()[:62]; vt=2 if f in('ninja','eletrico') else 1; N=58
    for t in range(N):
        u=t/(N-1); y=-190*4*u*(1-u); c=min(1,u/.62)
        if c<.14: o.append(('pula',1,3,y))
        elif c<=.84: v=(c-.14)/.7; v=v*v*(3-2*v); o.append(('salto2',0,3,y,360*vt*v))
        else: o.append(('cai',0 if u<.75 else 1,3,y))
    return o+[('pousa',0,1,0)]*8+[('pousa',1,1,0)]*8
GP=[0,1,2,3,3,4,5,5,5,5,5,6,6,6,6,7,7,7,7]
def g(): return [('golpe',k,0,0) for k in GP for _ in range(3)]+[('parado',0,0,0)]*20
m='mineiro'
C=[('GOLPE DE PICARETA',g()*3,m),('NADANDO',R('nada',8,5,5,4),m),('SUBINDO NA ÁGUA',R('sobe_n',8,5,0,3),m),('LEVANDO DANO',R('dano',2,10,0,2)+[('morte',2,0,0)]*20+[('morte',5,0,0)]*50,m),('COMEMORANDO',R('festa',2,9,0,5),m),('CORRIDA',corre(m),m),('PULO DUPLO',duplo(m),m)]
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
cam=0; n=0; fotos=[]
for nome,L,FO in C:
    agua='NAD' in nome or 'ÁGUA' in nome
    im=Image.new('RGBA',(W,90)); d=ImageDraw.Draw(im); d.text((W/2,45),nome,font=FT,fill=(255,214,64,255),stroke_width=5,stroke_fill=(30,20,40,255),anchor='mm'); rot=np.array(im)[...,[2,1,0,3]]
    for z,(k,i,v,y,*gi) in enumerate(L):
        cam+=v; n+=1; bx=int(cam*.35)%(B.shape[1]); F=B2[:,bx:bx+W].astype(np.float32).copy(); tx=int(cam)%T.shape[1]
        if not agua: F[H-T.shape[0]+20:]=np.hstack([T]*3)[:H and T.shape[0]-20,tx:tx+W]
        q,ax,ay=quad(k,i)
        if agua:
            F=F*np.array([.95,.62,.35])+np.array([70,40,5]); base=H/2+30+math.sin(n*.045)*14; cola(F,q,W/2-q.shape[1]/2,base-q.shape[0]/2)
            for b in range(9):
                bxx=int((b*173+math.sin(n*.025+b)*12-cam*.6)%W); byy=int((H-(n*1.1+b*97)%H)); cv2.circle(F,(bxx,byy),4+b%4*2,(255,240,215),2)
        elif gi:
            D=int(math.hypot(*q.shape[:2]))+8; P=np.zeros((D,D,4),np.uint8); hh,ww=q.shape[:2]; P[(D-hh)//2:(D-hh)//2+hh,(D-ww)//2:(D-ww)//2+ww]=q; P=cv2.warpAffine(P,cv2.getRotationMatrix2D((D/2,D/2),-gi[0],1),(D,D),flags=0); cola(F,P,W/2-D/2,CH-150-D/2+y)
        else: cola(F,q,W/2-ax,CH-ay+y)
        cola(F,rot,0,30); p.stdin.write(np.clip(F,0,255).astype(np.uint8).tobytes())
        if z in(len(L)//4,len(L)*3//5): fotos.append(cv2.resize(np.clip(F,0,255).astype(np.uint8),(426,240)))
p.stdin.close(); p.wait(); print(n/60,'s')
while len(fotos)%4: fotos.append(fotos[0]*0)
cv2.imwrite('/tmp/v.png',np.vstack([np.hstack(fotos[i:i+4]) for i in range(0,len(fotos),4)]))

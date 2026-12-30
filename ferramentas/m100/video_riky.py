import cv2,json,numpy as np,subprocess,math
from PIL import Image,ImageDraw,ImageFont
import sys,io
A='/home/claude/rw/jogo/'; J=json.load(open(A+'arte/sprites.json')); S=cv2.imread(A+'arte/riky13_ricky.png',-1); W,H=1280,720; E=4; CH=600
def bg(n):
    im=np.array(Image.open(io.BytesIO(open(A+f'fundos/{n}.fundo','rb').read())).convert('RGB'))[...,::-1]; h=H; return cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h),interpolation=3)
T=cv2.imread('/tmp/ui/tutorial.png')[432:580,0:640]; T=cv2.resize(T,None,fx=1.0,fy=1.0); T=np.hstack([T,T[:,::-1]])
FT=ImageFont.truetype(sys.argv[1],40)
def quad(n,i,ay=0): a=J['r13_ricky_'+n]['q'][i%len(J['r13_ricky_'+n]['q'])]; return cv2.resize(S[a[1]:a[1]+a[3],a[0]:a[0]+a[2]],None,fx=E,fy=E,interpolation=0),a[4]*E,a[5]*E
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
C=[('PARADO',R('parado',8,8)),('ANDANDO',R('anda',8,3,4,4)),('CORRENDO',[('corre',int(t*400/60/(128/5)),24,0) for t in range(210)]),('PULANDO',pulo()*2),('GOLPES',R('combo',8,4,0,2)),('JOGANDO VIDEOGAME',R('joga',8,4,0,2)),('NADANDO',R('nada',8,4,5,3)),('SUBINDO NA ÁGUA',R('sobe_n',8,4,0,2)),('DERROTADO',R('morte',6,7)+[('morte',5,0,0)]*28),('COMEMORANDO',R('festa',2,8,0,5))]
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
cam=0; n=0; fotos=[]
for nome,L in C:
    agua='NAD' in nome or 'ÁGUA' in nome
    im=Image.new('RGBA',(W,90)); d=ImageDraw.Draw(im); d.text((W/2,45),nome,font=FT,fill=(255,214,64,255),stroke_width=5,stroke_fill=(30,20,40,255),anchor='mm'); rot=np.array(im)[...,[2,1,0,3]]
    for z,(k,i,v,y) in enumerate(L):
        cam+=v; n+=1; bx=int(cam*.35)%(B.shape[1]); F=B2[:,bx:bx+W].astype(np.float32).copy(); tx=int(cam)%T.shape[1]
        if not agua: F[H-T.shape[0]+20:]=np.hstack([T]*3)[:H and T.shape[0]-20,tx:tx+W]
        q,ax,ay=quad(k,i)
        if agua:
            F=F*np.array([.95,.62,.35])+np.array([70,40,5]); base=H/2+30+math.sin(n*.045)*14; cola(F,q,W/2-q.shape[1]/2,base-q.shape[0]/2)
            for b in range(9):
                bxx=int((b*173+math.sin(n*.025+b)*12-cam*.6)%W); byy=int((H-(n*1.1+b*97)%H)); cv2.circle(F,(bxx,byy),4+b%4*2,(255,240,215),2)
        else: cola(F,q,W/2-ax,CH-ay+y)
        cola(F,rot,0,30); p.stdin.write(np.clip(F,0,255).astype(np.uint8).tobytes())
        if z in(len(L)//3,len(L)*2//3): fotos.append(cv2.resize(np.clip(F,0,255).astype(np.uint8),(426,240)))
p.stdin.close(); p.wait(); print(n/60,'s')
while len(fotos)%4: fotos.append(fotos[0]*0)
cv2.imwrite('/tmp/v.png',np.vstack([np.hstack(fotos[i:i+4]) for i in range(0,len(fotos),4)]))

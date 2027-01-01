"""parado vivo para quem já tem desenho bom: o mesmo desenho respira e a capa, o cabelo, a cauda e a saia balançam com atraso.
A deformação é contínua, então não abre vão em lugar nenhum"""
import sys; sys.path.insert(0,'/home/claude/m100'); from arte18 import *; import cv2
from PIL import ImageDraw
S_={}
def quad(n,i):
    m=M[n]; f=m['folha']; S_.setdefault(f,Image.open(J+f+'.png').convert('RGBA')); q=m['q'][i]; return np.array(S_[f].crop((q[0],q[1],q[0]+q[2],q[1]+q[3]))),q[4],q[5],m['k']
# quadro, altura do quadril (o que está abaixo fica plantado), respiração em pixels, panos: contorno, para onde prende (x,y), força
B={'trollzito':(0,100,2.2,[([(0,26),(40,26),(46,70),(30,125),(0,125)],(40,24),5.5)]),
 'moneycoach':(0,120,1.6,[([(0,60),(14,60),(14,90),(0,90)],(13,76),3.5)]),
 'teorico':(0,96,2.0,[([(0,0),(62,0),(62,40),(34,60),(0,66)],(48,52),5.0),([(0,70),(40,76),(44,128),(0,128)],(34,70),3.5)]),
 'guruzinha':(5,92,1.6,[([(0,24),(30,24),(40,60),(36,104),(0,104)],(40,20),4.5),([(0,90),(38,90),(38,128),(0,128)],(38,86),3.0)]),
 'botnet':(0,74,2.4,[([(34,0),(60,0),(56,24),(44,24)],(52,26),3.0),([(78,0),(104,0),(92,24),(78,24)],(82,26),-3.0)]),
 'rainha':(0,96,1.5,[([(0,20),(40,20),(44,60),(36,98),(0,98)],(44,18),4.5),([(0,96),(36,104),(40,149),(0,149)],(52,90),3.0)])}
N=10; MG=8
def faz(n):
    i,hip,amp,panos=B[n]; a,ax,ay,k=quad(n+'_anda',i); h,w=a.shape[:2]; A=np.zeros((h+2*MG,w+2*MG,4),np.uint8); A[MG:-MG,MG:-MG]=a; H,W=A.shape[:2]; yy,xx=np.mgrid[:H,:W].astype(np.float32); X,Y=xx-MG,yy-MG; O=[]
    ms=[]
    for poly,pv,f in panos:
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x+MG,y+MG) for x,y in poly],fill=255); m=cv2.GaussianBlur((np.array(m)>0).astype(np.float32),(0,0),5.0); d=np.hypot(X-pv[0],Y-pv[1]); ms.append((m,d/ max(1,d[m>.5].max()),f))
    for q in range(N):
        t=q/N*2*np.pi; r=np.sin(t); u=np.clip((hip-Y)/hip,0,1); dy=-amp*r*u**.8; dx=amp*.35*np.sin(t-.5)*u   # o tronco sobe e vai um pouco para a frente
        for m,d,f in ms: dx=dx+m*f*(d**1.4)*np.sin(t-d*1.9-.4); dy=dy+m*abs(f)*.30*(d**1.4)*np.cos(t-d*1.9)
        # mapa inverso com duas voltas: fica liso e sem rasgo
        mx,my=xx-dx,yy-dy
        for _ in range(2): mx=xx-cv2.remap(dx.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); my=yy-cv2.remap(dy.astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        O.append(cv2.remap(A,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT))
    return O,ax+MG,ay+MG,k
CICLO={'trollzito':150,'teorico':175,'guruzinha':112,'rainha':112,'moneycoach':150,'botnet':120}
if __name__=='__main__':
    x=y=1; hl=0; L=1536; F=Image.new('RGBA',(L,2200)); V=Image.new('RGBA',(5*170,6*170),(84,96,124,255))
    for j,n in enumerate(B):
        O,ax,ay,k=faz(n); M[n+'_parado']={'folha':'respira','k':k,'q':[]}; M[n+'_anda']['ciclo']=CICLO[n]
        for i,o in enumerate(O):
            im=Image.fromarray(o); b=im.getbbox(); c=im.crop(b)
            if x+c.width+1>L: x=1; y+=hl+1; hl=0
            F.paste(c,(x,y)); M[n+'_parado']['q'].append([x,y,c.width,c.height,round(ax-b[0],1),round(ay-b[1],1)]); x+=c.width+1; hl=max(hl,c.height)
            if i%2==0: V.alpha_composite(im.crop((0,0,min(im.width,170),min(im.height,170))),(i//2*170,j*170))
    F=F.crop((0,0,L,y+hl+1)); F.save(J+'respira.png'); json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':')); print(F.size); V.resize((1275,1530),0).convert('RGB').save('/tmp/re.png')

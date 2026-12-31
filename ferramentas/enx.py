"""enxame: vídeo na esquerda e no Riky; o resto vem do quadro pintado, com cada vilão respirando e avançando no seu tempo"""
import cv2,numpy as np,subprocess
W,H=1280,720; P=cv2.imread('/home/claude/rw/tools/hf13/int-enxame.jpeg'); h,w=P.shape[:2]; a=int(w*9/16); 
if a<=h: P=P[(h-a)//2:(h-a)//2+a]
P=cv2.resize(P,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); print(w,h)
v=cv2.VideoCapture('enxame.mp4'); V=[]
while 1:
    ok,f=v.read()
    if not ok: break
    V.append(f)
y,x=np.mgrid[0:H,0:W].astype(np.float32); X=x/W; Y=y/H
s=lambda z:np.clip(z,0,1)
L=np.where(Y<.17,.392,np.where(Y<.60,.428,.402)).astype(np.float32); M=s((L-X)/.02+.5); M=cv2.GaussianBlur(M,(0,0),4)[...,None]
# centro x,y, raio x,y, amplitude x,y, frequência, fase
G=[(.495,.80,.06,.24,7,4,3.0,.5),(.555,.20,.085,.22,5,9,1.0,0),(.60,.62,.075,.27,6,7,1.5,1.2),(.70,.62,.10,.30,-16,6,.75,2.0),(.775,.30,.10,.30,5,6,1.25,3.1),(.885,.72,.13,.28,-10,7,1.75,.4)]
B=[(.40,.09,.05),(.71,.09,.05),(.93,.09,.05),(.93,.38,.055)] # balões que pulam
o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1280x720 -r 24 -i - -c:v libx264 -crf 10 -pix_fmt yuv420p enxame_ok.mp4',shell=True,stdin=subprocess.PIPE)
for i,f in enumerate(V):
    t=i/24; dx=np.zeros((H,W),np.float32); dy=dx.copy()
    for cx,cy,rx,ry,ax,ay,fr,fa in G:
        g=np.exp(-(((X-cx)/rx)**2+((Y-cy)/ry)**2)**2); q=np.sin(2*np.pi*fr*t+fa); dx+=g*ax*max(q,-.35); dy+=g*ay*np.sin(2*np.pi*fr*t+fa+.9)
    for k,(cx,cy,r) in enumerate(B): g=np.exp(-(((X-cx)/r)**2+((Y-cy)/(r*1.6))**2)**2); dy+=g*5*np.sin(2*np.pi*2*t+k*1.7)
    A=cv2.remap(P,x-dx,y-dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    o.stdin.write(np.clip(f*M+A*(1-M),0,255).astype(np.uint8).tobytes())
o.stdin.close(); o.wait()

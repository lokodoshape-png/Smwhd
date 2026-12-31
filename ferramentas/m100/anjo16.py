# tira a camiseta do Rikanjo no vídeo falado: o miolo entre as abas da camisa vira peito, quadro a quadro
import cv2,numpy as np,subprocess
from scipy import ndimage as nd
H='/home/claude/rw/tools/hf13/'; v=cv2.VideoCapture(H+'falb8.mp4'); W,A=1344,768
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1344x768','-r','24','-i','-','-c:v','libx264','-crf','10','-preset','veryfast','-pix_fmt','yuv420p',H+'falb8n.mp4'],stdin=subprocess.PIPE)
S=[np.array(c,float) for c in ((112,152,216),(130,176,236),(140,188,245))] # sombra, meio, luz (BGR)
n=0; ant=None
while True:
    ok,f=v.read()
    if not ok: break
    g=f.astype(float); L=g.mean(-1); X0,X1,Y0=560,785,560
    pele=(g[...,2]-g[...,0]>55)&(g[...,2]>150)&(g[...,1]<200)
    est=(g[...,2]-g[...,0]>90)&(g[...,1]>165)
    claro=((L>125)&(~pele))|est; claro[:Y0]=0; claro[:,:X0]=0; claro[:,X1:]=0
    lab,k=nd.label(claro); s=lab[735:766,655:690]; s=s[s>0]
    if len(s)==0: m=ant
    else:
        m=lab==np.bincount(s).argmax(); m=nd.binary_closing(np.pad(m,12),iterations=6)[12:-12,12:-12]; m=nd.binary_fill_holes(m)
    m=m.copy(); m[A-1:]=m[A-2]; ant=m
    # apaga também a gola: a linha escura entre o pescoço e a camiseta
    xs=np.where(m.any(0))[0]; x0,x1=xs.min(),xs.max(); topo=np.array([np.argmax(m[:,x]) if m[:,x].any() else A for x in range(W)])
    M=m.copy()
    for x in range(x0+6,x1-5):
        y=topo[x]
        for d in range(-3,18):
            if d>1 and pele[y-d,x] and pele[y-d-2,x] and pele[y-d-4,x]: break
            M[y-d,x]=1
    yy,xx=np.mgrid[:A,:W]; cx=(x0+x1)/2; larg=(x1-x0)/2; yc=np.median(topo[int(cx)-20:int(cx)+20]); u=(xx-cx)/larg; t=(yy-yc)
    dist=nd.distance_transform_edt(np.pad(m,((0,40),(0,0)),mode='edge'))[:A]
    tom=np.ones((A,W),int); tom[(np.abs(u)>.72)|((dist<9)&(np.abs(u)>.5))]=0
    tom[((u-.36)/.30)**2+((t-62)/30)**2<1]=2; tom[((u+.36)/.30)**2+((t-62)/30)**2<1]=2
    linha=(np.abs(xx-cx)<2)&(t>44); clav=(np.abs(t-(10+np.abs(u)*-16))<2)&(np.abs(u)>.16)&(np.abs(u)<.62); peito=(np.abs(t-(112-26*(np.abs(np.abs(u)-.45)/.45)**2))<2.2)&(np.abs(u)<.9)
    tom[linha|peito]=0
    q=4; t2=tom[q//2::q,q//2::q].repeat(q,0).repeat(q,1)[:A,:W]; C=np.stack(S)[t2]
    luz=np.clip(cv2.GaussianBlur(L,(0,0),14)/215,.96,1.02)[...,None]; g[M]=(C*luz)[M]
    sat=g.max(-1)-g.min(-1); faixa=nd.binary_dilation(M,iterations=5)&~M&(xx>x0+8)&(xx<x1-8)&(sat<62)&(yy<yc+30); g[faixa]=S[1]
    p.stdin.write(g.clip(0,255).astype('uint8').tobytes()); n+=1
    if n in(24,120,216): cv2.imwrite(f'/tmp/n{n}.png',g[300:,300:1040])
p.stdin.close(); p.wait(); print(n)

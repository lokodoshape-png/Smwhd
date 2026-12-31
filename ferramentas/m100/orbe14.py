"""orbe da saída secreta: esfera de vidro com energia girando dentro. Em tons de cinza, porque o jogo pinta com a cor do mundo."""
import numpy as np,json
from PIL import Image
N=8; R=22; L=60; A='/home/claude/rw/jogo/arte/'; W=np.zeros((L,N*(L+2),4),np.uint8); Q=[]
LV=np.array([.20,.34,.48,.62,.76,.90,1.0])
for f in range(N):
    y,x=np.mgrid[0:L,0:L]+.5; dx,dy=x-L/2,y-L/2; r=np.hypot(dx,dy); u=r/R; an=np.arctan2(dy,dx); g=f/N*2*np.pi
    z=np.sqrt(np.clip(1-u*u,0,1)); luz=np.clip((-dx*.5-dy*.65)/R*.75+z*.55,0,1)
    v=.18+.42*luz
    br=np.cos(3*(an+g*2/3*1.0)+4.2*u*1.5)            # três braços de energia girando (volta inteira = laço perfeito)
    v=np.where(br>.35,np.maximum(v,.62+.30*(1-u)),v); v=np.where(br>.80,.95,v)
    nuc=.26+.05*np.sin(g*2); v=np.where(u<nuc,1.0,v); v=np.where((u>=nuc)&(u<nuc+.09),.55,v)
    v=np.where(u>.86,.30+.45*np.clip((dy)/R,0,1),v)    # borda do vidro com luz refletida embaixo
    hx,hy=dx+8.5,dy+10.5; v=np.where((hx*hx/26+hy*hy/9+hx*hy*.05)<1,1.0,v); v=np.where(((dx+13)**2+(dy+4)**2)<3.2,1.0,v)
    a=r<=R; q=LV[np.abs(v[...,None]-LV).argmin(-1)]; q=np.where((r>R-1.35)&a,.10,q)
    I=np.zeros((L,L,4),np.uint8); I[a]=np.stack([(q*255)]*3+[np.full(q.shape,255)],-1)[a].astype(np.uint8)
    for k in range(4): # quatro faíscas em volta, cada uma no seu passo
        w=g+k*np.pi/2; px=int(round(L/2+np.cos(w)*(R+4.5))); py=int(round(L/2+np.sin(w)*(R+4.5)*.96)); on=(k+f)%4
        for (ox,oy) in ([(0,0),(1,0),(-1,0),(0,1),(0,-1)] if on==0 else [(0,0)] if on<3 else []):
            if 0<=px+ox<L and 0<=py+oy<L: I[py+oy,px+ox]=(255,255,255,255)
    W[:,f*(L+2):f*(L+2)+L]=I; Q.append([f*(L+2),0,L,L,L/2,L/2])
Image.fromarray(W).save(A+'orbe14.png'); S=json.load(open(A+'sprites.json')); S['orbe']={'folha':'orbe14','k':.6,'q':Q}; json.dump(S,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False)
o=Image.new('RGB',(N*150,300),'#223'); t=np.array([192,138,255])/255
for l,c in enumerate([np.ones(3),t]):
    for f in range(N): s=W[:,f*(L+2):f*(L+2)+L].astype(float); s[...,:3]*=c; s=Image.fromarray(s.astype(np.uint8)).resize((144,144),0); o.paste(s,(f*150+3,l*150+3),s)
o.save('/tmp/orb.png')

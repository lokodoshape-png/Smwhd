"""Tik e Treta: recorta as poses do pacote do Rafael e anima cada uma por deformacao (cauda, cabeca, topete, braco, piscada, boca). Saida: arte/tik.png, arte/treta.png, fases/esquilos.json e o pacote de quadros"""
import cv2,numpy as np,json,os,shutil,sys
A=cv2.imread('/home/claude/tt/Tik_Treta_Cutscene_Only/Tik_Treta_Sprite_Reference.png',-1); W,H=320,236; PI=np.pi
X1=[(0,312),(312,600),(600,890),(890,1195),(1195,1536)]; X2=[(0,300),(300,572),(572,825),(825,1125)]
Y={'tik':((0,192),(206,398)),'treta':((408,616),(636,826))}
def corta(x0,x1,y0,y1):
    a=A[y0:y1,x0:x1].copy(); m=(a[...,3]>215).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8); k=1+np.argmax(s[1:,4]); M=l==k; bx=s[k]
    ex=np.zeros_like(M); 
    for i in range(1,n):
        if i!=k and s[i][4]>60: ex|=l==i
    b=a[...,:3].copy(); a[...,3]=np.where(M,255,0); a[~M,:3]=0; e=np.zeros_like(a); e[ex]=np.dstack([b,np.full(M.shape,255,np.uint8)])[ex]; return a,e,bx
def quadro(a,bx,px=14):
    o=np.zeros((H,W,4),np.uint8); p=a[bx[1]:bx[1]+bx[3],bx[0]:bx[0]+bx[2]]; o[H-p.shape[0]:H,px:px+p.shape[1]]=p[:, :W-px]; return o
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def deforma(im,cauda=0,cab=(0,0),gira=0,topo=0,ar=0,squ=0,braco=0,ombro=None):
    """cauda: graus; cab: desloca a cabeca; gira: graus da cabeca; topo: topete; ar: respiracao; squ: achata; braco: empurra o que esta a direita"""
    top=int(np.where(im[...,3]>0)[0].min()); h=H-top; dx=np.zeros((H,W),np.float32); dy=dx.copy(); xr=ombro or 118
    wt=(1-ss(xr-34,xr+8,gx))*ss(0,60,H-gy); r=np.deg2rad(cauda); bx,by=xr-20,H-8; dx+=wt*(-(gy-by)*r); dy+=wt*((gx-bx)*r)
    wh=ss(xr-20,xr+22,gx)*ss(18,74,H-gy); r=np.deg2rad(gira); cx,cy=xr+70,H-40; dx+=wh*(cab[0]-(gy-cy)*r); dy+=wh*(cab[1]+(gx-cx)*r)
    wp=ss(xr-10,xr+30,gx)*ss(h*.62,h*1.0,H-gy); dx+=wp*topo
    wb=ss(H-104,H-40,gy)*ss(218,246,gx)*(1-ss(0,1,(gy<H-108).astype(np.float32))); dx+=wb*braco
    dy+=(-(ar+squ*-1)*(H-gy)/h)
    return cv2.remap(im,gx-dx,gy-dy,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
BOCA={'tik':(207,204),'treta':(209,200)}
def boca(im,n,k,c):
    """k 0 fechada .. 3 aberta: pinta sobre o focinho da pose de olhar"""
    if k==0: return im
    o=im.copy(); x,y=c; w,h=[(0,0),(13,7),(17,13),(20,21)][k]; pele=np.median(im[y-7:y-4,x-14:x+6].reshape(-1,4),0); cv2.ellipse(o,(x,y),(15,4),-8,0,360,[int(v) for v in pele],-1)
    m=np.zeros((H,W),np.uint8); P=np.int32([(x-w,y-4),(x-w*.4,y-2),(x+w*.3,y-3),(x+w,y-7),(x+w*.72,y+h*.45),(x+w*.2,y+h*.86),(x-w*.35,y+h*.80),(x-w*.8,y+h*.35)]); cv2.fillPoly(m,[P],1); b=cv2.dilate(m,np.ones((5,5),np.uint8)); o[b>0]=(26,8,20,255); o[m>0]=(44,14,92,255)
    if k>1: t=np.zeros((H,W),np.uint8); cv2.ellipse(t,(x,int(y+h*.72)),(int(w*.62),max(3,int(h*.36))),0,0,360,1,-1); o[(t>0)&(m>0)]=(128,96,226,255); d=np.zeros((H,W),np.uint8); cv2.fillPoly(d,[np.int32([(x-w,y-5),(x-w*.4,y-3),(x+w*.3,y-4),(x+w,y-8),(x+w*.9,y-2),(x,y+1),(x-w*.9,y)])],1); o[(d>0)&(m>0)]=(245,250,255,255)
    return o
def fecha(im,olhos,pal):
    o=im.copy()
    for x0,y0,x1,y1 in olhos:
        r=im[y0:y1,x0:x1,:3].min(2); m=((r>185)&(im[y0:y1,x0:x1,3]>0)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(m); 
        if n<2: continue
        k=np.isin(l,[q for q in range(1,n) if s[q][4]>14]); pt=np.argwhere(k)[:,::-1]+[x0,y0]
        if len(pt)<4: continue
        c=cv2.convexHull(pt.astype(np.int32)); m2=np.zeros((H,W),np.uint8); cv2.fillPoly(m2,[c],1); m2=cv2.dilate(m2,np.ones((3,3),np.uint8)); o[m2>0]=pal; xa,ya=c[:,0].min(0); xb,yb=c[:,0].max(0); cv2.ellipse(o,(int((xa+xb)//2),int(ya+(yb-ya)*.55)),(int((xb-xa)//2),max(4,int((yb-ya)*.30))),0,5,175,(20,8,12,255),4)
    return o
def acoes(n):
    (a0,a1),(b0,b1)=Y[n]; P=[]; E=[]
    for r,xs,(y0,y1) in((0,X1,(a0,a1)),(1,X2,(b0,b1))):
        for x0,x1 in xs: a,e,bx=corta(x0,x1,y0,y1); P.append(quadro(a,bx)); E.append((e,bx))
    a,e,bx=corta(1125,1329,b0,b1) if n=='tik' else corta(1327,1536,b0,b1); a=a[bx[1]:bx[1]+bx[3],bx[0]:bx[0]+bx[2]]; a=a if n=='tik' else a[:,::-1]; f=1.32; a=cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_NEAREST); o=np.zeros((H,W,4),np.uint8); o[H-a.shape[0]:,8:8+a.shape[1]]=a[:,:W-8]; P.append(o)
    mx=dict(tik=(212,190),treta=(207,192))[n]
    mb=BOCA[n]; ol=dict(tik=[(128,148,184,198),(187,148,216,198)],treta=[(138,140,206,186),(208,140,238,186)])[n]; pal=dict(tik=(190,96,30,255),treta=(26,56,196,255))[n]; F={}
    s=np.sin; c=lambda i,N:2*PI*i/N
    F['espreita']=[deforma(P[0],cauda=4*s(c(i,12)),cab=(1.5*s(c(i,12)),0),topo=3*s(c(i,12)-.9),ar=2*s(c(i,12))) for i in range(12)]
    F['olha']=[deforma(P[1],cauda=6*s(c(i,16)),cab=(2*s(c(i,16)),-1.5*s(c(i,16))),gira=1.6*s(c(i,16)),topo=4*s(c(i,16)-1),ar=2.5*s(c(i,16))) for i in range(16)]
    F['lado']=[deforma(P[2],cauda=5*s(c(i,12)),cab=(3+2*s(c(i,12)),0),gira=1.5*s(c(i,12)),topo=4*s(c(i,12)-1),ar=2*s(c(i,12))) for i in range(12)]
    F['cochicha']=[deforma(P[3],cauda=5*s(c(i,10)),cab=(3*s(2*c(i,10)),1.5*s(2*c(i,10)+1)),gira=2.2*s(2*c(i,10)),topo=4*s(2*c(i,10)-1),ar=2*s(c(i,10)),braco=3*s(2*c(i,10)+.6)) for i in range(10)]
    F['fala']=[deforma(boca(P[1],n,k,mb),cauda=6*s(c(i,4)),cab=(1.5*s(c(i,4)),-k*1.6),gira=-1.2*k*.6+1.2*s(c(i,4)),topo=3*s(c(i,4)-1)+k,ar=k*1.2) for k in range(4) for i in range(4)]
    F['sorri']=[deforma(P[4],cauda=7*s(c(i,12)),cab=(1.5*s(c(i,12)),-2*abs(s(c(i,12)))),gira=2*s(c(i,12)),topo=4*s(c(i,12)-1),ar=2*s(c(i,12))) for i in range(12)]
    F['ri']=[deforma(P[5],cauda=9*s(c(i,8)),cab=(0,-5*abs(s(c(i,8)))),gira=-2+3*s(c(i,8)),topo=6*s(c(i,8)-1),squ=-5*abs(s(c(i,8)))) for i in range(8)]
    F['espanta']=[deforma(P[6],cauda=8*s(c(i,6)),cab=(0,-6*(1-i/5)),topo=7*(1-i/5)*(-1)**i,ar=7*(1-i/5)) for i in range(6)]
    F['abaixa']=[deforma(P[7],cauda=6*s(c(i,6)),cab=(2*s(2*c(i,6)),0),topo=5*s(2*c(i,6)),squ=2*s(c(i,6))) for i in range(6)]
    F['aponta']=[deforma(P[8],cauda=6*s(c(i,10)),cab=(2*s(2*c(i,10)),-1.5*s(2*c(i,10))),gira=1.6*s(2*c(i,10)),topo=4*s(2*c(i,10)-1),ar=2*s(c(i,10)),braco=9*max(0,s(2*c(i,10)))) for i in range(10)]
    F['soquinho']=[deforma(P[9],cauda=6*s(c(i,8)),cab=(1.5*s(c(i,8)),-2*abs(s(c(i,8)))),gira=1.5*s(c(i,8)),topo=4*s(c(i,8)-1),ar=2*s(c(i,8))) for i in range(8)]
    sp=[]; 
    for q in(5,6): e,bx=E[q]; ys,xs=np.where(e[...,3]>0); ys0,xs0=ys.min(),xs.min(); sp.append((e[ys0:ys.max()+1,xs0:xs.max()+1],int(xs0-bx[0]+14),int(ys0-(bx[1]+bx[3])+H)))
    return F,sp
def pixel(F,sp):
    """vira pixel art: metade da resolucao, paleta unica de 30 cores por personagem, borda dura e contorno escuro de 1 pixel"""
    def red(im):
        im=im[:im.shape[0]//2*2,:im.shape[1]//2*2]; a=im[...,3]>127; h,w=a.shape; q=im[...,:3].reshape(h//2,2,w//2,2,3).swapaxes(1,2).reshape(h//2,w//2,4,3).astype(int); m=a.reshape(h//2,2,w//2,2).swapaxes(1,2).reshape(h//2,w//2,4); lu=np.where(m,q.sum(3),9999); esc=(lu<150).sum(2)>=2
        n=np.maximum(1,m.sum(2)); md=(q*m[...,None]).sum(2)/n[...,None]; k=np.argmin(np.where(m,((q-md[:,:,None])**2).sum(3),1e9),2); c=np.take_along_axis(q,k[...,None,None],2)[:,:,0]; c[esc]=(20,8,14); al=m.sum(2)>=2; return c.astype(np.uint8),al
    R={k:[red(f) for f in v] for k,v in F.items()}; X=np.concatenate([c[a][::7] for k in R for c,a in R[k][::3]]).astype(np.float32); cv2.setRNGSeed(9); _,_,pal=cv2.kmeans(X,28,None,(3,25,.5),2,cv2.KMEANS_PP_CENTERS); pal=np.vstack([np.round(pal),[[128,96,226],[52,18,96]]]).astype(np.float32)
    def q(c,a):
        d=((c.reshape(-1,1,3).astype(np.float32)-pal[None])**2).sum(2).argmin(1); o=np.zeros((*a.shape,4),np.uint8); o[...,:3]=pal[d].reshape(c.shape); bo=a&~(cv2.erode(np.pad(a,1).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))[1:-1,1:-1]>0); bo[-1]=False; o[bo,:3]=(20,8,14); o[...,3]=a*255; o[~a]=0; return o
    F2={k:[q(c,a) for c,a in v] for k,v in R.items()}; s2=[]
    for im,x,y in sp: c,a=red(im); o=np.dstack([c,a*255]).astype(np.uint8); s2.append((o,x//2,y//2))
    return F2,s2
D={'w':W//2,'h':H//2,'fps':12}; FPS=dict(ri=14,espreita=10,olha=11,espanta=12); PK='/home/claude/tt/pacote'; shutil.rmtree(PK,ignore_errors=True); V=[]
for n in('tik','treta'):
    F,sp=pixel(*acoes(n)); W2,H2=W//2,H//2; L=[f for v in F.values() for f in v]; col=11; R=-(-len(L)//col); S=np.zeros((R*H2+80,col*W2,4),np.uint8); D[n]={}; k=0
    for i,f in enumerate(L): S[i//col*H2:i//col*H2+H2,i%col*W2:i%col*W2+W2]=f
    for a,v in F.items():
        D[n][a]=dict(ini=k,n=len(v),fps=FPS.get(a,12)); k+=len(v); d=f'{PK}/{n}/{a}'; os.makedirs(d); [cv2.imwrite(f'{d}/{n}_{a}_{i:02d}.png',q) for i,q in enumerate(v)]; cv2.imwrite(f'{PK}/{n}/{n}_{a}_folha.png',np.hstack(v)); json.dump(dict(frame_width=W2,frame_height=H2,frame_count=len(v),fps=FPS.get(a,12),ordem=list(range(len(v)))),open(f'{PK}/{n}/{n}_{a}.json','w'))
    x=0; D[n]['risco']=[]
    for im,px,py in sp: S[R*H2:R*H2+im.shape[0],x:x+im.shape[1]]=im; D[n]['risco'].append([x,R*H2,int(im.shape[1]),int(im.shape[0]),px,py]); x+=im.shape[1]+4
    D[n]['col']=col; cv2.imwrite(f'/home/claude/rw/jogo/arte/{n}.png',S); V.append([F['olha'][0],F['olha'][10],F['fala'][4],F['fala'][8],F['fala'][12],F['cochicha'][3],F['ri'][2],F['aponta'][2],F['soquinho'][0],F['abaixa'][1]])
json.dump(D,open('/home/claude/rw/jogo/fases/esquilos.json','w'))
bg=lambda x:(x[...,:3]*(x[...,3:]/255.)+np.array([60,90,60])*(1-x[...,3:]/255.)).astype(np.uint8)
cv2.imwrite('/tmp/tt.png',np.vstack([np.hstack([bg(q) for q in V[j][s:s+5]]) for j in(0,1) for s in(0,5)]))

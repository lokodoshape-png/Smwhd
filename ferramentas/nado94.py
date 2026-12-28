"""Nado de peito para todas as formas: cabeca em pe, corpo deitado batendo as pernas e bracada em 8 quadros, com as pecas das poses de cada forma"""
import sys,json; sys.path.insert(0,'/home/claude/rw/tools')
import pendura94 as P
from pendura94 import *
F=['cabeludo','capa','eletrico','gelo','blindado','ninja','mineiro','gigante','rickanjo']; w,h=330,270; NK=(196,150)
def aff(im,piv,ang,dst,sx=1.): M=cv2.getRotationMatrix2D(piv,ang,sx); M[0,2]+=dst[0]-piv[0]; M[1,2]+=dst[1]-piv[1]; return cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_NEAREST)
def sobre(o,p): m=p[...,3]>127; o[m]=p[m]
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def pecas(f):
    g=f=='gigante'; dy=-24 if g else 0; b=tela(f+'_borda'); c=b.copy(); y0=(104 if g else 124)+Y; c[:y0]=0
    if f=='gelo': c[:172+Y,:96]=0
    if g: c[:128+Y][:,np.r_[0:80,158:W]]=0
    hd=tela(f+'_pula'); m=pol([(30,14),(174,14),(174,66),(165,80),(157,97),(149,122),(120,131),(92,126),(84,112),(30,122)] if not g else [(60,0),(164,0),(162,72),(150,92),(120,100),(84,90),(66,74)]); 
    if f=='blindado': m=pol([(70,20),(168,20),(167,84),(158,106),(148,122),(118,128),(90,122),(78,104)])
    if f=='ninja': m|=pol([(28,84),(90,84),(90,136),(28,136)])
    hd[~m]=0; hd[pol(REM)]=0 if not g else hd[pol(REM)]
    ar=tela(('mineiro' if f=='capa' else f)+'_pula') # braco solto inteiro, com manga e punho
    if g: pa=[(80,78),(94,100),(88,128),(92,166),(68,174),(20,152),(20,108),(44,82)]; pv=(74.,98.+Y); a0=112
    elif f=='blindado': pa=[(98,108),(104,136),(90,150),(82,190),(34,190),(34,138),(60,110)]; pv=(88.,126.+Y); a0=122
    else: pa=[(98,114),(107,130),(98,142),(94,174),(54,178),(48,150),(66,132),(82,116)]; pv=(97.,127.+Y); a0=127
    ar[~pol(pa)]=0
    if f=='cabeludo': q=ar[...,:3].astype(int); ar[(q[...,2]-q[...,0]>95)&(q[...,1]>150)&(gy<(134+Y))]=0
    if f!='eletrico':
        nn,ll,ss,_=cv2.connectedComponentsWithStats((hd[...,3]>127).astype(np.uint8)); hd[ll!=1+int(np.argmax(ss[1:,4]))]=0
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)); al=(ar[...,3]>127).astype(np.uint8); op=cv2.dilate(cv2.morphologyEx(al,cv2.MORPH_OPEN,k),np.ones((5,5),np.uint8))&al; nn,ll,ss,_=cv2.connectedComponentsWithStats(op) # so o braco, sem lascas do corpo
    ar[ll!=1+int(np.argmax(ss[1:,4]))]=0
    return c,(122.,y0+2.),hd,((120.,122.+Y) if not g else (120.,96.+Y)),ar,(pv,a0)
BR=[4,2,14,52,98,150,104,44]; TH=[-76,-77,-75,-71,-67,-66,-70,-74]
def quadros(f):
    c,pc,hd,ph,a,(pa,a0)=pecas(f); O=[]; g=f=='gigante'
    for i in range(8):
        s=np.sin(i*np.pi/2)*9; gg=np.clip((gy-(168+Y))/46,0,1); gg=gg*gg; d=np.where(gx<116,1,-1)*s*gg; cc=cv2.remap(c,gx-d.astype(np.float32),gy,cv2.INTER_NEAREST); o=np.zeros((h,w,4),np.uint8); n=(NK[0],NK[1]-[0,0,1,3,4,3,1,0][i])
        far=aff(a[:,::-1],(W-1-pa[0],pa[1]),180-a0-BR[i]+10,(n[0]+(8 if not g else 12),n[1]+9)); far[...,:3]=(far[...,:3]*.70).astype(np.uint8); sobre(o,far); sobre(o,aff(cc,pc,TH[i],(n[0]-2,n[1]+8))); sobre(o,aff(hd,ph,[-4,-4,-3,0,3,4,2,-2][i],(n[0]+8,n[1]+4))); sobre(o,aff(a,pa,a0-BR[i],(n[0]-(12 if not g else 10),n[1]+(18 if not g else 26)))); O.append(o)
    return O
if __name__=='__main__':
    M=json.load(open(J+'sprites.json')); S=np.zeros((2400,2000,4),np.uint8); x=y=2; hl=0; V=[]
    for f in F:
        L=quadros(f); V.append(L); qs=[]
        for q in L:
            ys,xs=np.where(q[...,3]>0); x0,x1,y0,y1=int(xs.min()),int(xs.max())+1,int(ys.min()),int(ys.max())+1
            if x+x1-x0+2>2000: x=2; y+=hl+3; hl=0
            S[y:y+y1-y0,x:x+x1-x0]=q[y0:y1,x0:x1]; qs.append([x,y,x1-x0,y1-y0,float(NK[0]-24-x0),float(NK[1]+82-y0)]); x+=x1-x0+3; hl=max(hl,y1-y0)
        M[f+'_nada']=dict(folha='nado',q=qs,k=.5292)
    cv2.imwrite(J+'nado.png',S[:y+hl+2]); json.dump(M,open(J+'sprites.json','w'),ensure_ascii=False)
    bg=lambda o:(o[...,:3]*(o[...,3:]/255.)+np.array([170,130,90])*(1-o[...,3:]/255.)).astype(np.uint8)[20:240,10:320]
    cv2.imwrite('/tmp/nn.png',cv2.resize(np.vstack([np.hstack([bg(v[i]) for i in (0,3,5,6)]) for v in V[:5]]+[np.hstack([bg(v[i]) for i in (0,3,5,6)]) for v in V[5:]]),None,fx=.8,fy=.8))

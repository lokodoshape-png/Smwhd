"""castelo de cada chefe no mapa: recorte, portão vazado (a luz do portal gira lá dentro) e cadastro"""
import json,numpy as np,cv2; from PIL import Image; from scipy import ndimage as nd
J='/home/claude/rw/jogo/arte/'; D='/home/claude/rw/tronos/castelos/'; d=json.load(open(J+'sprites.json')); M=d.get('meta',d)
# semente do portão (um ponto dentro da boca escura)
G={1:(566,735),2:(535,680),3:(520,760),4:(530,790),5:(517,730),6:(520,690),7:(513,710),8:(530,690),9:(530,760),10:(523,720)}; it=[]; ALT={1:330,2:370,3:360,4:390,5:380,6:360,7:390,8:390,9:380,10:390}
for w in range(1,11):
    a=np.array(Image.open(D+f'c{w}.webp').convert('RGB')).astype(int); bg=np.median(np.r_[a[:30].reshape(-1,3),a[:,:30].reshape(-1,3)],0); c=a/np.maximum(np.linalg.norm(a,axis=2,keepdims=True),1); cb=bg/np.linalg.norm(bg); sim=(c@cb); lum=a.sum(2)/bg.sum(); k=(sim>.985)&(lum>.45)&(lum<1.25)
    l,n=nd.label(k); b=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]); fora=np.isin(l,b[b>0]); s=nd.sum(k,l,range(1,n+1)); 
    for i,v in enumerate(s,1):
        if v>500 and np.abs(a[l==i]-bg).sum(1).mean()<70: fora|=l==i # janela por onde se vê o fundo
    m=~fora; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); l,n=nd.label(m); s=nd.sum(m,l,range(1,n+1)); g=1+int(np.argmax(s)); q=l==g
    q=cv2.erode(q.astype(np.uint8),np.ones((3,3),np.uint8))>0; be=q&~nd.binary_erosion(q,iterations=6); cont=be&((a/np.maximum(np.linalg.norm(a,axis=2,keepdims=True),1))@cb>.93)&(a.max(2)>60); a[cont]=(20,14,26)
    # portão: região escura ligada à semente
    sx,sy=G[w]; co=a[sy-6:sy+6,sx-6:sx+6].reshape(-1,3).mean(0); pt=(np.abs(a-co).sum(2)<30); pt=cv2.morphologyEx(pt.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); 
    pt[:, :sx-75]=0; pt[:, sx+75:]=0; pt[:sy-190]=0; l,n=nd.label(cv2.morphologyEx(pt,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))); pt=nd.binary_fill_holes(l==l[sy,sx]); ys,xs=np.nonzero(pt); gx0,gx1,gy0,gy1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    q&=~pt; Y,X=np.nonzero(q|pt); x0,x1,y0,y1=X.min(),X.max()+1,Y.min(),Y.max()+1; al=(q*255).astype(np.uint8); im=Image.fromarray(np.dstack([a.astype(np.uint8),al])).crop((x0,y0,x1,y1)); e=ALT[w]/(y1-y0); wv,hv=round(im.width*e),round(im.height*e)
    p=np.array(im).astype(np.float32); p[...,:3]*=p[...,3:]/255; r=cv2.resize(p,(wv,hv),interpolation=cv2.INTER_AREA); A=r[...,3]; r[...,:3]=r[...,:3]/np.maximum(A[...,None],1)*255; o=np.dstack([np.clip(r[...,:3],0,255),(A>127)*255]).astype(np.uint8)
    cxg=((gx0+gx1)/2-x0)*e; va=[round(v,4) for v in((gx0-x0)/(x1-x0),(gy0-y0)/(y1-y0),(gx1-gx0)/(x1-x0),(gy1-gy0)/(y1-y0))]; it.append((w,Image.fromarray(o),cxg,va,(gy1-y0)*e)); print(w,o.shape[:2][::-1],'portao',(gx0,gy0,gx1,gy1))
L=1024; x=y=1; hl=0; F=Image.new('RGBA',(L,4096)); V=Image.new('RGB',(5*420,2*410),(96,130,90))
for w,im,cx,va,pe in sorted(it,key=lambda t:-t[1].height):
    if x+im.width+1>L: x=1; y+=hl+1; hl=0
    F.paste(im,(x,y)); M[f'cas_{w}']={'folha':'mapa/castelos','k':.5,'q':[[x,y,im.width,im.height,round(cx,1),round(pe,1)]],'vao':va,'num':[round(cx/im.width,3),round(max(.1,va[1]-.075),3)]}; x+=im.width+1; hl=max(hl,im.height)
F=F.crop((0,0,L,y+hl+1)); F.save(J+'mapa/castelos.png',optimize=True); json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':'))
for w,im,cx,va,pe in it: V.paste(im,((w-1)%5*420+10,(w-1)//5*410+405-im.height),im)
V.save('/tmp/cast.png'); print(F.size)

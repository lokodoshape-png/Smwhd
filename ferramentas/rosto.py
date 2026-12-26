"""Rosto nítido: acha os óculos em cada quadro e redesenha óculos, olhos e boca em vetor, no traço da tela inicial."""
import cv2,numpy as np,math,cairocffi as C
from cabelo import surf,arr
def pele(f):
    h=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV); return ((f[...,3]>200)&(h[...,0]<23)&(h[...,1]>75)&(h[...,2]>165)).astype(np.uint8)
def face(f):
    H=f.shape[0]; m=cv2.morphologyEx(pele(f),cv2.MORPH_CLOSE,np.ones((21,21),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); n,l,s,c=cv2.connectedComponentsWithStats(m); v=[i for i in range(1,n) if s[i,4]>.012*f.shape[0]*f.shape[1] and s[i,4]>900]
    if not v: return None
    i=min(v,key=lambda i:c[i][1]-.25*s[i,2]); return s[i,:4],(l==i)
def modelo(G):
    h=int(G*.46); t=np.zeros((h,G),np.float32); e=max(2,int(G*.055)); 
    for a,b in ((.03,.49),(.57,.97)): cv2.rectangle(t,(int(a*G),int(.06*G)),(int(b*G),int(.38*G)),1,e)
    cv2.line(t,(int(.49*G),int(.13*G)),(int(.57*G),int(.13*G)),1,e); return cv2.GaussianBlur(t,(0,0),1.4)
def acha(f):
    r=face(f)
    if r is None: return None
    (x,y,w,h),m=r; v=f[...,:3].max(2).astype(np.float32); esc=np.where(f[...,3]>200,np.clip((125-v)/90,0,1),.35).astype(np.float32); esc=cv2.GaussianBlur(esc,(0,0),1.4); P=30; e=cv2.copyMakeBorder(esc,P,P,P,P,cv2.BORDER_CONSTANT,value=.35); best=None
    for G in range(int(w*.62),int(w*1.12),4):
        t=modelo(G); y0,y1=y-int(h*.05)+P,y+int(h*.80)+P; x0,x1=x+int(w*.05)+P,min(e.shape[1],x+int(w*1.22)+P); z=e[max(0,y0):y1,max(0,x0):x1]
        if z.shape[0]<=t.shape[0] or z.shape[1]<=t.shape[1]: continue
        q=cv2.matchTemplate(z,t,cv2.TM_CCOEFF_NORMED); _,s,_,p=cv2.minMaxLoc(q); s-=abs(G/w-.86)*.25
        if best is None or s>best[0]: best=(s,G,p[0]+max(0,x0)-P,p[1]+max(0,y0)-P)
    return best and (*best,(x,y,w,h),m)
MOD=[]; ORIG=[None]
def prep(f): 
    a=f[...,3:]/255.; b=cv2.GaussianBlur((f[...,:3]*a+np.array([90,110,120])*(1-a)).astype(np.uint8),(0,0),2.0); return cv2.resize(b,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def modelos():
    from prancha import quadros
    o=quadros()
    for nm in('normal','cabeludo'):
        f=o[nm][0][1]; s,G,gx,gy,_,m=acha(f); MOD.append((prep(f),G,gx,gy))
def acha2(f,g0=.45,g1=1.75):
    if not MOD: modelos()
    z=cv2.copyMakeBorder(prep(f),24,24,24,24,cv2.BORDER_CONSTANT,value=(90,110,120)); z=z[:int(z.shape[0]*.82)]; best=(-1,)
    for im,G,gx,gy in MOD:
        cx,cy=(gx+G*.45)/2,(gy+G*.30)/2; tw,th=int(G*1.18/2),int(G*.86/2)
        for e in np.arange(g0,g1,.07):
            for ang in (-8,0,8,16,26):
                w,h=int(tw*e),int(th*e)
                if w>=z.shape[1] or h>=z.shape[0] or w<14: continue
                M=cv2.getRotationMatrix2D((cx,cy),-ang,e); M[:,2]+=np.array([w/2-cx,h/2-cy]); t=cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_LINEAR)
                q=cv2.matchTemplate(z,t,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(q); v-=abs(np.log(e))*.05+abs(ang)*.0010
                if v>best[0]: best=(v,G*e,(p[0]+w/2-24)*2,(p[1]+h/2-24)*2,ang)
    return best
def poe(f,boca='sorri',pisca=False,minimo=.50,forca=None):
    r=forca or acha2(f); o0=f
    if r[0]<minimo: return f,r[0]
    s,G,cx,cy,ang=r; P=70; bd=lambda i:cv2.copyMakeBorder(i,P,P,P,P,cv2.BORDER_CONSTANT,value=(0,0,0,0)); f=bd(f); cx+=P; cy+=P
    gira=lambda i,a:cv2.warpAffine(i,cv2.getRotationMatrix2D((cx,cy),a,1),(i.shape[1],i.shape[0]),flags=cv2.INTER_CUBIC) if a else i
    f=gira(f,ang); G=int(G); g,_=_desenha(f,s,G,cx-G*.45,cy-G*.30,boca,pisca); g=gira(g[:,:f.shape[1]],-ang)
    z=np.zeros(g.shape[:2],np.uint8); cv2.ellipse(z,(int(cx+G*.05),int(cy+G*.05)),(int(G*.95),int(G*.70)),ang,0,360,255,-1); z=cv2.GaussianBlur(z,(0,0),3)[...,None]/255.
    return (g*z+bd(o0)*(1-z)).clip(0,255).astype(np.uint8)[P:-P,P:-P],s
def _desenha(f,s,G,gx,gy,boca,pisca):
    k=int(G*.3)|1; n,lab=cv2.connectedComponents(cv2.morphologyEx(pele(f),cv2.MORPH_CLOSE,np.ones((k,k),np.uint8))); ly,lx=int(gy+G*.55),int(gx+G*.3); k=lab[min(max(ly,0),f.shape[0]-1),min(max(lx,0),f.shape[1]-1)]; m=(lab==k) if k else lab>0
    H,W=f.shape[:2]; f=f.copy()
    # apaga óculos e boca antigos com a pele em volta
    z=np.zeros((H,W),np.uint8); cv2.rectangle(z,(int(gx-G*.04),int(gy-G*.04)),(int(gx+G*1.03),int(gy+G*.46)),1,-1); bx,by=gx+G*.60,gy+G*.64; cv2.ellipse(z,(int(bx),int(by)),(int(G*.34),int(G*.17)),0,0,360,1,-1)
    dentro=cv2.erode((f[...,3]>200).astype(np.uint8),np.ones((3,3)),iterations=max(3,int(G*.055))); cont=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((int(G*.5)|1,int(G*.5)|1),np.uint8)); z&=dentro&cv2.dilate(cont,np.ones((5,5)))
    p=pele(f)&(1-cv2.dilate(z,np.ones((3,3)))); g=(p*cv2.dilate(m.astype(np.uint8),np.ones((3,3)))).astype(np.float32); sg=G*.13; num=cv2.GaussianBlur(f[...,:3].astype(np.float32)*g[...,None],(0,0),sg); den=cv2.GaussianBlur(g,(0,0),sg)
    md=np.array([np.median(f[...,k][g>0]) for k in range(3)]); cor=(num+md*.02)/(den[...,None]+.02); a=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.2)[...,None]; f[...,:3]=(f[...,:3]*(1-a)+cor*a).clip(0,255)
    M=int(G*.25); im=np.zeros((H,W+M,4),np.uint8); im[:,:W]=f; sf=C.ImageSurface(C.FORMAT_ARGB32,W+M,H); c=C.Context(sf); c.set_source_surface(surf(im)); c.paint(); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND)
    K=(.05,.035,.05); L=G*.052; X=lambda a:gx+a*G; Y=lambda b:gy+b*G
    def lente(a,b,t,u): 
        c.new_path(); k=.05; c.move_to(X(a+k),Y(t)); c.line_to(X(b-k),Y(t+.012)); c.curve_to(X(b),Y(t),X(b),Y(t+k),X(b),Y(t+k)); c.line_to(X(b-.02),Y(u-k)); c.curve_to(X(b-.02),Y(u),X(b-k),Y(u),X(b-k),Y(u)); c.line_to(X(a+k),Y(u)); c.curve_to(X(a+.01),Y(u),X(a+.01),Y(u-k),X(a+.01),Y(u-k)); c.line_to(X(a),Y(t+k)); c.curve_to(X(a),Y(t),X(a+k),Y(t),X(a+k),Y(t)); c.close_path()
    # haste até a orelha
    c.move_to(X(.04),Y(.12)); c.line_to(X(-.34),Y(.17)); c.set_source_rgb(*K); c.set_line_width(L*1.05); c.stroke()
    for a,b,px in ((.03,.50,.31),(.58,.98,.80)):
        lente(a,b,.05,.40); c.set_source_rgba(1,.965,.90,.93); c.fill()
        if pisca: c.move_to(X(px-.09),Y(.25)); c.curve_to(X(px-.04),Y(.29),X(px+.04),Y(.29),X(px+.09),Y(.25)); c.set_source_rgb(*K); c.set_line_width(L*.8); c.stroke()
        else:
            c.save(); c.translate(X(px),Y(.225)); c.scale(1,1.28); c.arc(0,0,G*.072,0,7); c.restore(); c.set_source_rgb(*K); c.fill(); c.arc(X(px+.022),Y(.185),G*.026,0,7); c.set_source_rgb(1,1,1); c.fill()
        c.move_to(X(a+.05),Y(.35)); c.line_to(X(a+.13),Y(.10)); c.set_source_rgba(1,1,1,.55); c.set_line_width(L*.55); c.stroke()
        lente(a,b,.05,.40); c.set_source_rgb(*K); c.set_line_width(L); c.stroke()
    c.move_to(X(.50),Y(.15)); c.line_to(X(.58),Y(.15)); c.set_line_width(L); c.stroke()
    bx,by=.62,.60
    if boca=='sorri': c.move_to(X(bx-.17),Y(by)); c.curve_to(X(bx-.07),Y(by+.10),X(bx+.09),Y(by+.10),X(bx+.17),Y(by-.02)); c.set_line_width(L*.8); c.stroke()
    elif boca=='aberto':
        c.move_to(X(bx-.17),Y(by-.02)); c.curve_to(X(bx-.05),Y(by+.02),X(bx+.08),Y(by+.02),X(bx+.18),Y(by-.04)); c.curve_to(X(bx+.15),Y(by+.17),X(bx-.11),Y(by+.18),X(bx-.17),Y(by-.02)); c.close_path(); c.set_source_rgb(1,1,1); c.fill_preserve(); c.set_source_rgb(*K); c.set_line_width(L*.75); c.stroke()
    else: c.save(); c.translate(X(bx),Y(by+.03)); c.scale(1,1.2); c.arc(0,0,G*.06,0,7); c.restore(); c.set_source_rgb(.45,.10,.10); c.fill_preserve(); c.set_source_rgb(*K); c.set_line_width(L*.7); c.stroke()
    o=arr(sf); return (o if (o[:,W:,3]>8).any() else o[:,:W]),s
if __name__=='__main__':
    from prancha import quadros
    o=quadros(); L=[]
    for nm in('normal','cabeludo','capa','eletrico','gelo','pedra','ninja','mineiro','mini','gigante'):
        c=np.full((330,4300,3),(200,190,130),np.uint8); x=5
        for i,(_,f) in enumerate(o[nm]):
            g,s=poe(f,('sorri','aberto','o')[i%3]); g=g[-300:]; h,w=g.shape[:2]
            if x+w>4300: break
            al=g[...,3:]/255.; c[328-h:328,x:x+w]=c[328-h:328,x:x+w]*(1-al)+g[...,:3]*al; cv2.putText(c,f'{i}:{s:.2f}',(x,24),0,.8,(0,0,200),2); x+=w+6
        L.append(c)
    v=np.vstack(L); cv2.imwrite('v17.png',cv2.resize(v,None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA)); cv2.imwrite('v18.png',v[0:660,0:1900])

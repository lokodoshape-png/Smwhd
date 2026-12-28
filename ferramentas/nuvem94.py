"""Roupa de nuvem: em cada pose do Ricky, o cabelo vira capuz fofo e a camisa vira casaco de nuvem. Gera nv_<pose> e a plataforma de nuvem"""
import json,cv2,numpy as np,glob,sys
J='/home/claude/rw/jogo/arte/'; M=json.load(open(J+'sprites.json')); C={}
def fo(f):
    if f not in C: C[f]=cv2.imread(glob.glob(J+f'**/{f}.png',recursive=True)[0],-1)
    return C[f]
def H(s): return np.array([int(s[4:6],16),int(s[2:4],16),int(s[0:2],16)],float)
CL=[H('ffffff'),H('dcefff'),H('a9cff5'),H('7da8dd')]; OL=H('1c2a4e')
def nuvem(m,r,im,fr=None,n=None):
    """cobre a mancha m com tufos: circulos na borda, miolo cheio, sombra embaixo"""
    h,w=m.shape; cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); u=m.astype(np.uint8).copy(); pts=[]
    for c in cs:
        L=len(c); k=max(5,int(round(L/(r*1.55)))); i0=int(np.argmin(c[:,0,1]))
        for i in range(k): x,y=c[(i0+i*L//k)%L,0]; q=int(round(r*(1.0+.22*((i*7)%3-1)*.6))); pts.append((int(x),int(y),q)); cv2.circle(u,(int(x),int(y)),q,1,-1)
    u=u>0; 
    if fr is not None: u&=~fr
    k=np.ones((3,3),np.uint8); ol=(cv2.dilate(u.astype(np.uint8),k,iterations=2)>0)&~u
    if fr is not None: ol&=~fr
    im[ol]=[*OL,255]; im[u]=[*CL[0],255]; ys,xs=np.where(u); y0,y1=ys.min(),ys.max(); yy=(np.arange(h)[:,None]-y0)/max(1,y1-y0); dist=cv2.distanceTransform(u.astype(np.uint8),cv2.DIST_L2,3)
    b=u&(np.roll(u,-max(2,r//2),0)==0); im[b]=[*CL[2],255]; b=u&(np.roll(u,-max(1,r//4),0)==0); im[b]=[*CL[3],255]
    for x,y,q in pts: # cada tufo tem a sua sombrinha em arco
        a=np.zeros((h,w),np.uint8); cv2.ellipse(a,(x,y),(q-1,q-1),0,20,130,1,max(1,r//5)); a=(a>0)&u&(dist>2); im[a]=[*CL[1],255] 
    gx,gy=np.meshgrid(np.arange(w),np.arange(h)); st=max(4,int(r*1.9)) # tufos por dentro, em fileiras desencontradas, com sombra macia
    for j,y in enumerate(range(y0+int(r*1.4),y1,max(3,int(r*1.35)))):
        for x in range(int(xs.min())+(st//2 if j%2 else 0),int(xs.max()),st):
            if 0<=y<h and 0<=x<w and u[y,x] and dist[y,x]>r*.75: a=np.zeros((h,w),np.uint8); cv2.ellipse(a,(x,y),(int(r*.95),int(r*.75)),0,25,155,1,max(1,r//4)); a=(a>0)&u&(dist>r*.35)&((im[...,:3]==CL[0]).all(2)); im[a]=[*(CL[1] if (y-y0)/max(1,y1-y0)<.6 else CL[2]*.45+CL[1]*.55),255]
    return im
def veste(im,k):
    """k: escala do desenho no jogo (tamanho do pixel)"""
    P=int(round(26/k*.5292/ .5292)); im=im.astype(float); a=im[...,3]>127; v=im[...,:3].max(2); s=v-im[...,:3].min(2); pad=int(9/k); im=np.pad(im,((pad,pad),(pad,pad),(0,0))); a=np.pad(a,pad); v=np.pad(v,pad); s=np.pad(s,pad)
    esc=a&(v<92)&(s<46); e=max(1,int(round(1.35/k))); n=cv2.morphologyEx(esc.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*e+3,2*e+3)))>0
    b0,g0,r0=im[...,0],im[...,1],im[...,2]; pl=(a&(r0>150)&(r0-b0>45)&(g0>70)).astype(np.uint8); nf,lf,sf,cf=cv2.connectedComponentsWithStats(cv2.morphologyEx(pl,cv2.MORPH_CLOSE,np.ones((2*int(4/k)+1,)*2,np.uint8)))
    if nf>1: # cabelo: tudo que e escuro ou azulado acima do meio do rosto vira capuz
        i=1+int(np.argmax([sf[q][4]*(1.6 if sf[q][1]<a.shape[0]*.55 else .5) for q in range(1,nf)])); ym=sf[i][1]+sf[i][3]*.42; yy=np.arange(a.shape[0])[:,None]; cab=a&(yy<ym)&(v<190)&(r0<b0+16); co=cv2.morphologyEx(cab.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*e+3,2*e+3)))
        nn,ll,ss,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(co,cv2.MORPH_CLOSE,np.ones((2*int(3/k)+1,)*2,np.uint8)))
        for q in range(1,nn):
            if ss[q][4]*k*k>40 and ss[q][1]<sf[i][1]+sf[i][3]*.25: n|=ll==q
    n=cv2.morphologyEx(n.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((2*e+3,2*e+3),np.uint8))>0; N,l,st,_=cv2.connectedComponentsWithStats(n.astype(np.uint8)); ok=[i for i in range(1,N) if st[i][4]*k*k>46]
    if not ok: return im[...,:4],pad
    b,g,r=im[...,0],im[...,1],im[...,2]; est=a&(r>170)&(g>125)&(b<120)&(r-g<90)&(g-b>55); est=cv2.dilate(est.astype(np.uint8),np.ones((3,3),np.uint8))>0; est&=a&(b<130); cm=np.zeros_like(a); cm|=cv2.dilate(n.astype(np.uint8),np.ones((2*int(5/k)+1,)*2,np.uint8))>0; est&=cm&(np.arange(a.shape[0])[:,None]>(ym if nf>1 else 0)); pele=a&(r>150)&(r-b>45)&(g>70)&~est; ve=a&(im[...,:3].min(2)>175)
    ros=cv2.morphologyEx((pele|ve).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(5/k)+1,)*2))>0 # rosto com oculos fica livre
    n2,l2,s2,_=cv2.connectedComponentsWithStats(ros.astype(np.uint8)); fr=np.zeros_like(a)
    for i in range(1,n2):
        if s2[i][4]*k*k>18: fr|=l2==i
    orig=im.copy(); R=max(3,int(round(5.2/k)))
    for i in sorted(ok,key=lambda i:-st[i][1]): m=l==i; im=nuvem(m,R if st[i][4]*k*k>150 else max(3,int(R*.7)),im,fr&~m)
    N3,l3,s3,c3=cv2.connectedComponentsWithStats(cv2.morphologyEx(est.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((2*int(2/k)+1,)*2,np.uint8)))
    q=[t for t in range(1,N3) if 7<s3[t][4]*k*k<190]
    if q: # estrela inteira, redesenhada no peito
        t=max(q,key=lambda t:s3[t][4]); cx,cy=c3[t]; ra=max(4.2,min(6.4,np.sqrt(s3[t][4]*k*k)*.72))/k; pt=lambda R:np.int32([(cx+R*(1 if z%2==0 else .46)*np.sin(z*np.pi/5),cy-R*(1 if z%2==0 else .46)*np.cos(z*np.pi/5)) for z in range(10)])
        if 1: g2=im.copy(); cv2.fillPoly(g2,[pt(ra+2.2/k)],(40,70,150,255)); cv2.fillPoly(g2,[pt(ra)],(40,205,255,255)); m3=np.zeros(a.shape,np.uint8); cv2.circle(m3,(int(cx),int(cy)),int(ra+4/k),1,-1); g2[pele&(m3>0)]=im[pele&(m3>0)]; im=g2
    return im,pad
PO=[n for n in M if (n.startswith('ricky_') or n in('x_ricky_anda','x_ricky_parado','x_ricky_corre','x_ricky_pula','x_ricky_cai','x_ricky_agacha','x_soco_dir','x_soco_esq','x_gancho') or n.startswith('x_ricky_'))]
if __name__=='__main__':
    PO=[n for n in PO if n not in('ricky_transf',)]; S=np.zeros((9000,2400,4),np.uint8); x=y=2; hl=0; V=[]; cache={}
    for n in PO:
        m=M[n]; qs=[]
        for a in m['q']:
            ky=(m['folha'],*a[:4],m['k'])
            if ky not in cache:
                im=fo(m['folha'])[int(a[1]):int(a[1]+a[3]),int(a[0]):int(a[0]+a[2])]; o,pad=veste(im,m['k']); o=np.clip(o,0,255).astype(np.uint8); hh,ww=o.shape[:2]
                if x+ww+2>2400: x=2; y+=hl+3; hl=0
                S[y:y+hh,x:x+ww]=o; cache[ky]=(x,y,ww,hh,pad); x+=ww+3; hl=max(hl,hh)
            X,Y_,ww,hh,pad=cache[ky]; qs.append([X,Y_,ww,hh,a[4]+pad,a[5]+pad])
        M['nv_'+n]=dict(folha='nuvem',q=qs,k=m['k'])
        if n in('ricky_parado','x_ricky_anda','ricky_corre','ricky_pula','ricky_cai','x_soco_dir','ricky_nada','ricky_pendura','ricky_susto','ricky_festa','ricky_agacha','ricky_escada'): V.append((n,qs[len(qs)//3],m['k']))
    qs=[] # plataforma: 8 quadros balancando
    for i in range(8):
        w,h=250,110; m=np.zeros((h,w),np.uint8); cv2.ellipse(m,(w//2,58),(82+int(3*np.sin(i*.785)),15),0,0,360,1,-1); im=np.zeros((h,w,4),float); im=nuvem(m>0,17+int(round(1.5*np.sin(i*.785))),im); 
        if x+w+2>2400: x=2; y+=hl+3; hl=0
        S[y:y+h,x:x+w]=np.clip(im,0,255).astype(np.uint8); qs.append([x,y,w,h,w/2,44]); x+=w+3; hl=max(hl,h)
    M['nv_plat']=dict(folha='nuvem',q=qs,k=.5292); V.append(('plat',qs[0],.5292))
    # plataforma de gelo: bloco facetado, brilho e pingentes
    w,h=214,96; im=np.zeros((h,w,4),np.uint8); T=np.int32([(8,16),(22,6),(192,6),(206,16),(200,34),(186,44),(176,40),(168,66),(160,42),(132,46),(122,76),(112,46),(84,44),(76,60),(68,43),(44,45),(34,80),(26,44),(14,36)]); O2=np.zeros((h,w),np.uint8); cv2.fillPoly(O2,[T],1); b=cv2.dilate(O2,np.ones((3,3),np.uint8),iterations=2); im[b>0]=(78,40,18,255); im[O2>0]=(236,190,110,255)
    fa=lambda P,c:im.__setitem__((cv2.fillPoly(np.zeros((h,w),np.uint8),[np.int32(P)],1)>0)&(O2>0),(*c,255)); fa([(8,16),(22,6),(192,6),(206,16),(196,20),(18,20)],(255,246,222)); fa([(18,20),(196,20),(200,34),(14,34)],(250,218,150)); fa([(120,20),(150,20),(128,46),(100,46)],(255,236,190)); fa([(40,20),(52,20),(34,46),(24,46)],(255,240,204)); fa([(170,20),(196,20),(200,34),(186,44),(176,40)],(214,158,84))
    for P in([(60,22),(74,32),(68,42)],[(148,22),(140,30),(156,38)]): cv2.polylines(im,[np.int32(P)],False,(196,138,64,255),2)
    for q0,q1 in(((26,11),(70,11)),((82,11),(94,11)),((168,11),(178,11))): cv2.line(im,q0,q1,(255,255,255,255),3)
    if x+w+2>2400: x=2; y+=hl+3; hl=0
    S[y:y+h,x:x+w]=im; M['gelo_plat']=dict(folha='nuvem',q=[[x,y,w,h,w/2,8]],k=.5292); V.append(('gelo',[x,y,w,h],.5292)); x+=w+3; hl=max(hl,h)
    qi=[]
    for i in range(4): # item: nuvenzinha com brilho
        w,h=140,104; m=np.zeros((h,w),np.uint8); cv2.ellipse(m,(70,64),(40,13),0,0,360,1,-1); cv2.circle(m,(62,48),17,1,-1); cv2.circle(m,(88,54),12,1,-1); im=np.clip(nuvem(m>0,13+(i%2),np.zeros((h,w,4),float)),0,255).astype(np.uint8); X0,Y0=[(44,34),(96,40),(70,28),(54,52)][i]; cv2.line(im,(X0-7,Y0),(X0+7,Y0),(120,230,255,255),3); cv2.line(im,(X0,Y0-7),(X0,Y0+7),(120,230,255,255),3)
        if x+w+2>2400: x=2; y+=hl+3; hl=0
        S[y:y+h,x:x+w]=im; qi.append([x,y,w,h,w/2,h-10]); x+=w+3; hl=max(hl,h)
    M['nuvem_item']=dict(folha='nuvem',q=qi,k=.36); M['mi_nuvem_item']=dict(folha='nuvem',q=qi,k=.36)
    for a in('parado','anda','corre','pula','cai','bunda','especial','morte'): M['nuvem_'+a]=M['nv_ricky_'+a]
    print(len(PO),'poses',y+hl); assert y+hl<4090; cv2.imwrite(J+'nuvem.png',S[:y+hl+2]); json.dump(M,open(J+'sprites.json','w'),ensure_ascii=False)
    I=[]
    for n,q,k in V:
        im=S[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])]; im=cv2.resize(im,None,fx=k*3,fy=k*3,interpolation=cv2.INTER_AREA); o=np.full((300,330,3),(150,120,80),np.uint8); im=im[:300,:330]; al=im[...,3:]/255.; o[300-im.shape[0]:,:im.shape[1]]=im[...,:3]*al+o[300-im.shape[0]:,:im.shape[1]]*(1-al); cv2.putText(o,n,(4,14),0,.45,(255,255,255)); I.append(o)
    while len(I)%5: I.append(I[0]*0)
    cv2.imwrite('/tmp/nv.png',np.vstack([np.hstack(I[i:i+5]) for i in range(0,len(I),5)]))

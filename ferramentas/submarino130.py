"""Submarino refeito: ombro preso ao tronco (nada de braço esticado), o braço de trás recolhido junto ao corpo, nado para cima e mergulho"""
import sys; sys.path.insert(0,'/home/claude/rw/tools')
import submarino95 as Z, nado94 as N
from submarino95 import *
import nado130 as V
from nado130 import roda,NK,h,w,folha,perna,escuro
Z.NK=NK; Z.h=h; Z.w=w; PT=(126.,y(136.)); BI=[]
def monta(br,brl,p1,p2,th,hb,dy,cx=0,g=0,tras=True,nad=True,mao=True,f1=0,f2=0,asn=(0,0)):
    c=np.zeros((H,W,4),np.uint8)
    def r(im,piv,ang,dx=0): M=cv2.getRotationMatrix2D(piv,ang,1.); M[0,2]+=dx; q=cv2.warpAffine(im,M,(W,H),flags=0); k=q[...,3]>127; c[k]=q[k]
    r(esc(per,.72),(104.,float(y(170))),p2,24); r(per,(104.,float(y(170))),p1); k=tr[...,3]>127; c[k]=tr[k]; r(TAN[g%4],(0,0),0)
    o=np.zeros((h,w,4),np.uint8); n=(NK[0]+cx,NK[1]-dy); T=(n[0]-2,n[1]+8)
    at=lambda px,py:(lambda q:(T[0]+q[0],T[1]+q[1]))(roda((px-PT[0],py-PT[1]),th)) # ponto do tronco depois de girado
    b=at(*BO); BI.append((b[0],b[1],-th))
    def pe(ang,dx,flex,k): # nadadeira: sai da bota e dobra atrasada em relação à perna
        r=lambda v,g:(lambda t:(v[0]*np.cos(t)+v[1]*np.sin(t),-v[0]*np.sin(t)+v[1]*np.cos(t)))(np.deg2rad(g))
        d=r((-22.,46.),ang); tip=np.array(at(104+dx+d[0],y(170)+d[1])); u=np.array(roda(r((-.43,.90),ang),th)); u/=np.hypot(*u); a1=np.array(roda(u,-flex*.5)); a2=np.array(roda(u,-flex)); n1=np.array([-a1[1],a1[0]]); n2=np.array([-a2[1],a2[0]])
        m1=tip+a1*14; m2=m1+a2*17; q=np.zeros((h//2,w//2,4),np.uint8); L=lambda *v:np.int32([[int(round(z[0]/2)),int(round(z[1]/2))] for z in v]); cor=lambda c:tuple(int(z*k) for z in c)+(255,)
        P_=L(tip-n1*5,m1-n1*8,m2-n2*11,m2+n2*11,m1+n1*8,tip+n1*5); cv2.polylines(q,[P_],True,B+(255,),3); cv2.fillPoly(q,[P_],cor((232,150,24)))
        cv2.fillPoly(q,[L(tip-n1*5,m1-n1*8,m2-n2*11,m2-n2*3,m1-n1*2,tip)],cor((255,205,80))); cv2.polylines(q,[L(tip+n1*2,m1+n1*3,m2+n2*4)],False,cor((150,84,10)),1); q=cv2.resize(q,(w,h),interpolation=0); sobre(o,q)
    if nad: pe(p2,24,f2,.70); pe(p1,0,f1,1.)
    if tras: sobre(o,aff(esc(bra,.66),PB,A0-brl,at(136+asn[0],y(130)+asn[1])))
    sobre(o,aff(c,PT,th,T)); sobre(o,aff(cab,(126.,y(130.)),hb,(n[0]+10*np.cos(np.deg2rad(th)*.9)*0+n_x(th),n[1]+n_y(th))))
    if mao: sobre(o,aff(bra,PB,A0-br,at(118,y(138))))
    a=(o[...,3]>127).astype(np.uint8); bd=(a>0)&(cv2.erode(a,np.ones((3,3),np.uint8))==0)&(o[...,:3].max(2)>95); o[bd]=B+(255,); return o
n_x=lambda th:10*np.sin(np.deg2rad(min(90,abs(th)))); n_y=lambda th:6-6*abs(np.sin(np.deg2rad(th)))*(1 if abs(th)<100 else -.2)
C=lambda i,f=0:np.cos(i*np.pi/4+f); Q={}
K=lambda i,f=0:np.sin(i*np.pi/4+f) # batida de pernas alternada, com o corpo ondulando um tempo atrás
Q['submarino_nada']=[monta(4+7*C(i),0,-10+34*K(i),-10-34*K(i),-80+6*K(i,.8),-22+5*K(i,1.6),3*K(i,.8),0,i,False,f1=34*C(i),f2=-34*C(i)) for i in range(8)]
Q['submarino_rapido']=[monta(0+3*C(2*i),0,-8+30*K(2*i),-8-30*K(2*i),-88+5*K(2*i,.8),-28+4*K(2*i,1.6),2.5*K(2*i,.8),2,i,False,f1=30*C(2*i),f2=-30*C(2*i)) for i in range(8)]
Q['submarino_boia']=[monta(118+24*C(i),58-22*C(i),6+22*K(i),-6-22*K(i),-8+4*C(i,2),0+3*C(i),3*C(i,1),0,i,f1=24*C(i),f2=-24*C(i)) for i in range(8)]
Q['submarino_jato']=[monta([0,3,1,0][i],0,[24,-18,-26,14][i],[-20,24,28,-16][i],[-76,-82,-84,-80][i],[-16,-22,-20,-18][i],0,[0,-8,-5,-2][i],i,False) for i in range(4)]
Q['submarino_desce_n']=[monta(76+6*C(i),0,-10+32*K(i),-10-32*K(i),-146+6*K(i,.8),-64+4*K(i,1.6),2*C(i),0,i,False,f1=32*C(i),f2=-32*C(i)) for i in range(8)]
SO=V.SO; L=[]
for i in range(8):
    u=SO[i]; L.append(monta(-92-150*u if u<.5 else 268-150*u,-84+150*u,28*K(i),-28*K(i),4*K(i,.8),10-6*u,[0,-1,-2,-1,3,5,3,1][i],0,i,f1=30*C(i),f2=-30*C(i)))
for i in range(3):
    b=V.tela('submarino_borda') if hasattr(V,'tela') else tela('submarino_borda'); m=pol([(150,10),(200,10),(200,128),(158,140),(146,126),(152,100),(156,70)]); b[~m]=0; o=np.zeros((h,w,4),np.uint8); n=(NK[0]-2,NK[1]+8+[0,-1,1][i])
    fr=aff(b,(126.,y(136.)),[2,0,-3][i],(n[0]+2,n[1])); tr2=aff(esc(b[:,::-1],.66),(W-1-126.,y(136.)),[-2,0,3][i],(n[0]-2,n[1])); base=L[i].copy()
    corpo_=monta(118,58,28*K(i),-28*K(i),4*K(i,.8),10,[0,-1,-2][i],0,i,False,f1=30*C(i),f2=-30*C(i),mao=False); BI.pop(); sobre(o,tr2); sobre(o,fr); sobre(o,corpo_); L[i]=o
Q['submarino_sobe_n']=L
if __name__=='__main__':
    ex={}; b=0
    for k,l in Q.items():
        if k.endswith(('nada','rapido','boia','jato')): ax=lambda q:(NK[0]-24,NK[1]+82)
        else:
            def ax(q): x0,x1,y0,y1=V.corta(q); return ((x0+x1)/2+(4 if 'desce' in k else 0),(y0+y1)/2+42)
        ex[k]={'bico':[[round(float(BI[b+j][0]-ax(q)[0]),1),round(float(BI[b+j][1]-ax(q)[1]),1),round(float(BI[b+j][2]),1)] for j,q in enumerate(l)]}; b+=len(l)
    # corta() centraliza só as poses novas; as deitadas usam a âncora de sempre
    f0=V.folha; import types
    src=lambda k:k.endswith(('_nada','rapido','boia','jato'))
    M=json.load(open(J+'sprites.json')); S=np.zeros((3000,2000,4),np.uint8); x=yy=2; hl=0
    for k,l in Q.items():
        qs=[]
        for q in l:
            x0,x1,y0,y1=V.corta(q)
            if x+x1-x0+2>2000: x=2; yy+=hl+3; hl=0
            S[yy:yy+y1-y0,x:x+x1-x0]=q[y0:y1,x0:x1]; a=(NK[0]-24,NK[1]+82) if src(k) else ((x0+x1)/2+(4 if 'desce' in k else 0),(y0+y1)/2+42)
            qs.append([x,yy,x1-x0,y1-y0,float(a[0]-x0),float(a[1]-y0)]); x+=x1-x0+3; hl=max(hl,y1-y0)
        M[k]=dict(folha='nadosub',q=qs,k=.5292,**ex[k])
    cv2.imwrite(J+'nadosub.png',S[:yy+hl+2]); json.dump(M,open(J+'sprites.json','w'),ensure_ascii=False)

"""Pacote de upgrades: recorta a prancha e cria o conjunto de quadros de cada transformação do Ricky."""
import cv2,numpy as np,math,os,cairocffi as C,random
from cabelo import surf,arr,cabeca
from desenho import cl
def limpa(im,lim=13,minimo=30000):
    g=cv2.GaussianBlur(im,(0,0),1.0); k=np.ones((3,3)); gr=(cv2.dilate(g,k)-cv2.erode(g,k)).max(2); l=cv2.erode((gr<lim).astype(np.uint8),np.ones((2,2)))
    n,lab,st,_=cv2.connectedComponentsWithStats(l,connectivity=4); bg=np.isin(lab,[i for i in range(1,n) if st[i,4]>minimo]).astype(np.uint8); bg=cv2.dilate(bg,k); fg=1-bg
    a=cv2.GaussianBlur(cv2.erode(fg*255,np.ones((2,2))),(0,0),.8); return np.dstack([im,a])
U=limpa(cv2.imread('up2x.png'))
LIN=dict(normal=(118,182),cabeludo=(205,272),capa=(286,358),eletrico=(382,436),gelo=(460,514),pedra=(535,592),ninja=(612,664),submarino=(686,732),mineiro=(752,798),mini=(818,858),gigante=(880,942),efeitos=(955,1003))
def recorta():
    o={}; j=cv2.morphologyEx((U[...,3]>40).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); n,l,s,_=cv2.connectedComponentsWithStats(j)
    for nm,(a,b) in list(LIN.items())+[('itens',(12,58))]:
        ids=[i for i in range(1,n) if a-6<=(s[i,1]+s[i,3]/2)/2<=b and s[i,0]/2>(270 if nm not in('efeitos','itens') else (700 if nm=='itens' else 20)) and s[i,4]>700 and s[i,3]>36 and s[i,3]<260 and s[i,2]<420]
        o[nm]=[(s[i],np.dstack([U[s[i,1]:s[i,1]+s[i,3],s[i,0]:s[i,0]+s[i,2],:3],U[s[i,1]:s[i,1]+s[i,3],s[i,0]:s[i,0]+s[i,2],3]*(l[s[i,1]:s[i,1]+s[i,3],s[i,0]:s[i,0]+s[i,2]]==i)])) for i in sorted(ids,key=lambda i:s[i,0])]
    return o
def base(img,M=46):
    h,w=img.shape[:2]; big=np.zeros((h+M+8,w+2*M,4),np.uint8); big[M:M+h,M:M+w]=img; s=C.ImageSurface(C.FORMAT_ARGB32,w+2*M,h+M+8); return big,s,C.Context(s),cabeca(big)
def g2(c,y0,y1,a,b): g=C.LinearGradient(0,y0,0,y1); g.add_color_stop_rgb(0,*cl(a)); g.add_color_stop_rgb(1,*cl(b)); c.set_source(g)
def tr(c,cor,ct=4,p=True):
    c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(.06,.03,.05); c.set_line_width(ct*2); c.stroke_preserve(); cor() if callable(cor) else c.set_source_rgb(*cl(cor)); c.fill()
def espetos(c,x,t,cw,b,f,n,alt,cor1,cor2,ponta,volta=1.0,semente=1):
    """cabeleira espetada ao redor da cabeça (atrás) + topete por cima"""
    cx=x+cw*.45; cy=t+(b-t)*.42; R=(b-t)*.5; r=random.Random(semente); P=[]
    for k in range(n):
        a=math.pi*(1.5-volta*.72+volta*1.30*k/(n-1)) ; L=R*(1+alt*(.75+.5*r.random())) + math.sin(f*6.28+k)*2; d=math.pi*volta*.72/(n-1)
        P+= [(cx+math.cos(a-d)*R*.92,cy+math.sin(a-d)*R*.92),(cx+math.cos(a-.12)*L,cy+math.sin(a-.12)*L)]
    c.new_path(); [c.line_to(*p) for p in P]; c.close_path(); tr(c,lambda:g2(c,cy-R*(1+alt),cy+R*.5,cor1,cor2),4)
    c.set_line_width(3); c.set_line_cap(C.LINE_CAP_ROUND)
    for q in range(1,len(P),2): (a,bb)=P[q]; c.move_to(a+(cx-a)*.12,bb+(cy-bb)*.12); c.line_to(a+(cx-a)*.38,bb+(cy-bb)*.38); c.set_source_rgba(*cl(ponta),.9); c.stroke()
def topete(c,x,t,cw,b,n,alt,cor1,cor2,ponta):
    y=t+13; P=[(x-4,y+12)]
    for k in range(n): P+=[(x-6+(cw+2)*(k+.35)/n,t-alt*(1-.35*abs(k/(n-1)-.45))),(x-4+cw*(k+1)/n,y-7+abs(k-n*.4)*1.6)]
    P+=[(x+cw-3,y+4)]; c.new_path(); [c.line_to(*p) for p in P]; c.close_path(); tr(c,lambda:g2(c,t-alt,y+10,cor1,cor2),3)
    for q in range(1,len(P)-1,2): a,bb=P[q]; c.move_to(a,bb+4); c.line_to(a+1,bb+alt*.5); c.set_line_width(3); c.set_source_rgba(*cl(ponta),.9); c.stroke()
def aura(big,cor,forca=.8,r=9):
    a=cv2.GaussianBlur(cv2.dilate(big[...,3],np.ones((7,7))),(0,0),r/2).astype(np.float32)/255*forca; o=np.zeros_like(big); o[...,:3]=np.array(cl(cor))[::-1]*255; o[...,3]=(a*255).clip(0,255); return o
def pinta(c,im): c.set_source_surface(surf(im)); c.paint()
def cabeludo(img,f):
    from cabelo import cabelo
    return cabelo(img,f,atras=lambda c,x,t,cw,b,f: espetos(c,x,t,cw,b,f,10,.72,'3a2420','160c0e','ff8a20',1.2,4))
def eletrico(img,f):
    big,s,c,(x,t,cw,b)=base(img); pinta(c,aura(big,'ffe030',.75)); espetos(c,x,t,cw,b,f,6,.62,'2a2c40','10101a','ffe84a',.62,9); pinta(c,big); topete(c,x,t,cw,b,3,17,'2a2c40','14141e','ffe84a')
    r=random.Random(int(f*40)); c.set_line_cap(C.LINE_CAP_ROUND)
    for _ in range(3):
        px=r.uniform(20,big.shape[1]-20); py=r.uniform(t,big.shape[0]-20); c.move_to(px,py); [c.rel_line_to(r.uniform(-11,11),r.uniform(4,11)) for _ in range(4)]; p=c.copy_path(); c.set_line_width(6); c.set_source_rgba(.2,.55,1,.85); c.stroke(); c.append_path(p); c.set_line_width(2.4); c.set_source_rgb(.95,1,1); c.stroke()
    return arr(s)
def gelo(img,f):
    big,s,c,(x,t,cw,b)=base(img); pinta(c,aura(big,'60d0ff',.75)); espetos(c,x,t,cw,b,f,6,.42,'d8f6ff','3aa0e0','ffffff',.6,3); pinta(c,big); topete(c,x,t,cw,b,3,12,'d8f6ff','3aa0e0','ffffff'); r=random.Random(int(f*30)+2)
    for _ in range(4):
        px=r.uniform(16,big.shape[1]-16); py=r.uniform(t-6,big.shape[0]-14); c.set_line_width(2.4); c.set_source_rgba(.85,.97,1,.95)
        for k in range(3): a=k*math.pi/3; c.move_to(px-math.cos(a)*6,py-math.sin(a)*6); c.line_to(px+math.cos(a)*6,py+math.sin(a)*6); c.stroke()
    return arr(s)
def ninja(img,f):
    big,s,c,(x,t,cw,b)=base(img); y=t+(b-t)*.29
    for k in (0,1): d=math.sin(f*6.28+k*1.5)*6; c.new_path(); c.move_to(x+4,y+3); c.curve_to(x-16,y-6+k*10,x-26,y+8+k*9+d,x-42,y+k*15+d); c.line_to(x-40,y+11+k*15+d); c.curve_to(x-24,y+18+k*9+d,x-12,y+10+k*8,x+4,y+12); c.close_path(); tr(c,lambda:g2(c,y-8,y+24,'ff5a6a','a01838'),3.5)
    pinta(c,big); c.new_path(); c.move_to(x-3,y-3); c.curve_to(x+cw*.3,y-10,x+cw*.7,y-10,x+cw-2,y-5); c.line_to(x+cw,y+7); c.curve_to(x+cw*.7,y+2,x+cw*.3,y+2,x-3,y+11); c.close_path(); tr(c,lambda:g2(c,y-10,y+10,'ff5a6a','b81c3c'),3)
    c.new_path(); c.rectangle(x+cw*.44,y-8,cw*.27,10); tr(c,'c8d0e0',2); return arr(s)
def submarino(img,f):
    big,s,c,(x,t,cw,b)=base(img); y=t+(b-t)*.52; pinta(c,big)
    # touca, máscara verde em volta dos óculos e respirador
    c.new_path(); c.move_to(x-5,y-13); c.curve_to(x-6,t-8,x+cw*.35,t-9,x+cw*.6,t-6); c.curve_to(x+cw,t-2,x+cw+3,y-16,x+cw,y-14); c.close_path(); tr(c,lambda:g2(c,t-8,y-8,'30c0b8','0f6a78'),3.5)
    c.save(); c.translate(x+cw*.60,y); c.scale(1,.50); c.new_path(); c.arc(0,0,cw*.47,0,7); c.restore(); c.set_source_rgba(.45,1,.95,.22); c.fill_preserve(); c.set_line_width(9); c.set_source_rgb(.06,.04,.06); c.stroke_preserve(); c.set_line_width(5); c.set_source_rgb(*cl('4ae060')); c.stroke()
    c.move_to(x+cw*.95,y+22); c.curve_to(x+cw*1.25,y+18,x+cw*1.14,y-20,x+cw*1.10,t-22); p=c.copy_path(); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_width(13); c.set_source_rgb(.06,.04,.06); c.stroke(); c.append_path(p); c.set_line_width(7); c.set_source_rgb(*cl('ff9a2a')); c.stroke(); return arr(s)
def mineiro(img,f):
    big,s,c,(x,t,cw,b)=base(img); y=t+(b-t)*.27; pinta(c,big); c.new_path(); c.move_to(x-7,y+4); c.curve_to(x-8,t-20,x+cw+6,t-20,x+cw+2,y); c.close_path(); tr(c,lambda:g2(c,t-16,y+4,'ffe05a','e8901a'),4); c.new_path(); c.move_to(x-12,y+7); c.line_to(x+cw+11,y+1); c.line_to(x+cw+10,y-6); c.line_to(x-11,y-1); c.close_path(); tr(c,'ffc83a',3.5)
    g=C.RadialGradient(x+cw*.72,t-3,1,x+cw*.72,t-3,26); g.add_color_stop_rgba(0,1,1,.8,.9); g.add_color_stop_rgba(1,1,.95,.5,0); c.new_path(); c.arc(x+cw*.72,t-3,9,0,7); tr(c,'fffbe0',3); c.set_source(g); c.arc(x+cw*.72,t-3,26,0,7); c.fill(); return arr(s)
FORMAS=dict(cabeludo=cabeludo,eletrico=eletrico,gelo=gelo,ninja=ninja,submarino=submarino,mineiro=mineiro)
if __name__=='__main__':
    from extrair import D
    L=[]
    for fn in FORMAS.values():
        v=np.full((210,1600,3),(200,170,120),np.uint8); x=0
        for k in ('ricky_parado','ricky_corre','ricky_pula','ricky_cai','ricky_agacha','ricky_dano','ricky_festa','ricky_rasteja','ricky_escada'):
            f=fn(D[k][0],.2)[-205:]; h,w=f.shape[:2]; a=f[...,3:]/255.; v[205-h:205,x:x+w]=v[205-h:205,x:x+w]*(1-a)+f[...,:3]*a; x+=min(w,155)
        L.append(v)
    cv2.imwrite('v5.png',cv2.resize(np.vstack(L),None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA))
    o=recorta(); print({k:len(v) for k,v in o.items()})
    for nm in('itens','efeitos','eletrico','gelo'):print(nm,[(i,int(b[0]/2),int(b[1]/2),int(b[2]/2),int(b[3]/2)) for i,(b,_) in enumerate(o[nm])])
    a=U[...,3:]/255.; cv2.imwrite('v6.png',cv2.resize((U[...,:3]*a+np.array([255,230,120])*(1-a)).astype(np.uint8),(1536,1024),interpolation=cv2.INTER_AREA))

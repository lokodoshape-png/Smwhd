"""Poses novas montadas com as pecas do proprio Ricky (cabeca, bracos e pernas das poses originais): pendurado, socos e videogame"""
import json,cv2,numpy as np
J='/home/claude/rw/jogo/'; _m=json.load(open(J+'arte/sprites.json')); _H=cv2.imread(J+'arte/heroi.png',-1)
def pose(n,i=0): q=_m['ricky_'+n]['q'][i]; h=_H[int(q[1]):int(q[1]+q[3]),int(q[0]):int(q[0]+q[2])][::2,::2].copy(); h[h[...,3]<=100]=0; h[h[...,3]>0,3]=255; return h
def tira(I,*cx):
    """recorta: cada caixa e (x0,y0,x1,y1), extremos incluidos"""
    O=np.zeros_like(I)
    for x0,y0,x1,y1 in cx: O[y0:y1+1,max(0,x0):x1+1]=I[y0:y1+1,max(0,x0):x1+1]
    return O
def limpa(I,*cx):
    I=I.copy()
    for x0,y0,x1,y1 in cx: I[y0:y1+1,max(0,x0):x1+1]=0
    return I
def tela(w=100,h=110): return np.zeros((h,w,4),np.uint8)
def poe(T,S,dx,dy):
    ys,xs=np.nonzero(S[...,3]); y=ys+dy; x=xs+dx; k=(y>=0)&(x>=0)&(y<T.shape[0])&(x<T.shape[1]); T[y[k],x[k]]=S[ys[k],xs[k]]
def fecha(T):
    """linha de contorno onde uma emenda deixou o miolo encostado no vazio"""
    a=(T[...,3]>0).astype(np.uint8); b=(a>0)&(cv2.erode(a,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8),borderValue=0)==0); cl=b&(T[...,:3].max(-1)>95); T[cl,:3]=(T[cl,:3]*.30).astype(np.uint8); return T
def solta(T):
    n,l,s,_=cv2.connectedComponentsWithStats((T[...,3]>0).astype(np.uint8),connectivity=8)
    for z in range(1,n):
        if s[z][4]<26: T[l==z]=0
    return T
def corta(T,ax,ay): ys,xs=np.nonzero(T[...,3]); y0,x0=ys.min(),xs.min(); return (T[y0:ys.max()+1,x0:xs.max()+1].copy(),ax-x0,ay-y0)
BO,PU,CA,DA,SO,AG,PA=[pose(n) for n in ('borda','pula','cai','dano','soco','agacha','parado')]
# ---- pendurado por um braco (grade das poses de salto)
cab_pu=tira(PU,(12,0,48,33),(26,34,46,37)); cab_ca=tira(CA,(18,0,55,28),(23,29,55,33),(28,34,52,37)); cab_ca[:, :]=cab_ca
calma=cab_pu.copy(); poe(calma,tira(BO,(16,10,40,37)),7,-1)
# a testa e o cabelo continuam os da cabeca com orelha
poe(calma,tira(PU,(12,0,48,9)),0,0)
br_solto=tira(PU,(0,34,19,63)); br_solto=limpa(br_solto,(17,34,19,35)); br_abana=tira(CA,(0,17,21,46),(22,33,24,46))
tronco=limpa(BO,(0,0,40,37),(0,0,12,45),(0,60,60,90)); braco=tira(BO,(41,0,53,36),(40,28,53,42)); pernas={'bo':(tira(BO,(0,59,60,90)),0,0),'pu':(tira(PU,(8,57,55,90)),-6,3),'ca':(tira(CA,(18,57,68,90)),-13,2)}
def pendura(cab,br,pe,cx=0,cy=0):
    T=tela(); ox,oy=26,4; S,dx,dy=pernas[pe]; poe(T,S,ox+dx,oy+dy); poe(T,tronco,ox,oy)
    if br=='solto': poe(T,br_solto,ox-7,oy+3)
    else: poe(T,br_abana,ox-12,oy+3)
    C,dx={'calma':(calma,-7),'pula':(cab_pu,-7),'cai':(cab_ca,-14)}[cab]; poe(T,C,ox+dx+cx,oy+1+cy); poe(T,braco,ox,oy); return corta(solta(fecha(T)),ox+47,oy+10)
PENDURA=[pendura('calma','solto','bo'),pendura('calma','solto','pu',0,1),pendura('calma','abana','ca'),pendura('cai','abana','ca',-1,0),pendura('pula','solto','pu',0,-1),pendura('pula','abana','pu',0,0)]; K_PEND=.5292*2
# ---- socos (grade das poses em pe)
cab_so=tira(SO,(5,0,40,26),(13,27,38,28),(17,29,36,33)); cab_ag=tira(AG,(7,0,42,26),(17,27,41,30),(19,31,36,33))
br_dir=tira(SO,(36,28,56,41)); corpo=limpa(SO,(36,28,56,41)); so_corpo=limpa(corpo,(0,0,42,26),(13,27,38,28),(17,29,36,31))
_S=cv2.imread('/home/claude/rw/tools/sc/socos.png',-1)[133:215,15:100]; _S[_S[...,3]<=100]=0; _S[_S[...,3]>0,3]=255
def azul(I): # calca e sapato na paleta do Ricky
    O=I.copy(); a=I[...,3]>0; hsv=cv2.cvtColor(I[...,:3],cv2.COLOR_BGR2HSV); v=hsv[...,2]; je=a&(hsv[...,0]>95)&(hsv[...,0]<125)&(hsv[...,1]>90)&(v>45); R=np.array([(74,46,28),(104,66,36),(138,92,48),(160,112,62)],np.uint8)
    d=cv2.distanceTransform((je).astype(np.uint8),cv2.DIST_L2,3); y,x=np.mgrid[0:I.shape[0],0:I.shape[1]]; n=np.clip((v.astype(float)-60)/85*2.1+np.minimum(d,4)*.34-.35,0,3).round().astype(int); O[je,:3]=R[n[je]]; return O
ys=np.nonzero(_S[...,3])[0].min(); _S=_S[ys:]; PE_AV=azul(limpa(_S,(0,0,90,43)))
def em_pe(cab,cabx,ccx,ccy,bdx,bdy,cxo=0):
    T=tela(); ox,oy=22,10; poe(T,so_corpo,ox,oy)
    if bdx>-4: poe(T,br_dir,ox+bdx,oy+bdy)
    poe(T,cab,ox+cabx+ccx,oy+ccy)
    if bdx<=-4: poe(T,br_dir,ox+bdx,oy+bdy)
    return corta(solta(fecha(T)),ox+22,oy+66)
def direto():
    T=tela(110,110); ox,oy=34,10; poe(T,PE_AV,ox-6,oy+4); up=limpa(so_corpo,(0,51,60,70)); poe(T,up,ox+3,oy-1)
    a=tira(SO,(36,28,43,41)); poe(T,a,ox+3,oy-1); poe(T,tira(SO,(38,28,43,41)),ox+9,oy-1); poe(T,tira(SO,(44,28,56,41)),ox+9,oy-1); poe(T,cab_so,ox+6,oy); return corta(solta(fecha(T)),ox+24,oy+4+int(np.nonzero(PE_AV[...,3])[0].max())+1)
_ag=AG.copy()
SOCOS=[em_pe(cab_ag,-2,0,0,-9,-1),em_pe(cab_so,0,0,0,0,0),em_pe(cab_ag,-2,-2,1,-13,1),direto(),corta(_ag,24,AG.shape[0])]; K_SOCO=.635*2
GANCHO=[corta(PU.copy(),33,PU.shape[0])]; K_GAN=.5582*2
# ---- jogando: bracos dobrados nos dois lados do portatil
br_e=tira(SO,(0,31,15,48)); br_d=br_e[:,:16][:,::-1].copy()
def portatil(i,luz):
    h=lambda s:(int(s[4:],16),int(s[2:4],16),int(s[:2],16),255); I=np.zeros((13,24,4),np.uint8); I[1:12]=h('15121c'); I[:,1:23]=h('15121c'); I[1:12,1:23]=h('39405a'); I[1,2:22]=h('6b7596'); I[2:10,1]=h('56608a'); I[10:12,1:23]=h('262b40')
    E=["..a..","aaaaa",".aaa.",".a.a."]
    for y,l in enumerate(E):
        for x,c in enumerate(l):
            if c=='a': I[4+y,10+x]=h(('ffe04a','ffc62e')[y>1])
    for x in range(5,20): I[0,x]=h(luz)
    I[10,3]=h('ff5a5a'); I[10,20]=h('5af07a'); return I
corpo_pa=limpa(PA,(0,29,10,54),(33,29,45,54),(0,0,41,26),(8,27,36,30),(18,31,30,32))
def joga(cab,cabx,ccy,py,luz,px=0):
    T=tela(); ox,oy=20,8; poe(T,corpo_pa,ox,oy); poe(T,br_e,ox+1,oy+1+py//2); poe(T,br_d,ox+27,oy+1+py//2); poe(T,cab,ox+cabx,oy+ccy); poe(T,portatil(0,luz),ox+10+px,oy+35+py)
    f=tira(SO,(9,35,14,45)); f=f[35:46,9:15]; poe(T,f,ox+8+px,oy+36+py); poe(T,f[:,::-1],ox+30+px,oy+36+py)
    ys,xs=np.nonzero(T[...,3]); g=(ys<oy+35)&(ys>oy+24)&(np.abs(xs-ox-22)<13)&(T[ys,xs,2]>150); b=np.array([int(luz[4:],16),int(luz[2:4],16),int(luz[:2],16)]); T[ys[g],xs[g],:3]=(T[ys[g],xs[g],:3]*.88+b*.12).astype(np.uint8); return corta(solta(fecha(T)),ox+21,oy+66)
cab_pa=tira(PA,(3,0,39,28),(14,29,35,33))
JOGA=[joga(cab_ag,-3,1,0,'7fd0ff'),joga(cab_ag,-3,2,1,'9af0a0',-1),joga(cab_pa,0,0,-1,'ffd86a',1),joga(cab_so,0,1,0,'ff9ab0')]; K_JOGA=1.251
if __name__=='__main__':
    import sys; sys.path.insert(0,'/tmp'); import gr; cv2.imwrite('/tmp/gr.png',gr.junta([gr.big(x[0],6) for x in PENDURA+SOCOS+JOGA]))

"""Logo inteira, recortada de novo da referência: letras completas e contorno liso, no mesmo enquadramento da antiga (936x384)"""
import cv2,numpy as np
R='/home/claude/rw/tools/'; t=cv2.imread(R+'ref_t2.png'); H,W=t.shape[:2]; cor=(t.max(2)>70).astype(np.uint8)
hs=cv2.cvtColor(t,cv2.COLOR_BGR2HSV); q=((hs[...,0]<34)|(hs[...,0]>168))&(hs[...,1]>150)&(hs[...,2]>120); area=np.zeros((H,W),np.uint8)
cv2.fillPoly(area,[np.int32([(100,346),(320,338),(560,352),(690,346),(840,346),(842,440),(960,470),(945,650),(780,652),(140,690),(30,520),(40,500),(100,490)])],1)
n,l,s,_=cv2.connectedComponentsWithStats(cor&area,connectivity=4); m=np.zeros((H,W),np.uint8)
for i in range(1,n):
    k=l==i
    if s[i][4]>60 and (q&k).sum()>.35*s[i][4]: m[k]=1
print([tuple(s[i][:5]) for i in range(1,n) if s[i][4]>400])
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
b=cv2.imread(R+'ui_hd/logo.png',-1)
def caixa(im,a): h=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2HSV); y=((h[...,0]>5)&(h[...,0]<34)&(h[...,1]>150)&(h[...,2]>180)&(a>0)); ys,xs=np.where(cv2.morphologyEx(y.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))); return xs.min(),xs.max(),ys.min(),ys.max()
A=caixa(t,m); B=caixa(b,b[...,3]>128); print(A,B)
e=(B[1]-B[0])/(A[1]-A[0]); M=np.float32([[e,0,B[0]-A[0]*e],[0,e,B[3]-A[3]*e]])
fr=cv2.warpAffine(t,M,(936,384),flags=cv2.INTER_AREA); f=cv2.warpAffine(m*255,M,(936,384),flags=cv2.INTER_LINEAR); f=cv2.GaussianBlur(f,(0,0),.8)
# RIKY: tira o C e redistribui as letras vermelhas no mesmo espaço
n,l,s_,_=cv2.connectedComponentsWithStats((f>128).astype(np.uint8),connectivity=4); hv=cv2.cvtColor(fr,cv2.COLOR_BGR2HSV); L_=[]
for i in range(1,n):
    if s_[i][4]<900: continue
    k=l==i; px=hv[k]; verm=((px[:,0]<8)|(px[:,0]>170)).mean(); print(i,s_[i][:5],round(float(verm),2)); 
    if verm>.5 and s_[i][1]<120: L_.append(i)
L_.sort(key=lambda i:s_[i][0]); print('letras',[int(s_[i][0]) for i in L_]); assert len(L_) in(4,5)
if len(L_)==4: # K e Y encostados: separa pela coluna mais fina
    i=L_[-1]; x0,_,w0,_,_=s_[i]; col=(l==i).sum(0)[x0+int(w0*.35):x0+int(w0*.6)]; print('K+Y juntos')
fr2=fr.copy(); f2=f.copy()
for i in L_: z=cv2.dilate((l==i).astype(np.uint8),np.ones((9,9),np.uint8))>0; z&=~np.isin(l,[j for j in range(1,n) if j not in L_ and s_[j][4]>900]); f2[z]=0
G=[i for k,i in enumerate(L_) if k!=2]; x0=int(s_[L_[0]][0]); x1=int(s_[L_[-1]][0]+s_[L_[-1]][2]); tot=sum(int(s_[i][2]) for i in G); ESC=1.20; gap=((x1-x0)-tot*ESC)/(len(G)-1); X=x0; print('vao',gap)
for i in G:
    lx,ly,lw,lh=map(int,s_[i][:4]); me=(cv2.dilate((l==i).astype(np.uint8),np.ones((5,5),np.uint8))>0)&((l==i)|(l==0)); mm=np.where(me,f,0).astype(np.uint8); ly_=ly+lh; sy=1.03 if i!=G[0] else 1.0
    MM=np.float32([[ESC,0,X-lx*ESC],[0,sy,ly_-ly_*sy]]); a_=cv2.warpAffine(mm,MM,(936,384),flags=cv2.INTER_CUBIC); c_=cv2.warpAffine(fr,MM,(936,384),flags=cv2.INTER_CUBIC); q_=a_>90; fr2[q_]=c_[q_]; f2=np.maximum(f2,a_); X+=lw*ESC+gap
fr=fr2; f=f2
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(37,37)); o=cv2.dilate((f>128).astype(np.uint8),K); o=cv2.morphologyEx(cv2.copyMakeBorder(o,40,40,40,40,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(29,29)))[40:-40,40:-40]
ct,_=cv2.findContours(o.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(o,ct,-1,1,-1) # sem furos no contorno
print('borda',o[0].sum(),o[-1].sum(),o[:,0].sum(),o[:,-1].sum()); o=cv2.GaussianBlur(o*255,(0,0),1.2)
u=(f/255.)[...,None]; c=fr*u+np.array([12,4,8])*(1-u); np.save('/tmp/m.npy',f); cv2.imwrite('/tmp/logo_nova.png',np.dstack([c.astype(np.uint8),o]))
a=o[...,None]/255.; cv2.imwrite('/tmp/ln.png',cv2.resize((c*a+np.array([200,170,120])*(1-a)).astype(np.uint8),None,fx=1.6,fy=1.6))

import sys; sys.path.insert(0,R); from pixel91 import pix
L=cv2.resize(cv2.imread('/tmp/logo_nova.png',-1),(1404,576),interpolation=cv2.INTER_CUBIC); cv2.imwrite('/home/claude/rw/velho/borrado/logo.png',L)
J='/home/claude/rw/jogo/arte/ui/'; cv2.imwrite(J+'logo.png',pix(L,6,.7,128,40)); s=pix(cv2.resize(L,(1100,450),interpolation=cv2.INTER_AREA),10,.9,120,32)[::10,::10]; cv2.imwrite(J+'logo_m.png',cv2.resize(s,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST))

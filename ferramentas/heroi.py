"""Conjuntos de animação do Ricky a partir da prancha do usuário, com pivô estável (cabeça + pés)."""
import cv2,numpy as np
from prancha import quadros
import formas
from prancha import nitido
from formas import aura,FORMAS
from cabelo import surf,arr
import cairocffi as C
O=quadros(); Kt=1/3
M=45
def veste3(fn,f,t):
    """acessório que não existe na prancha (capacete, máscara): desenhado em 3x e reduzido ao pixel da arte"""
    b0=formas.base; formas.base=lambda i,_=46:b0(i,M)
    try: g=fn(np.repeat(np.repeat(f,3,0),3,1),t)
    finally: formas.base=b0
    H_,W_=g.shape[0]//3*3,g.shape[1]//3*3; g=g[:H_,:W_].astype(np.float32); al=g[...,3:]/255; p=cv2.resize(np.dstack([g[...,:3]*al,g[...,3]]),(W_//3,H_//3),interpolation=cv2.INTER_AREA); q=np.maximum(p[...,3:],1)/255
    return np.dstack([np.minimum(255,p[...,:3]/q),p[...,3]]).astype(np.uint8)
def pivo(f,rec=None):
    a=(f[...,3]>120)
    if rec: a=a.copy(); a[:,rec:]=False
    ys=np.where(a.any(1))[0]; t,b=ys[0],ys[-1]+1; m=a[t:t+int((b-t)*.42)].sum(0); hx=(m*np.arange(len(m))).sum()/m.sum(); m=a.sum(0); cx=(m*np.arange(len(m))).sum()/m.sum(); return [round(float(hx*.55+cx*.45)),int(b)]
def Q(nm,*ids,rec=None,corta=0): 
    r=[]
    for i in ids:
        f=O[nm][i][1]
        if corta: f=f[corta:]
        r.append((f,pivo(f,rec)))
    return r
N=dict(parado=(0,1,2,1),anda=(3,4,5,6),corre=(7,8,9,10),pula=(11,12,13),cai=(14,15,16),agacha=(17,18,19),dano=(20,21),festa=(22,23))
S={f'ricky_{k}':Q('normal',*v) for k,v in N.items()}
def veste(k,fn): return [(veste3(fn,f,i/4),[p[0]+15,p[1]+15]) for i,(f,p) in enumerate(S['ricky_'+k])]
def gelado(f,t): big,s,c,_=formas.base(f); formas.pinta(c,aura(big,'60d0ff',.85)); formas.pinta(c,big); return arr(s)
add=lambda nm,**k:[S.__setitem__(f'{nm}_{a}',v) for a,v in k.items()]
add('cabeludo',parado=Q('cabeludo',0,1,2,1),anda=Q('cabeludo',3,4,5,4),corre=Q('cabeludo',6,7,8,7),pula=Q('cabeludo',12,13,14),cai=Q('cabeludo',14,13),lanca=Q('cabeludo',9),dano=Q('cabeludo',15),transf=Q('cabeludo',17,18))
add('capa',parado=Q('capa',0,1,2,1),anda=Q('capa',3,4,5,4),corre=Q('capa',3,4,5,4),pula=Q('capa',6,7),cai=Q('capa',7),sobe=Q('capa',8,9,10),plana=Q('capa',11,12,13,14),mergulha=Q('capa',15,16),desce=Q('capa',17))
add('eletrico',parado=Q('eletrico',0,1,2,1),anda=Q('eletrico',3,4,5,6),corre=Q('eletrico',3,4,5,6),pula=Q('eletrico',10,11,12),cai=Q('eletrico',12,11),lanca=Q('eletrico',7),dano=Q('eletrico',14),transf=Q('eletrico',15,16,17,18))
add('gelo',parado=Q('gelo',0,1,2,1),anda=veste('anda',gelado),corre=veste('corre',gelado),pula=Q('gelo',9,10,11),cai=Q('gelo',11,10),lanca=Q('gelo',4),dano=Q('gelo',12),transf=Q('gelo',14,15,16))
add('blindado',parado=Q('pedra',0,1,2,1),anda=Q('pedra',3,4,5,6),corre=Q('pedra',3,4,5,6),pula=Q('pedra',11,12,13),cai=Q('pedra',13),soco=Q('pedra',7,10),dano=Q('pedra',14),transf=Q('pedra',16,17,18))
add('ninja',parado=Q('ninja',0,1,2,1),anda=Q('ninja',3,4,5,4),corre=Q('ninja',3,4,5,4),pula=Q('ninja',6,7,8),cai=Q('ninja',9),corta=Q('ninja',10,rec=31),dano=Q('ninja',14),transf=Q('ninja',15,16,17))
add('submarino',nada=Q('submarino',0,1,2,3),rapido=Q('submarino',4,5,6,7),sobe=Q('submarino',8,9,10,11),transf=Q('submarino',15,16,14))
for k in N: S['submarino_'+k]=veste(k,FORMAS['submarino'])
for k in N: S['mineiro_'+k]=veste(k,FORMAS['mineiro'])
add('mineiro',cava=Q('mineiro',3,4,5,6),transf=Q('mineiro',14,15,16))
add('mini',parado=Q('mini',0,1,2,1),anda=Q('mini',3,4,5,6),corre=Q('mini',3,4,5,6),pula=Q('mini',9,10,11),cai=Q('mini',11))
add('gigante',parado=Q('gigante',0,1,2,1),anda=Q('gigante',3,4,5,4),corre=Q('gigante',3,4,5,4),pula=Q('gigante',9),cai=Q('gigante',12),soco=Q('gigante',6,7))
def antigo(x0,y0,x1,y1,esc):
    from formas import U; f=U[y0*2:y1*2,x0*2:x1*2].copy(); n,l,s,_=cv2.connectedComponentsWithStats((f[...,3]>60).astype(np.uint8)); f[...,3]=f[...,3]*(l==1+np.argmax(s[1:,4])); y,x=np.where(f[...,3]>8); return cv2.resize(f[y.min():y.max()+1,x.min():x.max()+1],None,fx=esc,fy=esc,interpolation=cv2.INTER_AREA)
EF=dict(fogo=[antigo(166,972,212,1006,.95)],bola_gelo=[antigo(636,468,684,506,.95)],bola_raio=[cv2.resize(O['eletrico'][9][1],None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST)],corte=[antigo(1224,954,1290,1000,1.)])
S={k:[(nitido(f),[p[0]*4,p[1]*4]) for f,p in v] for k,v in S.items()}
if __name__=='__main__':
    print(len(S)); L=[]; 
    for form in ('ricky','cabeludo','capa','eletrico','gelo','blindado','ninja','submarino','mineiro','mini','gigante'):
        c=np.full((230,3000,3),(200,190,130),np.uint8); x=40
        for k,v in S.items():
            if k.split('_')[0]!=form: continue
            cv2.putText(c,k.split('_')[1],(x,14),0,.5,(0,0,0),1)
            for f,p in v:
                f=f[-210:]; h,w=f.shape[:2]
                if x+w>2990: break
                a=f[...,3:]/255.; c[228-h:228,x:x+w]=c[228-h:228,x:x+w]*(1-a)+f[...,:3]*a; q=int(x+p[0]); c[222:228,q-1:q+2]=(0,0,255); x+=w+2
            x+=16
        L.append(c)
    for n,v in EF.items(): pass
    cv2.imwrite('v11.png',cv2.resize(np.vstack(L),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))

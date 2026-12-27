"""Ricky careca: troca o cabelo da prancha por pele, com volume, brilho e contorno, sem mexer em oculos, rosto e corpo.
Medidas de cada pose na grade: x0,x1 (lados do cabelo), topo, og (linha de cima dos oculos), or (coluna onde a orelha comeca)."""
import cv2,numpy as np
M=dict(parado=(4,39,0,12,8),anda=(3,37,0,12,7),corre=(19,52,0,9,23),pula=(13,42,0,11,17),cai=(6,40,0,11,10),agacha=(8,42,0,11,12),ataque=(18,53,0,11,22),dano=(2,35,0,12,6),morte=(4,30,0,11,8),
 ricky=(3,38,0,12,7),capa=(21,55,0,11,25),eletrico=(18,48,11,22,22),mini=(0,27,0,9,3),gigante=(11,52,0,14,16))
C=[(62,104,192),(86,150,234),(112,184,250),(150,214,255),(214,244,255)]; ESC=(20,14,24)
LIGADO=False # True deixa o Ricky careca em todas as poses
def careca(f,n):
    if not LIGADO or n not in M: return f
    if n=='morte': return cv2.rotate(_f(cv2.rotate(f,cv2.ROTATE_90_CLOCKWISE).copy(),n),cv2.ROTATE_90_COUNTERCLOCKWISE)
    return _f(f.copy(),n)
def _f(f,n):
    x0,x1,tp,og,ore=M[n]; h,w=f.shape[:2]; yy,xx=np.mgrid[:h,:w].astype(np.float32); x0+=1; x1-=2; cx=(x0+x1)/2; rx=(x1-x0)/2+.5; cy=og+1.5; ry=cy-tp-1.5; ab=rx*.62
    d=np.abs((xx-cx)/rx)**2.35+np.abs((yy-cy)/np.where(yy<cy,ry,ab))**2.35; den=d<=1; q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(int); op=f[...,3]>0
    am=op&(q[...,0]>18)&(q[...,0]<36)&(q[...,1]>150)&(q[...,2]>170) if n=='eletrico' else np.zeros((h,w),bool)
    cab=(xx>=x0-3)&(xx<=x1+4)&(yy<og); nuca=(xx>=x0-3)&(xx<ore)&(yy>=og)&(yy<og+ab*.8); esc=op&(q[...,2]<112)&(q[...,1]<190)
    nuca&=(esc|~den); f[(cab|nuca)&~am]=0
    # volume: luz de cima, um pouco a direita; reflexo da careca
    u=(xx-cx)/rx; v=(yy-cy)/ry; L=.60-.50*v-.10*np.abs(u-.15)**2-.62*np.clip(-u-.45,0,1)-.35*np.clip(u-.62,0,1)-.25*np.clip(yy-og+1,0,3)/3
    i=np.clip(np.floor(L*3.2+.35+.35*(((xx+yy)%2)-.5)*0),0,3).astype(int); br=((u-.22)/.24)**2+((v+.62)/.16)**2<1; pele=(cab|nuca)&den&~am
    for k in range(4): f[pele&(i==k)]=C[k]+(255,)
    f[pele&br]=C[4]+(255,)
    g=(f[...,3]>0).astype(np.uint8); viz=cv2.erode(cv2.copyMakeBorder(den.astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))[1:-1,1:-1]; f[pele&(viz==0)]=ESC+(255,)
    # costeleta vira pele; sobra a haste fina dos oculos e entram as sobrancelhas
    gd=n=='gigante'; mn=n=='mini'; lx=ore+(4 if mn else 8 if gd else 6); q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(int); al=3 if mn else 5
    cs=(yy>=og)&(yy<og+al)&(xx>=x0+1)&(xx<lx)&(f[...,3]>0)&((q[...,2]<120)|((q[...,1]>200)&((q[...,0]<6)|(q[...,0]>170)))); cs&=~((yy>=og+2)&(xx>=ore-1)&(xx<ore+4)); f[cs]=C[1]+(255,); f[cs&(xx<x0+3)]=C[0]+(255,)
    f[(yy>=og+1)&(yy<og+(3 if gd else 2))&(xx>=ore)&(xx<=lx)&(f[...,3]>0)]=(30,20,26,255)
    if not mn:
        l=(x1-x0)/34.; b1=round(x0+15*l); b2=round(x0+27*l); y=og-2
        for x,yb in [(b1+k,y-(k>3)) for k in range(round(7*l))]+[(b2+k,y-1+(k>2)) for k in range(round(5*l))]:
            if den[yb,x]: f[yb,x]=(34,30,48,255) if gd else (44,60,112,255); f[yb-1,x]=(70,84,130,255) if gd else f[yb-1,x]
    return f

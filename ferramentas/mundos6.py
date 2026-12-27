"""Monta o cenario novo de cada mundo a partir das pranchas do SpriteCook: terreno em blocos, enfeites em grupos e fundos.
Saida: jogo/arte/mundo_N.png (3x, vizinho mais proximo), jogo/arte/mundos.json (posicoes em pixels de arte) e jogo/fundos/N_a|N_b.fundo"""
import cv2,numpy as np,json,sys
from inimigos6 import reduz
def le(p): I=cv2.imread(p,-1); I[I[...,3]<128]=0; I[...,3]=np.where(I[...,3]>0,255,0); return I
def pecas(I,mi=60):
    n,l,s,_=cv2.connectedComponentsWithStats(cv2.dilate((I[...,3]>0).astype(np.uint8),np.ones((5,5))),connectivity=8); return [(s[i],l==i) for i in range(1,n) if s[i,4]>mi]
def corte(P,o):
    """emenda horizontal: sobrepoe as o ultimas colunas nas primeiras pelo caminho de menor diferenca"""
    w=P.shape[1]-o; a=P[:,:o].astype(int); b=P[:,w:].astype(int); e=(np.abs(a-b)).sum(2).astype(float); H=len(e); c=e.copy()
    for y in range(1,H):
        for x in range(o): c[y,x]+=c[y-1,max(0,x-1):x+2].min()
    x=int(c[-1].argmin()); r=P[:,:w].copy()
    for y in range(H-1,-1,-1):
        r[y,:x]=P[y,w:w+x]
        if y: lo=max(0,x-1); x=lo+int(c[y-1,lo:x+2].argmin())
    return r
def terreno(w):
    I=le(f'sc/t{w}.png'); C=sorted([p for p in pecas(I,900)],key=lambda p:p[0][1])[:3]; R=[]
    for s,m in C: f=I.copy(); f[~m]=0; y,x=np.where(f[...,3]>0); R.append(f[y.min():y.max()+1,x.min():x.max()+1])
    L,P,K=R; al=L[...,3]>0; lin=int(np.argmax(al.mean(1)>.90)) # linha onde o chao fica cheio
    TOP=6; L=cv2.copyMakeBorder(L,TOP,0,0,0,cv2.BORDER_CONSTANT)[lin:lin+TOP+34]; h=TOP+32
    if L.shape[0]<h: L=np.vstack([L]+[L[-1:]]*(h-L.shape[0]))
    L=L[:h]; W=L.shape[1]
    meio=corte(L[:,46:46+320-0+14] if W>=400 else L[:,44:44+256+14],14); n=meio.shape[1]//32; meio=meio[:,:n*32]
    ce=np.argmax(L[TOP+20,:,3]>0); cd=W-np.argmax(L[TOP+20,::-1,3]>0) # beirada do corpo: a grama passa um pouco dela
    esq=np.zeros((h,40,4),np.uint8); dir_=esq.copy(); s=L[:,max(0,ce-8):ce+32]; esq[:,40-s.shape[1]:]=s; s=L[:,cd-32:cd+8]; dir_[:,:s.shape[1]]=s
    # miolo: parte de baixo da coluna
    al=K[...,3]>0; l2=int(np.argmax(al.mean(1)>.9)); corpo=K[-74:-1]; b0=np.argmax(corpo[10,:,3]>0); b1=corpo.shape[1]-np.argmax(corpo[10,::-1,3]>0); mi=corpo[:,b0+12:b1-12]; o=max(4,min(12,mi.shape[1]-96)); q=corte(mi[:,:96+o],o); hh=64; o=max(3,min(12,q.shape[0]-hh))
    q=corte(q[:hh+o].transpose(1,0,2),o).transpose(1,0,2); q[...,3]=255
    le_=corpo[:64+max(2,min(8,corpo.shape[0]-64)),b0:b0+10]; le_=corte(le_.transpose(1,0,2),le_.shape[0]-64).transpose(1,0,2); ld=corpo[:64+max(2,min(8,corpo.shape[0]-64)),b1-10:b1]; ld=corte(ld.transpose(1,0,2),ld.shape[0]-64).transpose(1,0,2)
    # plataforma: pontas e meio, 30 px de altura
    al=P[...,3]>0; l3=int(np.argmax(al.mean(1)>.8)); P=cv2.copyMakeBorder(P,TOP,0,0,0,cv2.BORDER_CONSTANT)[l3:]; alt=min(46,P.shape[0]); P=P[:alt]; w2=P.shape[1]; pm=corte(P[:,w2//2-48:w2//2+48+12],12)
    ex=lambda f,a,b:np.pad(f,((0,a),(0,b),(0,0)),mode='wrap')
    return dict(meio=ex(meio,0,1),esq=esq,dir=dir_,corpo=ex(q,1,1),le=ex(le_,1,0),ld=ex(ld,1,0),pe=P[:,:56],pm=ex(pm,0,1),pd=P[:,w2-56:],pi=P)
def enfeites(w):
    I=le(f'sc/p{w}.png'); H,W=I.shape[:2]; n,l,s,_=cv2.connectedComponentsWithStats((I[...,3]>0).astype(np.uint8),connectivity=8); R=[np.zeros((H,W),bool) for _ in range(8)]
    for j in range(1,n):
        cx=s[j,0]+s[j,2]/2; cy=s[j,1]+s[j,3]/2; R[int(cx//(W/4))+4*int(cy>H*.52 if True else 0)]|=l==j
    o={}
    for i,m in enumerate(R):
        f=I.copy(); f[~m]=0; y,x=np.where(f[...,3]>0); o[f'p{i}']=f[y.min():y.max()+1,x.min():x.max()+1]
    return o
def fundo(w,l):
    I=cv2.imread(f'sc/f{w}{l}.png')[...,:3]; D=np.hstack([I,I[:,::-1]]); D=np.repeat(np.repeat(D,2,0),2,1); cv2.imwrite('/tmp/f.webp',D,[cv2.IMWRITE_WEBP_QUALITY,101]); open(f'../jogo/fundos/{w}_{l}.fundo','wb').write(open('/tmp/f.webp','rb').read())
if __name__=='__main__':
    J={}
    for w in range(1,10):
        d=terreno(w); d.update(enfeites(w)); A=np.zeros((900,512,4),np.uint8); x=y=1; ln=0; M={}
        for k,f in sorted(d.items(),key=lambda t:-t[1].shape[0]):
            h,ww=f.shape[:2]
            if x+ww+1>512: x=1; y+=ln+2; ln=0
            A[y:y+h,x:x+ww]=f; M[k]=[x,y,ww,h]; x+=ww+2; ln=max(ln,h)
        A=A[:y+ln+1]; cv2.imwrite(f'../jogo/arte/mundo_{w}.png',np.repeat(np.repeat(A,3,0),3,1)); J[w]=M; fundo(w,'a'); fundo(w,'b'); print(w,A.shape,{k:v[2:] for k,v in M.items() if k[0]!='p' or k in('pe','pm')})
    json.dump(J,open('../jogo/arte/mundos.json','w'),separators=(',',':'))

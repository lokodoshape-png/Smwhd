"""Monta tudo: sprites individuais, folhas (atlas) e metadados para o Godot."""
import cv2,numpy as np,json,os,shutil,math
from extrair import D,hue,T
from formas import FORMAS,recorta
from desenho import INIM,CHEF,ITENS,quadro,morto,Q,C as CA
import cenario
A='../jogo/arte/'; SP='../sprites/'; shutil.rmtree(SP,ignore_errors=True)
def piv(im,chao=True):
    a=im[...,3]>120; xs=np.where(a.any(0))[0]; ys=np.where(a.any(1))[0]; m=a.sum(0); return [round(float((m*np.arange(len(m))).sum()/m.sum()),1),int(ys[-1]+1 if len(ys) else im.shape[0])]
G={'heroi':{}, 'inimigos':{}, 'chefes':{}, 'cenario':{}, 'itens':{}}
piso=lambda im:im
for k,v in D.items():
    if k.startswith('ricky'):
        if k=='ricky_escada': G['heroi'][k]=v
    elif k.split('_')[0]=='dourado': G['heroi'][k]=v
    elif k.split('_')[0]=='blindado' or k=='nuvem_plana': pass
    elif k.split('_')[0] in('guardiao','touro','dragao','imperador'): G['chefes'][k]=v
    elif k.endswith('_anda') or k.endswith('_morto'): G['inimigos'][k]=v
    elif k.endswith('_tile'): pass
    elif '_' in k and k.split('_')[1] in('deco','escada','espinho'): G['cenario'][k]=v
    else: G['itens'][k]=v
import heroi,props
G['heroi'].update(heroi.S); G['cenario'].update(props.P)
UP=recorta()
for nm,v in UP.items():
    os.makedirs(SP+'prancha_upgrades',exist_ok=True); [cv2.imwrite(f'{SP}prancha_upgrades/{nm}_{i+1:02d}.png',f) for i,(b,f) in enumerate(v)]
I=lambda k,i:UP[k][i][1]
G['itens'].update(raio_item=[I('itens',1)[:86]],armadura=[I('itens',3)],barbatana=[I('itens',4)],picareta=[I('itens',5)])
G['itens'].update(heroi.EF)
for n,f in INIM.items(): G['inimigos'][n+'_anda']=[quadro(f,i/4,False) for i in range(4)]; G['inimigos'][n+'_ataca']=[quadro(f,.25,True)]; G['inimigos'][n+'_morto']=[morto(f)]
for n,(f,w,h) in CHEF.items(): G['chefes'][n+'_anda']=[quadro(f,i/4,False,w,h) for i in range(4)]; G['chefes'][n+'_ataca']=[quadro(f,.25,True,w,h)]; G['chefes'][n+'_morto']=[morto(f,w,h,.5)]
def asas(im,p):
    h,w=im.shape[:2]; q=Q(w+190,h+40); d=math.sin(p*6.28)*16; x=-10; y=-h*.55
    for s in (-1,1): q.cu([(x+s*20,y),(x+s*60,y-70-d),(x+s*128,y-60-d),(x+s*104,y-22-d*.5),(x+s*110,y+16-d*.3),(x+s*70,y+4),(x+s*30,y+30)],'f0c030' if s<0 else 'ffd850')
    from cabelo import surf; q.c.set_source_surface(surf(im),-w/2,-h+6); q.c.paint(); return q.fim()
for k in ('anda','ataca','morto'):
    q=[hue(f,-68,1.15,.95) for f in D['dragao_'+k]]; G['chefes']['tempestade_'+k]=[asas(f,i/4) for f in q for i in (range(4) if k=='anda' else range(1))] if k!='morto' else q
for n,(f,k,w,h) in ITENS.items(): G['itens'][n]=[quadro(f,i/k,False,w,h) for i in range(k)]
G['itens'].update(heroi.EF)
F,TS=cenario.terrenos()
from extrair import REC
AT3=cv2.imread('atlas3x.png')
def alta(f):
    """versão 3x do mesmo recorte do atlas original"""
    if id(f) not in REC: return f,.5
    X0,Y0,X1,Y1,a=REC[id(f)]; g=AT3[int(Y0*1.5):int(Y1*1.5),int(X0*1.5):int(X1*1.5)]; b=cv2.resize(a,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; b=np.clip((b-.56)*2.2+.5,0,1); return np.dstack([g,(b*255).astype(np.uint8)]),1/3
import blocos
for n_ in F: G['itens']['bloco_'+n_]=blocos.faz(F[n_],TS[n_])
meta={}; KT={}
for g,S in G.items():
    fr=[]
    for n,v in S.items():
        os.makedirs(f'{SP}{g}',exist_ok=True)
        for i,f in enumerate(v):
            kt=.5
            if isinstance(f,tuple): f,pv=f; kt=1/3
            elif n in heroi.EF or n in props.P: pv=piv(f); kt=1/3
            else: f,kt=alta(f); pv=piv(f)
            KT[n]=kt; a=np.where(f[...,3]>8); y0,y1,x0,x1=a[0].min(),a[0].max()+1,a[1].min(),a[1].max()+1; f=f[y0:y1,x0:x1]; cv2.imwrite(f'{SP}{g}/{n}_{i+1}.png',f); fr.append((n,i,f,[round(float(pv[0]-x0),1),int(pv[1]-y0)]))
    fr.sort(key=lambda t:-t[2].shape[0]); L=4096; x=y=h=0; pos=[]
    for n,i,f,p in fr:
        hh,ww=f.shape[:2]
        if x+ww+4>L: x=0;y+=h+4;h=0
        pos.append((x+2,y+2)); x+=ww+4; h=max(h,hh)
    at=np.zeros((y+h+6,L,4),np.uint8)
    for (n,i,f,p),(X,Y) in zip(fr,pos): hh,ww=f.shape[:2]; at[Y:Y+hh,X:X+ww]=f; meta.setdefault(n,{'folha':g,'q':{}})['q'][i]=[X,Y,ww,hh,*p]
    # estende a cor sob o transparente (evita franja ao filtrar)
    m=(at[...,3]<8).astype(np.uint8); b=cv2.blur(at[...,:3],(5,5)); at[...,:3]=np.where(m[...,None]==1,np.minimum(b,60),at[...,:3])
    cv2.imwrite(f'{A}{g}.png',at); print(g,len(fr),at.shape)
for n in meta: meta[n]['k']=round(KT[n],4)
for n in meta: meta[n]['q']=[meta[n]['q'][i] for i in sorted(meta[n]['q'])]
json.dump(meta,open(A+'sprites.json','w'),separators=(',',':'))
NT=list(F); cor={}
for n in NT: cv2.imwrite(f'{A}solo_{n}.png',F[n]); cv2.imwrite(f'{A}topo_{n}.png',TS[n])
for n in ['colinas','floresta','deserto','gelo','sombra','lava','ceu','cristal','pedra','metal','final']:
    c,l,p=cenario.fundo(n); cor[n]=c; cv2.imwrite(f'{A}longe_{n}.png',l); 
    if n in('colinas','floresta'): # suaviza: o fundo não disputa com o primeiro plano
        a=np.array([235,205,150] if n=='colinas' else [150,190,150]); p=np.dstack([(p[...,:3]*.56+a*.44).astype(np.uint8),p[...,3]])
    cv2.imwrite(f'{A}perto_{n}.png',p)
json.dump(cor,open(A+'ceus.json','w'))
if 1:
    V=[]
    for n in cor:
        a,b=cor[n]; a=np.array([int(a[i:i+2],16) for i in (4,2,0)]);b=np.array([int(b[i:i+2],16) for i in (4,2,0)]); v=(a+(b-a)*np.linspace(0,1,512)[:,None,None]*np.ones((512,1024,1))).astype(np.float32)
        for q in ('longe','perto'): t=cv2.imread(f'{A}{q}_{n}.png',-1); al=t[...,3:]/255.; v=v*(1-al)+t[...,:3]*al
        s=F[n]; g=np.tile(s,(1,4,1))[:120,:1024]; v[392:]=g; t=np.tile(TS[n],(1,11,1))[:, :1024]; al=t[...,3:]/255.; v[380:438]=v[380:438]*(1-al)+t[...,:3]*al
        V.append(cv2.resize(v.astype(np.uint8),(512,256),interpolation=cv2.INTER_AREA))
    V.append(V[0]*0); cv2.imwrite('v4.png',np.vstack([np.hstack(V[i:i+3]) for i in range(0,12,3)]))

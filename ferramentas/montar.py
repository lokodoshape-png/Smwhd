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
ORI=cv2.imread('/home/claude/pack/Ricky_World_Sprite_Pack/00_REFERENCIA/sprite_atlas_completo_REFERENCIA.png')
def endurece(a): return (np.clip((a.astype(np.float32)/255-.32)/.34,0,1)*255).astype(np.uint8)
def pix(f,kt):
    """1 pixel de arte = 1 unidade do mundo; ampliado 3x sem suavizar"""
    if id(f) in REC: # pixels originais do pacote
        X0,Y0,X1,Y1,a=REC[id(f)]; x0,y0=X0//2,Y0//2; w,h=(X1+1)//2-x0,(Y1+1)//2-y0; c=np.zeros((h*2,w*2),np.uint8); c[Y0-y0*2:Y0-y0*2+a.shape[0],X0-x0*2:X0-x0*2+a.shape[1]]=a; p=np.dstack([ORI[y0:y0+h,x0:x0+w],endurece(cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA))])
    else:
        w,h=max(1,round(f.shape[1]*kt)),max(1,round(f.shape[0]*kt)); g=f.astype(np.float32); al=g[...,3:]/255; p=cv2.resize(np.dstack([g[...,:3]*al,g[...,3]]),(w,h),interpolation=cv2.INTER_AREA); q=np.maximum(p[...,3:],1)/255; p=np.dstack([np.minimum(255,p[...,:3]/q),endurece(p[...,3])]).astype(np.uint8)
    return np.repeat(np.repeat(p,3,0),3,1)
import blocos
for n_ in F: G['itens']['bloco_'+n_]=blocos.faz(np.repeat(np.repeat(F[n_],2,0),2,1),np.repeat(np.repeat(TS[n_],2,0),2,1))
meta={}; KT={}
for g,S in G.items():
    fr=[]
    for n,v in S.items():
        os.makedirs(f'{SP}{g}',exist_ok=True)
        for i,f in enumerate(v):
            kt=.5
            if isinstance(f,tuple): f,pv=f; kt=.375
            elif n in heroi.EF or n in props.P: f=pix(f,1/3); pv=piv(f); kt=1/3
            else: f=pix(f,.5); pv=piv(f); kt=1/3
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
for n in NT: cv2.imwrite(f'{A}solo_{n}.png',np.repeat(np.repeat(F[n],3,0),3,1)); cv2.imwrite(f'{A}topo_{n}.png',(lambda t:np.repeat(np.repeat(np.dstack([t[...,:3],endurece(t[...,3])]),3,0),3,1))(TS[n]))
for n in ['colinas','floresta','deserto','gelo','sombra','lava','ceu','cristal','pedra','metal','final']:
    c,l,p=cenario.fundo(n); cor[n]=c; l,p=[np.repeat(np.repeat(np.dstack([z[...,:3],endurece(z[...,3]) if n in('colinas','floresta') else z[...,3]]),2,0),2,1) for z in (l,p)]; cv2.imwrite(f'{A}longe_{n}.png',l); 
    if n in('colinas','floresta'): # suaviza: o fundo não disputa com o primeiro plano
        a=np.array([235,205,150] if n=='colinas' else [150,190,150]); p=np.dstack([(p[...,:3]*.56+a*.44).astype(np.uint8),p[...,3]])
    cv2.imwrite(f'{A}perto_{n}.png',p)
json.dump(cor,open(A+'ceus.json','w'))
# interface: mesma grade de pixels
import shutil
UI=A+'ui/'; os.makedirs('ui_hd',exist_ok=True)
for n,k in dict(arvore=.5,castelo=.5,logo=.5,ricky_punho=.5,ricky_bracos=.5).items():
    if not os.path.exists(f'ui_hd/{n}.png'): shutil.copy(UI+n+'.png',f'ui_hd/{n}.png')
    f=cv2.imread(f'ui_hd/{n}.png',-1); g=f.astype(np.float32); al=g[...,3:]/255; p=cv2.resize(np.dstack([g[...,:3]*al,g[...,3]]),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); q=np.maximum(p[...,3:],1)/255; p=np.dstack([np.minimum(255,p[...,:3]/q),endurece(p[...,3])]).astype(np.uint8); cv2.imwrite(UI+n+'.png',np.repeat(np.repeat(p,3,0),3,1))

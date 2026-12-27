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
import heroi,boneco,mundo5,itens5,chefes5
from ricky5 import limpa
G['heroi']={k:v for k,v in boneco.S.items()}
def mini_(t):
    k=.76; g=t.astype(np.float32); al=g[...,3:]/255; w,h=round(t.shape[1]*k),round(t.shape[0]*k); p=cv2.resize(np.dstack([g[...,:3]*al,g[...,3]]),(w,h),interpolation=cv2.INTER_AREA); c=p[...,:3]/(np.maximum(p[...,3:],1)/255); c=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),1.))*.5,0,255); o=boneco.tela(); boneco.poe(o,np.dstack([c,(p[...,3]>115)*255]).astype(np.uint8),boneco.CX-round(boneco.CX*k),boneco.CH-round(boneco.CH*k)); return o
for k_ in list(G['heroi']):
    if k_.startswith('mini_'): G['heroi'][k_]=[mini_(t) for t in G['heroi'][k_]]
G['_']={}; del G['_']; G['cenario'].update(mundo5.P5)
UP=recorta()
for nm,v in UP.items():
    os.makedirs(SP+'prancha_upgrades',exist_ok=True); [cv2.imwrite(f'{SP}prancha_upgrades/{nm}_{i+1:02d}.png',f) for i,(b,f) in enumerate(v)]
I=lambda k,i:UP[k][i][1]
G['itens'].update(raio_item=[I('itens',1)[:86]],armadura=[I('itens',3)],barbatana=[I('itens',4)],picareta=[I('itens',5)])
G['itens'].update(heroi.EF)
from volume import vol
for n,f in INIM.items(): G['inimigos'][n+'_anda']=[vol(quadro(f,i/4,False)) for i in range(4)]; G['inimigos'][n+'_ataca']=[vol(quadro(f,.25,True))]; G['inimigos'][n+'_morto']=[vol(morto(f))]
for n,(f,w,h) in CHEF.items(): G['chefes'][n+'_anda']=[quadro(f,i/4,False,w,h) for i in range(4)]; G['chefes'][n+'_ataca']=[quadro(f,.25,True,w,h)]; G['chefes'][n+'_morto']=[morto(f,w,h,.5)]
def asas(im,p):
    h,w=im.shape[:2]; q=Q(w+190,h+40); d=math.sin(p*6.28)*16; x=-10; y=-h*.55
    for s in (-1,1): q.cu([(x+s*20,y),(x+s*60,y-70-d),(x+s*128,y-60-d),(x+s*104,y-22-d*.5),(x+s*110,y+16-d*.3),(x+s*70,y+4),(x+s*30,y+30)],'f0c030' if s<0 else 'ffd850')
    from cabelo import surf; q.c.set_source_surface(surf(im),-w/2,-h+6); q.c.paint(); return q.fim()
for k in ('anda','ataca','morto'):
    q=[hue(f,-68,1.15,.95) for f in D['dragao_'+k]]; G['chefes']['tempestade_'+k]=[asas(f,i/4) for f in q for i in (range(4) if k=='anda' else range(1))] if k!='morto' else q
for n,(f,k,w,h) in ITENS.items(): G['itens'][n]=[quadro(f,i/k,False,w,h) for i in range(k)]
G['itens'].update(heroi.EF)
F,TS=mundo5.terra()
E5=[limpa(f) for _,f in itens5.E]; A5=[limpa(f) for _,f in itens5.A]
def red(f,k): g=f.astype(np.float32); al=g[...,3:]/255; p=cv2.resize(np.dstack([g[...,:3]*al,g[...,3]]),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); q=np.maximum(p[...,3:],1)/255; return np.dstack([np.minimum(255,p[...,:3]/q),(p[...,3]>110)*255]).astype(np.uint8)
def tom(f,h,sat=1.): q=cv2.cvtColor(f[...,:3],cv2.COLOR_BGR2HSV).astype(int); q[...,0]=(q[...,0]+h)%180; q[...,1]=np.clip(q[...,1]*sat,0,255); return np.dstack([cv2.cvtColor(q.astype(np.uint8),cv2.COLOR_HSV2BGR),f[...,3]])
NAT=dict(moeda=red(A5[1],.8),ui_moeda=red(A5[1],.8),gema_v=tom(red(A5[2],.8),60),gema_a=tom(red(A5[2],.8),105),gema_l=tom(red(A5[2],.8),140),gema_r=red(A5[2],.8),estrela=A5[4],coracao=A5[6],ui_coracao=red(A5[6],.8),chave=A5[7],ui_chave=red(A5[7],.8),fogo=red(E5[3],.6),bola_gelo=tom(red(E5[3],.6),92),bola_raio=red(E5[6],.75),fumaca=red(E5[11],.62))
G['itens'].update({k:[v] for k,v in NAT.items()})
RSC=boneco.real; r_=boneco.B['ricky']['orig']; yy=np.where(r_[...,3].any(1))[0][0]; G['itens']['ui_ricky']=[boneco.corta(r_[yy:yy+30])]; NAT['ui_ricky']=1
def moldura(q,cor=(18,14,16),luz=.35):
    q=q[:32,:32].copy(); f=q.astype(np.float32); f[1:3,1:31]=f[1:3,1:31]*(1-luz)+255*luz; f[1:31,1:3]=f[1:31,1:3]*(1-luz)+255*luz; f[29:31,1:31]*=.6; f[1:31,29:31]*=.6; q=f.astype(np.uint8); q[[0,-1]]=cor; q[:,[0,-1]]=cor; a=np.full((32,32),255,np.uint8); a[[0,0,-1,-1],[0,-1,0,-1]]=0; return np.dstack([q,a])
def racha(q,pts):
    q=q.copy()
    for p in pts: cv2.polylines(q,[np.array(p,np.int32)],False,(16,12,14,255),1); cv2.polylines(q,[np.array(p,np.int32)+1],False,tuple(int(v) for v in np.minimum(255,q[...,:3].reshape(-1,3).mean(0)*1.35))+(255,),1); cv2.polylines(q,[np.array(p,np.int32)],False,(16,12,14,255),1)
    return q
R1=[[(9,1),(13,8),(10,14),(17,19),(15,30)],[(13,8),(22,11),(30,9)],[(17,19),(26,23)],[(10,14),(2,18)]]; R2=[[(1,9),(9,12),(16,8),(23,14),(30,12)],[(9,12),(8,21),(13,30)],[(23,14),(20,23)]]
fo=mundo5.P5['colinas_arvore2'][0]; al=(fo[...,3]>0); cx=np.where(al[8])[0]; f1=mundo5.P5['colinas_arvore1'][0]; mt=f1[7:18,10:42]; mt=np.vstack([mt,mt[::-1],mt])[:32]; g_=mt[mt[...,3]>0][:,:3].mean(0); mt=np.where(mt[...,3:]>0,mt,np.append(g_*.45,255).astype(np.uint8)); yy_,xx_=np.mgrid[:32,:32]; mt[...,3]=np.where((np.abs(yy_-15.5)/16.2)**5+(np.abs(xx_-15.5)/16.2)**5<=1,255,0); bd=(mt[...,3]>0)&(cv2.erode(np.pad(mt[...,3],1),np.ones((3,3)))[1:-1,1:-1]==0); mt[bd]=(14,34,12,255)
OBS=dict(gelo_esp=moldura(F['gelo'],(120,52,16),.5),mato=mt.astype(np.uint8),terra=racha(moldura((F['colinas']*.72).astype(np.uint8)),R2[:1]),rachada=racha(moldura(F['metal']),R1),fragil=racha(moldura(F['deserto']),R1),fresta=racha(moldura((F['metal']*.7).astype(np.uint8)),R2))
G['itens'].update({k:[v] for k,v in OBS.items()}); NAT.update(OBS)
from extrair import REC
AT3=cv2.imread('atlas3x.png')
ORI=cv2.imread('/home/claude/pack/Ricky_World_Sprite_Pack/00_REFERENCIA/sprite_atlas_completo_REFERENCIA.png')
def endurece(a): return (np.clip((a.astype(np.float32)/255-.32)/.34,0,1)*255).astype(np.uint8)
def pix(f,kt):
    """tudo na mesma grade: 1 pixel de arte = 1,5 unidade do mundo (bloco = 32 pixels), ampliado 3x sem suavizar"""
    if id(f) in REC: # pixels originais do pacote
        X0,Y0,X1,Y1,a=REC[id(f)]; x0,y0=X0//2,Y0//2; w,h=(X1+1)//2-x0,(Y1+1)//2-y0; c=np.zeros((h*2,w*2),np.uint8); c[Y0-y0*2:Y0-y0*2+a.shape[0],X0-x0*2:X0-x0*2+a.shape[1]]=a; g=np.dstack([ORI[y0:y0+h,x0:x0+w],cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA)]).astype(np.float32); kt=1
    else: g=f.astype(np.float32)
    w,h=max(1,round(g.shape[1]*kt/1.5)),max(1,round(g.shape[0]*kt/1.5)); al=g[...,3:]/255; p=cv2.resize(np.dstack([g[...,:3]*al,g[...,3]]),(w,h),interpolation=cv2.INTER_AREA); q=np.maximum(p[...,3:],1)/255; c=np.minimum(255,p[...,:3]/q); c=np.clip(c+(c-cv2.GaussianBlur(c,(0,0),1.1))*.45,0,255); p=np.dstack([c,endurece(p[...,3])>127]).astype(np.uint8); p[...,3]*=255
    return np.repeat(np.repeat(p,3,0),3,1)
def x3(f): return np.repeat(np.repeat(f,3,0),3,1)
import blocos
for n_ in F: G['itens']['bloco_'+n_]=[red(q,32/150) if False else cv2.resize(q,(32,32),interpolation=cv2.INTER_AREA) for q in blocos.faz(np.repeat(np.repeat(F[n_],2,0),2,1),np.repeat(np.repeat(cv2.copyMakeBorder(TS[n_],0,max(0,16-TS[n_].shape[0]),0,0,cv2.BORDER_REPLICATE),2,0),2,1))]
for n_ in F:
    for q in G['itens']['bloco_'+n_]: q[...,3]=(q[...,3]>110)*255; q[...,:3]=np.clip(q[...,:3]+(q[...,:3].astype(np.float32)-cv2.GaussianBlur(q[...,:3],(0,0),1.))*.5,0,255)
CH5=set(); G['chefes']={}
import chefes6
for k_,v_ in chefes6.sets().items():
    for a_,l_ in v_.items(): G['chefes'][f'{k_}_{a_}']=l_; CH5.add(f'{k_}_{a_}')
for k_,v_ in chefes5.TIROS.items(): G['itens'][k_]=v_; CH5.add(k_)
MI=chefes5.MI; G['inimigos'].update(moranguinho_anda=[MI[1],MI[4],MI[1],MI[4]],moranguinho_morto=[MI[1]],morangovoa_anda=[MI[5],MI[5]],morangovoa_morto=[MI[5]]); CH5|={'moranguinho_anda','moranguinho_morto','morangovoa_anda','morangovoa_morto'}
# objetos e portais CC0 convertidos (tools/hfitens.py)
import glob
for p_ in sorted(glob.glob('hfpng/*.png')):
    n_=os.path.basename(p_)[:-4]; f_=cv2.imread(p_,-1)
    if n_.startswith('portal_'): k_=n_.rsplit('_',1)[0]; G['itens'].setdefault(k_,[]).append(f_); CH5.add(k_)
    else: G['cenario'][n_]=[f_]; CH5.add(n_)
import inimigos6
for n_,d_ in inimigos6.tudo().items():
    for a_,v_ in d_.items(): G['inimigos'][n_+'_'+a_]=v_; CH5.add(n_+'_'+a_)
import rickanjo
R_,C_=rickanjo.tudo()
for k_,v_ in R_.items(): G['itens'][k_]=v_; CH5.add(k_)
for k_,v_ in chefes6.rainhaf().items(): G['chefes'][k_]=v_; CH5.add(k_)
# objetos grandes: marcos de cada fase, na mesma grade
for k_ in list(mundo5.P5):
    f_=mundo5.P5[k_][0]
    if f_.shape[0]>26: G['cenario']['g_'+k_]=[np.dstack([mundo5.amplia(f_[...,:3],2,40),np.repeat(np.repeat(f_[...,3],2,0),2,1)])]; CH5.add('g_'+k_)
import itens6
ALT6={}
for k_,(v_,h_) in itens6.tudo().items():
    if k_.startswith('__'): continue
    g_='cenario' if k_.endswith('_espinho') else 'itens'; G[g_][k_]=v_; CH5.add(k_); ALT6[k_]=h_/(v_[0].shape[0]*3)
import elenco6
PV6={}
def poe6(g_,d_):
    for k_,(v_,p_,q_) in d_.items(): G[g_][k_]=v_; ALT6[k_]=q_; PV6[k_]=p_
for k_ in [k for k in G['heroi'] if k.rsplit('_',1)[0] in elenco6.FO]: del G['heroi'][k_]
poe6('heroi',elenco6.heroi())
if os.path.exists('sc/ch2_ataca.png') and os.path.exists('sc/ch1_ataca.png'):
    for k_ in list(G['chefes']): del G['chefes'][k_]
    CH_=elenco6.chefes()
    def rim(f): # contorno claro: o vestido preto precisa saltar do fundo preto e vermelho
        a=(f[...,3]>110).astype(np.uint8); d=cv2.dilate(a,np.ones((5,5),np.uint8)); o=f.copy(); o[(d>0)&(a==0)]=(150,120,255,255); return o
    for k_ in CH_:
        if k_.startswith('rainha'): v_,p_,q_=CH_[k_]; CH_[k_]=([rim(f) for f in v_],p_,q_)
    poe6('chefes',CH_)
if os.path.exists('sc/i3_anim.png'):
    for n_ in elenco6.L3:
        for k_ in [k for k in G['inimigos'] if k.startswith(n_+'_') or k.startswith(n_+'G_')]: del G['inimigos'][k_]
    poe6('inimigos',elenco6.inimigos())
import golpes6
for k_,(v_,h_) in {**golpes6.tiros(),**golpes6.rostos()}.items(): G['itens'][k_]=v_; CH5.add(k_); ALT6[k_]=h_/(v_[0].shape[0]*3)
poe6('heroi',golpes6.efeitos())
meta={}; KT={}; E2=('heroi','chefes','inimigos') # guardados em 2x para caber na memoria dos celulares
for g,S in G.items():
    fr=[]
    for n,v in S.items():
        os.makedirs(f'{SP}{g}',exist_ok=True)
        for i,f in enumerate(v):
            kt=.5
            if n in PV6: f=x3(f); pv=[PV6[n][i][0]*3,PV6[n][i][1]*3]
            elif g=='heroi': f=x3(f); pv=[boneco.CX*3,boneco.CH*3]
            elif n in CH5 or n in mundo5.P5 or n in NAT or n.startswith('bloco_'): f=x3(f); pv=piv(f)
            elif n in heroi.EF: f=pix(f,1/3); pv=piv(f)
            else: f=pix(f,.5); pv=piv(f)
            KT[n]=ALT6.get(n,kt)
            if g in E2: f=np.repeat(np.repeat(f[1::3,1::3],2,0),2,1); pv=[pv[0]*2/3,pv[1]*2/3]; KT[n]*=1.5
            a=np.where(f[...,3]>8); y0,y1,x0,x1=a[0].min(),a[0].max()+1,a[1].min(),a[1].max()+1; f=f[y0:y1,x0:x1]; cv2.imwrite(f'{SP}{g}/{n}_{i+1}.png',f); fr.append((n,i,f,[round(float(pv[0]-x0),1),int(pv[1]-y0)]))
    fr.sort(key=lambda t:-t[2].shape[0]); ez=2 if g in E2 else 3; L=4080 if g in E2 else 4096; x=y=h=0; pos=[]
    VISTO={}
    for n,i,f,p in fr:
        hh,ww=f.shape[:2]; ch=(hh,ww,hash(f.tobytes()))
        if ch in VISTO: pos.append(VISTO[ch]); continue
        if x+ww+4>L: x=0;y+=h+4;h=0
        VISTO[ch]=(x+ez,y+ez); pos.append((x+ez,y+ez)); x+=(ww+ez-1)//ez*ez+2*ez; h=max(h,hh)
    at=np.zeros((y+h+6,L,4),np.uint8)
    for (n,i,f,p),(X,Y) in zip(fr,pos): hh,ww=f.shape[:2]; at[Y:Y+hh,X:X+ww]=f; meta.setdefault(n,{'folha':g,'q':{}})['q'][i]=[X,Y,ww,hh,*p]
    # estende a cor sob o transparente (evita franja ao filtrar)
    m=(at[...,3]<8).astype(np.uint8); b=cv2.blur(at[...,:3],(5,5)); at[...,:3]=np.where(m[...,None]==1,np.minimum(b,60),at[...,:3])
    cv2.imwrite(f'{A}{g}.png',at); print(g,len(fr),at.shape)
for n in meta: meta[n]['k']=round(KT[n],4)
for n in meta: meta[n]['q']=[meta[n]['q'][i] for i in sorted(meta[n]['q'])]
json.dump(meta,open(A+'sprites.json','w'),separators=(',',':'))
cor=json.load(open(A+'ceus.json'))
for n in F:
    cv2.imwrite(f'{A}solo_{n}.png',x3(F[n])); cv2.imwrite(f'{A}topo_{n}.png',x3(TS[n])); l=mundo5.longe(n); cor[n]=['%02x%02x%02x'%tuple(int(v) for v in l[2,2][::-1]),'%02x%02x%02x'%tuple(int(v) for v in l[-3,3][::-1])]
    db=lambda z:np.repeat(np.repeat(z,2,0),2,1)
    cv2.imwrite(f'{A}longe_{n}.png',mundo5.desfoca(db(l),3.0)); cv2.imwrite(f'{A}perto_{n}.png',mundo5.desfoca(db(mundo5.perto(n,F,TS)),1.5)); cv2.imwrite(f'{A}frente_{n}.png',mundo5.frente(n))
json.dump(cor,open(A+'ceus.json','w'))
# interface: mesma grade de pixels
import shutil
UI=A+'ui/'; os.makedirs('ui_hd',exist_ok=True)
for n,k in dict(arvore=.5,castelo=.5,logo=.5,ricky_punho=.5,ricky_bracos=.5).items():
    if not os.path.exists(f'ui_hd/{n}.png'): shutil.copy(UI+n+'.png',f'ui_hd/{n}.png')
    f=cv2.imread(f'ui_hd/{n}.png',-1); g=f.astype(np.float32); al=g[...,3:]/255; p=cv2.resize(np.dstack([g[...,:3]*al,g[...,3]]),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); q=np.maximum(p[...,3:],1)/255; p=np.dstack([np.minimum(255,p[...,:3]/q),endurece(p[...,3])]).astype(np.uint8); cv2.imwrite(UI+n+'.png',np.repeat(np.repeat(p,3,0),3,1))

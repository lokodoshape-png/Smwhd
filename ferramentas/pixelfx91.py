"""Efeitos da biblioteca pixelfx (Patch, MIT; ver CREDITOS_PIXELFX.txt) -> jogo/arte/efeitos.png + entradas px_* em sprites.json. Quadros em pfx/r, feitos por generate2dsprite/fx_pixelfx.py"""
import glob,json,cv2,numpy as np
R='/home/claude/rw/pfx/r/'; J='/home/claude/rw/jogo/'
# nome: (efeito, primeiro, ultimo, passo, ancora x, ancora y ou None=centro)  -- ancora em pixels do quadro original
T={'px_bate':('blunt-hit',0,15,1),'px_crit':('crit-hit',0,13,1),'px_pow':('cartoon-pow',0,21,1),'px_baque':('ground-slam',0,40,2),'px_poof':('poof',0,27,1),'px_caco':('ice-shatter',0,50,2),'px_fogo':('fire-tornado',0,999,2),'px_brasa':('dissolve-burn',26,66,2),'px_choque':('ball-lightning',0,999,2),'px_zap':('zap-hit',3,18,1),'px_tufao':('tornado',0,999,2),'px_corte':('double-slash',0,15,1),'px_terra':('dirt-explosion',0,44,2),'px_agua':('water-orb',0,999,3),'px_respingo':('splash',6,40,2),'px_pilar':('holy-pillar',0,64,2),'px_penas':('feather-burst',0,58,2),
'px_nuke':('nuke',0,150,6),'px_bum':('big-explosion',0,110,4),'px_buraco':('black-hole',0,999,4),'px_implode':('implosion',0,33,1),'px_nuvem':('storm-cloud',0,999,3),'px_raio':('lightning-strike',12,54,2),'px_geada':('frost-nova',2,60,3),'px_flocos':('snowflake-burst',0,62,3),'px_moedas':('coin-drop',0,58,2),'px_amor':('charmed',0,999,3),'px_coluna':('flame-pillar',10,80,3),'px_sol':('sunburst',0,999,4),'px_mana':('mana-burst',0,36,1),'px_tonto':('stunned',0,999,3),'px_festa':('firework-burst',4,60,3)}
CH={'px_baque','px_poof','px_caco','px_fogo','px_brasa','px_tufao','px_terra','px_respingo','px_pilar','px_nuke','px_bum','px_raio','px_geada','px_moedas','px_coluna'} # apoiados no chao
O=[]
for n,(e,a,b,p) in T.items():
    F=sorted(glob.glob(R+e+'/frames/*.png')); F=F[a:min(b+1,len(F))][::p]; I=[cv2.imread(f,-1) for f in F]
    for i in I:
        i[i[...,3]<=100]=0; i[i[...,3]>0,3]=255
        if n in('px_baque','px_terra','px_brasa'): es_=i[...,:3].max(-1)<96; i[es_,:3]=np.clip(i[es_,:3].astype(float)*1.75+34,0,255) # fumaca mais clara, para nao virar mancha preta
    if n=='px_agua':
        for i in I: i[int(i.shape[0]*.86):]=0
    m=np.max([i[...,3] for i in I],0); ys,xs=np.nonzero(m); H,W=m.shape
    if n in CH: cc=np.max([i[...,3] for i in I[:max(2,len(I)//3)]],0); ay=np.nonzero(cc)[0].max()+1; fx=json.load(open(R+e+'/fx.json')); ax=W/2
    else: ay=None; ax=W/2
    if ay is None: y1,x1=np.nonzero(I[min(2,len(I)-1)][...,3]); ay=(y1.min()+y1.max())/2 if len(y1) else H/2
    if len(xs) and n not in('px_corte','px_zap'): k=np.nonzero(np.max([i[...,3] for i in I[:max(2,len(I)//2)]],0))[1]; ax=(k.min()+k.max())/2
    q=[]
    for i in I:
        yy,xx=np.nonzero(i[...,3])
        if len(yy)<3: q.append((np.zeros((1,1,4),np.uint8),0,0)); continue
        y0,x0=yy.min(),xx.min(); q.append((i[y0:yy.max()+1,x0:xx.max()+1],ax-x0,ay-y0))
    O.append((n,q))
import sys; sys.path.insert(0,'/home/claude/rw/tools'); import caidos91 as CD
KK={}
for n_ in []: o_,k_=CD.monta(n_); KK[n_+'_caido']=k_; q=[]; \
    [q.append((I[np.nonzero(I[...,3])[0].min():np.nonzero(I[...,3])[0].max()+1,np.nonzero(I[...,3])[1].min():np.nonzero(I[...,3])[1].max()+1],ax-np.nonzero(I[...,3])[1].min(),ay-np.nonzero(I[...,3])[0].min())) for I,ax,ay in o_]; O.append((n_+'_caido',q))
import mineiro91 as MN
for n_,q_ in MN.OMBRO.items(): O.append((n_,q_)); KK[n_]=MN.K_M
import veic93 as VE
for n_,q_ in VE.quadros().items(): O.append((n_,q_)); KK[n_]=3.0 if n_!='v_foguete_f' else 1.27
import anima93 as AN
for n_ in list(O): pass
O=[z for z in O if z[0] not in('mineiro_p_golpe','ninja_p_golpe','submarino_p_tiro','katana_costas','pic_costas')]
for n_,q_ in AN.tudo().items(): O.append((n_,q_)); KK[n_]=AN.K
import mimi93 as MM
for n_,q_ in MM.quadros().items():
  if n_ in('lagrima','lenco','moedao'): O.append((n_,q_)); KK[n_]={'ret_guruzinha':1.27,'lenco':1.9}.get(n_,MM.K)
import fogo93 as FG, bordas93 as BD
for n_,q_ in FG.quadros().items(): O.append((n_,q_)); KK[n_]=2.25
for n_,q_ in BD.tudo().items(): O.append((n_,q_)); KK[n_]=1.5
# empacota por altura
P=[(n,i,c,ax,ay) for n,q in O for i,(c,ax,ay) in enumerate(q)]; P.sort(key=lambda t:-t[2].shape[0]); W=4092; x=y=1; hh=0; pos={}
for n,i,c,ax,ay in P:
    h,w=c.shape[:2]
    if x+w+2>W: x=1; y+=hh+2; hh=0
    pos[n,i]=(x,y); x+=w+2; hh=max(hh,h)
A=np.zeros((y+hh+2,W,4),np.uint8); M=json.load(open(J+'arte/sprites.json')); M={k:v for k,v in M.items() if not k.startswith('px_') and not k.endswith('_caido_') and k not in('mt_pow','mt_chama','mt_gelo','mt_raio','mt_vento','mt_corte','mt_bolha','mt_cogu')}
for n,q in O:
    L=[]
    for i,(c,ax,ay) in enumerate(q): x,y=pos[n,i]; h,w=c.shape[:2]; A[y:y+h,x:x+w]=c; L.append([int(x),int(y),int(w),int(h),float(ax),float(ay)])
    M[n]={'folha':'efeitos','k':KK.get(n,1.5),'q':L}
cv2.imwrite(J+'arte/efeitos.png',A); json.dump(M,open(J+'arte/sprites.json','w')); print(A.shape,len(O)); 
for n,q in O: print(n,len(q),end=' ')

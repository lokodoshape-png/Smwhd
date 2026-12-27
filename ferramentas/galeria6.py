"""pranchas do artbook (aba ARTE) montadas com a arte atual do jogo"""
import cv2,numpy as np,json
J='../jogo/'; m=json.load(open(J+'arte/sprites.json')); F={g:cv2.imread(J+f'arte/{g}.png',-1) for g in ('heroi','chefes','inimigos','itens')}
def q(n,i=0):
    a=m[n]['q'][min(i,len(m[n]['q'])-1)]; return F[m[n]['folha']][int(a[1]):int(a[1]+a[3]),int(a[0]):int(a[0]+a[2])]
def folha(linhas,cw,ch,cor=(92,54,40)):
    S=np.zeros((ch*len(linhas),cw*max(map(len,linhas)),3),np.float32); S[:]=cor
    for y,l in enumerate(linhas):
        if y%2: S[y*ch:(y+1)*ch]*=.86
        ref=min(1.6,(ch-12)/max(x.shape[0] for x in l))
        for x,I in enumerate(l):
            k=min(ref,(cw-8)/I.shape[1]); I=cv2.resize(I,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_NEAREST); h,w=I.shape[:2]; y0=(y+1)*ch-h-5; x0=x*cw+(cw-w)//2; a=I[...,3:]/255.; c=S[y0:y0+h,x0:x0+w]; c[:]=c*(1-a)+I[...,:3]*a
    return S.astype(np.uint8)
def salva(n,I): cv2.imwrite(J+f'arte/galeria/{n}.webp',I,[cv2.IMWRITE_WEBP_QUALITY,88]); print(n,I.shape)
C=['trollzito','moneycoach','climatico','teorico','ragegamer','guruzinha','haterzinho','botnet','rainha','rainha2','rainha3','rainhaf']
def chefe(n): return [q(n+'_anda',0)]+[q(n+'_fala',i) for i in (0,2) if n+'_fala' in m]+[q(n+'_ataca',i) for i in (0,1,2)]+[q(n+'_morto',0)]
R=[chefe(n) for n in C]; salva('a_chefes',folha([R[i]+R[i+6] for i in range(6)],190,200))
FO=['ricky','cabeludo','capa','gelo','eletrico','blindado','ninja','submarino','mineiro','gigante','mini','rickanjo']; AC=['parado','anda','corre','pula','agacha','bunda','soco','especial','dano','festa','morte']
salva('a_formas',folha([[q(f+'_'+a,9 if a=='morte' else 2 if a in('anda','corre') else 0) for a in AC] for f in FO],140,130))
E_=sorted({k[:-5] for k in m if k.endswith('_anda') and m[k]['folha']=='inimigos'} & {l.split('=')[1].split()[0] for f in __import__('glob').glob(J+'fases/*-*.txt') for l in open(f) if l.startswith('inimigo=')}); print(len(E_)); L=[q(n+'_anda',0) for n in E_]; salva('a_atlas',folha([L[i:i+12] for i in range(0,len(L),12)],150,130))
fu=lambda n:cv2.imdecode(np.fromfile(J+f'fundos/{n}.fundo',np.uint8),1)
def grade(I,c,w=560,h=315): I=[cv2.copyMakeBorder(cv2.resize(x,(w-12,h-12),interpolation=cv2.INTER_AREA),6,6,6,6,cv2.BORDER_CONSTANT,value=(70,40,30)) for x in I]; return np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)])
def r169(I): h=I.shape[0]; w=min(I.shape[1],h*16//9); return I[:,:w]
salva('a_mundos',grade([r169(fu(f'{w}_a')) for w in range(1,10)],3)); salva('a_mapa',cv2.resize(fu('mapa_1'),(1500,844),interpolation=cv2.INTER_AREA))
salva('a_primeiros',grade([fu('cine_'+n)[:360,:640] for n in ('quarto','rainha','portal','queda','chao','jantar')],3))
E_=E_
ro=sorted(k for k in m if k.startswith('ret_')); print(ro)
if ro: L=[q(n,0) for n in ro]; salva('a_rostos',folha([L[i:i+7] for i in range(0,len(L),7)],190,190))

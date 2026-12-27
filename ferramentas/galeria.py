"""Imagens da Galeria: retratos grandes dos chefes e pranchas de conceito do Rafael. Ficam de fora os trechos com logos de outras plataformas."""
import cv2,numpy as np,os,glob
D='../jogo/arte/galeria/'; os.makedirs(D,exist_ok=True); P='/home/claude/'
S=cv2.imread(P+'pack3/Ricky_World_Pacote_Unico_Chefes_Arenas_Audio/01_REFERENCIAS_VISUAIS/atlas_arenas_cenarios_tiles.png'); R=cv2.imread(P+'pack3/Ricky_World_Pacote_Unico_Chefes_Arenas_Audio/01_REFERENCIAS_VISUAIS/atlas_chefes_streamers.png')
def grava(n,i,q=88): cv2.imwrite(D+n+'.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])
def amp(i,k): g=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(g,(0,0),1.6); return cv2.addWeighted(g,1.55,b,-.55,0)
for n,(a,b) in dict(trollzito=(18,180),moneycoach=(198,356),climatico=(374,534),teorico=(554,713),ragegamer=(734,884),guruzinha=(901,1052),haterzinho=(1072,1210),botnet=(1232,1380),rainha=(1398,1590)).items(): grava('c_'+n,amp(S[60+a//2:60+b//2,8:115 if n!='rainha' else 136],4),90)
def moldura(i,w,h): 
    k=max(w/i.shape[1],h/i.shape[0]); g=amp(i,k); y=(g.shape[0]-h)//2; x=(g.shape[1]-w)//2; g=g[y:y+h,x:x+w].copy(); cv2.rectangle(g,(0,0),(w-1,h-1),(255,190,170),4); return g
def grade(L,c,w,h,f=(52,24,30)):
    n=-(-len(L)//c); o=np.full((n*(h+14)+14,c*(w+14)+14,3),f,np.uint8)
    for k,i in enumerate(L): y=14+(k//c)*(h+14); x=14+(k%c)*(w+14); o[y:y+h,x:x+w]=moldura(i,w,h)
    return o
grava('a_rainha',cv2.imread(P+'pack3/Ricky_World_Pacote_Unico_Chefes_Arenas_Audio/01_REFERENCIAS_VISUAIS/rainha_morangona_tres_fases.png'))
grava('a_formas',cv2.imread(P+'pack2/Ricky_World_Upgrades_Claude/Ricky_World_Upgrades_SpriteSheet.png')[92:950,272:1536])
grava('a_atlas',cv2.imread(P+'pack/Ricky_World_Sprite_Pack/00_REFERENCIA/sprite_atlas_completo_REFERENCIA.png'))
grava('a_mapa',cv2.imread(P+'pack7/Ricky_World_WorldMap_Kit/01_REFERENCIA_COMPLETA/Ricky_World_World_Map_Completo.png')[92:600])
grava('a_mundos',grade([cv2.imread(f)[18:88,24:162] for f in sorted(glob.glob(P+'pack7/Ricky_World_WorldMap_Kit/02_FRAMES_MUNDOS/*.png'))],3,480,250))
grava('a_primeiros',grade([R[112:228,6:236],R[122:232,1032:1240],R[372:474,520:748],R[372:470,1032:1240],R[612:738,6:280],R[614:736,520:748]],3,480,290))
grava('a_rostos',grade([amp(S[60+(18+178*k)//2-(k>4)*(k-4)*4:60+(18+178*k)//2+80-(k>4)*(k-4)*4,884:1058],2) for k in range(9)],3,480,220))
import chefes6; v=np.full((8*132+20,1500,3),(92,58,44),np.uint8); T=chefes6.tudo()
for i,n in enumerate(chefes6.CAB):
    x=20; yb=(i+1)*132
    for p,k in(('anda',0),('anda',1),('anda',2),('anda',3),('ataca',0),('ataca',1),('morto',0)):
        f=T[f'{n}_{p}'][k]; f=np.repeat(np.repeat(f,1,0),1,1); h,w=f.shape[:2]; v[yb-h:yb,x:x+w]=np.where(f[...,3:]>0,f[...,:3],v[yb-h:yb,x:x+w]); x+=130
Q=chefes6.rainhas(); Q['rf']={p[8:]:q for p,q in chefes6.rainhaf().items()}; yb=250
for n in('rainha','rainha2','rainha3','rf'):
    x=950
    for p,k in(('anda',0),('ataca',0),('morto',0)): f=Q[n][p][k]; h,w=f.shape[:2]; v[yb-h:yb,x:x+w]=np.where(f[...,3:]>0,f[...,:3],v[yb-h:yb,x:x+w]); x+=170
    yb+=250
grava('a_chefes',np.repeat(np.repeat(v,2,0),2,1)[:,:],86)
for f in sorted(os.listdir(D)): 
    if f.endswith('.webp'): print(f,cv2.imread(D+f).shape,os.path.getsize(D+f)//1024,'KB')
L=[cv2.resize(cv2.imread(D+f),(480,320),interpolation=cv2.INTER_AREA) for f in sorted(os.listdir(D)) if f.endswith('.webp')]
while len(L)%4: L.append(L[0]*0)
cv2.imwrite('/tmp/a.jpg',np.vstack([np.hstack(L[i:i+4]) for i in range(0,len(L),4)]))

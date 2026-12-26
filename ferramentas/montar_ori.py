"""Blocos de terreno nos pixels originais do pacote."""
import cv2,numpy as np
import extrair as E
ORI=cv2.imread('/home/claude/pack/Ricky_World_Sprite_Pack/00_REFERENCIA/sprite_atlas_completo_REFERENCIA.png')
def tile(n,i):
    li=E.nomes.index(n)//3; k=E.nomes.index(n)%3; a,b=(E.xs,E.xs2,E.xs3)[li][k][i]; y0,y1=E.R[8+li]; f=ORI[y0:y1,a:b]; al=cv2.resize(E.T[y0*2:y1*2,a*2:b*2,3],(b-a,y1-y0),interpolation=cv2.INTER_AREA); m=al>200; ys=np.where(m.sum(1)>m.shape[1]*.6)[0]; xs=np.where(m.sum(0)>len(ys)*.6)[0]; return np.dstack([f,(m*255).astype(np.uint8)])[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]

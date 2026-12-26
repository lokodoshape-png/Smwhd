"""Itens, projéteis e efeitos da prancha 'Pacote completo de assets'."""
import cv2,numpy as np
from p5 import pecas,P
from ricky5 import limpa
A=pecas(438,342,712,388,'it5',60); E=pecas(12,930,378,1008,'ef5',60)
I=pecas(258,428,712,776,'chf',60); N=pecas(14,342,420,390,'ini5',150)
if __name__=='__main__':
    v=np.full((560,1500,3),(200,150,90),np.uint8); x=4;y=60
    for G in (A,E,N,I):
        for i,(b,f) in enumerate(G):
            f=limpa(f); f=np.repeat(np.repeat(f,2,0),2,1); h,w=f.shape[:2]
            if h>110 or w>300: continue
            if x+w>1490: x=4;y+=70
            if y>555: break
            al=f[...,3:]//255; h=min(h,y); f=f[-h:]; al=al[-h:]; v[y-h:y,x:x+w]=np.where(al,f[...,:3],v[y-h:y,x:x+w]); cv2.putText(v,str(i),(x,y-h+8),0,.35,(0,0,0),1); x+=w+8
        x=4;y+=70
    cv2.imwrite('z1.png',v); print([[tuple(map(int,b)) for b,_ in G] for G in (A,E,N)])

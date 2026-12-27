"""Recorta os bustos nitidos da prancha 'Atlas Visual' (tamanho natural, 1 pixel = 1 pixel)."""
import cv2,numpy as np
A=cv2.imread('/home/claude/pack5/Ricky_World_Atlas_Visual.png'); CR=cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))
CX=dict(trollzito=(17,427,121,475,(48,72,86)),moneycoach=(17,482,133,521,(48,60,100)),climatico=(17,528,118,564,(48,50,92)),teorico=(17,570,103,606,(48,60,84)),ragegamer=(17,611,115,646,(48,70,84)),guruzinha=(17,653,101,687,(40,40,78)),haterzinho=(17,693,115,731,(48,60,80)),botnet=(26,737,118,776,(48,60,90)))
def busto(n):
    x0,y0,x1,y1,_=CX[n]; I=A[y0:y1,x0:x1]; h,w=I.shape[:2]; g=I.max(2).astype(int); esc=(g<72).astype(np.uint8); esc=cv2.dilate(esc,CR)
    livre=1-esc; livre=np.pad(livre,((1,0),(1,1)),constant_values=1); livre=np.pad(livre,((0,1),(0,0)),constant_values=0); n_,l,s,_=cv2.connectedComponentsWithStats(livre.astype(np.uint8),connectivity=4); fora=(l==l[0,0])[1:-1,1:-1]
    fora=cv2.dilate(fora.astype(np.uint8),CR)>0; m=(~fora).astype(np.uint8)
    # tira o halo claro que sobrou na beira
    for _ in range(3):
        b=(m>0)&~(cv2.erode(np.pad(m,1),CR)[1:-1,1:-1]>0); b[-1]=False; q=b&(I.min(2)>95); m[q]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,CR); n_,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=4); i=1+np.argmax(s[1:,4]); m=l==i; m8=(~m).astype(np.uint8); n_,l,s,_=cv2.connectedComponentsWithStats(np.pad(m8,1,constant_values=1),connectivity=4); 
    for j in range(1,n_):
        if j!=l[0,0] and s[j,4]<400: m|=(l==j)[1:-1,1:-1]
    o=np.dstack([I,(m*255).astype(np.uint8)]); return o
if __name__=='__main__':
    L=[]
    for n in CX:
        f=busto(n); v=np.full(f.shape[:2]+(3,),(90,160,90),np.uint8); v=np.where(f[...,3:]>0,f[...,:3],v); v=cv2.copyMakeBorder(v,0,50-v.shape[0],0,120-v.shape[1],cv2.BORDER_CONSTANT); L.append(cv2.resize(v,None,fx=5,fy=5,interpolation=cv2.INTER_NEAREST))
    cv2.imwrite('/tmp/a.png',np.vstack([np.hstack(L[i:i+2]) for i in range(0,8,2)]))

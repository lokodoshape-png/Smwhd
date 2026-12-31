"""tira pedaço do quadro vizinho e risquinhos soltos das folhas riky13_*. Rodar sempre depois do riky13.py (pode repetir)."""
import json,cv2,numpy as np
J='/home/claude/rw/jogo/arte/'; S=json.load(open(J+'sprites.json')); IM={}
def F(k,i):
    m=S[k]; f=J+m['folha']+'.png'; I=IM.setdefault(f,cv2.imread(f,-1)); x,y,w,h=map(int,m['q'][i][:4]); return I[y:y+h,x:x+w]
f=F('r13_gigante_cai',0)
if f.shape[:2]==(81,90): f[31:50,:5,3]=0; f[33:50,5:7,3]=0
for k in('r13_cabeludo_salto2','r13_submarino_salto2'):
    for i in range(len(S[k]['q'])):
        f=F(k,i); n,l,s,c=cv2.connectedComponentsWithStats((f[...,3]>20).astype(np.uint8),connectivity=8)
        for z in range(1,n):
            if s[z,4]<max(s[1:,4])*.06: f[...,3][l==z]=0
for p,I in IM.items(): cv2.imwrite(p,I)
f=F('r13_gigante_cai',0); h,w=f.shape[:2]; a=f[...,3:]/255.; G=(np.full((h,w,3),90)*(1-a)+f[...,:3]*a).astype(np.uint8); cv2.imwrite('/tmp/c.png',cv2.resize(G,None,fx=5,fy=5,interpolation=0))

# ORDEM DA ESCADA: uma mao de cada vez (solta, sobe a direita, segura no alto, solta, sobe a esquerda, segura)
for k,m in S.items():
    if k.startswith('r13_') and k.endswith('_escada') and len(m['q'])==8: m['q']=[m['q'][i] for i in(1,0,2,5,4,6)]
json.dump(S,open(J+'sprites.json','w'),separators=(',',':'),ensure_ascii=False)

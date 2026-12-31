"""Guias dos inimigos antigos: 2 por folha, andar + ataque em grade 8x4. Saida /mnt/user-data/outputs/gi (vai para E:)."""
import cv2,json,numpy as np,os
A='/home/claude/rw/jogo/arte/'; S=json.load(open(A+'sprites.json')); IM={}
ONDE={'inimigos':None,'n98':A+'n98.png'}
def folha(f):
    if f not in IM:
        p=next((A+f+x for x in('.png','.webp') if os.path.exists(A+f+x)),None); IM[f]=cv2.imread(p,-1)
    return IM[f]
P=[('moranguinho','panela'),('clone','vulcao'),('bode','garcom'),('moderador','camera'),('abobora','impressora'),('maoleve','lanterna'),('vigia','rochedo'),('cogumelo','tornado'),('fantasma','abelha'),('coruja','chama'),('areia','mimico'),('toupeira','olho'),('besouro','elefante'),('drone','morcristal'),('foguete','morcego'),('cacto','sapo'),('camaleao','arbusto'),('pipa','ima'),('balao','cegonha'),('ourico','foca'),('iglu','aguaviva'),('quartzo','morangovoa'),('cbtanque','cbninja'),('cbtv','cbcao'),('cbbomba','cbcaveira'),('cbrato','cbdrone'),('peixe',None)]
def q(n,i):
    m=S[n]; a=[int(z) for z in m['q'][i%len(m['q'])][:4]]; return folha(m['folha'])[a[1]:a[1]+a[3],a[0]:a[0]+a[2]]
if __name__=='__main__':
    O='/mnt/user-data/outputs/gi/'; os.makedirs(O,exist_ok=True); V=[]
    for z,(a,b) in enumerate(P):
        I=np.zeros((1024,1536,3),np.uint8); fundo=(255,0,255) if {a,b}&{'cacto','sapo','camaleao','arbusto','pipa','iglu','balao','cbtv','cbrato','cbcaveira','cbninja','cbtanque','cbcao','cbbomba','cbdrone'} else (0,255,0); I[:]=fundo
        for r,k in enumerate((a,b)):
            if not k: continue
            ks=[k+'_anda',k+'_ataca']; 
            fr=[[q(ks[0],i) for i in range(8)],[q(ks[1],i) for i in (0,0,1,1,1,2,2,0)] if ks[1] in S and len(S[ks[1]]['q'])<8 and len(S[ks[1]]['q'])>1 else [q(ks[1] if ks[1] in S else ks[0],i) for i in range(8)]]
            for l,L in enumerate(fr):
                e=min(170/max(f.shape[1] for f in L),215/max(f.shape[0] for f in L)); e=min(e,170/max(f.shape[1] for f in fr[0]),215/max(f.shape[0] for f in fr[0]))
                for c,f in enumerate(L):
                    g=cv2.resize(f,None,fx=e,fy=e,interpolation=cv2.INTER_NEAREST if e>1.5 else cv2.INTER_AREA); h,w=g.shape[:2]; x=c*192+96-w//2; y=(r*2+l)*256+240-h; al=g[...,3:]/255.; I[y:y+h,x:x+w]=I[y:y+h,x:x+w]*(1-al)+g[...,:3]*al
        cv2.imwrite(O+f'{z+1:02d}-{a}-{b}.png',I); V.append(cv2.resize(I,(512,341)))
    while len(V)%4: V.append(V[0]*0)
    cv2.imwrite('/tmp/gi.jpg',np.vstack([np.hstack(V[i:i+4]) for i in range(0,len(V),4)])); print(len(P),os.listdir(O)[:3])

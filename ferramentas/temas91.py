"""Molduras da interface, uma familia por mundo: arte/ui/t{1..9}_{botao,off,painel,caixa,barra,slot}.png. 1 pixel de arte = 2 unidades"""
import cv2,numpy as np
J='/home/claude/rw/jogo/arte/ui/'
def h(c,a=255): return np.array([int(c[4:],16),int(c[2:4],16),int(c[:2],16),a],np.uint8)
# contorno, fio claro, fio medio, fio escuro, miolo claro, miolo, miolo escuro, sombra, fundo do painel, borda do fundo
T={1:'1a100c e8b878 b57a42 6f4425 a06a3e 83522d 6b4124 532f19 241914 2f221a',2:'2a180c ffe6ae d9ab62 8a5c2c c4935a a87642 8c5e32 6d4524 2c1f14 3a2a1b',3:'0f2036 ffffff a9ddf5 4a8cc0 7cc4ea 4f9ccc 3a7cb0 29608f 12263c 1b3652',4:'10140f 8fae62 4f6b3a 2a3a22 4d5540 3a4132 2c3227 1e231b 141a14 1e261d',5:'140908 ffb04a b04a22 5a2318 4a3633 382825 2a1d1b 1d1312 1c100e 2b1815',6:'1c3050 ffffff f0d58a b48a3c 9ad0f0 6aaede 4f90c4 3a74a6 17304e 21426a',7:'0c2430 d8fff6 58d8cc 1f8a90 4fc0c0 2f979e 22767f 175860 0e2630 153641',8:'14151a f0c08a b87a48 6e452a 8a93a2 6a7280 535a67 3e4450 1c1e25 2a2d36',9:'0c0608 ff8a7a c02a34 6a1420 4a2228 341519 260e12 18080b 14080a 220d11'}
def caixote(w,hh,c,corte=2):
    I=np.zeros((hh,w,4),np.uint8)
    def r(a,x,k):
        for y in range(a,hh-a):
            for z in range(a,w-a):
                if min(z-a,w-a-1-z)+min(y-a,hh-a-1-y)>=k: I[y,z]=x
    r(0,h(c[0]),corte); r(1,h(c[2]),corte); I[1,3:w-3]=h(c[1]); I[3:hh//2,1]=h(c[1]); I[hh-2,3:w-3]=h(c[3]); I[hh//2:hh-3,w-2]=h(c[3]); r(2,h(c[0]),max(0,corte-1)); return I,r
def enfeita(I,t,c,botao):
    """detalhes de cada material; so usa o miolo repetivel (colunas 7..w-7) e os cantos"""
    H,W=I.shape[:2]; p=lambda x,y,k: I.__setitem__((y%H,x%W),h(k)) if I[y%H,x%W,3] else None; m0,m1=7,W-7; g=np.random.default_rng(t)
    if t==1 and botao: # veios e pregos
        for y,a,b in ((6,9,17),(8,20,29),(12,8,14),(13,19,31)):
            for x in range(a,b): p(x,y,c[7] if x%7 else c[6])
        for x in (4,W-5): p(x,H//2,c[1]); p(x,H//2+1,c[0])
    if t==1 and not botao:
        for (x,y) in ((2,3),(3,2),(4,2),(2,4),(3,3)): p(x,y,'6fae3a'); p(W-1-x,H-1-y,'4f8a2c')
        p(4,3,'a8dc5a'); p(W-5,H-4,'6fae3a')
    if t==2 and botao: # blocos de arenito
        for y in range(4,H-4): p(16,y,c[7]); p(17,y,c[4]); 
        for x,y in ((10,8),(11,8),(11,9),(25,12),(26,12),(26,11)): p(x,y,c[7])
        for x in (4,W-5): p(x,H//2-1,c[1]); p(x-1,H//2,c[1]); p(x+1,H//2,c[1]); p(x,H//2+1,c[1])
    if t==2 and not botao:
        for s in (0,1):
            for x in range(3): p(3+x if not s else W-4-x,3 if not s else H-4,c[1]); p(3 if not s else W-4,3+x if not s else H-4-x,c[1])
    if t==3: # neve em cima, pingentes embaixo
        for x in range(2,W-2):
            k=1+int(1.6+1.3*np.sin(x*2*np.pi/13.)); 
            for y in range(0,k+1):
                if I[min(y,H-1),x,3] or y>0: I[y,x]=h('ffffff') if y<k else h('cfeaf8')
        for x,l in ((9,3),(14,2),(20,4),(27,2),(5,2),(W-6,3)):
            if x<W-2:
                for y in range(l): I[H-3-l+1+y if botao else H-3+min(0,y-1),x]=h('e8f8ff' if y<l-1 else '8fd0ee')
        if botao:
            for x,y in ((12,11),(13,10),(14,9),(24,12),(25,11)): p(x,y,'b8e6fa')
    if t==4: # casca torta com musgo e cogumelo
        for x in range(2,W-2):
            k=int(1.2+1.2*np.sin(x*2*np.pi/13.+1)); 
            for y in range(1,1+k): I[y+0,x]=h('7fa84a' if y<k else '55782f')
        if botao:
            for y,a,b in ((8,9,15),(11,17,27),(13,8,12)):
                for x in range(a,b): p(x,y,c[7])
        for x,y in ((4,H-6),(W-5,H-7)): p(x,y,'ffb13a'); p(x-1,y,'d9721c'); p(x+1,y,'d9721c'); p(x,y+1,'e8d8b0')
    if t==5: # rachaduras de lava
        L=[(8,H-5),(9,H-6),(10,H-6),(11,H-7),(12,H-6),(13,H-5),(20,5),(21,6),(22,6),(23,7),(24,8),(25,8),(26,7),(29,H-5),(30,H-6)] if botao else [(3,3),(4,4),(3,5),(5,3),(W-4,H-4),(W-5,H-5),(W-4,H-6),(W-6,H-4)]
        for i,(x,y) in enumerate(L): p(x,y,'ffc04a' if i%3==1 else 'ff6a1c')
        for x in range(4,W-4): 
            if x%5<3: p(x,H-3,'d8481c')
    if t==6: # marmore com filete e nuvenzinha
        if botao:
            for x,y in ((10,7),(11,8),(12,8),(13,9),(24,12),(25,11),(26,11),(27,10)): p(x,y,'c8e8fa')
        for s in (0,1):
            for a,b in ((3,3),(4,3),(5,3),(3,4),(3,5)): p(a if not s else W-1-a,b if not s else H-1-b,'ffffff')
    if t==7: # facetas
        if botao:
            for x0 in (9,22):
                for k in range(5): p(x0+k,H-6-k,'a8f4ea'); p(x0+k+1,H-6-k,c[4])
        for a,b in ((3,3),(4,3),(3,4)): p(a,b,'ffffff'); p(W-1-a,b,'ff9ad0'); p(a,H-1-b,'ff9ad0'); p(W-1-a,H-1-b,'ffffff')
    if t==8: # rebites
        for a,b in ((4,4),(W-5,4),(4,H-5),(W-5,H-5)): p(a,b,'e6ebf2'); p(a+1,b,'9aa3b2'); p(a,b+1,'9aa3b2'); p(a+1,b+1,'2a2d36')
        if botao:
            for x in range(8,W-8): 
                if x%2: p(x,H//2,c[5]); p(x,H//2+1,c[6])
    if t==9: # espinhos e brasas
        for x in range(5,W-5,6):
            if I[0,x,3]: I[1,x]=h('ff8a7a')
        if botao:
            for x,y in ((10,H-6),(11,H-6),(23,6),(24,6),(25,7)): p(x,y,'8a1c28')
        for a,b in ((3,3),(W-4,3),(3,H-4),(W-4,H-4)): p(a,b,'ff4a50')
    return I
Z=lambda I:cv2.resize(I,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
def faz(t):
    c=T[t].split(); W,H=40,21
    I,r=caixote(W,H,c); r(3,h(c[5]),1); I[3,4:W-4]=h(c[4]); I[4,4:W-4]=h(c[4]); I[H-5,3:W-3]=h(c[6]); I[H-4,4:W-4]=h(c[7]); B=enfeita(I,t,c,True); cv2.imwrite(J+f't{t}_botao.png',Z(B))
    g=B.copy(); l=cv2.cvtColor(B[...,:3],cv2.COLOR_BGR2GRAY)[...,None].astype(float); g[...,:3]=np.clip(l*.45+B[...,:3]*.16+14,0,255); cv2.imwrite(J+f't{t}_off.png',Z(g))
    for n,W,cor in (('painel',36,2),('caixa',34,2),('barra',34,2)):
        I,r=caixote(W,W,c); r(3,h(c[9]),0); r(4,h(c[8]),0); cv2.imwrite(J+f't{t}_{n}.png',Z(enfeita(I,t,c,False)))
    I,r=caixote(30,30,c); r(3,h(c[9]),0); r(4,h(c[8]),0); cv2.imwrite(J+f't{t}_slot.png',Z(enfeita(I,t,c,False)))
for t in T: faz(t)
# prova: botao esticado + painel
R=[]
def nove(I,w,hh,m):
    H,W=I.shape[:2]; O=np.zeros((hh,w,4),np.uint8); xs=[x if x<m else (W-(w-x) if x>=w-m else m+(x-m)%(W-2*m)) for x in range(w)]; ys=[y if y<m else (H-(hh-y) if y>=hh-m else m+(y-m)%(H-2*m)) for y in range(hh)]; return I[np.ix_(ys,xs)]
for t in T:
    a=nove(cv2.imread(J+f't{t}_botao.png',-1),330,42,14); b=nove(cv2.imread(J+f't{t}_painel.png',-1),240,96,14); s=cv2.imread(J+f't{t}_slot.png',-1); C=np.full((110,660,3),(120,150,90),np.uint8)
    for I,x,y in ((a,6,30),(b,346,6),(s,594,20)): al=I[...,3:]/255; C[y:y+I.shape[0],x:x+I.shape[1]]=I[...,:3]*al+C[y:y+I.shape[0],x:x+I.shape[1]]*(1-al)
    R.append(C)
cv2.imwrite('/tmp/tm.png',cv2.resize(np.vstack([np.hstack(R[i:i+3]) for i in (0,3,6)]),None,fx=1,fy=1))

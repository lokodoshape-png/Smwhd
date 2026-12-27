"""Golpes, projeteis, efeitos, rostos e botoes de toque das pranchas do SpriteCook."""
import cv2,numpy as np
from itens6 import grade,alt
from elenco6 import gira,le
def tiros():
    """nome -> (quadros, altura em unidades do jogo)"""
    G=grade('sc/golpes1.png',6,3); K=grade('sc/golpes4.png',3,1); F=grade('sc/frutas.png',6,3); o={}
    def p(n,f,h,q=1): f=alt(f,round(h/1.1)); o[n]=([f] if q==1 else [f,gira(f,90),gira(f,180),gira(f,270)] if q==4 else [f,cv2.flip(f,0)],h)
    for n,i,h in (('morango',0,46),('geleia',1,46),('cristal_gelo',2,48),('olho_t',3,44),('furia_p',4,46),('orbe_h',5,44),('mic',9,46),('bola_raio',10,42),('fogo',11,34),('bola_gelo',12,34),('neve',12,26),('corte',13,40),('bolha',15,26),('tiro_verde',16,26),('tiro_roxo',17,26)): p(n,G[i],h)
    p('lamina',G[8],40,4); o['pena']=([gira(G[14],45)],22)
    p('hate',K[0],46); p('nucleo',K[1],40); p('onda',K[2],34); p('onda_g',K[2],44)
    for n,i,h in (('fruta_abacaxi',0,56),('fruta_banana',1,42),('fruta_uva',2,46),('fruta_laranja',3,42),('fruta_melancia',4,42),('fruta_kiwi',5,38),('fruta_cereja',6,42)): p(n,F[i],h,4)
    for n,i,h in (('semente',7,24),('orbe_r',8,42),('tiro_azul',9,24),('tiro_verm',10,24),('bomba',11,36),('cometa',12,40),('nota',14,34),('fumaca',17,24)): p(n,F[i],h)
    P=grade('sc/presentes.png',6,3)
    for n,i,h,q in (('morango',0,52,4),('geleia',10,40,1),('fruta_abacaxi',9,52,1),('fruta_banana',14,46,4),('fruta_uva',15,40,1),('fruta_laranja',2,46,1),('fruta_melancia',1,56,1),('fruta_kiwi',4,42,1),('fruta_cereja',3,52,1),('semente',13,24,1)): p(n,P[i],h,q)
    for n,i,h in (('presente_anel',5,44),('presente_galaxia',6,56),('presente_perfume',7,50),('presente_rosca',8,46)): p(n,P[i],h)
    R=grade('sc/roteador.png',4,2); m=max(f.shape[0] for f in R); o['liquid']=([cv2.copyMakeBorder(R[i],m-R[i].shape[0],0,(130-R[i].shape[1])//2,130-R[i].shape[1]-(130-R[i].shape[1])//2,cv2.BORDER_CONSTANT) for i in (0,3,4,5,4,6,7)],190)
    a,b=F[15],F[16]; e=lambda f,s:cv2.resize(f,(round(f.shape[1]*(2-s)),round(f.shape[0]*s)),interpolation=cv2.INTER_NEAREST); W=[f[:,::-1].copy() for f in grade('sc/offline.png',4,1)]; o['vitamina']=(W,96)
    return o
FX={'golpes2':['fx_gelo','fx_raio','fx_corte','fx_terra','fx_luz'],'golpes3':['fx_boom','fx_fruta','fx_grito','fx_agua','fx_sombra']}
def efeitos():
    """efeitos em 6 quadros: nome -> (quadros, pivos, k). Os de chao ficam em pe na base; os outros no centro"""
    o={}
    for p,L in FX.items():
        I=le(f'sc/{p}.png'); H,W=I.shape[:2]; n,l,s,c=cv2.connectedComponentsWithStats((I[...,3]>0).astype(np.uint8),connectivity=8); un=(I[...,3]>0).sum(1); B=[0]
        for r in range(1,5): m=int(H*r/5); z=un[m-22:m+22]; w=np.where(z==z.min())[0]; B.append(m-22+int(w[len(w)//2]))
        B.append(H); lin=np.array([int(np.searchsorted(B,c[j][1],'right')-1) for j in range(n)]); col=np.array([min(5,int(c[j][0]//(W/6))) for j in range(n)])
        for r,nm in enumerate(L):
            fr=[]
            for q in range(6):
                k=(lin[l]==r)&(col[l]==q)&(l>0); f=np.where(k[...,None],I,0).astype(np.uint8); cx=int((q+.5)*W/6); x0=max(0,cx-56); g=f[B[r]:B[r+1],x0:min(W,cx+56)]; fr.append((g,cx-x0))
            u=np.max([(g[...,3]>0).any(1) for g,_ in fr],0); y=np.where(u)[0]; cy=y.max()+1 if nm in('fx_gelo','fx_terra','fx_boom','fx_fruta','fx_agua') else (y.min()+y.max())/2
            o[nm]=([g for g,_ in fr],[[a,cy] for _,a in fr],1.75/3)
    G=grade('sc/golpesf.png',6,1); o['fx_fruta']=(G,[[g.shape[1]/2,g.shape[0]/2+18] for g in G],3.4/3)
    return o
RO=['trollzito','moneycoach','climatico','teorico','ragegamer','guruzinha','haterzinho','botnet','rainha','rainhaf']
def rostos():
    o={'ret_'+n:([f],100) for n,f in zip(RO,grade('sc/rostos.png',5,2))}; C=grade('sc/caras.png',3,1)
    for n,f in zip(('rainha','rainhaf','vitamina'),C): o['ret_'+n]=([f[:int(f.shape[1]*1.12)]],100)
    return o
def interface(ui):
    T=grade('sc/toque.png',6,3)
    for n,f in zip(['b_pula','b_soco','b_troca','b_baixo','b_corre','b_pausa','b_base','b_bola','i_cadeado','i_relogio','i_disquete','i_play','i_x','i_ok','i_esq','i_dir','i_lixo','i_escudo'],T):
        m=max(f.shape[:2]); q=np.zeros((m,m,4),np.uint8); y=(m-f.shape[0])//2; x=(m-f.shape[1])//2; q[y:y+f.shape[0],x:x+f.shape[1]]=f; cv2.imwrite(f'{ui}{n}.png',np.repeat(np.repeat(q,3,0),3,1))
if __name__=='__main__': interface('../jogo/arte/ui/')

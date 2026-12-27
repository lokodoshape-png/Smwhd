"""Itens, caixas, moedas e icones das pranchas do SpriteCook. tudo() -> {nome: (quadros, altura em unidades do jogo)}"""
import cv2,numpy as np
from inimigos6 import reduz
def grade(p,cols,lins):
    I=cv2.imread(p,-1); I[I[...,3]<128]=0; I[...,3]=np.where(I[...,3]>0,255,0); H,W=I.shape[:2]; n,l,s,_=cv2.connectedComponentsWithStats((I[...,3]>0).astype(np.uint8),connectivity=8); m=[np.zeros((H,W),bool) for _ in range(cols*lins)]
    for j in range(1,n):
        cx=s[j,0]+s[j,2]/2; cy=s[j,1]+s[j,3]/2; m[min(lins-1,int(cy//(H/lins)))*cols+min(cols-1,int(cx//(W/cols)))]|=l==j
    R=[]
    for k in m: f=I.copy(); f[~k]=0; y,x=np.where(f[...,3]>0); R.append(f[y.min():y.max()+1,x.min():x.max()+1])
    return R
def alt(f,h): return reduz(f,max(6,round(f.shape[1]*h/f.shape[0]))) if h<f.shape[0]*.94 else f
def sq(f,n=48):
    g=cv2.resize(f[...,:3],(n,n),interpolation=cv2.INTER_AREA).astype(np.float32); g=np.clip(g+(g-cv2.GaussianBlur(g,(0,0),1.))*.45,0,255).astype(np.uint8); a=cv2.resize(f[...,3],(n,n),interpolation=cv2.INTER_AREA); return np.dstack([g,np.where(a>120,255,0).astype(np.uint8)])
def frente(f): h,w=f.shape[:2]; return f[h-w:]  # tira a tampa em perspectiva
T=['colinas','deserto','gelo','sombra','lava','ceu','cristal','metal','final']
def tudo():
    o={}; P=grade('sc/poderes.png',6,3)
    for n,f,h in zip(['tonico','capa_item','raio_item','floco','armadura','bandana','barbatana','picareta','frasco_mini','halter','nuvem_item','escudo','chave','estrela','coracao','gema_v','gema_a','gema_l'],P,[42,44,42,44,46,30,40,44,42,36,42,54,56,46,40,34,34,34]): o[n]=([alt(f,round(h/1.1))],h)
    o['punho']=o['armadura']; o['ui_coracao']=(o['coracao'][0],32); o['ui_chave']=o['chave']; o['ui_gema']=(o['gema_l'][0],36)
    O=grade('sc/objetos.png',6,3)
    for n,f,h in zip(['bandeira','cristal_save','mola','porta','canhao','martelo'],O,[96,92,70,None,80,84]):
        if h: o[n]=([alt(f,round(h/1.5))],h)
    o['plataforma']=([alt(O[12],22)],33); o['pressao']=([alt(O[14],17)],26); o['colinas_espinho']=([alt(O[13],26)],36); o['gelo_espinho']=o['colinas_espinho']; 
    B=cv2.imread('sc/blocos_raw.png',-1); k=1344/1200; cel=lambda i:B[int(([51,262,474][i//6])*k):int(([51,262,474][i//6]+152)*k),int([37,232,427,621,816,1011][i%6]*k):int(([37,232,427,621,816,1011][i%6]+152)*k)]
    ouro=sq(frente(O[7])); usada=sq(frente(O[8])); pedra=sq(frente(O[11]))
    for i,t in enumerate(T):
        tj=sq(cel(9+i)); cor=tj[...,:3].reshape(-1,3).mean(0); pd=pedra.copy(); g=pedra[...,:3].astype(np.float32).mean(2,keepdims=True)/128; pd[...,:3]=np.clip(pedra[...,:3]*.35+g*cor*.75,0,255).astype(np.uint8); o['bloco_'+t]=([sq(cel(i)),ouro,usada,tj,pd],48)
    o['bloco_floresta']=o['bloco_colinas']; o['bloco_pedra']=([*o['bloco_metal'][0][:3],o['bloco_sombra'][0][3],pedra],48); o['caixa']=([ouro],48); o['usada']=([usada],48); o['tijolo']=([o['bloco_colinas'][0][3]],48); o['pedra_bloco']=([pedra],48)
    r=sq(frente(O[10])); o['rachada']=([r],48); q=r.copy(); q[...,:3]=np.clip(r[...,:3]*np.float32([.55,.85,1.25]),0,255); o['fragil']=([q],48)
    C=grade('sc/icones.png',6,4); W=max(f.shape[1] for f in C[:6]); mo=[]
    for f in C[:6]: a=W-f.shape[1]; mo.append(cv2.copyMakeBorder(f,0,0,a//2,a-a//2,cv2.BORDER_CONSTANT)); 
    h=max(f.shape[0] for f in mo); mo=[cv2.copyMakeBorder(f,(h-f.shape[0])//2,h-f.shape[0]-(h-f.shape[0])//2,0,0,cv2.BORDER_CONSTANT) for f in mo]; L=reduz(np.hstack(mo),36*6); w=L.shape[1]//6; o['moeda']=([L[:,i*w:(i+1)*w] for i in range(6)],36); o['ui_moeda']=([C[0]],36)
    for n,f in zip(['','ui_ajustes','','ui_som','ui_mudo','ui_controle','ui_mapa','ui_mundo','','','','ui_pausa','mapa_caverna','mapa_forte','mapa_casa','mapa_ar','mapa_castelo','mapa_bonus'],C[6:]):
        if n: o[n]=([f],48)
    for n,f in zip('fone anel balao claquete engrenagem camera presente olho mic rindo trofeu foguete live saco troll partido estrela joystick'.split(),grade('sc/live.png',6,3)): o['st_'+n]=([f],48)
    f=cv2.imread('../jogo/arte/ui/ricky_vivo.png',-1)[:312,:480].copy(); m=np.zeros(f.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([(0,0),(290,0),(300,95),(304,170),(286,205),(262,240),(215,258),(120,258),(70,215),(0,200)],np.int32)],255); f[m==0]=0; f[f[...,3]<128]=0; yy,xx=np.where(f[...,3]>0); f=f[yy.min():yy.max()+1,xx.min():xx.max()+1]; g=reduz(f,58); o['ui_ricky']=([g],48)
    r=cv2.imread('sc/ui1.png',-1); r[r[...,3]<128]=0; n,l,s,_=cv2.connectedComponentsWithStats((r[...,3]>0).astype(np.uint8),connectivity=8); md=min(range(1,n),key=lambda i:abs(s[i,2]-s[i,3])*4+abs(s[i,2]-60)+(0 if s[i,1]>200 else 999)); d=r[s[md,1]:s[md,1]+s[md,3],s[md,0]:s[md,0]+s[md,2]].copy(); c=reduz(f,40); y=(d.shape[0]-c.shape[0])//2; x=(d.shape[1]-c.shape[1])//2; a=c[...,3]>0; d[y:y+c.shape[0],x:x+c.shape[1]][a]=c[a]; o['vida']=([d],52)
    o['ui_atlas']=o['ui_mapa']; o['__play']=([C[6]],0); o['__disquete']=([C[8]],0); o['__trofeu']=([C[14]],0); o['__cadeado']=([C[15]],0); o['__coroa']=([C[16]],0); return o

"""Junta as animacoes novas (quadros dos videos) em sprites do jogo"""
import pickle,numpy as np,cv2
from filme93 import maior
S='/home/claude/rw/hf2/'; K=1.27
def carrega(v): return pickle.load(open(S+v+'.pkl','rb'))
def pe(R):
    R=maior(R); ys,xs=np.nonzero(R[...,3]); b=ys.max(); k=ys>b-4; return (xs[k].min()+xs[k].max())/2,b+1
def monta(v,ix,ref=0,extra=0,dx=0,anc=None,solto=False):
    """ix: quadros; ref: quadro que da a posicao dos pes; extra: tamanho minimo dos pedacos soltos que ficam (lagrimas, pedras)"""
    L=carrega(v); cx,cy=pe(L[ref][0]) if anc is None else anc; X=cx+L[ref][1]+dx; Y=cy+L[ref][2]; O=[]
    for i in ix:
        R,ox,oy=L[i]; R=R.copy() if solto else maior(R,extra); ys,xs=np.nonzero(R[...,3]); y0,x0=ys.min(),xs.min(); O.append((R[y0:ys.max()+1,x0:xs.max()+1].copy(),int(round(X-ox))-x0,int(round(Y-oy))-y0))
    return O
def espelha(Q): return [(I[:,::-1].copy(),I.shape[1]-ax,ay) for I,ax,ay in Q]
def base(Q):
    """prende os pes no chao: nenhum quadro fica flutuando ou enterrado"""
    return [(I,ax,I.shape[0]) for I,ax,ay in Q]
def tudo():
    O={}
    O['x_ricky_corre']=monta('rcorre',range(22,32),24); O['x_ricky_anda']=base(monta('randa',range(0,16),0))
    O['x_soco_dir']=base(monta('jab',[0,1,2,3,4],0)); O['x_soco_esq']=base([*monta('jab',[4,5,7,9],0)]); O['x_gancho']=base(monta('gancho',[8,9,10,11,12,14,16],0))
    e=monta('esc',[0,4,5,6,7,8,9,10],8); O['x_ricky_escada']=e+espelha(e)
    O['x_chora']=base(monta('chora',range(0,16),0,3)); O['x_chora']=[(I,ax,ay) for I,ax,ay in monta('chora',range(0,16),0,3)]
    O['x_cai']=monta('cai',range(0,16),0,anc=(98,70))
    O['x_mineiro_corre']=monta('corre',[13,14,15,17,18,19,20,21,22,24,25,26],19); O['x_mineiro_anda']=O['x_mineiro_corre']
    p=monta('corre',[0],0)[0]; I,ax,ay=p; H=I.shape[0]; c=H-23 # cintura
    def baixa(n):
        J=np.zeros_like(I); J[c:]=I[c:]; U=I[:c]; k=np.zeros_like(I); k[n:c+n-0]=U[:c] if n==0 else U[:len(k[n:c+n])]; m=k[...,3]>0; J[m]=k[m]; return J
    O['x_mineiro_parado']=[(baixa(n),ax,ay) for n in (0,0,1,1,1,0)]; O['x_mineiro_agacha']=[(baixa(9)[9:],ax,ay-9)]*3
    O['x_mineiro_pula']=monta('corre',[16],19); O['x_mineiro_cai']=monta('corre',[10],19)
    g=monta('golpe',[0,1,4,5,6,8,10,16],0,6); O['mineiro_p_golpe']=g
    O['ninja_p_golpe']=monta('ninja',[0,1,4,5,6,8,11],0)
    O['x_gigante_soco']=monta('gigante',[0,2,3,4,6,10,14],0,5)
    O['x_blindado_soco']=monta('pedra',[0,1,3,4,5,10,14],0)
    A=np.load(S+'s_arpao.npy'); O['submarino_p_tiro']=[(A,26-d,A.shape[0]) for d in (0,-4,-2)]
    return O
if __name__=='__main__':
    O=tudo(); L=[]
    for n,Q in O.items():
        r=[]
        for I,ax,ay in Q[:16]:
            c=np.full((112,120,3),130,np.uint8); h,w=I.shape[:2]; y=104-ay; x=50-ax; ys,xs=np.nonzero(I[...,3]); k=(ys+y>=0)&(ys+y<112)&(xs+x>=0)&(xs+x<120); c[ys[k]+y,xs[k]+x]=I[ys[k],xs[k],:3]; c[104]=(90,90,90); r.append(c)
        while len(r)<16: r.append(r[0]*0)
        cv2.putText(r[0],n,(1,9),0,.3,(0,255,255),1); L.append(np.hstack(r))
    cv2.imwrite('/tmp/an.png',np.vstack(L)); print({k:len(v) for k,v in O.items()})

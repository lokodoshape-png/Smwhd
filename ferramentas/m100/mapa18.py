"""Riky do mapa: lado = os desenhos novos da fase; frente e costas = Labs (folhas s18_m1/m2)"""
import sys; sys.path.insert(0,'/home/claude/m100'); from arte18 import *
F1=['ricky','cabeludo','capa','eletrico','gelo','blindado']; F2=['ninja','submarino','mineiro','nuvem','gigante']
R=json.load(open(J+'mapa/rk.json')); C={}
def jogo(n,i):
    z=M[n]; C.setdefault(z['folha'],Image.open(J+z['folha']+'.png').convert('RGBA')); q=z['q'][i]; return C[z['folha']].crop((q[0],q[1],q[0]+q[2],q[1]+q[3])),q[4],q[5]
c1=celas(chave('s18_m1.jpeg'),6,4); c2=celas(chave('s18_m2.jpeg',True),5,4)
def pe(o): a=np.array(o)[...,3]>0; l,r=np.where(a[int(a.shape[0]*.3):int(a.shape[0]*.72)].any(0))[0][[0,-1]]; return (l+r+1)/2
def monta(f,c,col,alvo,k):
    Q={}; ref=c[(0,col)][0].height
    for r,n in [(0,'frente'),(2,'costas')]:
        s=alvo/c[(r,col)][0].height
        a,b=reduz(c[(r,col)][0],s); a=a.crop(b); p,b=reduz(c[(r+1,col)][0],s); p=p.crop(b)
        # passada do outro lado: pernas espelhadas, rosto e tronco como estao
        h=p.height; corte=int(h*.66); e=p.transpose(Image.FLIP_LEFT_RIGHT); cx=pe(p); ce=pe(e); w=p.width; t=Image.new('RGBA',(w+12,h)); dx=round(cx-ce); t.paste(e.crop((0,corte,w,h)),(6+dx,corte)); u=p.crop((0,0,w,corte+1)); t.paste(u,(6,0),u); 
        q=Image.new('RGBA',(w+12,h)); q.paste(p,(6,0)); 
        A=(a,pe(a),a.height); S1=(q,cx+6,h); S2=(t,cx+6,h); L=lambda z,y:(z[0],z[1],z[2]+y)
        Q[n+'_parado']=[A]*4; w8=[L(A,0),L(S1,0),L(S1,2),L(S1,1),L(A,0),L(S2,0),L(S2,2),L(S2,1)]; Q[n+'_anda']=w8; Q[n+'_corre']=[L(A,1),L(S1,1),L(S1,4),L(S1,2),L(A,1),L(S2,1),L(S2,4),L(S2,2)]
        for v in('parado','anda','corre'): Q[f'{n}d_{v}']=Q[f'{n}_{v}']
    for an,n in [('parado',6),('anda',8),('corre',8)]:
        z='r13_%s_%s'%(f,an); m=len(M[z]['q']); Q['lado_'+an]=[jogo(z,i*m//n) for i in range(n)]
    return {n:[(a,x,y,k) for a,x,y in v] for n,v in Q.items()}
def grava(f,Q):
    U={}; 
    for n,v in Q.items():
        for a,x,y,k in v: U[a.tobytes()+bytes([a.width%256])]=a
    L=sorted(U.items(),key=lambda t:-t[1].height); W=1024; x=y=1; hl=0; pos={}
    for key,a in L:
        if x+a.width+1>W: x=1; y+=hl+1; hl=0
        pos[key]=(x,y); x+=a.width+1; hl=max(hl,a.height)
    A=Image.new('RGBA',(W,y+hl+1))
    for key,a in L: A.paste(a,pos[key])
    A.save(J+f'mapa/rk_{f}.png',optimize=True); R[f]={n:{'k':v[0][3],'q':[[*pos[a.tobytes()+bytes([a.width%256])],a.width,a.height,round(float(x),1),round(float(y),1)] for a,x,y,_ in v]} for n,v in Q.items()}
if __name__=='__main__':
    K=.82
    for c,L in ((c1,F1),(c2,F2)):
        for i,f in enumerate(L):
            alvo={'gigante':92,'eletrico':80,'gelo':80}.get(f,77); Q=monta(f,c,i,alvo,K); grava(f,Q)
            if f=='ricky': grava('mini',{n:[(a,x,y,.60) for a,x,y,_ in v] for n,v in Q.items()})
    json.dump(R,open(J+'mapa/rk.json','w'),separators=(',',':'))
    W=Image.new('RGBA',(1500,1100),(110,150,110,255))
    for r,f in enumerate(F1+F2):
        A=Image.open(J+f'mapa/rk_{f}.png'); x=10
        for n in ['frente_parado','frente_anda','costas_anda','lado_anda']:
            for q in R[f][n]['q'][:1 if 'parado' in n else 8:1]: W.alpha_composite(A.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])),(int(x+28-q[4]),int(r*98+92-q[5]))); x+=58
    W.convert('RGB').save('/tmp/rk18.png')

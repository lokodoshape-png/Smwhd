"""pranchas -> folhas do jogo: uma folha por chefe, mesma altura de sempre, pé na mesma linha, quadril no assento do trono"""
import sys,json,pickle,importlib; sys.path.insert(0,'/home/claude/rw/boneco'); from articula import *
J='/home/claude/rw/jogo/arte/'; K=1.24; O,AJ,OX,OY=pickle.load(open('/home/claude/rw/tronos/sentados.pkl','rb'))
H=dict(trollzito=(133,212),teorico=(142,222),guruzinha=(133,256),rainha=(149,245),tt1=(145,225),moneycoach=(144,236),climatico=(134,210),haterzinho=(129,210),botnet=(117,192),ragegamer=(143,207))
HS=dict(trollzito=(0,52),teorico=(0,53),guruzinha=(4,64),rainha=(4,62),tt1=(0,58),moneycoach=(0,34),climatico=(4,40),haterzinho=(-4,64),botnet=(0,26),ragegamer=(0,56)) # quadril sentado: desvio em x e altura do chão
CIC=dict(trollzito=(34,.58,46,.42),teorico=(31,.58,44,.42),guruzinha=(22,.58,34,.42),rainha=(20,.58,32,.42),tt1=(34,.58,50,.42),moneycoach=(17,.56,28,.42),climatico=(40,.58,60,.42),haterzinho=(40,.58,60,.42),botnet=(24,.56,36,.44),ragegamer=(46,.58,62,.42))
SB=json.load(open('/home/claude/rw/tronos/sobe.json')) # altura do estrado
def lava(q): c=q[...,:3].astype(int); m=(q[...,3]>0)&(c[...,0]>150)&(c[...,0]-c[...,2]>90)&(c[...,1]<175); o=q.copy(); o[...,3]=np.where(m,255,0); return o
def faz(n,so_olhar=False):
    md=importlib.import_module('b_'+n); B=md.B; anc={}; 
    if n=='ragegamer':
        q0=B.quadro
        def qq(**k): P=dict(B.R0); P.update(k); M=q0(**k); hx,hy=B.GX+P['x'],B.GY-P['hh']; c,q=math.cos(P['inc']),math.sin(P['inc']); anc[id(M)]=(hx+c*7+q*82,hy+q*7-c*82,P['inc']); return M
        B.quadro=qq
    A=md.acoes(); h,alt=H[n]; e=h/alt; it=[]; kw=dict(clareia=True) if n=='ragegamer' else {}; X,Y=B.GX*e,B.GY*e; viv={}
    esp=A.pop('especial'); A['especial']=esp[:6]; A['esp_l']=esp[6:]
    if n=='tt1': A['golpe2']=[esp[i] for i in (0,1,3,4,5,6,8,10)]
    for a,F in A.items():
        nm='tiktreta_senta' if (n,a)==('tt1','senta') else n+'_'+a
        for i,m in enumerate(F):
            im=reduz(m,e,**kw); ax,ay=X,Y
            if a=='senta': nt='tiktreta' if n=='tt1' else n; _,_,_,hp,pe=O[nt]; dx,hh=HS[n]; ax=X+dx*e+(hp[0]-pe[0]); ay=Y-hh*e-(hp[1]-pe[1])+SB.get(nt,0)
            def poe(nn,g):
                g=Image.fromarray(g); b=g.getbbox() or (0,0,1,1); it.append((nn,i,g.crop(b),ax-b[0],ay-b[1]))
            poe(nm,im)
            if n=='ragegamer': poe(nm+'_l',lava(im)); u=anc[id(m)]; viv.setdefault(nm,[]).append([round(u[0]*e-ax,1),round(u[1]*e-ay,1),round(u[2],3)])
    return it,viv,e
def grava(n,it,viv,e):
    d=json.load(open(J+'sprites.json')); M=d.get('meta',d); L=1024; x=y=1; hl=0; F=Image.new('RGBA',(L,4096)); f='mestres/'+n+'_b'
    for nn in {t[0] for t in it}: M[nn]={'folha':f,'k':K,'q':[None]*sum(1 for t in it if t[0]==nn)}
        if nn.endswith('_senta') or nn.endswith('_senta_l'): M[nn]['estrado']=1
    vis={}
    for nn,i,im,ax,ay in sorted(it,key=lambda t:-t[2].height):
        ch=(im.size,im.tobytes())
        if ch in vis: px,py=vis[ch]
        else:
            if x+im.width+1>L: x=1; y+=hl+1; hl=0
            F.paste(im,(x,y)); px,py=x,y; vis[ch]=(x,y); x+=im.width+1; hl=max(hl,im.height)
        M[nn]['q'][i]=[px,py,im.width,im.height,round(ax,1),round(ay,1)]
    F=F.crop((0,0,L,y+hl+1)); F.save(J+f+'.png',optimize=True); S1,d1,S2,d2=CIC[n]
    M[n+'_anda']['ciclo']=round(2*S1/d1*e*K,1); M[n+'_corre']['ciclo']=round(2*S2/d2*e*K,1)
    for nn,ps in viv.items(): M[nn]['vivo']=[{'n':'ragegamer_fogo','atras':1,'fps':11,'vento':.0011,'ps':ps},{'n':nn+'_l','pulso':1}]
    json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':')); import os; print(n,F.size,os.path.getsize(J+f+'.png')//1024,'KB',flush=True)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    ns=sys.argv[1:] or list(H)
    with ProcessPoolExecutor(4) as ex:
        for n,r in zip(ns,ex.map(faz,ns)): grava(n,*r)

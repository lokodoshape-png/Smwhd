"""recorta as folhas 18 do Labs e poe no jogo"""
import json,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
S='/home/claude/rw/tools/hf13/'; J='/home/claude/rw/jogo/arte/'
d=json.load(open(J+'sprites.json')); M=d.get('meta',d)
def chave(n,verde=False):
    a=np.array(Image.open(S+n).convert('RGB')).astype(int); R,G,B=a[...,0],a[...,1],a[...,2]
    f=(G-np.maximum(R,B)>70) if verde else (np.minimum(R,B)-G>95)&(abs(R-B)<90)
    # franja: cor do fundo misturada na beirada
    be=nd.binary_dilation(f,iterations=3)&~f; fr=be&((G-np.maximum(R,B)>18) if verde else (np.minimum(R,B)-G>40)&(abs(R-B)<80)); f|=fr
    o=np.dstack([a,np.where(f,0,255)]).astype(np.uint8); return Image.fromarray(o)
def celas(im,c,l,mn=60,junta=9):
    """agrupa as pecas pela cela em que esta o centro delas"""
    A=np.array(im)[...,3]>0; L,n=nd.label(nd.binary_dilation(A,iterations=junta)); L=L*A; W,H=im.size; o={}
    for k,s in enumerate(nd.find_objects(L),1):
        if s is None: continue
        t=(L[s]==k); 
        if t.sum()<mn: continue
        cy,cx=nd.center_of_mass(t); q=(int((s[0].start+cy)/(H/l)),int((s[1].start+cx)/(W/c))); o.setdefault(q,[]).append((k,s))
    R={}
    for q,v in o.items():
        y0=min(s[0].start for _,s in v); y1=max(s[0].stop for _,s in v); x0=min(s[1].start for _,s in v); x1=max(s[1].stop for _,s in v)
        a=np.array(im)[y0:y1,x0:x1].copy(); a[~np.isin(L[y0:y1,x0:x1],[k for k,_ in v])]=0; R[q]=(Image.fromarray(a),x0,y0)
    return R
def reduz(im,s,nit=1):
    a=np.array(im).astype(float); al=a[...,3:]/255; p=Image.fromarray(np.uint8(np.clip(a[...,:3]*al,0,255))); w,h=max(1,round(im.width*s)),max(1,round(im.height*s))
    q=np.array(p.resize((w,h),Image.BOX)).astype(float); m=np.array(Image.fromarray(a[...,3].astype(np.uint8)).resize((w,h),Image.BOX)).astype(float)/255
    c=np.where(m[...,None]>.02,q/np.maximum(m[...,None],.02),0); o=Image.fromarray(np.dstack([np.clip(c,0,255),np.where(m>.45,255,0)]).astype(np.uint8))
    if nit: r=o.convert('RGB').filter(ImageFilter.UnsharpMask(.8,55,2)); r.putalpha(o.split()[3]); o=r
    b=o.getbbox(); return o,b
P=[]  # (nome,indice,imagem,ax,ay,k)
def add(n,i,im,ax,ay,k=1.1): P.append((n,i,im,ax,ay,k))
if __name__=='__main__':
    F=['ricky','cabeludo','capa','eletrico','gelo','blindado','ninja','submarino','mineiro','nuvem','gigante','mini']
    c=celas(chave('s18_olha.jpeg'),4,3)
    for z,f in enumerate(F):
        im,x0,y0=c[(z//4,z%4)]; h0=M[f'r13_{f}_parado']['q'][0][3]; o,b=reduz(im,(h0+1)/im.height); o=o.crop(b); a=np.array(o)[...,3]>0; pes=np.where(a[-6:].any(0))[0]; ax=(pes.min()+pes.max()+1)/2
        add(f'r13_{f}_olha',0,o,ax,o.height,M[f'r13_{f}_parado']['k'])
    c=celas(chave('s18_morte.jpeg'),6,3); s=76/413
    N={(0,0):'queima',(0,1):'queima',(0,2):'gela',(0,3):'gela',(0,4):'choca',(0,5):'choca',(1,0):'amassa',(1,1):'amassa',(1,2):'fura',(1,3):'fura',(1,4):'afoga',(1,5):'veneno',(2,0):'areia',(2,1):'tonto',(2,2):'senta',(2,3):'senta',(2,4):'triste',(2,5):'triste'}; ct={}
    for q in sorted(N):
        im,_,_=c[q]; o,b=reduz(im,s); o=o.crop(b); i=ct.get(N[q],0); ct[N[q]]=i+1; a=np.array(o)[...,3]>0; pes=np.where(a[-5:].any(0))[0]; add('m18_'+N[q],i,o,(pes.min()+pes.max()+1)/2 if N[q] not in('choca','gela') else o.width/2,o.height)
    c=celas(chave('s18_ninja.jpeg',True),4,3); s=74/400
    for i in range(8):
        im,_,_=c[(i//4,i%4)]; o,b=reduz(im,s); o=o.crop(b); a=np.array(o)[...,3]>0; h=a.shape[0]; pes=np.where(a[int(h*.93):].any(0))[0]; add('k18_golpe',i,o,(pes.min()+pes.max()+1)/2,h)
    for i,n in enumerate(['gruda','gruda','baixo','salto']):
        im,_,_=c[(2,i)]
        if n=='gruda': # tira o risco da parede
            a=np.array(im); w=a.shape[1]; col=(a[...,3]>0).sum(0); x=w-1
            while x>w-70: 
                if col[x]>a.shape[0]*.72: a[:,x:,3]=0
                x-=1
            im=Image.fromarray(a); im=im.crop(im.getbbox())
        o,b=reduz(im,s); o=o.crop(b); add('k18_'+n,i if i<2 else 0,o,o.width if n=='gruda' else o.width/2,o.height)
    c=celas(chave('s18_obj.jpeg'),5,4)
    for z in range(10):
        im,_,_=c[(z//5,z%5)]; im=im.resize((im.width,round(im.height*.74)),Image.LANCZOS); o,b=reduz(im,88/im.width); o=o.crop(b); add(f'esp18_{z+1}',0,o,o.width/2,o.height)
    for i in range(4): im,_,_=c[(2,i)]; o,b=reduz(im,.20); o=o.crop(b); add('sincelo',i,o,o.width/2,o.height if i==3 else 0)
    im,_,_=c[(2,4)]; o,b=reduz(im,.20); o=o.crop(b); add('sincelo_bicho',0,o,o.width/2,o.height)
    for i,n in enumerate(['lampada','lampada','tapete','xicara','florespinho']): im,_,_=c[(3,i)]; o,b=reduz(im,.24 if i<2 else .23); o=o.crop(b); add(n,i if i<2 else 0,o,o.width/2,o.height)
    c=celas(chave('s18_can.jpeg'),5,4)
    for z in range(10):
        r=0 if z<5 else 2
        a_,x0,y0=c[(r,z%5)]; b_,x1,y1=c[(r+1,z%5)]; s=66/a_.height if z not in(5,6,7,8,9) else 62/max(a_.height,300)
        W0=2336/5
        for i,(im,x,y) in enumerate([(a_,x0,y0),(b_,x1,y1)]):
            o,b=reduz(im,s); a=np.array(o)[...,3]>0; ax=(W0*(z%5+.5)-x)*s; add(f'can18_{z+1}',i,o,ax,o.height)
    # atlas
    L=sorted(range(len(P)),key=lambda i:-P[i][2].height); W=1024; x=y=2; hl=0; pos={}
    for i in L:
        im=P[i][2]
        if x+im.width+2>W: x=2; y+=hl+2; hl=0
        pos[i]=(x,y); x+=im.width+2; hl=max(hl,im.height)
    A=Image.new('RGBA',(W,y+hl+2))
    for k in [k for k in M if M[k].get('folha')=='arte18']: del M[k]
    for i,(n,j,im,ax,ay,k) in enumerate(P):
        A.paste(im,pos[i]); e=M.setdefault(n,{'folha':'arte18','k':k,'q':[]}); 
        while len(e['q'])<=j: e['q'].append(None)
        e['q'][j]=[*pos[i],im.width,im.height,round(float(ax),1),round(float(ay),1)]
    A.save(J+'arte18.png',optimize=True); json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':')); print(A.size,{n:len(M[n]['q']) for n in M if M[n].get('folha')=='arte18'})
    B=Image.new('RGBA',A.size,(96,130,110,255)); B.alpha_composite(A); B.resize((A.width*2,A.height*2),0).convert('RGB').save('/tmp/a18.png')

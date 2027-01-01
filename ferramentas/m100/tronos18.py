import sys; sys.path.insert(0,'/home/claude/m100'); from arte18 import *
D='/home/claude/rw/tronos/'
def ch(f):
    a=np.array(Image.open(D+f).convert('RGB')).astype(int); R,G,B=a[...,0],a[...,1],a[...,2]; bg=a[5,5]; d=np.abs(a-bg).sum(2); hue=(B-R>95)&(B-G>70)&(B>150)&(G<130)&(G>45)&(R<75)
    f_=(d<60)|hue; L,n=nd.label(f_); s=nd.sum(f_,L,range(1,n+1)); keep=np.isin(L,[i+1 for i,v in enumerate(s) if v>900 or False]); brd=np.unique(np.r_[L[0],L[-1],L[:,0],L[:,-1]]); keep=np.isin(L,brd[brd>0])
    # vãos internos lisos da cor do fundo
    for i,v in enumerate(s,1):
        if v>120 and d[L==i].mean()<26: keep|=L==i
    o=np.dstack([a,np.where(keep,0,255)]).astype(np.uint8); return Image.fromarray(o)
A=celas(ch('a.webp'),5,2,mn=400,junta=7); B=celas(ch('b.webp'),3,1,mn=400,junta=7); print(len(A),len(B))
T={'trollzito':A[(0,0)],'moneycoach':A[(0,1)],'climatico':A[(0,2)],'teorico':A[(0,3)],'ragegamer':B[(0,0)],'guruzinha':A[(1,0)],'haterzinho':B[(0,1)],'botnet':B[(0,2)],'rainha':A[(1,2)],'tiktreta':A[(1,3)]}
L=[]
for n,(im,_,_) in T.items():
    a=np.array(im); k=a[...,3]>0; l,c=nd.label(k); s=nd.sum(k,l,range(1,c+1)); a[~np.isin(l,[i+1 for i,v in enumerate(s) if v>250])]=0; im=Image.fromarray(a); im=im.crop(im.getbbox())
    h=176; w=round(im.width*h/im.height); o,b=reduz(im,h/im.height)
    a=np.array(o).astype(int); al_=a[...,3]>0; bo=al_&~nd.binary_erosion(al_,iterations=2); az=bo&(a[...,2]-a[...,0]>55)&(a[...,2]-a[...,1]>35)&(a[...,2]>90)
    if n in('climatico','tiktreta'): az&=(a[...,0]<70)&(a[...,2]>150)
    if n=='botnet': az|=al_&(a[...,2]-a[...,0]>90)&(a[...,2]>140)
    a[az,:3]=(20,16,26)
    if n=='botnet':
        q=az&~bo; a[q,3]=0
    o=Image.fromarray(a.astype(np.uint8)); L.append((n,o.crop(b)))
if __name__=='__main__':
    x=y=1; hl=0; F=Image.new('RGBA',(1024,512))
    for n,o in L:
        if x+o.width+1>1024: x=1; y+=hl+1; hl=0
        F.paste(o,(x,y)); M['trono_'+n]={'folha':'tronos','k':1.24,'q':[[x,y,o.width,o.height,o.width/2,o.height]]}; x+=o.width+1; hl=max(hl,o.height)
    F=F.crop((0,0,1024,y+hl+1)); F.save(J+'tronos.png'); json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':'))
    V=Image.new('RGBA',F.size,(70,90,110,255)); V.alpha_composite(F); V.convert('RGB').save('/tmp/tr.png'); print(F.size)

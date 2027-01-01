import sys; sys.path.insert(0,'/home/claude/m100'); from arte18 import *
from PIL import ImageDraw
c=celas(chave('s18_ico.jpeg',True),6,5)
N=[['ui_coracao,coracao','ui_moeda','estrela','ui_controle','ui_mapa,ui_atlas','ui_mundo'],['ui_ajustes','ui_pausa','ui_som','ui_mudo','armadura','picareta'],['capa_item','floco','raio_item','nuvem_item','tonico','frasco_mini'],['barbatana','halter','bandana','gema_a','gema_v','gema_l,ui_gema'],['','st_trofeu','st_partido','st_live','st_claquete','']]
L=[]
for r in range(5):
    for k in range(6):
        if not N[r][k]: continue
        im=c[(r,k)][0]; s=52/max(im.size); o,b=reduz(im,s); o=o.crop(b)
        if N[r][k]=='bandana': # placa lisa, sem simbolo
            a=np.array(o); h,w=a.shape[:2]; y0,y1,x0,x1=int(h*.50),int(h*.83),int(w*.40),int(w*.66); cor=np.median(a[y0:y1,x0:x1].reshape(-1,4),0); z=a[y0:y1,x0:x1]; esc=z[...,:3].sum(2)<cor[:3].sum()-60; z[esc]=cor
        m=max(o.size); q=Image.new('RGBA',(m,m)); q.paste(o,((m-o.width)//2,(m-o.height)//2)); L.append((N[r][k].split(','),q))
h=celas(chave('s18_m1.jpeg'),6,4)[(0,0)][0]; h=h.crop((0,0,h.width,int(h.height*.505))); s=44/h.width; o,b=reduz(h,s*1.15); o=o.crop(b); a=np.array(o); H,Wd=a.shape[:2]
# tira ombro e braço: fica so a cabeça
lin=[(a[y,:,3]>0).sum() for y in range(H)]; corte=min(range(int(H*.72),H),key=lambda y:lin[y]); a=a[:corte+1]; o=Image.fromarray(a); o=o.crop(o.getbbox()); m=max(o.size); q=Image.new('RGBA',(m,m)); q.paste(o,((m-o.width)//2,m-o.height)); L.append((['ui_ricky'],q)); print('cabeca',o.size)
A=Image.new('RGBA',(512,((len(L)+8)//9)*54+2)); 
for i,(ns,im) in enumerate(L):
    x,y=i%9*54+2,i//9*54+2; A.paste(im,(x,y))
    for n in ns:
        if n not in M: print('sem',n); continue
        if len(M[n]['q'])>1: print('varios quadros',n,len(M[n]['q'])); continue
        alt=M[n]['q'][0][3]*M[n]['k']; M[n]={'folha':'ico18','k':alt/im.height,'q':[[x,y,im.width,im.height,im.width/2,im.height]]}
A.save(J+'ico18.png'); json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':'))
W=Image.new('RGBA',A.size,(70,80,110,255)); W.alpha_composite(A); W.resize((A.width*2,A.height*2),0).convert('RGB').save('/tmp/ico18.png')

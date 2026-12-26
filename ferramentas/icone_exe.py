"""Troca o ícone do modelo do Windows no lugar, sem remontar o executável."""
import lief,cv2,sys,struct
s,d=sys.argv[1:3]; raw=bytearray(open(s,'rb').read()); b=lief.PE.parse(s); im=cv2.imread('../jogo/arte/icone.png',-1)
def anda(n,t=None,p=0):
    if n.is_data: yield t,n
    else:
        for c in n.childs: yield from anda(c,c.id if p==0 else t,p+1)
grupo=[bytes(n.content) for t,n in anda(b.resources) if t==14][0]; tam={struct.unpack_from('<H',grupo,6+14*i+12)[0]:(grupo[6+14*i] or 256) for i in range(struct.unpack_from('<H',grupo,4)[0])}
k=0
for t in b.resources.childs:
    if t.id!=3: continue
    for i in t.childs:
        for l in i.childs:
            c=bytes(l.content); w=tam[i.id]; a=cv2.resize(im,(w,w),interpolation=cv2.INTER_AREA); png=c[:4]==b'\x89PNG'
            if png:
                for q in (a,cv2.convertScaleAbs(a)//8*8,a//32*32):
                    n=cv2.imencode('.png',q,[cv2.IMWRITE_PNG_COMPRESSION,9])[1].tobytes()
                    if len(n)<=len(c): break
                assert len(n)<=len(c),(w,len(n),len(c)); n+=b'\0'*(len(c)-len(n))
            else:
                n=bytearray(c); h=struct.unpack_from('<I',c,0)[0]; bpp=struct.unpack_from('<H',c,14)[0]; assert bpp==32; px=a[::-1].tobytes(); n[h:h+len(px)]=px; m=((w+31)//32)*4*w; n[h+len(px):h+len(px)+m]=b'\0'*m; n=bytes(n[:len(c)])
            o=raw.find(c); assert o>0; raw[o:o+len(c)]=n; k+=1; print(w,'png' if png else 'bmp',len(c))
open(d,'wb').write(raw); print('icones',k)

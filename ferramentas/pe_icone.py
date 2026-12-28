"""poe icone e dados de versao no modelo Windows do Godot (sem depender de rcedit). uso: entrada.exe icone.ico saida.exe versao"""
import sys,struct,pefile
ent,ico,sai,ver=sys.argv[1:5]
pe=pefile.PE(ent,fast_load=True); pe.parse_data_directories([2]); dados=bytearray(open(ent,'rb').read())
R={}
for t in pe.DIRECTORY_ENTRY_RESOURCE.entries:
    for n in t.directory.entries:
        for l in n.directory.entries:
            d=l.data.struct; R[(t.id,n.id,l.id)]=pe.get_data(d.OffsetToData,d.Size)
R={k:v for k,v in R.items() if k[0] not in (3,14,16)}; assert all(isinstance(x,int) for k in R for x in k)
I=open(ico,'rb').read(); n=struct.unpack_from('<H',I,4)[0]; g=struct.pack('<HHH',0,1,n)
for i in range(n):
    w,h,c,r,p,b,tam,off=struct.unpack_from('<BBBBHHII',I,6+16*i); R[(3,i+1,1033)]=I[off:off+tam]; g+=struct.pack('<BBBBHHIH',w,h,c,r,p or 1,b or 32,tam,i+1)
R[(14,1,1033)]=g
al=lambda b,k=4:b+b'\0'*(-len(b)%k)
def no(ch,val=b'',txt=False,filhos=()):
    cab=ch.encode('utf-16le')+b'\0\0'; corpo=al(b'\0'*6+cab)+val
    for f in filhos: corpo=al(corpo)+f
    return struct.pack('<HHH',len(corpo),len(val)//2 if txt else len(val),1 if txt else 0)+corpo[6:]
v=[int(x) for x in ver.split('.')]+[0]*4; ms,ls=v[0]<<16|v[1],v[2]<<16|v[3]
fixo=struct.pack('<13I',0xFEEF04BD,0x10000,ms,ls,ms,ls,0x3F,0,0x40004,1,0,0,0)
S=dict(CompanyName='Rafiux',FileDescription='Ricky World',FileVersion=ver,ProductName='Ricky World',ProductVersion=ver,InternalName='RickyWorld',OriginalFilename='RickyWorld.exe',LegalCopyright='(c) 2026 Rafiux. Feito com Godot Engine (MIT).')
R[(16,1,1033)]=no('VS_VERSION_INFO',fixo,False,[no('StringFileInfo',b'',True,[no('040904b0',b'',True,[no(k,(x+'\0').encode('utf-16le'),True) for k,x in S.items()])]),no('VarFileInfo',b'',True,[no('Translation',struct.pack('<HH',0x409,1200))])])
# arvore: tipo > nome > idioma > dado
arv={}
for (a,b,c),x in R.items(): arv.setdefault(a,{}).setdefault(b,{})[c]=x
dirs=1+len(arv)+sum(map(len,arv.values())); ents=len(arv)+sum(map(len,arv.values()))+len(R); base_d=dirs*16+ents*8; base_b=base_d+16*len(R)
SA=pe.OPTIONAL_HEADER.SectionAlignment; FA=pe.OPTIONAL_HEADER.FileAlignment; u=max(pe.sections,key=lambda s:s.VirtualAddress); rva=-(-(u.VirtualAddress+max(u.Misc_VirtualSize,u.SizeOfRawData))//SA)*SA
T=bytearray(base_d); D=b''; B=b''; livre=[0]
def dir_(m,f):
    p=livre[0]; livre[0]+=16+8*len(m); struct.pack_into('<IIHHHH',T,p,0,0,0,0,0,len(m))
    for i,k in enumerate(sorted(m)): struct.pack_into('<II',T,p+16+8*i,k,f(m[k]))
    return p
def folha(x):
    global D,B
    o=base_d+len(D); D+=struct.pack('<IIII',rva+base_b+len(B),len(x),0,0); B=al(B+x,8); return o
def raiz():
    # reserva em ordem: cada diretorio aloca antes de descer
    return dir_(arv,lambda n:0x80000000|dir_(n,lambda l:0x80000000|dir_(l,folha)))
raiz(); assert livre[0]==base_d
blob=bytes(T)+D+B; cru=al(blob,FA)
cab=pe.sections[-1].get_file_offset()+40; assert cab+40<=pe.OPTIONAL_HEADER.SizeOfHeaders and not any(dados[cab:cab+40])
fim=max(s.PointerToRawData+s.SizeOfRawData for s in pe.sections); print('sobra apos secoes',len(dados)-fim)
dados+=b'\0'*(-len(dados)%FA); pos=len(dados); dados+=cru
struct.pack_into('<8sIIIIIIHHI',dados,cab,b'.rsrc2',len(blob),rva,len(cru),pos,0,0,0,0,0x40000040)
struct.pack_into('<H',dados,pe.FILE_HEADER.get_file_offset()+2,pe.FILE_HEADER.NumberOfSections+1)
o=pe.OPTIONAL_HEADER.get_file_offset(); struct.pack_into('<I',dados,o+56,-(-(rva+len(blob))//SA)*SA)
d=pe.OPTIONAL_HEADER.DATA_DIRECTORY[2]; struct.pack_into('<II',dados,d.get_file_offset(),rva,len(blob))
struct.pack_into('<I',dados,o+64,0)
q=pefile.PE(data=bytes(dados),fast_load=True); struct.pack_into('<I',dados,o+64,q.generate_checksum()); open(sai,'wb').write(dados)

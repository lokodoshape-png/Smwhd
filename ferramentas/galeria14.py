"""Pranchas da aba ARTE da galeria, montadas com os sprites que estão no jogo agora. Rode de novo sempre que a arte mudar."""
import json,re,glob,os,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
J='/home/claude/rw/jogo/'; A=J+'arte/'; D=A+'galeria/'; S=json.load(open(A+'sprites.json')); F={}
N=Image.NEAREST; Lz=Image.LANCZOS
def folha(n):
    if n not in F: F[n]=Image.open(A+n+'.png').convert('RGBA')
    return F[n]
def sp(n,i=0):
    m=S[n]; q=m['q'][i%len(m['q'])]; x,y,w,h=map(round,q[:4]); return folha(m['folha']).crop((x,y,x+w,y+h)),float(m['k'])
def fundo(n): return Image.open(J+'fundos/%s.fundo'%n).convert('RGB')
def cobre(I,w,h,cy=.5):
    k=max(w/I.width,h/I.height); I=I.resize((round(I.width*k),round(I.height*k)),Lz); x=(I.width-w)//2; y=round((I.height-h)*cy); return I.crop((x,y,x+w,y+h))
def fonte(t): return ImageFont.truetype(A+'fonte.ttf',t)
def txt(I,p,s,t,c='#fff',a='mm'): ImageDraw.Draw(I).text(p,s,font=fonte(t),fill=c,anchor=a,stroke_width=max(2,t//7),stroke_fill='#1a1030')
def escuro(I,k): return Image.blend(I,Image.new('RGB',I.size,(22,14,44)),k)
def poe(I,n,i,cx,by,w,h,z=None):
    s,k=sp(n,i); e=z*k if z else min(w/s.width,h/s.height); e=min(e,w/s.width,h/s.height)
    s=s.resize((max(1,round(s.width*e)),max(1,round(s.height*e))),N if e>=1 else Lz); d=ImageDraw.Draw(I,'RGBA'); d.ellipse((cx-s.width*.38,by-7,cx+s.width*.38,by+7),fill=(0,0,0,90)); I.paste(s,(round(cx-s.width/2),round(by-s.height)),s)
def grava(n,I): I.save(D+n+'.webp',quality=90,method=6); print(n,I.size,os.path.getsize(D+n+'.webp')//1024,'KB')
MU=['COLINAS VERDES','DESERTO DOURADO','REINO CONGELADO','','','','','','','']
MU=[x for x in re.findall(r'\[+"([^"]+)", "[a-z]+", "',open(J+'src/dados.gd').read().split('const MUNDOS')[1].split('\n')[0])]; print(MU)
# inimigos, por mundo em que aparecem primeiro
nome={}
for f in('inimigo','inimigo2'):
    T=open(J+'src/%s.gd'%f).read().split('const TAB')[1].split('\n}')[0]
    for a,b in re.findall(r'"(\w+)": \[[^"\]]*"([^"]+)"',T): nome[a]=b
prim={}
for w in range(1,11):
    for f in glob.glob(J+'fases/%d-*.txt'%w):
        for l in open(f):
            if l.strip()=='---': break
            if l.startswith('inimigo='): prim.setdefault(l[8:].split()[0],w)
por={w:[e for e in nome if prim.get(e,0)==w and e+'_anda' in S] for w in range(1,11)}; print({w:len(v) for w,v in por.items()},'fora:',[e for e in nome if e not in prim])
def atlas():
    col=10; cw=192; ch=178; bl=[]
    for w in range(1,11):
        L=por[w]
        if not L: continue
        n=-(-len(L)//col); H=44+n*ch; I=escuro(cobre(fundo('tela_%d'%w),col*cw,H,.6),.42); txt(I,(16,24),'%d. %s'%(w,MU[w-1].upper()),24,'#ffe08a','lm')
        for i,e in enumerate(L):
            x=(i%col)*cw+cw//2; y=44+(i//col)*ch; poe(I,e+'_anda',1,x,y+132,cw-26,122,2.0); t=15
            while fonte(t).getlength(nome[e])>cw-12 and t>9: t-=1
            txt(I,(x,y+154),nome[e],t)
        bl.append(I)
    V=Image.new('RGB',(col*cw,sum(b.height+6 for b in bl)-6),(255,197,38)); y=0
    for b in bl: V.paste(b,(0,y)); y+=b.height+6
    # duas colunas para ficar legível na tela deitada
    met=V.height/2; a=[];b=[]; s=0
    for q in bl:
        (a if s<met-60 else b).append(q); s+=q.height+6
    H=max(sum(q.height+6 for q in a),sum(q.height+6 for q in b))-6; V=Image.new('RGB',(col*cw*2+8,H),(255,197,38))
    for k,L in enumerate((a,b)):
        y=0; sob=H-(sum(q.height+6 for q in L)-6); L=L[:]
        for i,q in enumerate(L):
            if i==len(L)-1 and sob>0: 
                w0=[w for w in por if por[w]][(len(a) if k else 0)+i]; Q=escuro(cobre(fundo('tela_%d'%w0),q.width,q.height+sob,.6),.42); Q.paste(q,(0,0)); q=Q
            V.paste(q,(k*(col*cw+8),y)); y+=q.height+6
    grava('a_atlas',V.resize((V.width*2//3,V.height*2//3),Lz))
def linhas(n,L,PO,cw,ch,fd):
    W=170+len(PO)*cw; V=Image.new('RGB',(W,len(L)*(ch+4)-4),(255,197,38))
    for j,(b,nm) in enumerate(L):
        I=escuro(cobre(fundo(fd[j]),W,ch,.55),.4); t=22; ps=nm.split('|')
        for z,p in enumerate(ps):
            while fonte(t).getlength(p)>156: t-=1
        for z,p in enumerate(ps): txt(I,(85,ch/2+(z-(len(ps)-1)/2)*(t+8)),p,t,'#ffe08a')
        alt=max(sp(c)[0].height*sp(c)[1] for c in [b+'_'+p for p,_ in PO[:1]] if c in S)
        for i,(p,f) in enumerate(PO):
            c=next((b+'_'+q for q in p.split('/') if b+'_'+q in S),None)
            if c: m=len(S[c]['q']); poe(I,c,int(f*m) if f<1 else m-1,170+i*cw+cw//2,ch-12,cw+10,ch-16,(ch-34)/alt*.92)
        V.paste(I,(0,j*(ch+4)))
    if len(L)>6: # duas colunas: cabe grande na tela deitada
        m=-(-len(L)//2); h=m*(ch+4)-4; U=Image.new('RGB',(W*2+8,h),(255,197,38)); U.paste(V.crop((0,0,W,h)),(0,0)); R=V.crop((0,h+4,W,V.height)); U.paste(R,(W+8,(h-R.height)//2)); V=U.resize((U.width*4//5,U.height*4//5),Lz)
    grava(n,V)
def formas():
    L=[('ricky','Riky'),('cabeludo','Cabeludo'),('capa','Capa'),('eletrico','Elétrico'),('gelo','Gelo'),('blindado','Blindado'),('ninja','Ninja'),('submarino','Submarino'),('mineiro','Mineiro'),('mini','Mini'),('nuvem','Nuvem'),('gigante','Gigante'),('rickanjo','Rikanjo')]
    L=[('r13_'+a,b) for a,b in L]
    linhas('a_formas',L,[('parado',0),('anda',.1),('anda',.6),('corre',.2),('corre',.7),('pula',.4),('agacha',.9),('desliza',.6),('combo/golpe/giro/lanca',.5),('transf',.7),('festa',.5),('nada/dano',.3)],150,150,['tela_%d'%w for w in(1,1,6,8,3,5,4,7,2,1,6,2,9)])
def chefes():
    L=[('trollzito','Trollzito'),('moneycoach','Moneycoach'),('climatico','Climático'),('teorico','Teórico'),('ragegamer','Ragegamer'),('guruzinha','Mimizinha'),('haterzinho','Haterzinho'),('botnet','BotNÉT'),('rainha','Feiticeira|1ª forma'),('rainha2','Feiticeira|2ª forma'),('rainha3','Feiticeira|3ª forma'),('rainhaf','Feiticeira|4ª forma')]
    linhas('a_chefes',L,[('anda',0),('anda',.35),('anda',.7),('fala',.4),('ataca',.25),('ataca',.7),('especial/ataca',.5),('cai/caido/morto',.7)],215,200,['%d_9'%w for w in(1,2,3,4,5,6,7,8,9,9,9,9)])
    linhas('a_tiktreta',[('tt%d'%i,'%dª forma'%i) for i in range(1,6)],[('anda',0),('anda',.35),('anda',.7),('ataca',.25),('ataca',.7),('golpe2',.3),('golpe2',.7)],230,230,['10_a','10_b','10_c','10_d','10_a'])
def grade(n,L,c,w,h):
    r=-(-len(L)//c); V=Image.new('RGB',(c*(w+8)-8,r*(h+8)-8),(255,197,38))
    for i,I in enumerate(L):
        u=i%c; y=i//c; rest=len(L)-y*c; off=((c-min(c,rest))*(w+8))//2; V.paste(I,(u*(w+8)+off,y*(h+8)))
    grava(n,V)
def leg(I,s,t=24): txt(I,(I.width//2,I.height-24),s,t); return I
def rostos():
    L=[('trollzito','Trollzito',1),('moneycoach','Moneycoach',2),('climatico','Climático',3),('teorico','Teórico',4),('ragegamer','Ragegamer',5),('guruzinha','Mimizinha',6),('haterzinho','Haterzinho',7),('botnet','BotNÉT',8),('rainha','Feiticeira Tiktoker',9),('rainhaf','Feiticeira Viral',9)]; O=[]
    for a,nm,w in L:
        I=escuro(cobre(fundo('%d_9'%w),360,330),.35); s,_=sp('ret_'+a); s=limpa(s); e=min(320/s.width,270/s.height); s=s.resize((round(s.width*e),round(s.height*e)),N if e>=1 else Lz); I.paste(s,((360-s.width)//2,300-s.height),s); O.append(leg(I,nm,22))
    grade('a_rostos',O,5,360,330)
def limpa(s): # só o rosto: tira os pedacinhos soltos do corpo
    import cv2; a=np.array(s); n,l,st,_=cv2.connectedComponentsWithStats((a[...,3]>40).astype(np.uint8),connectivity=8)
    if n>2: g=1+st[1:,4].argmax(); a[l!=g]=0
    y,x=np.nonzero(a[...,3]); return Image.fromarray(a[y.min():y.max()+1,x.min():x.max()+1])
def lojas():
    L=[('henrique','Henrique'),('rafiux','Rafiux'),('najita','Najita'),('rafaela','Rafaela'),('osni','Osni'),('kyra','Kyra'),('gabriel','Gabriel'),('evelin','Evelin')]; O=[]
    for i,(a,nm) in enumerate(L):
        I=escuro(cobre(fundo('tela_%d'%(i+1)),400,440),.25); poe(I,'npg_'+a,0,200,392,380,370); O.append(leg(I,nm))
    grade('a_lojas',O,4,400,440)
def mundos(): grade('a_mundos',[leg(cobre(fundo('tela_%d'%w),480,270),MU[w-1],22) for w in range(1,11)],5,480,300)
def mapa(): I=fundo('vale_1'); k=1920/I.width; grava('a_mapa',I.resize((1920,round(I.height*k)),Lz))
def quadro(f,t): 
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-'],capture_output=True).stdout; return Image.frombytes('RGB',(960,540),r)
def cenas():
    grade('a_primeiros',[quadro(J+'filmes/intro.ogv',t).resize((640,360),Lz) for t in(1.2,3.6,6.2,9,11,12.6)],3,640,360)
    grade('a_finais',[quadro(J+'filmes/fin_%s.ogv'%n,2.0).resize((640,360),Lz) for n in('tomada','sacada','festa','cidade','mesa','jantar')],3,640,360)
    # miniaturas dos capítulos: 12 quadros do próprio vídeo (vai e volta para não dar tranco)
    for n in('tomada','sacada','festa','jantar','cidade','mesa'):
        ts=[2+.125*z for z in([0,1,2,3,4,5,6,5,4,3,2,1])]
        if n=='tomada': ts=[.3+.28*z for z in range(12)]
        V=Image.new('RGB',(1920,810))
        for i,t in enumerate(ts): V.paste(quadro(J+'filmes/fin_%s.ogv'%n,t).resize((480,270),Lz),(i%4*480,i//4*270))
        V.save(J+'fundos/cine_%s.fundo'%n,'WEBP',quality=86)
    for n,a,d in(('quarto',.2,3.2),('milhao',.4,2.9),('rainha',0,1.6),('enxame',.2,3.4),('portal',1.,5.),('queda',0,2.2),('caiu',.1,3.5),('viral',.5,4.8),('chao',.1,3.5),('anjo',.3,5.),('continua',.1,3.5),('fim',.1,3.5)):
        V=Image.new('RGB',(1920,810))
        for i in range(12): V.paste(quadro(J+'filmes/fin_%s.ogv'%n,a+d*(i if i<7 else 12-i)/6).resize((480,270),Lz),(i%4*480,i//4*270))
        V.save(J+'fundos/cine_%s.fundo'%n,'WEBP',quality=86)
if __name__=='__main__':
    import sys
    for f in(sys.argv[1:] or ['atlas','formas','chefes','rostos','lojas','mundos','mapa','cenas']): globals()[f]()

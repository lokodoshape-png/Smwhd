"""estrado de cada trono: o trono é visto de cima em 3/4, então ganha uma base redonda que encosta no chão da fase de verdade. Assa a base junto na arte do trono"""
import json,pickle,math,os,numpy as np,cv2; from PIL import Image,ImageDraw
J='/home/claude/rw/jogo/arte/'; A='/home/claude/rw/tronos/tronos_antes_estrado.png'; MA='/home/claude/rw/tronos/meta_antes_estrado.json'
d=json.load(open(J+'sprites.json')); M=d.get('meta',d); O,*_=pickle.load(open('/home/claude/rw/tronos/sentados.pkl','rb')); N=['trollzito','moneycoach','climatico','teorico','ragegamer','guruzinha','haterzinho','botnet','rainha','tiktreta']
if not os.path.exists(A): Image.open(J+'tronos.png').save(A); json.dump({n:M[n] for n in M if M[n].get('folha')=='tronos'},open(MA,'w'))
F=Image.open(A).convert('RGBA'); M0=json.load(open(MA)); rng=np.random.default_rng(7)
# topo claro, topo escuro, frente clara, frente escura, friso, detalhe
P=dict(trollzito=('8b93a0','6d7582','68707e','3e4450','4f8a2c','pedra'),moneycoach=('ffd65a','e8a824','e09a1c','9a5a10','fff0a8','ouro'),climatico=('d8f6ff','9fdcf6','78c4ee','3a86c8','ffffff','gelo'),teorico=('a86a3c','86502c','7a4626','46240f','c89058','tabua'),ragegamer=('4a4248','342c32','3a3038','1c161c','ff7a1a','lava'),
 guruzinha=('fff4fa','f2d4e4','f0c8dc','b87898','ffc94a','marmore'),haterzinho=('6a4a9c','4c3078','442a70','22123e','32e0e8','cristal'),botnet=('8c929c','6a7078','5c626c','30343c','ff4030','metal'),rainha=('3c3640','2a242c','2a2430','120e16','d8203c','tapete'),tiktreta=('34408a','242c66','20285c','10143a','40e8ff','neon'))
h=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float); SOBE=15
def base(n,w):
    c1,c2,f1,f2,fr,det=P[n]; c1,c2,f1,f2,fr=map(h,(c1,c2,f1,f2,fr)); rx,ry=w/2+13,35; W=int(rx*2+20); cx=W/2; H=int(ry*2+SOBE+10); cy=ry+3; Yb=cy+ry+SOBE-3; yy,xx=np.mgrid[:H,:W]+.0; xx+=.5; yy+=.5; I=np.zeros((H,W,4))
    def eli(rx_,ry_,cy_): return ((xx-cx)/rx_)**2+((yy-cy_)/ry_)**2<=1
    u=(xx-cx)/rx
    for deg,(ex,dy) in enumerate(((9,7.),(0,0.))): # dois degraus: o de baixo mais largo
        R=rx+ex; top=eli(R,ry+ex*.5,cy+dy); corpo=(abs(xx-cx)<=R)&(yy>=cy+dy)&(yy<=Yb+ (1-((xx-cx)/R)**2)*3)|top; q=abs((xx-cx)/R); luz=np.clip(1-((xx-cx)/R+.35)**2*.9,0,1); col=f2+(f1-f2)*luz[...,None]; col=np.floor(col/10)*10
        tc=c2+(c1-c2)*np.clip(.5-(yy-cy-dy)/(ry*2)+.35*(u<0)*(-u),0,1)[...,None]; tc=np.floor(tc/9)*9; I[corpo,:3]=col[corpo]; I[corpo,3]=255; I[top,:3]=tc[top]
        bor=eli(R,ry+ex*.5,cy+dy)&~eli(R-3,ry+ex*.5-2.6,cy+dy)&(yy>cy+dy-4); I[bor,:3]=fr if det in('ouro','neon','marmore','tapete','lava','metal') and deg==1 else np.minimum(c1*1.18,255)
        k=corpo.astype(np.uint8); o=(k-cv2.erode(k,np.ones((3,3),np.uint8)))>0; sep=eli(R,ry+ex*.5,cy+dy+1.6)&~eli(R,ry+ex*.5,cy+dy)&(yy>cy+dy)&corpo; I[sep,:3]=I[sep,:3]*.35; 
    fora=I[...,3]>0; par=fora&~eli(rx,ry,cy)
    for z in range(-7,8): # juntas da parede, mais juntas nas pontas: dá a volta
        x=cx+rx*math.sin(z/7.5*math.pi/2)
        if det in('pedra','tabua','metal','marmore','cristal','gelo'): m=par&(abs(xx-x)<.6)&(((yy//7)%2==z%2) if det=='pedra' else True); I[m,:3]*=.62
        if det=='metal': m=par&((xx-x-4)**2+(yy-(cy+ry*math.sqrt(max(0,1-((x-cx)/rx)**2))+6))**2<2.6); I[m,:3]=[210,214,222]
        if det=='neon' and z%2: m=par&(abs(xx-x)<1)&(yy%9<5); I[m,:3]=fr
    if det=='lava':
        for z in range(9):
            x=cx+rng.uniform(-rx,rx)*.9; y=cy+ry*math.sqrt(1-((x-cx)/rx)**2)+1
            while y<H:
                m=fora&(abs(xx-x)<1.2)&(abs(yy-y)<1.1); I[m,:3]=[255,rng.integers(90,190),30]; x+=rng.choice([-1,0,1]); y+=1
    if det in('tapete','marmore'): # passadeira que desce pela frente
        larg=17; t=fora&(abs(xx-cx+6+ (yy-cy)*-.0)<larg)&(yy>cy); co=np.array([206,34,60]) if det=='tapete' else np.array([244,120,178]); I[t,:3]=co*(1-.22*((yy[t]>cy+ry)[:,None])); b_=t&(abs(abs(xx-cx+6)-larg+1.6)<1.1); I[b_,:3]=[255,214,96]
    if det=='ouro':
        for z in range(16): x=cx+rng.uniform(-rx,rx)*.98; y=Yb-rng.uniform(0,5); m=((xx-x)/4.5)**2+((yy-y)/2.4)**2<1; I[m,:3]=[255,214,70]; I[m,3]=255; m=(((xx-x)/4.5)**2+((yy-y)/2.4)**2<1.5)&~m; I[m,:3]=[120,66,8]; I[m,3]=255
    if det=='pedra':
        for z in range(9): x=cx+rng.uniform(-rx,rx)*.95; y=cy+ry*math.sqrt(max(0,1-((x-cx)/rx)**2)); m=fora&(((xx-x)/rng.uniform(4,9))**2+((yy-y)/3)**2<1); I[m,:3]=[84,142,44]
    if det in('gelo','cristal'):
        for z in range(7): x=cx+(-1)**z*rx*rng.uniform(.72,1.04); al=rng.uniform(12,24); lg=rng.uniform(4,6.5); m=(yy<Yb)&(yy>Yb-al)&(abs(xx-x)<lg*(1-(Yb-yy)/al)); I[m,:3]=np.where((xx<x)[m][:,None],c1,f1); I[m,3]=255; 
    al=(I[...,3]>0).astype(np.uint8); o=cv2.dilate(al,np.ones((3,3),np.uint8))-al; I[o>0]=[*(f2*.35),255]
    som=(((xx-cx)/(rx+9))**2+((yy-cy-5)/(ry-1))**2<1)&eli(rx-2,ry-2,cy); I[som&(yy>cy-20)&(abs(xx-cx)<w/2+4),:3]*=.80 # o trono escurece o piso em volta dele
    return np.clip(I,0,255).astype(np.uint8),cx,cy,Yb
novo={}
for n in N:
    q=M0['trono_'+n]['q'][0]; t=F.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])); a=np.array(t); m=a[...,3]>0; h_,w=m.shape
    if n=='moneycoach': xs=(24,133); w_=109; cxt=78.5; L=189-5 # as moedas do chão não contam
    else: w_=w; cxt=w/2; L=h_-1
    b,cx,cy,Yb=base(n,w_); dy=int(round(cy+29-L)); dx=int(round(cx-cxt)); W=max(b.shape[1],dx+w); top=max(0,-dy); V=Image.new('RGBA',(W+max(0,-dx),b.shape[0]+top)); ox=max(0,-dx); V.alpha_composite(Image.fromarray(b),(ox,top)); V.alpha_composite(t,(dx+ox,dy+top))
    # âncora: x do trono igual ao de antes; chão = fundo do estrado
    ax=dx+ox+q[4]; ay=top+Yb-1; sobe=ay-(dy+top+q[5]); novo[n]=(V,ax,ay,sobe)
Im=[]; 
for n in N:
    V,ax,ay,s=novo[n]; Im.append(('trono_'+n,0,V,ax,ay)); q=M0['trono_'+n+'_f']['q'][0]; Im.append(('trono_'+n+'_f',0,F.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])),q[4],q[5]+s)); O_=O[n]; M.setdefault('trono_'+n,{}); print(n,V.size,'sobe',round(s,1))
q=M0['polegar']['q'][0]; Im.append(('polegar',0,F.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])),q[4],q[5]))
L_=1024; G=Image.new('RGBA',(L_,2048)); x=y=1; hl=0
for n,i,im,ax,ay in sorted(Im,key=lambda v:-v[2].height):
    if x+im.width+1>L_: x=1; y+=hl+1; hl=0
    G.paste(im,(x,y)); M[n]={'folha':'tronos','k':1.24,'q':[[x,y,im.width,im.height,round(ax,1),round(ay,1)]]}; x+=im.width+1; hl=max(hl,im.height)
for n in N: hp,pe=O[n][3],O[n][4]; M['trono_'+n]['assento']=round((pe[1]-hp[1]+novo[n][3])*1.24,1)
json.dump({n:round(float(novo[n][3]),1) for n in N},open('/home/claude/rw/tronos/sobe.json','w')); G.crop((0,0,L_,y+hl+1)).save(J+'tronos.png',optimize=True)
json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':'))
R=Image.new('RGBA',(5*190,2*260),(84,120,90,255)); D=ImageDraw.Draw(R)
for i,n in enumerate(N): V,ax,ay,s=novo[n]; X,Y=i%5*190+100,i//5*260+235; D.rectangle((i%5*190,Y,i%5*190+190,Y+30),fill=(60,100,40)); R.alpha_composite(V,(int(X-ax),int(Y-ay+4)))
R.convert('RGB').resize((1900,1040),0).save('/tmp/es.png')

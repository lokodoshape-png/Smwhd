"""abertura nova: só cenas do próprio jogo (pinturas animadas da história + jogo de verdade), na trilha original dos menus"""
import sys; sys.argv=sys.argv[:]
import cv2,numpy as np,math,json,subprocess,random
exec(open('/home/claude/intro/cena.py').read().replace("MD=json.load(open(J+'fases/abertura.json'))","MD={}"))
_c={}
def pintura(n): # 12 quadros da pintura animada da história
    if n not in _c:
        s=cv2.imdecode(np.fromfile(J+f'fundos/cine_{n}.fundo',np.uint8),1); f=[s[k//4*270:k//4*270+270,k%4*480:k%4*480+480] for k in range(12)]; _c[n]=f
    return _c[n]
_fl={}; DIS=None
def meio(n,u): # passa de um quadro para o outro seguindo o movimento, sem pulo
    global DIS
    f=pintura(n); u=max(0,u); i=int(u)%12; j=(i+1)%12; a=u-int(u)
    if DIS is None: DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    if (n,i) not in _fl: A,B=[cv2.cvtColor(q,cv2.COLOR_BGR2GRAY) for q in (f[i],f[j])]; _fl[n,i]=(DIS.calc(A,B,None),DIS.calc(B,A,None))
    F,G=_fl[n,i]; yy,xx=np.mgrid[:270,:480].astype(np.float32); A=cv2.remap(f[i],xx-F[...,0]*a,yy-F[...,1]*a,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REFLECT); B=cv2.remap(f[j],xx-G[...,0]*(1-a),yy-G[...,1]*(1-a),cv2.INTER_NEAREST,borderMode=cv2.BORDER_REFLECT)
    a=min(1,max(0,(a-.3)/.4)); return cv2.resize(cv2.addWeighted(A,1-a,B,a,0),(1440,810),interpolation=cv2.INTER_NEAREST)
U="/mnt/user-data/uploads/Games/Riky World/sprites/"; _g={}
def gem(n,u): # vídeo do Gemini no segundo u (leitura em ordem)
    v,p,im,fps=_g.get(n,(None,-1,None,24))
    if v is None: v=cv2.VideoCapture(('/home/claude/intro/hist/quarto.mp4' if n=='quarto' else (U if n in('rainha','queda') else '/home/claude/intro/lab/')+f'gv-{n}.mp4')); fps=v.get(5) or 24
    q=max(0,min(int(v.get(7))-1,int(u*fps+.01)))
    if q!=p:
        if q<p or q>p+12: v.set(1,q); p=q-1
        while p<q:
            ok,a=v.read(); p+=1
            if ok: im=a
        im2=im
    _g[n]=(v,q,im,fps); return cv2.resize(im,(1440,810),interpolation=cv2.INTER_LANCZOS4)
_v={}
def jogo(n,q): # quadro q do jogo gravado
    v,p,im=_v.get(n,(None,-1,None))
    if v is None: v=cv2.VideoCapture(f'/home/claude/trailer/c/{n}.avi'); p=-1
    if q!=p:
        if q!=p+1: v.set(1,q)
        ok,a=v.read(); im=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA) if ok else im; _v[n]=(v,q,im)
    return im
VIL=[('trollzito',1,'TROLLZITO','Rei do Caps Lock',(80,200,255)),('moneycoach',2,'MONEYCOACH','Barão do Pix',(255,205,60)),('climatico',3,'CLIMÁTICO','Profeta da Previsão',(130,220,255)),('teorico',4,'TEÓRICO','Mestre das Conspirações',(190,110,255)),('ragegamer',5,'RAGEGAMER','Vulcão do Rage',(255,110,50)),('guruzinha',6,'MIMIZINHA','A que Chora por Tudo',(110,200,255)),('haterzinho',7,'HATERZINHO','Senhor dos Comentários',(120,150,255)),('botnet',8,'BOTNÉT','Enxame de Bots',(255,90,80))]
B=.4
GP=[('k_n11',93),('k_n59',95),('k_n75',90),('k_n102',70)] # gravadas a 45 quadros por segundo: passam em câmera lenta
FM=[('k_cabeludo',69,'FOGO',(255,130,40)),('k_gelo',54,'GELO',(120,215,255)),('k_eletrico',58,'RAIO',(255,230,80)),('k_ninja',75,'NINJA',(190,130,255)),('k_gigante',12,'GIGANTE',(130,235,130)),('k_nuvem',66,'NUVEM',(235,245,255))]
CH=[('k_b4',84),('k_tt5b',135)]
LEG=[[6.3,8.9,'Era só mais uma live...',0],[9.7,12.5,'até a Feiticeira invadir a transmissão.',0],[16.3,18.9,'Dez mundos, todos no escuro.',0],[22.6,25.3,'E ela no trono de todos eles.',0],[25.9,28.4,'Só que ela mexeu com o streamer errado.',0],[39.5,42.1,'É hora de acender tudo de novo!',1],[46.0,48.4,'Vem comigo, chat!',1]]
def quadro(T):
    fl=0; fc=(255,255,255); vi=True
    if T<9.16:
        v=T-5.9; k=v/3.26; u=v*1.9 if v<.82 else 4.0+(v-.82)*.56; b=cam(gem('quarto',u),1.0+.04*k,.5,.5); b*=min(1,v/.4); vi=False
        if .82<=v<.9: fl=.25
    elif T<15.96:
        v=T-9.16; k=v/6.8; b=cam(gem('rainha',v*9.9/6.8),1.0+.05*k,.5,.5,*shake(T,1.5+4*k*k)); fl=max(0,.8-v*4); fc=(255,40,70); vi=False
        if v>6.5: fl=max(fl,(v-6.5)/.3)
    elif T<19.16:
        v=T-15.96; k=v/3.2; b=cam(gem('queda',.3+9.3*k**1.0),1.0+.05*k,.5,.5,*shake(T,3)); fl=max(0,1-v*3); vi=False
    elif T<22.36: # chefes de dois em dois, com tempo de ver cada um
        v=T-19.16; i=min(3,int(v/.8)); w=v-i*.8; A,Z=VIL[i*2],VIL[i*2+1]; f=[cv2.GaussianBlur(cv2.resize(cv2.imdecode(np.fromfile(J+f'fundos/{q[1]}_1.fundo',np.uint8),1),(W,H)),(0,0),5).astype(np.float32)*.42 for q in(A,Z)]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32([(W*.5+70,0),(W,0),(W,H),(W*.5-70,H)])],255,cv2.LINE_AA); m=m[...,None]/255.; b=f[0]*(1-m)+f[1]*m; o=np.zeros((H,W,3),np.float32)
        for l,q in((-1,A),(1,Z)):
            for k in range(7): a=k*.9+i; cv2.line(o,(int(W*.5+l*320),int(H*.48)),(int(W*.5+l*320+math.cos(a)*330),int(H*.48+math.sin(a)*700)),tuple(float(c) for c in q[4][::-1]),5,cv2.LINE_AA)
        b+=o*.30; cv2.line(b,(int(W*.5+70),0),(int(W*.5-70),H),(255,255,255),6,cv2.LINE_AA)
        for l,q in((-1,A),(1,Z)):
            ent=1-(1-min(1,w/.16))**3; s,pv=spr(q[0]+'_ataca',2+int(w*5),470); x=W*.5+l*(320+(1-ent)*500)-l*w*10; e=(-l,1); cola(b,s,x+12,H*.86+8,esc=e,op=.5,tom=(0,0,0),piv=pv); cola(b,s,x,H*.86,esc=e,piv=pv); texto(b,q[2],W*.5+l*320,H*.90,52,(255,255,255),1); texto(b,q[3],W*.5+l*320,H*.90+40,26,q[4],1)
        fl=max(0,.6-w*6)
    elif T<25.56:
        v=T-22.36; k=v/3.2; b=cam(gem('viral',.35+k*5.35),1.0+.03*k,.5,.5,*shake(T,2+10*math.exp(-v*4))); fl=max(0,1-v*4); fc=(255,30,60); vi=False
    elif T<45.6 and not 39.2<=T<42.4: # jogo de verdade, sem repetir trecho
        if T<31.96: L,ini,d=GP,25.56,1.6
        elif T<39.2: L,ini,d=FM,31.96,1.2067
        else: L,ini,d=CH,42.4,1.6
        v=T-ini; i=min(len(L)-1,int(v/d)); w=v-i*d; z=L[i]; im=jogo(z[0],z[1]+int(w*FPS+.01)); p=math.exp(-w*9); b=cam(im,1.05+.10*p+.035*w,.5,.5,*shake(T,9*p)); b=b*1.13+3; fl=max(0,.55-w*6); vi=False
        if len(z)>2: xt=W*.5+900*(1-min(1,w/.09))**2*(1 if i%2 else -1); o=np.zeros((H,W),np.uint8); cv2.fillPoly(o,[np.int32([(0,H*.80),(W,H*.72),(W,H*.89),(0,H*.97)])],255); m=(o[...,None]/255.)*.62; b=b*(1-m)+cor(tuple(int(q*.22) for q in z[3]))*m; texto(b,z[2],xt,H*.845,84,z[3],1)
    elif T<42.4:
        v=T-39.2; k=v/3.2; b=cam(gem('anjo',.2+k*5.5),1.0+.05*k,.5,.45,*shake(T,10*math.exp(-v*4))); fl=max(0,1-v*3); fc=(255,245,200); vi=False
    else:
        v=T-45.6; k=v/3.96; b=cam(jogo('k_b9',K9+int(v*FPS+.01)),1.10+.75*s01(0,3.9,v),.60+.14*s01(0,1.2,v),.36,*shake(T,3+5*k))*1.35; fl=max(0,.8-v*5); fl=max(fl,s01(3.1,3.95,v)); fc=(255,250,235); vi=False
    if vi: b=b*VI
    if fl>0: veu(b,fc,min(1,fl))
    return b.clip(0,255).astype(np.uint8)
K9=51
if __name__=='__main__':
    if sys.argv[1]=='fotos':
        ts=[float(x) for x in sys.argv[2].split(',')]; n=4; w,h=480,270; S=np.zeros((math.ceil(len(ts)/n)*h,n*w,3),np.uint8)
        for i,t in enumerate(ts): S[i//n*h:i//n*h+h,i%n*w:i%n*w+w]=cv2.resize(quadro(t),(w,h),interpolation=cv2.INTER_AREA)
        cv2.imwrite('/tmp/fotos.jpg',S)
    elif sys.argv[1]=='leg': json.dump([[a,b,c,bool(d)] for a,b,c,d in LEG],open(J+'fases/abertura.json','w'),ensure_ascii=False)
    else:
        a,z,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-crf','10','-preset','veryfast','-pix_fmt','yuv420p','tmp_'+o],stdin=subprocess.PIPE)
        for i in range(a,z): p.stdin.write(quadro(5.9+i/FPS).tobytes())
        p.stdin.close(); p.wait(); import os; os.replace('tmp_'+o,o); print('ok',o)

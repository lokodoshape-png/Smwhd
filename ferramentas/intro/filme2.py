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
GP=[('n11',62),('n23',40),('x3-9',40),('n45',50),('n59',70),('n66',44),('n75',60),('x8-6',40),('n99',60),('n102',60),('capa',50),('n513',60),('n314',66)]
FM=[('p_cabeludo',46,'FOGO',(255,130,40)),('p_gelo',44,'GELO',(120,215,255)),('p_eletrico',56,'RAIO',(255,230,80)),('p_ninja',50,'NINJA',(190,130,255)),('p_blindado',50,'BLINDADO',(210,210,225)),('p_mineiro',44,'MINEIRO',(255,185,80)),('p_gigante',50,'GIGANTE',(130,235,130)),('p_nuvem',44,'NUVEM',(235,245,255))]
CH=[('b2',50),('b3',50),('b4',56),('b5',60),('b6',60),('b7',60),('b8',60),('tt5b',90)]
LEG=[[6.3,8.9,'Era só mais uma live...',0],[9.7,12.5,'até a Feiticeira invadir a transmissão.',0],[16.3,18.9,'Dez mundos, todos no escuro.',0],[22.6,25.3,'E ela no trono de todos eles.',0],[25.9,28.4,'Só que ela mexeu com o streamer errado.',0],[39.5,42.1,'É hora de acender tudo de novo!',1],[46.0,48.4,'Vem comigo, chat!',1]]
def quadro(T):
    fl=0; fc=(255,255,255); vi=True
    if T<9.16:
        v=T-5.9; b=cam(meio('quarto',v*7),1.0+.09*v,.56,.52); b*=min(1,v/.5)
    elif T<12.76:
        v=T-9.16; k=v/3.6; dx,dy=shake(T,2+10*k*k); b=cam(meio('rainha',v*8),1.02+.42*k*k,.5+.13*k,.48-.10*k,dx,dy); brilho(b,W*.66,H*.36,520+60*math.sin(T*31),(255,30,60),.35+.25*k); brasas(b,T,44,(255,70,80),-140,-90,5,4)
        if v<.5: s=int(26*(1-v/.5)); b=np.dstack([np.roll(b[...,0],s,1),b[...,1],np.roll(b[...,2],-s,1)]); fl=max(0,1-v*4); fc=(255,40,70)
        for h in (.8,1.6,2.0,2.4,2.8,3.0,3.2,3.4):
            if 0<v-h<.09: b=np.dstack([np.roll(b[...,0],22,1),b[...,1],np.roll(b[...,2],-22,1)])*1.25
    elif T<15.96:
        v=T-12.76; k=v/3.2; dx,dy=shake(T,14*math.exp(-v*3)+3); b=cam(meio('portal',min(9.9,v*3.3)),1.04+.55*k**2,.5,.5,dx,dy,rot=0); 
        for q in range(40): a=q*2.4+k*2.2; d=((1-(T*.8+q*.137)%1))**1.6*820; brilho(b,W/2+math.cos(a)*d,H/2+math.sin(a)*d*.6,10,[(90,230,255),(220,110,255),(255,255,255)][q%3],.8)
        fl=max(0,1-v*2.6); fc=(200,150,255)
        if v>2.9: fl=max(fl,(v-2.9)/.3)
    elif T<19.16:
        v=T-15.96; b=cam(meio('queda',v*9),1.22-.05*v,.5,.42+.05*v,*shake(T,3)); fl=max(0,1-v*3)
        o=np.zeros((H,W,3),np.float32) # vento subindo
        for q in range(26): x=(q*197)%W; y=H*1.2-((T*2400*(1+q%3*.3)+q*331)%(H*1.8)); cv2.line(o,(x,int(y)),(x+int((x-W/2)*.04),int(y+130+q%4*50)),(255.,255.,255.),2+q%2)
        b+=o*.16; k=s01(1.7,3.2,v); g=b.mean(-1,keepdims=True); b=b*(1-k)+(g*np.float32([.24,.14,.42]))*k; brasas(b,T,int(70*k),(255,50,40),0,-150,5,9)
    elif T<22.36:
        v=T-19.16; i=min(7,int(v/B)); w=v-i*B; n,m,no,ti,c=VIL[i]; l=-1 if i%2 else 1; f=cv2.imdecode(np.fromfile(J+f'fundos/{m}_1.fundo',np.uint8),1); bg=cv2.GaussianBlur(cv2.resize(f,(W,H)),(0,0),5); b=cam(bg,1.25+w*.25,.5+l*.08*w,.5)*.42; veu(b,tuple(int(q*.35) for q in c),.35); brilho(b,W*.5-l*190,H*.52,560,c,.75); o=np.zeros((H,W,3),np.float32)
        for k in range(9): a=k*.7+i; cv2.line(o,(int(W*.5-l*190),int(H*.5)),(int(W*.5+math.cos(a)*1400),int(H*.5+math.sin(a)*1400)),tuple(float(q) for q in c[::-1]),6,cv2.LINE_AA)
        b+=o*.35; ent=1-(1-min(1,w/.12))**3; s,pv=spr(n+'_ataca',int(w*22),600); x=W*.5-l*(190+(90 if i==6 else 0)+(1-ent)*700)-l*w*30; cola(b,s,x+16,H*1.06+10,esc=(l,1),op=.5,tom=(0,0,0),piv=pv); cola(b,s,x,H*1.06,esc=(l,1),piv=pv)
        xt=W*.5+l*(300+(1-ent)*600); texto(b,no,xt,H*.52,78,(255,255,255),1); texto(b,ti,xt,H*.52+72,34,c,1); fl=max(0,.7-w*7)
    elif T<25.56:
        v=T-22.36; b=cam(meio('viral',v*9),1.0+.11*v+.02*math.sin(T*15.7),.5,.42,*shake(T,3+12*math.exp(-v*4))); brilho(b,W/2,H*.4,560,(255,30,60),.22+.12*math.sin(T*15.7)); brasas(b,T,60,(255,60,70),0,-160,6,3); fl=max(0,1-v*4); fc=(255,30,60); b*=1-s01(3.05,3.2,v)
    elif T<45.6 and not 39.2<=T<42.4: # jogo de verdade, sem repetir trecho
        if T<35.96: L,ini,d=GP,25.56,.8
        elif T<39.2: L,ini,d=FM,35.96,.405
        else: L,ini,d=CH,42.4,B
        v=T-ini; i=min(len(L)-1,int(v/d)); w=v-i*d; z=L[i]; im=jogo(z[0],z[1]+int(w*FPS+.01)); p=math.exp(-w*9); b=cam(im,1.05+.10*p+(.05*w if d>.5 else .12*w),.5,.5,*shake(T,9*p)); b=b*1.13+3; fl=max(0,.55-w*6); vi=False
        if len(z)>2: xt=W*.5+900*(1-min(1,w/.09))**2*(1 if i%2 else -1); o=np.zeros((H,W),np.uint8); cv2.fillPoly(o,[np.int32([(0,H*.80),(W,H*.72),(W,H*.89),(0,H*.97)])],255); m=(o[...,None]/255.)*.62; b=b*(1-m)+cor(tuple(int(q*.22) for q in z[3]))*m; texto(b,z[2],xt,H*.845,84,z[3],1)
    elif T<42.4:
        v=T-39.2; b=cam(meio('anjo',v*9),1.0+.10*v,.5,.45,*shake(T,10*math.exp(-v*4))); brilho(b,W/2,H*.4,640,(255,215,110),.25+.08*math.sin(T*8))
        for q in range(46): a=q*2.4; d=((T*.5+q*.171)%1)*900; brilho(b,W/2+math.cos(a)*d,H*.42+math.sin(a)*d*.7,9,(255,230,140),.9)
        fl=max(0,1-v*3); fc=(255,245,200)
    else:
        v=T-45.6; k=v/3.96; b=cam(jogo('b9',K9+int(v*FPS+.01)),1.10+.75*s01(0,3.9,v),.60+.14*s01(0,1.2,v),.36,*shake(T,3+5*k))*1.35; fl=max(0,.8-v*5); fl=max(fl,s01(3.1,3.95,v)); fc=(255,250,235); vi=False
    if vi: b=b*VI
    if fl>0: veu(b,fc,min(1,fl))
    return b.clip(0,255).astype(np.uint8)
K9=34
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

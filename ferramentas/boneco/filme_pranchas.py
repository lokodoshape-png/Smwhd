"""vídeo das pranchas instaladas: os 10 chefes nas ações principais, com os quadros que estão no jogo"""
import json,subprocess; from PIL import Image,ImageDraw,ImageFont
J='/home/claude/rw/jogo/arte/'; d=json.load(open(J+'sprites.json')); M=d.get('meta',d); S={}
T=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',22); G=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',40)
N=[('trollzito','Trollzito'),('moneycoach','Moneycoach'),('climatico','Climático'),('teorico','Teórico'),('ragegamer','Ragegamer'),('guruzinha','Mimizinha'),('haterzinho','Haterzinho'),('botnet','BotNÉT'),('rainha','Feiticeira'),('tt1','Tiktreta')]
def q(n,i): m=M[n]; f=m['folha']; S.setdefault(f,Image.open(J+f+'.png').convert('RGBA')); a=m['q'][i%len(m['q'])]; return S[f].crop((a[0],a[1],a[0]+a[2],a[1]+a[3])),a[4],a[5]
def cola(V,n,i,x,y,k):
    if n not in M: return
    for v in M[n].get('vivo',[]):
        if v.get('atras'): c=v['ps'][i%len(v['ps'])]; im,ax,ay=q(v['n'],int(i*1.1)); im=im.resize((int(im.width*k),int(im.height*k)),0); V.alpha_composite(im,(max(0,int(x+(c[0]-ax)*k)),max(0,int(y+(c[1]-ay)*k))))
    im,ax,ay=q(n,i); im=im.resize((int(im.width*k),int(im.height*k)),0); V.alpha_composite(im,(max(0,int(x-ax*k)),max(0,int(y-ay*k))))
AC=[('parado','Parado: respira',8,3.2),('anda','Andando',12,3.2),('corre','Correndo',14,3.2),('ataca','Ataque',11,4.4),('especial+','Especial',9,3.6),('dano','Apanhando',8,1.9),('tonto','Tonto',9,2.4),('senta','Sentado no trono',8,3.2)]
W,H=1280,720; P=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','/mnt/user-data/outputs/riky-world-pranchas-dos-chefes.mp4'],stdin=subprocess.PIPE)
B=Image.new('RGBA',(W,H),(58,66,92,255)); D=ImageDraw.Draw(B)
for r in range(2):
    for c in range(5): D.rounded_rectangle((c*256+6,70+r*322,c*256+250,70+r*322+314),14,fill=(78,90,120,255)); D.line((c*256+20,70+r*322+262,c*256+236,70+r*322+262),fill=(52,60,84,255),width=3); D.text((c*256+128,70+r*322+276),N[r*5+c][1],font=T,fill='white',anchor='ma')
for a,tt,fps,seg in AC:
    ult=None
    for f in range(int(seg*30)):
        i=int(f/30*fps)
        if i!=ult:
            V=B.copy(); ImageDraw.Draw(V).text((W//2,12),tt,font=G,fill=(255,226,122),anchor='ma')
            for z,(n,_) in enumerate(N):
                x,y=z%5*256+122,70+z//5*322+262; nm=n+'_'+a; j=i
                if a=='especial+': nm,j=(n+'_especial',i) if i<6 else (n+'_esp_l',i-6)
                if a=='senta': nb='tiktreta' if n=='tt1' else n; cola(V,'trono_'+nb,0,x-0,y,1.0); nm=nb+'_senta'
                if nm not in M: nm=n+'_ataca'
                if a=='senta':
                    L=Image.new('RGBA',(W,H)); cola(L,nm,j,W//2,400,1.0); L=L.transpose(0); V.alpha_composite(L.crop((W//2-118,100,W//2+120,420)),(x-118 if x>118 else 0,y-300)); cola(V,'trono_'+nb+'_f',0,x,y,1.0)
                else: cola(V,nm,j,x,y,1.24)
            b=V.convert('RGB').tobytes(); ult=i
            if f==30: V.convert('RGB').save(f'/tmp/fp_{a[:5]}.png')
        P.stdin.write(b)
P.stdin.close(); P.wait(); print('ok')

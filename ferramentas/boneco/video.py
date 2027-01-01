import sys,io,numpy as np,subprocess; sys.path.insert(0,'/home/claude/m100'); from arte18 import M
from PIL import Image,ImageDraw,ImageFont
J='/home/claude/rw/jogo/'; m=M['ragegamer_anda']; S=Image.open(J+'arte/'+m['folha']+'.png').convert('RGBA'); K=1.24
V=[(S.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])),q[4],q[5]) for q in m['q']]
ESC=143/207; N={k:[(Image.fromarray(x),146*ESC,250*ESC) for x in np.load(f'/tmp/rage_{k}.npy')] for k in 'fri'}
Z=2.0; W,H=1280,720; L=W//2; CH=590
bg=Image.open(io.BytesIO(open(J+'fundos/5_b.fundo','rb').read())).convert('RGB'); bg=bg.resize((round(bg.width*CH/bg.height),CH),Image.LANCZOS); bg=Image.blend(bg,Image.new('RGB',bg.size,(40,22,26)),.18)
F=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',s) if __import__('os').path.exists('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf') else ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
rng=np.random.RandomState(3); P=[(i*90+rng.randint(-25,25),rng.randint(18,95),rng.randint(5,13)) for i in range(40)]
cache={}
def esc(key,im):
    if key not in cache: cache[key]=im.resize((round(im.width*K*Z),round(im.height*K*Z)),0)
    return cache[key]
def pista(quem,key,dist,tit,cor):
    c=Image.new('RGB',(L,H),(38,22,26)); x=int(dist*Z*.25)%max(1,bg.width-L); c.paste(bg,(-x,0)); d=ImageDraw.Draw(c); d.rectangle([0,CH,L,CH+8],fill=(255,120,40)); d.rectangle([0,CH+8,L,H],fill=(44,26,30))
    for px,py,r in P: xx=(px-dist*Z)%3600-60; d.ellipse([xx-r*1.6,CH+py-r*.6,xx+r*1.6,CH+py+r*.6],fill=(88,50,46))
    k0=int(dist*Z//160)
    for k in range(k0-3,k0+8): xx=L/2-60+k*160-dist*Z; d.rectangle([xx-3,CH,xx+3,CH+26],fill=(255,214,120))
    im,ax,ay=quem; g=esc(key,im); c.paste(g,(round(L/2-20-ax*K*Z),round(CH+4-ay*K*Z)),g); d.text((L/2,30),tit,font=F(44),fill=cor,anchor='ma',stroke_width=5,stroke_fill=(20,10,16)); return c
CIC={'f':2*46/.58*ESC*K,'r':2*62/.42*ESC*K}
T=[('ANDANDO','f',85,5.0,1),('CORRENDO','r',300,3.6,1),('PARADO','i',0,3.2,1),('ANDANDO EM CÂMERA LENTA','f',85,5.0,.4)]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','/mnt/user-data/outputs/riky-world-chefe-movimento.mp4'],stdin=subprocess.PIPE)
rel=0
for nome,k,v,dur,sl in T:
    dist=0; rel=0; fas=0
    for i in range(int(dur*30)):
        dt=sl/30; dist+=v*dt; rel+=min(.33,max(.13,v/640))*8/16*60*dt; fas+=(v*dt/CIC[k]) if k!='i' else dt/1.5
        a=pista(V[int(rel)%8],('v',int(rel)%8),dist,'ANTES',(235,235,240)); n=len(N[k]); q=int(fas*n)%n; b=pista(N[k][q],(k,q),dist,'DEPOIS',(255,206,70))
        f=Image.new('RGB',(W,H)); f.paste(a,(0,0)); f.paste(b,(L,0)); d=ImageDraw.Draw(f); d.rectangle([L-2,0,L+2,H],fill=(255,255,255)); d.text((W/2,H-16),nome,font=F(34),fill=(255,255,255),anchor='ms',stroke_width=5,stroke_fill=(20,10,16)); ff.stdin.write(f.tobytes())
        if i==20: f.save(f'/tmp/vv_{nome[:4]}{sl}.jpg')
ff.stdin.close(); ff.wait()

exec(open('/home/claude/intro/cena.py').read().replace("MD=json.load(open(J+'fases/abertura.json'))","MD={}"))
L=json.load(open(J+'fases/abertura.json')); av=cv2.VideoCapture('/tmp/ab.avi'); f=cv2.VideoCapture('g.mp4'); D=54.4
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','30','-i','-','-i',J+'som/m_pixel.ogg','-i','fx.wav','-i','../voz/intro_voz.wav','-filter_complex',f'[3:a]aresample=44100,pan=stereo|c0=c0|c1=c0,asplit[v1][v2];[1:a]atrim=0:{D},volume=.8[a0];[a0][v1]sidechaincompress=threshold=.02:ratio=5:attack=60:release=350[a];[2:a]aresample=44100,volume=.75[b];[a][b][v2]amix=inputs=3:normalize=0:weights=1 1 1.15,alimiter=limit=.95,afade=t=out:st={D-1.2}:d=1.2[o]','-map','0:v','-map','[o]','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart','/home/claude/out/riky-world-abertura-epica.mp4'],stdin=subprocess.PIPE)
for i in range(int(D*30)):
    t=i/30; ok,a=av.read()
    if 5.9<=t<49.56:
        r,b=f.read()
        if r:
            b=b.astype(np.float32)
            for x in L:
                if x[0]<=t<x[1]: texto(b,x[2],640,672,34,(255,235,115) if x[3] else (255,255,255),min(1,min(t-x[0],x[1]-t)*6))
            a=b.clip(0,255).astype(np.uint8)
    p.stdin.write(a.tobytes())
p.stdin.close(); p.wait()

import cv2,torch,numpy as np,sys,time,os
from spandrel import ModelLoader
net=ModelLoader().load_from_file('/home/claude/rw/tools/esr.pth').eval().model; torch.set_num_threads(2)
def amp(im,P=10,S=256):
    H,W=im.shape[:2]; out=np.zeros((H*2,W*2,3),np.uint8)
    with torch.inference_mode():
        for y in range(0,H,S):
            for x in range(0,W,S):
                a,b,c,d=max(0,y-P),min(H,y+S+P),max(0,x-P),min(W,x+S+P)
                r=net(torch.from_numpy(im[a:b,c:d,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1).permute(1,2,0).numpy()*255
                r=cv2.resize(r,((d-c)*2,(b-a)*2),interpolation=cv2.INTER_AREA)[...,::-1]; h,w=min(S,H-y),min(S,W-x); out[y*2:(y+h)*2,x*2:(x+w)*2]=r[(y-a)*2:(y-a+h)*2,(x-c)*2:(x-c+w)*2].round().astype(np.uint8)
    return out
if __name__=='__main__':
    if sys.argv[1]=='t':
        I=cv2.imdecode(np.fromfile('/home/claude/rw/jogo/fundos/vale_1.fundo',np.uint8),1)[480:736,800:1056]; t=time.time(); O=amp(I); print(time.time()-t)
        J=cv2.resize(cv2.GaussianBlur(cv2.resize(cv2.resize(I,(128,128),interpolation=cv2.INTER_AREA),(256,256)),(0,0),.5),(512,512)); cv2.imwrite('/tmp/am.png',cv2.resize(np.hstack([cv2.resize(I,(512,512),interpolation=2),O]),None,fx=1.8,fy=1.8,interpolation=0)); 
    else:
        for w in sys.argv[1:]:
            f=f'/home/claude/m100/hd_{w}.png'
            if os.path.exists(f): continue
            t=time.time(); cv2.imwrite(f,amp(cv2.imdecode(np.fromfile(f'/home/claude/m100/orig/{w}.webp',np.uint8),1))); print(w,round(time.time()-t),flush=True)
        print('FIM')

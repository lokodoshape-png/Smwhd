"""Amplia o atlas do pacote (4x com rede neural, reduz para 2x). Roda uma vez; gera atlas2x.png."""
import cv2,torch,numpy as np,sys
from spandrel import ModelLoader
m=ModelLoader().load_from_file(sys.argv[1]); m.eval(); net=m.model; torch.set_num_threads(2)
im=cv2.imread(sys.argv[2])[:,:,::-1]; H,W=im.shape[:2]; out=np.zeros((H*4,W*4,3),np.uint8); S=256; P=12
with torch.inference_mode():
    for y in range(0,H,S):
        for x in range(0,W,S):
            a,b,c,d=max(0,y-P),min(H,y+S+P),max(0,x-P),min(W,x+S+P)
            t=torch.from_numpy(im[a:b,c:d].copy()).permute(2,0,1)[None].float()/255
            r=(net(t)[0].clamp(0,1)*255).round().byte().permute(1,2,0).numpy()
            h,w=min(S,H-y),min(S,W-x); out[y*4:(y+h)*4,x*4:(x+w)*4]=r[(y-a)*4:(y-a+h)*4,(x-c)*4:(x-c+w)*4]
        print(y,flush=True)
cv2.imwrite(sys.argv[3],cv2.resize(out,(W*3,H*3),interpolation=cv2.INTER_AREA)[:,:,::-1])

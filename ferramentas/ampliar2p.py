"""Duas passadas: 4x, reduz para 2x, 4x de novo (8x) e reduz para o fator pedido."""
import cv2,torch,numpy as np,sys
from spandrel import ModelLoader
torch.set_num_threads(2); net=ModelLoader().load_from_file('esr.pth').eval().model
def up(im,S=256,P=12):
    H,W=im.shape[:2]; o=np.zeros((H*4,W*4,3),np.uint8)
    with torch.inference_mode():
        for y in range(0,H,S):
            for x in range(0,W,S):
                a,b,c,d=max(0,y-P),min(H,y+S+P),max(0,x-P),min(W,x+S+P); t=torch.from_numpy(im[a:b,c:d,::-1].copy()).permute(2,0,1)[None].float()/255
                r=(net(t)[0].clamp(0,1)*255).round().byte().permute(1,2,0).numpy()[:,:,::-1]; h,w=min(S,H-y),min(S,W-x); o[y*4:(y+h)*4,x*4:(x+w)*4]=r[(y-a)*4:(y-a+h)*4,(x-c)*4:(x-c+w)*4]
    return o
if __name__=="__main__":
  e,s,f,p=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); im=cv2.imread(e); H,W=im.shape[:2]; a=up(im)
  if p==2: a=up(cv2.resize(a,(W*2,H*2),interpolation=cv2.INTER_AREA))
  cv2.imwrite(s,cv2.resize(a,(int(W*f),int(H*f)),interpolation=cv2.INTER_AREA)); print('ok',s)

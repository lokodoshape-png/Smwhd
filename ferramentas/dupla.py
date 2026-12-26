"""Amplia em duas passadas de 4x: a segunda redesenha as linhas já limpas e deixa o contorno nítido."""
import cv2,torch,numpy as np,sys
from spandrel import ModelLoader
net=ModelLoader().load_from_file('esr.pth').eval().model; torch.set_num_threads(2)
def x4(im,S=192,P=12):
    H,W=im.shape[:2]; out=np.zeros((H*4,W*4,3),np.uint8)
    with torch.inference_mode():
        for y in range(0,H,S):
            for x in range(0,W,S):
                a,b,c,d=max(0,y-P),min(H,y+S+P),max(0,x-P),min(W,x+S+P); t=torch.from_numpy(im[a:b,c:d].copy()).permute(2,0,1)[None].float()/255
                r=(net(t)[0].clamp(0,1)*255).round().byte().permute(1,2,0).numpy(); h,w=min(S,H-y),min(S,W-x); out[y*4:(y+h)*4,x*4:(x+w)*4]=r[(y-a)*4:(y-a+h)*4,(x-c)*4:(x-c+w)*4]
    return out
def dupla(im,final):
    a=x4(im[:,:,::-1].copy()); a=cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); b=x4(a); return cv2.resize(b,(im.shape[1]*final,im.shape[0]*final),interpolation=cv2.INTER_AREA)[:,:,::-1]
if __name__=='__main__': cv2.imwrite(sys.argv[2],dupla(cv2.imread(sys.argv[1]),int(sys.argv[3])))

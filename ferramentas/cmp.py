import cv2,numpy as np,torch
from spandrel import ModelLoader
torch.set_num_threads(2); net=ModelLoader().load_from_file('esr.pth').eval().model
def up(a):
    with torch.inference_mode(): t=torch.from_numpy(a[:,:,::-1].copy()).permute(2,0,1)[None].float()/255; return (net(t)[0].clamp(0,1)*255).round().byte().permute(1,2,0).numpy()[:,:,::-1].copy()
s=cv2.imread('up_rgb.png')[115:185,280:480]
a=up(s); b=up(cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)); b3=cv2.resize(b,(600,210),interpolation=cv2.INTER_AREA)
us=lambda i,k:cv2.addWeighted(i,1+k,cv2.GaussianBlur(i,(0,0),1.6),-k,0)
L=[cv2.resize(s,(1200,420),interpolation=cv2.INTER_CUBIC),cv2.resize(cv2.resize(a,(600,210),interpolation=cv2.INTER_AREA),(1200,420),interpolation=cv2.INTER_LINEAR),cv2.resize(b,(1200,420),interpolation=cv2.INTER_AREA),us(cv2.resize(b,(1200,420),interpolation=cv2.INTER_AREA),.8)]
cv2.imwrite('v13.png',np.vstack(L))

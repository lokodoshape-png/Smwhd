import sys; sys.path.insert(0,'/home/claude/rw/tools')
import cv2,numpy as np, mineiro91 as M
c0,cs,ca=M.c0,M.cs,M.ca
def folha(nome,L,e=6,cw=480,ch=720,bg=200):
    C=np.full((ch,cw*len(L),3),bg,np.uint8)
    for k,(S,ax,ay) in enumerate(L):
        S=cv2.resize(S,None,fx=e,fy=e,interpolation=0); a=S[...,3]>0; h,w=S.shape[:2]; x=cw*k+max(4,min(cw-w-4,cw//2-ax*e)); y=ch-60-ay*e; y=max(0,y); C[y:y+h,x:x+w][a]=S[a][:,:3]
    cv2.imwrite(f'/home/claude/rw/hf2/{nome}.png',C); print(nome,C.shape)
if __name__=='__main__':
    folha('m_ombro',[M.rig(c0)]+[M.rig(c0,M.pernas('corre',i)) for i in (2,)])
    folha('m_golpe',[M.rig(cs,by=-1,hx=-2,G=(28,43),th=134),M.rig(cs,golpe=True,hx=1,G=(37,40),th=66),M.rig(cs,by=3,golpe=True,hx=3,G=(37,42),th=-18)],5,480,600)

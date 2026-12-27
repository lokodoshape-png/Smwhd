import cv2,numpy as np
K='/home/claude/pack7/Ricky_World_WorldMap_Kit/01_REFERENCIA_COMPLETA/Area_Mapa.png'
a=cv2.imread(K); o=cv2.imread('base_mapa.png')
def cola(dst,src,m): # mistura com borda macia de 2 px
    m=cv2.blur(m.astype(np.float32),(3,3))[...,None]; dst[:]=(dst*(1-m)+src*m).astype(np.uint8)
A=a[0:160,957:1093]; T=np.hstack([A[:,::-1],A,A[:,::-1],A])[:,30:510]; m=np.zeros((160,480)); m[:158,28:472]=1; s=o[:160,:480]; 
arv=(cv2.cvtColor(a[:160,:480],cv2.COLOR_BGR2HSV)); cola(s,T[:,:480],m)
nu=a[0:62,560:800]; b=o[8:70,150:390]; mk=(nu.min(2)>150).astype(np.float32); mk[:3]=0; cola(b,nu,mk)
s=o[312:414,200:296]; m=np.zeros(s.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([(0,100),(0,20),(22,0),(62,0),(95,22),(95,78),(96,100),(70,101),(20,101)],np.int32)],1); cola(s,a[312:414,297:393],m)
s=o[272:370,0:70]; cola(s,a[180:278,0:70],np.pad(np.ones((94,68)),((2,2),(0,2)))); s=o[272:368,1600:1672]; cola(s,a[180:276,1600:1672],np.pad(np.ones((92,70)),((2,2),(2,0))))
s=o[56:140,726:844]; m=np.zeros(s.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([(0,66),(0,30),(44,0),(74,0),(117,36),(117,66),(92,83),(26,83)],np.int32)],1); cola(s,a[46:130,968:1086],m)
s=o[204:262,1138:1244]; cola(s,np.hstack([a[204:262,1246:1300],a[204:262,1246:1300][:,::-1]])[:,:106],np.pad(np.ones((54,102)),2))
g=o[542:572,604:664].copy(); g=np.vstack([g,g[::-1],g]); g=np.hstack([g,g[:,::-1]])
s=o[340:414,196:302]; m=np.zeros(s.shape[:2],np.uint8); cv2.fillPoly(m,[np.array([(0,72),(4,8),(40,2),(104,4),(104,60),(92,68),(70,72),(20,73)],np.int32)],1); cola(s,g[:74,:106],m)
cv2.imwrite('base_mapa2.png',o)

"""nuvem de esporos do cogumelo (tools/hf13/fumaca.jpeg, 4x2) -> arte/esporo.png + meta t_esporo"""
import sys,json,cv2,numpy as np; sys.path[:0]=['/home/claude/m100','/home/claude/sk/atelie-de-sprites/scripts']
import gente13 as G0
A='/home/claude/rw/jogo/arte/'; Z=G0.limpa(G0.chave(cv2.imread('/home/claude/rw/tools/hf13/fumaca.jpeg'),False),12); e=60/540; W=np.zeros((72,8*76,4),np.uint8); Q=[]
for i in range(8):
    r,c=divmod(i,4); K=G0.reduz(Z[r*832:r*832+832,c*624:c*624+624],e); ys,xs=np.nonzero(K[...,3]); K=K[ys.min():ys.max()+1,xs.min():xs.max()+1][:70,:74]; h,w=K.shape[:2]; W[1:1+h,1+i*76:1+i*76+w]=K; Q.append([1+i*76,1,w,h,w/2,h/2])
W[...,:3]*=(W[...,3:]>0); cv2.imwrite(A+'esporo.png',W); S=json.load(open(A+'sprites.json')); S['t_esporo']={'folha':'esporo','k':1.6,'q':Q}; json.dump(S,open(A+'sprites.json','w'),separators=(',',':'),ensure_ascii=False); print([q[2:4] for q in Q])

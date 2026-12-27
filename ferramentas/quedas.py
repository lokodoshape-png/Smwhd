"""Agua, lava, areia e gelo que correm: para cada queda marcada nas pinturas, gera 8 quadros com o brilho descendo. Saida: arte/quedas.png e arte/quedas.json"""
import cv2,numpy as np,json
C=[(84,187,26,60),(379,134,32,94),(157,108,7,55),(294,139,8,42)]
Q={'1_a':[(376,200,24,40)],'5_a':[(160,176,56,44),(357,226,28,34)],'6_a':[(116,150,8,76),(373,186,8,60),(195,180,6,42)],
'7_a':[(43,100,16,56),(82,160,20,42),(192,158,14,32),(338,132,14,36),(295,158,12,32),(396,160,38,40),(454,106,14,50),(124,165,10,32)],'8_a':[(289,154,18,46)],'9_a':[(379,199,18,38)],
'1_b':[(272,186,24,42)],'2_b':[(144,2,14,150),(184,2,18,112),(104,30,10,86),(310,2,14,150),(398,2,12,112),(106,210,16,72),(188,212,16,70),(308,212,14,70),(390,212,16,70),(108,122,12,76)],
'3_b':[(116,142,32,94),(320,132,30,110)],'5_b':[(188,100,18,66),(198,166,18,36),(176,226,20,60),(298,160,14,42),(364,232,34,54)],'7_b':[(282,130,14,86)],
't1':[(92,180,20,66),(359,128,22,92)],'t8':[(380,137,32,92),(102,198,54,50)]}
for w in (2,3,4,5,6,7): Q[f't{w}']=C
Q['t9']=[(380,136,30,92),(83,188,23,56),(158,108,6,56),(297,138,6,44)]
MQ=[[(477,212,38,56),(598,370,62,90),(579,262,30,50),(612,190,42,30)],[(391,180,28,56),(456,180,30,58),(586,408,36,60),(960,320,28,120)],[],[(658,305,34,50)],[(536,392,30,60)],[(720,212,50,62),(165,522,20,50)],[(466,182,44,90),(370,92,30,80),(258,332,44,62)],[(420,155,42,50),(288,238,54,90),(745,230,40,44)],[(270,225,30,130),(462,210,28,90),(588,178,26,70),(598,345,34,50)]]
for i,l in enumerate(MQ): Q[f'm{i+1}']=l
def arq(k):
    if k[0]=='m': return f'sc/mk{k[1]}.png'
    return f'sc/f{k[0]}{k[2]}.png' if k[1]=='_' else ('sc/cena1_a.png' if k=='t1' else f'sc/cena{k[1]}_b.png')
def corre(P,n=8):
    H,W=P.shape[:2]; f=P.astype(np.float32); g=f@np.array([.114,.587,.299],np.float32); m=(g>(np.percentile(g,20)+np.percentile(g,88))/2).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,3)))
    yy,xx=np.mgrid[:H,:W]; bo=np.minimum(np.minimum(xx+1,W-xx)/3,np.minimum(yy+1,H-yy)/5).clip(0,1); a=m*(bo>.34); mf=a[...,None].astype(np.float32); bl=lambda z:cv2.blur(z,(1,25)); den=np.maximum(bl(a.astype(np.float32)),.05)[...,None]; ba=bl(f*mf).reshape(H,W,3)/den; hi=(f-ba)*mf; hi=np.where(mf>0,hi,0); R=[]
    for k in range(n):
        s=int(round(k*H/n)); h=np.roll(hi,s,0)*1.25; o=np.clip(ba+h,0,255).astype(np.uint8); R.append(np.dstack([o,(a*255).astype(np.uint8)]))
    return R
if __name__=='__main__':
    A=np.zeros((4000,1024,4),np.uint8); x=y=0; ln=0; J={}
    L=[(k,r) for k in Q for r in Q[k]]; L.sort(key=lambda t:-t[1][3])
    for k,(X,Y,W,H) in L:
        I=cv2.imread(arq(k))[...,:3]; H=min(H,I.shape[0]-Y); F=corre(I[Y:Y+H,X:X+W]); tw=(W+1)*8
        if x+tw>1024: x=0; y+=ln+1; ln=0
        for i,f in enumerate(F): A[y:y+H,x+i*(W+1):x+i*(W+1)+W]=f
        J.setdefault(k,[]).append([X,Y,W,H,x,y]); x+=tw; ln=max(ln,H)
    A=A[:y+ln+1]; print(A.shape); cv2.imwrite('../jogo/arte/quedas.png',np.repeat(np.repeat(A,2,0),2,1)); json.dump(J,open('../jogo/arte/quedas.json','w'),separators=(',',':'))

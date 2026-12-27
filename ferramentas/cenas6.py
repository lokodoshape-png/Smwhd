"""Cenas animadas: tira de 12 quadros do SpriteCook -> fundos/cine_X.fundo (webp, grade 4x3 de 640x360)"""
import cv2,numpy as np,os
N=dict(cenaa_v='quarto',filmeaa_v='rainha',cenad_v='portal',filmeff_v='queda',filmebb_v='viral',cenag_v='chao',cenah_v='anjo',filmecc_v='tomada',filmedd_v='sacada',filmeee_v='festa',cenal_v='jantar',continua_v='continua',fimdejogo_v='fim')
for a,n in N.items():
    if not os.path.exists(f'sc/{a}.png'): print('falta',a); continue
    I=cv2.imread(f'sc/{a}.png')[...,:3]; w=I.shape[1]//12; F=[I[:,i*w:(i+1)*w] for i in range(12)]
    F=[f if f.shape[:2]==(360,640) else cv2.resize(f,(640,360),interpolation=cv2.INTER_AREA) for f in F]
    b=cv2.imencode('.webp',np.vstack([np.hstack(F[r*4:r*4+4]) for r in range(3)]),[cv2.IMWRITE_WEBP_QUALITY,84])[1]; open(f'../jogo/fundos/cine_{n}.fundo','wb').write(b.tobytes()); print(n,len(b)//1024,'KB')

"""Paisagens geradas -> arquivos do jogo: tira riscos, dá profundidade de campo, fecha a emenda e acalma as cores."""
import cv2,numpy as np,glob,os
D='../jogo/fundos/'; os.makedirs(D,exist_ok=True); tot=0
for f in sorted(glob.glob('/home/claude/gera/s/[1-9]_[1-9].png')):
    n=os.path.basename(f)[:-4]; w=int(n[0]); a=cv2.imread(f); h,W=a.shape[:2]
    a=a[4:h-22]; a=cv2.bilateralFilter(a,7,22,5); a=cv2.resize(a,(1080,540),interpolation=cv2.INTER_CUBIC); b=np.hstack([a,a[:,::-1]])
    p=20; e=np.hstack([b[:,-p:],b,b[:,:p]]); far=cv2.GaussianBlur(e,(0,0),2.6)[:,p:-p]; fo=cv2.GaussianBlur(e,(0,0),5.5)[:,p:-p]; t=np.abs(np.linspace(0,1,540)-.62)[:,None,None]; k=np.clip((t-.22)*3,0,1); c=far*(1-k)+fo*k
    g=c.mean(2,keepdims=True); c=g+(c-g)*.90; c=c*(.93 if w in(1,2,3,6) else .80)+(14 if w in(1,2,3,6) else 0); cv2.imwrite('/tmp/z.webp',c.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]); os.replace('/tmp/z.webp',D+n+'.fundo'); tot+=os.path.getsize(D+n+'.fundo')
print(len(glob.glob(D+'*.fundo')),'paisagens',round(tot/1e6,1),'MB')

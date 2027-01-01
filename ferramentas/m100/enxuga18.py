"""refaz as folhas antigas guardando só os desenhos que o jogo ainda usa"""
import json,os
from PIL import Image
J='/home/claude/rw/jogo/arte/'; d=json.load(open(J+'sprites.json')); u={}
for k,v in d.items(): u.setdefault(v['folha'],[]).append(k)
tot=0
for f in ['inimigos','heroi','chefes','itens','efx14','cenario','efeitos','gemini13','novos','nado13','n99','n98','loj13','nado','nuvem','novos17','nadosub','pendura']:
    p=J+f+'.png'; a0=os.path.getsize(p); im=Image.open(p).convert('RGBA'); R={}
    for k in u[f]:
        for q in d[k]['q']: R[tuple(round(z) for z in q[:4])]=None
    ar=sum((r[2]+2)*(r[3]+2) for r in R); 
    if ar>im.width*im.height*.82: continue
    W=max(1024,max(r[2] for r in R)+4); W=max(W,min(4096,int((ar*1.1)**.5)//256*256+256)); x=y=1; hl=0
    for r in sorted(R,key=lambda r:(-r[3],-r[2])):
        if x+r[2]+1>W: x=1; y+=hl+1; hl=0
        R[r]=(x,y); x+=r[2]+1; hl=max(hl,r[3])
    H=y+hl+1
    if H>8192: print(f,'alto demais',W,H); continue
    N=Image.new('RGBA',(W,H))
    for r,(nx,ny) in R.items(): N.paste(im.crop((r[0],r[1],r[0]+r[2],r[1]+r[3])),(nx,ny))
    for k in u[f]:
        for q in d[k]['q']: t=tuple(round(z) for z in q[:4]); fx,fy=q[0]-t[0],q[1]-t[1]; q[0]=R[t][0]+fx; q[1]=R[t][1]+fy
    N.save(p,optimize=True); a1=os.path.getsize(p); tot+=a0-a1; print(f,im.size,'->',N.size,a0//1024,'->',a1//1024)
json.dump(d,open(J+'sprites.json','w'),ensure_ascii=False,separators=(',',':')); print('economia',tot//1048576,'MB')

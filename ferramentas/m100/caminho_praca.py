"""em cada mundo, o caminho largo da fase 1 ate o portal da praca: fica sempre aberto (vales.json -> praca)"""
import sys,json,heapq,numpy as np,cv2; sys.path.insert(0,'/tmp'); from ov import grade
P='/home/claude/rw/jogo/fases/vales.json'; d=json.load(open(P))
for w in range(1,11):
    g=grade(w)&127; dist=cv2.distanceTransform((g>0).astype(np.uint8),cv2.DIST_L2,5); N=d[str(w)]['nos']
    def ce(n):
        x,y=int(N[n][0]/4),int(N[n][1]/4)+3; ys,xs=np.nonzero(dist>=2); i=np.argmin((xs-x)**2+(ys-y)**2); return int(xs[i]),int(ys[i])
    a,b=ce('1'),ce('23'); D={a:0}; Q=[(0,a)]; pai={}
    while Q:
        c,(x,y)=heapq.heappop(Q)
        if (x,y)==b: break
        if c>D[(x,y)]: continue
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                u,v=x+dx,y+dy
                if (dx or dy) and 0<=u<512 and 0<=v<288 and dist[v,u]>=1.5:
                    n=c+(dx*dx+dy*dy)**.5*(1+14/dist[v,u]+(0 if g[v,u]==1 else 2.5))
                    if n<D.get((u,v),1e18): D[(u,v)]=n; pai[(u,v)]=(x,y); heapq.heappush(Q,(n,(u,v)))
    L=[b]
    while L[-1]!=a: L.append(pai[L[-1]])
    L=L[::-1]; d[str(w)]['praca']=[[x*4+2,y*4+2] for x,y in L[::4]+[L[-1]]]; print(w,len(L),'mais estreito',round(min(dist[y,x] for x,y in L)*4),'px')
json.dump(d,open(P,'w'),separators=(',',':'),ensure_ascii=False)

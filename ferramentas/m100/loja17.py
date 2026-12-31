"""corta as gravações dos vendedores nas pausas e salva uma voz por fala: som/voz/<quem>_<código>.ogg"""
import json,glob,subprocess,numpy as np,os
T=json.load(open('/home/claude/rw/tools/loja17/t.json')); H='/home/claude/rw/tools/loja17/'; V='/home/claude/rw/jogo/som/voz/'
G={'NYuM8lUOTGyzchzIYYpy':('najita',T['najita']),'00Zawog7wgNFRS1z1fvF':('rafaela',T['rafaela']),'kNI3piuxvC3MngFhGFpB':('osni',T['osni']),'HEbqz26U4frqHvU64Gi4':('gabriel',T['gabriel']),'AmS9KpqVTL1D5dWDpevi':('evelin',T['evelin']),'sQZUNxwLChyE6uwNWY0P':('rafiux',T['rafiux'])}
G['XCZ79khSSPeRxda2szDL']=('kyra',T['kyra']); hq=T['henrique']; d10=[x for x in hq if ' 10-' in x]; G['fD2VCW9LRvmW170ZLwCk']=('henrique',[x for x in hq if x not in d10]); G['yQCmERWTEgdNM5eIt5WR']=('henrique',d10)
def dj(s):
    x=5381
    for c in s: x=(x*33+ord(c))&0xffffffff
    return x
L={}
for f in glob.glob('/tmp/claude-tool-results/*/toolu_*.txt'):
    if 'generation_links' in (t:=open(f).read()):
        for l in json.loads(t).get('generation_links',[]): L[l['generation_id']]=l['download_url']
R=24000
for g,(q,F) in G.items():
    o=H+g+'.bin'
    if not os.path.exists(o): subprocess.run(['curl','-sfL','-o',o,L[g]],check=True)
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',o,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4'); w=240; e=np.sqrt(np.add.reduceat(a*a,np.arange(0,len(a),w))/w); m=e>max(.006,e.max()*.025); S=[];i=0
    idx=np.nonzero(m)[0]; i0,i1=idx[0],idx[-1]; j=i0
    while j<i1:
        if not m[j]:
            k=j
            while not m[k]: k+=1
            if k-j>18: S.append((j,k))
            j=k
        else: j+=1
    n=len(F); W=np.array([len(x)+4 for x in F],float); tot=(i1-i0)-sum(sorted([k-s for s,k in S],reverse=True)[:n-1]); taxa=tot/W.sum(); P=[(i0,i0)]+S+[(i1,i1)]; M=len(P); D=np.full((n+1,M),1e9); B=np.zeros((n+1,M),int); D[0][0]=0
    for z in range(1,n+1):
        for y in range(1,M):
            if (z==n)!=(y==M-1): continue
            for x in range(y):
                if D[z-1][x]>=1e9: continue
                d=P[y][0]-P[x][1]; r=np.log(max(d,1)/(W[z-1]*taxa)); u=D[z-1][x]+r*r*3+(0 if y==M-1 else max(0,1.3-(P[y][1]-P[y][0])/100)*.35)
                if u<D[z][y]: D[z][y]=u; B[z][y]=x
    y=M-1; ped=[]
    for z in range(n,0,-1):
        x=B[z][y]
        if z>1: ped.append(P[x])
        y=x
    ped.reverse(); curto=min(k-s for s,k in ped); prox=round(D[n][M-1],2); des=0
    print(q,len(a)//R,'s falas',n,'menor pausa usada',curto*10,'ms, custo',prox,'desvio %.3f'%des)
    ini=[i0]+[k for s,k in ped]; fim=[s for s,k in ped]+[i1]
    for x,s,k in zip(F,ini,fim):
        b=a[max(0,s-6)*w:(k+12)*w].copy(); b*=.9/max(.05,np.abs(b).max()); ff=int(.04*R); b[-ff:]*=np.linspace(1,0,ff); cps=len(x)/(len(b)/R)
        if not 7<cps<26: print('  ritmo estranho',round(cps,1),x[:50])
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','1','-i','-','-c:a','libvorbis','-q:a','4',V+f'{q}_{dj(x)}.ogg'],input=b.astype('f4').tobytes(),check=True)

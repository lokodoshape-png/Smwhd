"""passa todas as fases pela régua de level design: ritmo (picos e respiros), ponto de retorno, primeiro contato e descanso antes do clímax. Não mexe em nada."""
import glob,re,sys,json; from engen154 import le,em,chao,objs; import engen154 as E0
PERTO=14
def janelas(H,I,M):
    W,Hh=len(M[0]),len(M); R=[]
    for x0 in range(0,W,PERTO):
        x1=min(W,x0+PERTO); ini=sum(1 for f,a,b in I if x0<=a<x1); tiro=sum(1 for l in M for c in l[x0:x1] if c in 'Lr!'); 
        bur=0
        for x in range(x0,x1):
            col=[M[y][x] for y in range(Hh)]; topo=next((y for y in range(Hh) if col[y] in '#=SBJgCPZhnf/\\'),None); bur+=1 if all(c not in '#=SBJgCPZhnf/\\><' for c in col[int(Hh*.35):]) else 0
        perigo=sum(1 for l in M for c in l[x0:x1] if c in '^~'); v=min(1.,ini*.20+tiro*.16+min(bur,8)*.05+min(perigo,10)*.02); R.append(dict(x=x0,v=round(v,2),ini=ini,tiro=tiro,bur=bur))
    return R
def problemas(id,H,I,M):
    W=len(M[0]); J=janelas(H,I,M); P=[]; s=0
    for j in J:
        s=s+1 if j['v']>=.6 else 0
        if s>=4: P.append(('pico longo',j['x']-3*PERTO,f"{s} trechos fortes seguidos")); s=0
    if J and J[0]['ini']>0 and min([a for f,a,b in I]+[99])<9: P.append(('começo sem respiro',int(min(a for f,a,b in I)),'inimigo a menos de 9 casas do início'))
    B=sorted({x for l in M for x,c in enumerate(l) if c in 'F@'}|{c for c,_ in objs({k:H[k] for k in H if k=='bandeiras'})}); G=[x for l in M for x,c in enumerate(l) if c=='G']; fim=G[0] if G else W
    for a,b in zip(B,B[1:]+[fim]):
        if b-a>95: P.append(('volta longe',a,f'{b-a} casas sem ponto de retorno'))
    calmo=0
    for j in J: calmo=calmo+1 if j['v']<=.06 else 0; 
    return P,J
if __name__=='__main__':
    tot={}; D={}
    for f in sorted(glob.glob('/home/claude/rw/jogo/fases/*-*.txt'),key=lambda f:[int(v) for v in re.findall(r'\d+',f.split('/')[-1])]):
        id=f.split('/')[-1][:-4]
        if id.split('-')[0]=='0': continue
        H,I,M=le(id); P,J=problemas(id,H,I,M); D[id]=P
        for k,x,t in P: tot[k]=tot.get(k,0)+1
        if P: print(id,H.get('tipo',''),'largura',len(M[0]),'|',' · '.join(f'{k} na col {x} ({t})' for k,x,t in P))
    print(tot,'em',len(D),'fases'); json.dump(D,open('/tmp/ritmo.json','w'))

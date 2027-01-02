"""posição dos inimigos nas 134 fases: onde cada um nasce faz sentido? só relata (ou conserta com --arruma)"""
import glob,re,os,sys,collections
SOL=set('#BCPSYyRJmZXbLr><hufnH'); J='/home/claude/rw/jogo/'
src=open(J+'src/fase.gd').read(); LET=dict(re.findall(r'"(.)": ([A-Z_]+)',re.search(r'const LETRA := \{(.*?)\}\n',src)[1].replace('\\\\','\\')))
g1=open(J+'src/inimigo.gd').read(); g2=open(J+'src/inimigo2.gd').read()
VOA=set(re.findall(r'"(\w+)"',re.search(r'const VOA := \[(.*?)\]',g1)[1]))|set(re.findall(r'"(\w+)"',(re.search(r'VOA := \[(.*?)\]',g2) or [0,''])[1])); IA=dict(re.findall(r'"(\w+)": "(\w+)"',(re.search(r'const IA := \{(.*?)\}',g1,re.S) or [0,''])[1]))
AGUAF={'peixe','polvo','aguaviva'}
DURO=set('#BCPSYyRJZXLru><hbm')  # blocos em que se pisa
PLAT=set('=n')
def le(p):
    L=open(p).read().split('\n'); k=L.index('---') if '---' in L else next(i for i,l in enumerate(L) if len(l)>90 and '=' not in l[:12]); return L,L[:k],L[k+1:]
def main():
    tot=0; C=collections.Counter(); R=[]
    for p in sorted(glob.glob(J+'fases/*-*.txt'),key=lambda q:[int(z) for z in os.path.basename(q)[:-4].split('-')]):
        L,cab,M=le(p); M=[l for l in M if l]; W=max(map(len,M)); H=len(M); em=lambda x,y:M[y][x] if 0<=y<H and 0<=x<len(M[y]) else '.'
        duro=lambda x,y:em(x,y) in DURO; piso=lambda x,y:duro(x,y) or em(x,y) in PLAT or em(x,y) in '/\\'
        id=os.path.basename(p)[:-4]; E=[]
        for i,l in enumerate(cab):
            if l.startswith('inimigo='): q=l[8:].split(); E.append([i,q[0],int(float(q[1])),int(float(q[2])),q[3:]])
        ini=next(((x,y) for y in range(H) for x in range(len(M[y])) if M[y][x]=='@'),(5,0)); ban=[(x,y) for y in range(H) for x in range(len(M[y])) if M[y][x] in 'FT']
        for i,f,x,y,r in E:
            tot+=1; voa=f in VOA or IA.get(f,f) in VOA; pr=[]
            if duro(x,y) or duro(x,y-1) and not voa: pr.append('dentro')
            elif not voa:
                d=next((k for k in range(0,40) if piso(x,y+1+k)),None); liq=next((k for k in range(0,40) if em(x,y+1+k) in '~'),99)
                if d is None or liq<d: pr.append('sem_chao')
                elif d>0: pr.append('no_ar%d'%d)
                if d is not None:
                    yy=y+d
                    if em(x,yy) in '^~!': pr.append('no_perigo')
                    a=x
                    while x-a<8 and piso(a-1,yy+1) and not duro(a-1,yy) and em(a-1,yy) not in '^~': a-=1
                    b=x
                    while b-x<8 and piso(b+1,yy+1) and not duro(b+1,yy) and em(b+1,yy) not in '^~': b+=1
                    if b-a+1<3: pr.append('chao%d'%(b-a+1))
            if em(x,y) in '^~' and voa: pr.append('no_perigo')
            if abs(x-ini[0])<7 and abs(y-ini[1])<5: pr.append('no_comeco')
            if any(abs(x-a)<3 and abs(y-b)<3 for a,b in ban): pr.append('na_bandeira')
            for i2,f2,x2,y2,_ in E:
                if i2>i and abs(x2-x)<2 and abs(y2-y)<3: pr.append('colado_'+f2)
            for z in pr: C[re.sub(r'\d+$|_\w+$','',z) if not z.startswith(('no_','na_','sem_')) else re.sub(r'\d+$','',z)]+=1
            if pr: R.append((id,f,x,y,pr))
    print(tot,dict(C)); return R
if __name__=='__main__':
    R=main()
    for r in R[:int(sys.argv[1]) if len(sys.argv)>1 else 60]: print(*r)

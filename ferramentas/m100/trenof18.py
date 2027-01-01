import sys; sys.path.insert(0,'/home/claude/m100'); from arte18 import *
p=J+'efeitos.png'; E=Image.open(p).convert('RGBA'); a=np.array(E); s=a[888:939,1:80].copy()
P=[(0,38),(30,34),(75,38),(130,70),(165,103),(203,135),(211,140),(213,172),(235,190),(260,203),(300,204),(325,190),(335,172),(338,105),(345,95),(430,95),(474,0)]
xs=[q[0]/6 for q in P]; ys=[q[1]/6 for q in P]
for x in range(79): s[:int(round(np.interp(x+.5,xs,ys))),x,3]=0
a[888:939,81:160]=s; Image.fromarray(a).save(p)
q=M['m18_senta']['q'][1]; r=Image.open(J+'arte18.png').convert('RGBA').crop((q[0],q[1],q[0]+q[2],q[1]+q[3]))
W=Image.new('RGBA',(900,420),(70,90,120,255))
def f(im,k): return im.resize((round(im.width*k),round(im.height*k)),0)
tr=Image.fromarray(a[888:939,1:80]); fr=Image.fromarray(s)
for ox,ks in ((10,4.32),(470,4.32)):
    W.alpha_composite(f(fr if ox>400 else tr,ks),(ox,120))
    if ox<400: rr=f(r,2.2); W.alpha_composite(rr,(int(ox+43*ks-q[4]*2.2+8),int(120+42*ks-q[5]*2.2+4))); W.alpha_composite(f(fr,ks),(ox,120))
W.convert('RGB').save('/tmp/v.png')

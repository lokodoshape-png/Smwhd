import json,cv2,numpy as np
S=json.load(open('/home/claude/rw/jogo/arte/sprites.json')); M=cv2.imread('/home/claude/rw/jogo/arte/n98.png',-1); P=[['henrique','rafiux'],['najita','rafaela'],['osni','bee'],['gabriel','evelin']]
if __name__=='__main__':
    for i,p in enumerate(P):
        C=np.zeros((1024,1536,3),np.uint8); C[:]=(255,0,255)
        for r,n in enumerate(p):
            for c,q in enumerate(S['npg_'+n]['q']):
                x,y,w,h=map(int,q[:4]); e=min(3,186/w); F=cv2.resize(M[y:y+h,x:x+w],None,fx=e,fy=e,interpolation=0); h,w=F.shape[:2]; X=c*192+96-w//2; Y=r*512+490-h; a=F[...,3:]/255.; s=C[Y:Y+h,X:X+w]; s[:]=s*(1-a)+F[...,:3]*a
        cv2.imwrite(f'/home/claude/rwgit/ferramentas/guias/loj{i+1}.png',C)

"""as seis pontes que eram iguais, cada uma com um desenho próprio. (fase, 1a coluna do fosso, linha do chão, peças)
peça: (coluna dentro do fosso, letras, altura: 0 = nível do chão, negativo = mais alto)"""
import sys; sys.path.insert(0,'/home/claude/rw/tools')
from varia153 import *
P6=[('1-5',99,41,[(0,'===',0),(5,'===',-1),(10,'====',-2),(16,'==',-1),(20,'====',0)],[(11,-3),(12,-3),(6,-2),(7,-2),(16,-2),(17,-2),(21,-1),(22,-1)]), # arco
 ('1-6',230,17,[(0,'==',0),(4,'====',1),(11,'=====',0),(19,'==',-1),(22,'==',0)],[(5,0),(6,0),(12,-1),(13,-1),(14,-1),(19,-2),(20,-2),(9,-2)]), # desce e volta
 ('1-14',84,17,[(2,'##',0),(7,'###',-1),(13,'##',-2),(18,'====',-1)],[(2,-1),(3,-1),(8,-2),(13,-3),(14,-3),(19,-2),(20,-2),(21,-2)]), # pilares
 ('5-4',122,23,[(0,'====',0),(7,'>>>',0),(13,'==',-2),(17,'<<<<',0),(22,'==',-1)],[(1,-1),(8,-1),(13,-3),(14,-3),(18,-1),(19,-1),(22,-2),(23,-2)]), # esteiras
 ('5-14',174,17,[(0,'==',0),(4,'==',-2),(9,'=====',-3),(17,'==',-2),(8,'==',0),(14,'==',0),(21,'===',0)],[(4,-3),(5,-3),(10,-4),(11,-4),(12,-4),(17,-3),(8,-1),(14,-1)]), # dois andares
 ('8-4',130,26,[(1,'==',-1),(5,'>>>>>',0),(13,'==',-3),(13,'==',0),(18,'==',-1),(21,'<<<',0)],[(1,-2),(6,-1),(8,-1),(13,-4),(14,-4),(18,-2),(19,-2),(22,-1)])]
BI={'5-14':{'brasa 182':'brasa 185 13','caranguejo 194':'caranguejo 196 16'},'8-4':{'panela 150':'panela 152 25'},'1-5':{'arbusto 107':'arbusto 110 38'},'1-6':{'besouro 238':'besouro 243 16','maoleve 252':'maoleve 252 16'},'1-14':{'cogumelo 92':'cogumelo 92 15','arbusto 104':'arbusto 104 15'}}
if __name__=='__main__':
    for i,x0,y,pc,mo in P6:
        F=abre(i); L=F[1]; x1=x0+24; V=[list(l) for l in open('/home/claude/rw/fases_antes_153/'+i+'.txt').read().split('---\n',1)[1].split('\n') if l]
        for yy in range(y-5,len(L)): L[yy][x0-1:x1+1]=V[yy][x0-1:x1+1]
        for k,l in enumerate(F[0]):
            for de,pa in BI.get(i,{}).items():
                if l.startswith('inimigo='+de+' '): F[0][k]='inimigo='+pa
        for yy in range(y-5,y+1+(0 if i=='1-14' else 1)):
            for x in range(x0,x1):
                if L[yy][x] in '=#o<>' : L[yy][x]='.'
        for c,s,h in pc:
            for k,q in enumerate(s):
                L[y+h][x0+c+k]=q
                if i=='1-14' and q=='#':
                    for z in range(y+h,y+2): L[z][x0+c+k]='#'
        for c,h in mo:
            assert L[y+h][x0+c]=='.',(i,c,h,L[y+h][x0+c]); L[y+h][x0+c]='o'
        for yy in range(y-5,y+4): print('%3d'%yy,''.join(L[yy][x0-3:x1+3]))
        if len(sys.argv)>1: grava(i,F)

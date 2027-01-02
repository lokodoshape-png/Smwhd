"""trechos repetidos que pediam desenho à mão. cada item: fase, [(x, y, letras)] ; ' ' mantém o que havia"""
import sys; sys.path.insert(0,'/home/claude/rw/tools')
from varia153 import *
M={
'2-5':[(31,31,'<<<<<####'),(36,30,'###'),(40,31,'#'),(40,32,'#'),(44,31,'#<<<')],
'4-14':[(15,24,'....'),(15,23,'###')],
'6-6':[(77,19,'.oo.'),(78,18,'..'),(76,20,'#####'),(76,21,'#'),(76,22,'#')],
'6-9':[(112,16,'###')],
'7-5':[(59,32,'.'),(71,33,'#'),(71,34,'#'),(71,35,'#'),(71,36,'#')],
'7-12':[(64,24,'###'),(64,23,'oo')],
'7-14':[(126,14,'..o###o'),(127,13,'..ooo')],
'8-1':[(236,22,'.'),(229,21,'#')],
'8-2':[(162,22,'#######'),(163,21,'/###\\'),(165,20,'o')],
'8-8':[(33,y,'H#' if y==20 else 'H.') for y in range(20,25)],
'8-11':[(177,14,'###')],
'9-5':[(115,32,'##'),(115,31,'#')],
'9-6':[(104,27,'#'),(104,28,'#'),(104,29,'#'),(108,25,'.'),(216,20,'.'),(216,21,'.'),(216,22,'.')],
'10-2':[(14,21,'####'),(18,18,'###'),(271,16,'##')],
'10-3':[(171,27,'==='),(175,29,'##')],
'10-8':[(166,36,'======'),(174,39,'.===')],
'8-13':[(45,18,'#####'),(45,17,'#####'),(45,16,'ooooo'),(50,17,'<<<<<<<<######'),(54,13,'........'),(53,13,'CCCC...CCCC'),(57,10,'.====='),(57,9,'.oooo')],
'3-10':[(13,56,'...'),(15,53,'.'),(15,54,'o'),(19,55,'uuu')],
}
BI={'6-6':('bode 79 18','bode 79 19'),'8-11':('patrulha 178 14','patrulha 178 13')}
if __name__=='__main__':
    so=[a for a in sys.argv[1:] if a!='grava']
    for i,e in M.items():
        if so and i not in so: continue
        F=abre(i); L=F[1]; n0=sum(l.count('o') for l in L); f0=sum(q in '123KTFEGHP' for l in L for q in l)
        xs=[x+k for x,y,s in e for k in range(len(s))]; ys=[y for _,y,_ in e]
        for x,y,s in e:
            for k,q in enumerate(s):
                if q!=' ': L[y][x+k]=q
        if i in BI: F[0][:]=[l.replace(*BI[i]) for l in F[0]]
        n1=sum(l.count('o') for l in L); f1=sum(q in '123KTFEGHP' for l in L for q in l)
        en=[l for l in F[0] if l.startswith('inimigo') and min(xs)-2<=int(l.split(' ')[1])<=max(xs)+2 and min(ys)-4<=int(l.split(' ')[2])<=max(ys)+2]
        print(i,'moedas',n1-n0,'peças',f1-f0,en)
        for y in range(min(ys)-2,min(len(L),max(ys)+2)): print('%4d'%y,''.join(L[y][min(xs)-4:min(xs)+52]))
        if 'grava' in sys.argv: grava(i,F)

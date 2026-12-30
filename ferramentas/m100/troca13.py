"""cada inimigo no mundo dele. Chão troca por chão, voador por voador; posição e tamanho continuam."""
import glob,re,hashlib,os,collections
J='/home/claude/rw/jogo/fases/'
T={1:{},2:{'camaleao':['escaravelho','toupeira','escorpiao'],'ventilador':['escaravelho']},3:{'slime':['polvo','iglu','pinguim'],'ventilador':['boneco','polvo'],'balao':['raio']},4:{'mumia':['cavaleiro','esqueleto','mimico','toupeira'],'camaleao':['mimico','camaleao','lesma'],'olho':['olho','coruja'],'morcego':['morcego']},
5:{'panela':['toupeira','rochedo','brasa'],'olho':['morcego'],'foguete':['morcego'],'ourico':['rochedo'],'escaravelho':['caranguejo']},6:{'sapo':['bode','planta','sapo'],'slime':['bode'],'garcom':['planta','cogumelo']},7:{'camaleao':['toupeira','lesma','camaleao'],'olho':['morcristal'],'slime':['slime','lesma']},8:{},9:{'cegonha':['morangovoa']},10:{}}
n=0; C=collections.Counter()
for f in glob.glob(J+'*-*.txt'):
    i=os.path.basename(f)[:-4]; m=int(i.split('-')[0]); h,g=open(f).read().split('---\n',1); L=h.splitlines(); ult=collections.Counter(); k=0
    for q,l in enumerate(L):
        if not l.startswith('inimigo='): continue
        a=l.split('=')[1].split()
        if a[0] in T[m]: c=T[m][a[0]]; b=c[(int(hashlib.md5((i+a[0]).encode()).hexdigest(),16)+k)%len(c)]; k+=1; C[(m,a[0],b)]+=a[0]!=b; n+=a[0]!=b; a[0]=b; L[q]='inimigo='+' '.join(a)
    open(f,'w').write('\n'.join(L)+'\n---\n'+g)
print('trocados',n)

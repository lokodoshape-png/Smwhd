"""Vinheta de queda de cada mundo: a frase final do tema da propria fase, no mesmo tom e com os mesmos instrumentos, tropecando e caindo."""
from trilha3 import *
def queda(nome,d):
    ins=d['ins']; h0=d['hA'][0]; menor='m' in h0[1:3]; raiz=(NN[h0[0]]+(1 if h0[1:2]=='#' else -1 if h0[1:2]=='b' else 0))%12; bpm=max(92,min(150,d['bpm'])); m=M3(bpm,10,sum(map(ord,nome))); 
    for k,(p,v,pan) in ins.items(): m.inst(k,p,v,pan,52,8)
    m.inst('trom',57,92,74,50,4)
    L=mel(d['A'])[0]; ini=[x for x in L if x[0]<2][:4]; t=0
    for a,n,x in ini: m.poe('solo',a*.75,n,max(.2,x*.6),108,False) # comeca como a musica da fase
    t=max(a*.75+x*.6 for a,n,x in ini)+.12; b=72+raiz; b=b if b<77 else b-12; esc=[12,11,10,8 if menor else 9,7]
    for j,g in enumerate(esc): m.poe('solo',t+j*.34,b+g-(0 if j<4 else 0),.3,100-j*4,False); (m.poe('solo2',t+j*.34,b+g-(3 if menor else 4),.3,84,False) if 'solo2' in ins else None)
    u=t+len(esc)*.34+.1
    for j,(g,x) in enumerate(((3 if menor else 4,.55),(2,.55),(1,.55),(0,2.2))): m.poe('trom',u+j*.6,b-12+g,x,96,False); m.poe('baixo',u+j*.6,36+raiz+g-(12 if raiz>7 else 0),x,104,False)
    q=[0,3 if menor else 4,7]; [m.poe(k,u+1.8,b-12+g+(12 if k=='cordas' else 0),2.4,70,False) for k in('base','cordas') if k in ins for g in q]
    [m.poe('bat',a,p,.2,v,False) for a,p,v in((0,49,84),(t,38,90),(t+.68,45,86),(t+1.36,43,88),(u+1.8,36,112),(u+1.8,49,70),(u+2.6,75,60),(u+2.9,75,50))]
    m.t=u+4.2; m.salva('perdeu_'+nome,False,.13)
if __name__=='__main__':
    P=livro(); P['colinas']=P['menu']
    for k in ('colinas','deserto','gelo','sombra','lava','ceu','cristal','metal','final','castelo','caverna','casa','forte','noite','secreta','bonus','agua'): queda(k,P[k])

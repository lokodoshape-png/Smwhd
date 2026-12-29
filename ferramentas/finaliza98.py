"""lista.json, matriz.json (nomes) e dicas.json (onde fica cada saída secreta), lidos das fases prontas"""
import json,glob,re
J='/home/claude/rw/jogo/fases/'; ids=[f'{w}-{n}' for w in range(1,10) for n in range(1,15)]+[f'10-{n}' for n in range(1,9)]
M=[];D={}
for i in ids:
    h,g=open(J+i+'.txt').read().split('---\n'); inf=dict(l.split('=',1) for l in h.strip().split('\n') if not l.startswith('inimigo')); G=[l for l in g.split('\n') if l]; M.append(dict(id=i,nome=inf['nome'],lugar=inf['fundo'],hora=inf.get('hora',''),tipo=inf['tipo'],estrutura=inf.get('estrutura','')))
    p={c:(x,y) for y,l in enumerate(G) for x,c in enumerate(l) if c in 'KD'}
    if len(p)<2: continue
    W,H=len(G[0]),len(G)
    def onde(q):
        x,y=q
        if W<110 or H>70: a='bem no alto' if y<H*.3 else ('no meio da subida' if y<H*.65 else 'perto do chão'); a=a if 'desc' not in inf.get('estrutura','') else ('logo no começo da descida' if y<H*.3 else ('na metade da descida' if y<H*.65 else 'quase no fundo'))
        else: f=x/W; a='logo no começo' if f<.25 else ('antes da metade' if f<.48 else ('depois da metade' if f<.75 else 'quase no fim'))
        perto=[(abs(xx-x)+abs(yy-y),G[yy][xx]) for yy in range(max(0,y-9),min(H,y+7)) for xx in range(max(0,x-12),min(W,x+13)) if G[yy][xx] in 'fh']; c=min(perto)[1] if perto else 'f'
        return a,('embaixo de um chão rachado: dê uma bundada nele' if c=='h' else 'atrás de uma parede que brilha: encoste nela')
    a,b=onde(p['K']); c,d=onde(p['D']); w=i.split('-')[0]
    D.setdefault('9' if w=='10' else w,[]).append([i,f"Na fase {i}, o orbe fica {a}, {b}."]); D['9' if w=='10' else w].append([i,f"O portal da {i} fica {c}, {d}. Leve o orbe até lá!"])
json.dump(ids,open(J+'lista.json','w')); json.dump(M,open(J+'matriz.json','w'),ensure_ascii=False); json.dump(D,open(J+'dicas.json','w'),ensure_ascii=False,indent=1); print(len(M),{k:len(v) for k,v in D.items()}); print(D['1'])

"""Abre em várias linhas todo 'if a: ...; if b: ...' seguido de elif/else, que o GDScript liga ao if errado."""
import re,glob,sys
def corta(s,ch):
    d=0;q=None;o=[];i0=0;i=0
    while i<len(s):
        c=s[i]
        if q:
            if c=='\\': i+=1
            elif c==q: q=None
        elif c in '"\'': q=c
        elif c in '([{': d+=1
        elif c in ')]}': d-=1
        elif c=='#' and d==0: break
        elif c==ch and d==0: o.append(s[i0:i]); i0=i+1; 
        i+=1
    o.append(s[i0:]); return o
COMP=re.compile(r'^(if|elif|else|for|while)\b')
def expande(ind,st):
    st=st.strip()
    if not COMP.match(st): 
        p=corta(st,';'); 
        if len(p)==1: return [ind+st]
        r=[]
        for k,x in enumerate(p):
            x=x.strip()
            if COMP.match(x): return r+expande(ind,';'.join(p[k:]))
            r.append(ind+x)
        return r
    c=corta(st,':'); cab=c[0]+':'; resto=':'.join(c[1:]).strip()
    if not resto or resto.startswith('#'): return [ind+st]
    return [ind+cab]+expande(ind+'\t',resto)
n=0
for f in glob.glob('jogo/src/**/*.gd',recursive=True):
    L=open(f).read().split('\n'); o=[]
    for i,l in enumerate(L):
        ind=re.match(r'\t*',l).group(); st=l[len(ind):]; nx=L[i+1] if i+1<len(L) else ''
        if re.match(r'(if|elif)\b',st) and re.match(re.escape(ind)+r'(elif|else)\b',nx):
            c=corta(st,':'); resto=':'.join(c[1:]).strip()
            if any(re.match(r'(if|for|while)\b',x.strip()) for x in corta(resto,';')): o+=expande(ind,st); n+=1; print(f.split('/')[-1],i+1,st[:90]); continue
        o.append(l)
    open(f,'w').write('\n'.join(o))
print('linhas abertas',n)

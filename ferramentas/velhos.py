"""lista sprites do atlas que nao vieram da arte nova"""
import io,contextlib,json
src=open('montar.py').read()
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,'montar','exec'))
r={}
for g,S in G.items():
    v=sorted(k for k in S if k not in ALT6); r[g]=v; print(g,len(S),'antigos',len(v),' '.join(v))
json.dump(r,open('/tmp/velhos.json','w'))

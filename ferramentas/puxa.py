"""Baixa os desenhos recentes: python3 puxa.py lista.json. So grava o que ainda nao existe, com o nome dado pela ordem de criacao."""
import json,sys,subprocess,os,re
W={'meadow':1,'DESERT':2,'ICE':3,'HAUNTED':4,'VOLCANO':5,'LAVA':5,'SKY':6,'CRYSTAL':7,'STEAMPUNK':8,'MACHINE':8,'STRAWBERRY':9}
A=json.load(open(sys.argv[1]))['assets']
for a in sorted(A,key=lambda a:a['created_at']):
    p=a.get('prompt') or ''; n=None; w=next((v for k,v in W.items() if k in p),None)
    if a['asset_kind']!='image': continue
    if p.startswith('Another overworld'): n=f'mapa{9 if "strawberry queen" in p else w}_a'
    elif p.startswith('Parallax'):
        if w: n=f'f{w}'+('b' if 'inside' in p[:90] else 'a')
    elif p.startswith('Exactly the same sprite sheet'): n=f't{w}'
    elif p.startswith('Sprite sheet with the same'): n=f'p{w}'
    elif p.startswith('Game UI kit'): n='ui1'
    elif p.startswith('Power-up'): n='poderes'
    elif p.startswith('Level objects'): n='objetos'
    if n and not os.path.exists(n+'.png'): subprocess.run(['curl','-s','-o',n+'.png',a['sprite_url']]); print(n,a['asset_id'])

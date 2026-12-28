"""Baixa pela primeira palavra do pedido (CENA1, GOLPES2, TOQUE...): python3 puxa3.py lista.json"""
import json,sys,subprocess,os,re
for a in sorted(json.load(open(sys.argv[1]))['assets'],key=lambda a:a['created_at']):
    m=re.match(r'([A-Z]{4,}\d*[A-Z]?) ',a.get('prompt') or '')
    if not m or m[1] in ('SEAMLESS',): continue
    n=m[1].lower()+('_v' if a['asset_kind']=='animation' else '')
    if not os.path.exists(n+'.png'): subprocess.run(['curl','-s','-o',n+'.png',a.get('spritesheet_url') or a['sprite_url']]); print(n,a['asset_id'],a['width'],a['height'])

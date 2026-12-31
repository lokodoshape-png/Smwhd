# baixa as imagens do Labs: labs.py id=nome ...
import json,glob,os,subprocess,sys
G=dict(a.split('=') for a in sys.argv[1:]); Js=[json.load(open(f)) for f in sorted(glob.glob('/tmp/claude-tool-results/*/toolu_*.txt'),key=os.path.getmtime)[-3:] if 'generation_links' in open(f).read()]; J={'generation_links':sum((j.get('generation_links',[]) for j in Js),[])}
for l in J.get('generation_links',[]):
    n=G.get(l['generation_id']); o=f'/home/claude/rw/tools/hf13/{n}'
    if n: print(n,subprocess.run(['curl','-sfL','-o',o,l['download_url']]).returncode,'' if o.endswith('mp4') else subprocess.run(['identify','-format','%m %wx%h',o],capture_output=True,text=True).stdout)

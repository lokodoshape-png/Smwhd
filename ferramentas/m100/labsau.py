# baixa os áudios das últimas respostas do Labs: voz pela frase, som pela descrição (com _0 e _1)
import json,glob,os,subprocess,re
F=sorted(glob.glob('/tmp/claude-tool-results/*/toolu_*.txt'),key=os.path.getmtime)[-1:]; D='/home/claude/au15/'
S={'SUPER STORM':'sup_tempestade','SUPER TORCH':'sup_tocha','SUPER BLIZZARD':'sup_nevasca','SUPER QUAKE':'sup_terremoto','SUPER HURRICANE':'sup_furacao','SUPER TSUNAMI':'sup_tsunami','SUPER SUNLIGHT':'sup_luz','bursts into flames':'mt_fogo','magic freeze':'mt_gelo','Lightning bolt':'mt_raio','Small tornado':'mt_vento','ninja sword':'mt_corte','Holy beam':'mt_luz','Rock explosion':'mt_pedra','water bubble':'mt_bolha','Giant stomp':'mt_esmaga','fireball':'fogo','ice ball':'gelo','electric zap':'raio','water blast':'agua','Lava pillar':'ch_erup'}; C={}
for f in F:
    J=json.load(open(f)); P={g['id']:g for g in J['generations']}; print(J['status_counts'])
    for l in J['generation_links']:
        p=P[l['generation_id']]['prompt']; n=next((v for k,v in S.items() if k in p),None)
        if n: C[n]=C.get(n,-1)+1; n=f'{n}_{C[n]}'
        else: n='v_'+re.sub(r'\W+','_',re.sub(r'\[.*?\]','',p)).strip('_')[:40]
        r=subprocess.run(['curl','-sfL','-o',D+n+'.mp3',l['download_url']]).returncode; print(n,r,end='; ')

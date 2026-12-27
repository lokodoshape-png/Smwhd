"""Objetos e portais CC0 (Hugging Face: hellohelldar/itch-cc0-pixel-art) convertidos para a escala, paleta e contorno da prancha do Ricky -> sprites/hf/."""
import cv2,numpy as np,json,zipfile,sys,collections
D='/home/claude/hf/itch/'; S='hfpng/'
IT=[('colinas_fonte','Medieval Village','stone_fountain',46),('colinas_placa','Medieval Village','wooden_signpost',42),('colinas_carroca','Medieval Village','produce_cart',44),('colinas_casinha','Seasonal Nature','birdhouse_on_short_post',44),
('colinas_tronco','Seasonal Nature','hollow_log',34),('colinas_samambaia','Seasonal Nature','fern_clump',32),('deserto_anfora','Fantasy Dungeons','ancient_amphora',40),('deserto_obelisco','Fantasy Dungeons','carved_obelisk',54),('deserto_escudo','Fantasy Dungeons','golden_shield_on_stand',44),
('gelo_fonte','Seasonal Nature','frozen_birdbath',44),('gelo_troncos','Seasonal Nature','stacked_snowy_logs',36),('gelo_pedra','Seasonal Nature','ice-blue_boulder',36),('sombra_gargula','Halloween','gargoyle',50),('sombra_abobora','Halloween','jack_o_lantern',34),('sombra_portao','Halloween','iron_gate',54),('sombra_lapide','Halloween','raven_headstone',46),('sombra_seca','Halloween','dead_tree',58),
('lava_braseiro','Fantasy Dungeons','iron_brazier',44),('lava_gargula','Fantasy Dungeons','stone_gargoyle_statue',52),('lava_forja','Medieval Village','stone_forge',54),('ceu_vento','Weather Factory','anemometer_stand',48),('ceu_balao','Weather Factory','weather_balloon_basket',52),('ceu_ventilador','Weather Factory','windup_fan',42),
('cristal_orbe','Fantasy Dungeons','crystal_orb_on_stand',46),('cristal_suporte','Fantasy Dungeons','floating_crystal_held_within_metal_stand',50),('cristal_geodo','Museum','geode',36),('metal_bobina','Weather Factory','lightning_coil_machine',54),('metal_gerador','Cyberpunk City','power_generator',44),('metal_servidor','Cyberpunk City','server_cabinet',52),('metal_valvula','Weather Factory','valve_wheel_rack',44),
('final_trono','Halloween','vampire_throne',56),('final_espelho','Halloween','ornate_mirror',52),('final_coroa','Fantasy Dungeons','jeweled_crown_on_cushion',38)]
PO=dict(colinas='05-elderwood-way',floresta='10-mushroom-hollow',deserto='09-dune-obelisk',gelo='03-frost-spire',sombra='14-moonlit-veil',lava='02-infernal-crown',ceu='12-tempest-coil',cristal='16-arcane-prism',metal='07-clockwork-door',final='19-starlit-lotus')
def recorta(f): y,x=np.where(f[...,3]>40); return f[y.min():y.max()+1,x.min():x.max()+1]
def pal(P,k): _,l,c=cv2.kmeans(P.astype(np.float32),min(k,len(np.unique(P,axis=0))),None,(3,25,.5),2,cv2.KMEANS_PP_CENTERS); return c
def estilo(f,cores,k=1.,viv=1.32,borda=True):
    """reduz para a escala da prancha, aviva a cor, limita a paleta e fecha com contorno escuro de 1 px"""
    f=f.astype(np.float32); a=f[...,3:]/255; h,w=f.shape[:2]; t=(max(1,round(w*k)),max(1,round(h*k))); p=cv2.resize(f[...,:3]*a,t,interpolation=cv2.INTER_AREA); al=cv2.resize(a,t,interpolation=cv2.INTER_AREA); al=al.reshape(t[1],t[0]); c=p/np.maximum(al,.02)[...,None]; m=al>.45
    if k<1: c=c+(c-cv2.GaussianBlur(c,(0,0),1.))*.7
    q=cv2.cvtColor(np.clip(c,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32); q[...,1]=np.clip(q[...,1]*viv,0,255); v=q[...,2][m]
    if len(v) and k<1: lo,hi=np.percentile(v,[4,97]); q[...,2]=np.clip((q[...,2]-lo)/(hi-lo+1)*215+34,0,255)
    c=cv2.cvtColor(q.astype(np.uint8),cv2.COLOR_HSV2BGR); C=pal(c[m],cores); c[m]=C[((c[m][:,None].astype(np.float32)-C[None])**2).sum(2).argmin(1)].astype(np.uint8)
    o=np.dstack([c,m.astype(np.uint8)*255]); o[~m]=0
    if borda: o=cv2.copyMakeBorder(o,1,1,1,1,cv2.BORDER_CONSTANT); g=cv2.dilate(o[...,3],cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))); n=(g>0)&(o[...,3]==0); o[n]=(24,12,20,255)
    return o
TOM=dict(sombra=(1.28,.84,.98),final=(1.12,.82,1.22),deserto=(.80,1.,1.14),lava=(.88,.90,1.10),cristal=(1.16,.94,1.02),metal=(1.06,1.,.96))
def tinta(f,t):
    c=255*(f[...,:3]/255.)**.84*np.array(TOM.get(t,(1,1,1))); b=(f[...,:3].max(2)<30)[...,None]; return np.dstack([np.where(b,f[...,:3],np.clip(c,0,255)).astype(np.uint8),f[...,3]])
if __name__=='__main__':
    Z=zipfile.ZipFile(D+'d.zip'); N={n.split('images/',1)[-1]:n for n in Z.namelist() if 'images/' in n}; R=[json.loads(l) for l in open(D+'manifest.jsonl')]; le=lambda r:cv2.imdecode(np.frombuffer(Z.read(N[r['file_path'].split('images/',1)[-1]]),np.uint8),-1); CR={}
    for n,p,a,alt in IT:
        c=[r for r in R if p in r['pack_title'] and r['source_member'].split('/')[-1][3:-4]==a]; c.sort(key=lambda r:-r['height'])
        f=next((g for g in (le(r) for r in c) if g is not None and g.ndim==3 and g.shape[2]==4 and (g[...,3]<10).mean()>.05),None)
        if f is None: print('sem',n); continue
        f=recorta(f); cv2.imwrite(S+n+'.png',tinta(estilo(f,18,min(1,(alt-2)/f.shape[0])),n.split('_')[0])); CR[n]=(c[0]['pack_title'],c[0]['author'],c[0]['pack_url'],c[0]['ai_disclosure'])
    G=[r for r in R if 'Rift Garden' in r['pack_title']]
    for t,p in PO.items():
        c=sorted([r for r in R if 'Rift Garden' in r['pack_title'] and r['source_member'].startswith('Rift Garden/Spritesheets/'+p+'-loop')],key=lambda r:r['source_member'])
        F=le(c[0]); n=F.shape[1]//96; F=[F[:,i*96:i*96+96] for i in range(0,n,max(1,n//8))][:8]; m=np.max([f[...,3] for f in F],0); y,x=np.where(m>40); F=[f[y.min():y.max()+1,x.min():x.max()+1] for f in F]; print(t,n,F[0].shape)
        for i,f in enumerate(F): cv2.imwrite(S+f'portal_{t}_{i}.png',estilo(f,20,min(1.,66/f.shape[0]),1.1))
    CR['portais']=(G[0]['pack_title'],G[0]['author'],G[0]['pack_url'],G[0]['ai_disclosure'])
    json.dump(CR,open(S+'creditos.json','w'),ensure_ascii=False,indent=1)

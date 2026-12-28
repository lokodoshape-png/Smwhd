import sys,json,os,re,torch,random,numpy as np,soundfile as sf,time
sys.path.insert(0,'/home/claude/cbx/sp'); torch.set_num_threads(2)
from src.chatterbox.mtl_tts import ChatterboxMultilingualTTS
B='/home/claude/rw/voz/bruto/'; H=json.load(open('/home/claude/rw/jogo/fases/historia.json'))
X={'UM MILHÃO?! MÃE, SAI DA FRENTE DA CÂMERA!':'Um milhão?! Mãe, sai da frente da câmera!','AAAAAAAAH! CORTA! CORTA A TRANSMISSÃO!':'Aaaaaah! Corta! Corta a transmissão!','ENTÃO TOMA CONTEÚDO!':'Então toma conteúdo!'}
def lim(s):
    s=X.get(s,s); s=re.sub(r'^\.\.\.','',s); s=re.sub(r'\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{3,}\b',lambda m:m.group(0).lower(),s); s=s.replace('Pix','Pícs').replace('Wi-Fi','uai-fái').replace('TikTreta','Tik Treta').replace('2019','dois mil e dezenove').replace('chat','tchét').replace('online','onláini').replace('react','riéct'); return s[0].upper()+s[1:]
L=[]
E=[('Opa, opa! Tô caindooooo!',.9),('Selfie!',.6),('Ei! Volta aquiiiii!',.9),('O quêêêêê?!',.95),('Agora é pessoal!',.7),('Ricky World!',.8),('Vamos continuar de onde paramos?',.55),('Tem certeza? Aqui você começa do zero!',.55),('Seja bem-vindo ao Ricky World! Já vamos começar a live!',.6)]
for t,e in E: L.append(('ricky',t,{'Opa, opa! Tô caindooooo!':'Opa, opa! Tô caindoooo!','Selfie!':'Olha a sélfi!','O quêêêêê?!':'O quêêêê?!'}.get(t,t),e))
for c,t in (('tik','Tão todos felizes, né?'),('treta','Isso... é o que veremos.')): L.append((c,t,'Hiii! Tão todos felizes, néééé?' if c=='tik' else 'Hummm... Isso... é o que veremos... hahaha!',1.25))
for t in ['LIXO!','NOOB!','FLOPOU!','RUIM!','CHATO!','PERDEU!']: L.append(('trollzito',t,{'NOOB!':'Nubi!'}.get(t,t.capitalize()),.8))
for t in json.load(open('/home/claude/rw/voz/tutorial.json')): L.append(('ricky',t,lim(t).replace('Submarino','Submarino'),.6))
for k,P in H.items():
    for p in P:
        if p[0]=='fala' and p[1] in('ricky','rickanjo') and p[2]!='...': L.append((p[1],p[2],lim(p[2]),.65 if '!' in p[2] else .5))
json.dump(L,open('/home/claude/rw/voz/ricky.json','w'),ensure_ascii=False,indent=0)
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
if __name__=='__main__':
    M=ChatterboxMultilingualTTS.from_pretrained('cpu'); print('pronto',flush=True); ul=None
    for c,t,x,ex in L:
        o=f'{B}{c}_h{h(t)}.ogg'
        if os.path.exists(o): continue
        r={'trollzito':'trollzito','tik':'moneycoach','treta':'haterzinho'}.get(c,'ricky')
        if ul!=(r,ex): M.prepare_conditionals(f'/home/claude/rw/voz/ref/{r}.wav',exaggeration=ex); ul=(r,ex)
        t0=time.time(); s=h(t)%9999+int(os.environ.get('SEM','0')); torch.manual_seed(s); random.seed(s); np.random.seed(s)
        with torch.inference_mode(): w=M.generate(x,language_id='pt',exaggeration=ex,temperature=.7,cfg_weight=.45).squeeze(0).numpy()
        sf.write(o[:-4]+'_t.ogg',w,M.sr,format='OGG',subtype='VORBIS'); os.rename(o[:-4]+'_t.ogg',o); print(c,x[:40],round(len(w)/M.sr,1),'s em',round(time.time()-t0),flush=True)
    print('FIM',flush=True)

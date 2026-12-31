"""sons e falas do Labs -> ogg do jogo, com o volume igual ao do som antigo (falas: igual à média das falas do Riky)"""
import subprocess,numpy as np,glob,os,re
J='/home/claude/rw/jogo/som/'; A='/home/claude/au15/'; os.makedirs(A+'velho',exist_ok=True)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','44100','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768.
def forte(a,n=4410): r=[np.sqrt((a[i:i+n]**2).mean()) for i in range(0,max(1,len(a)-n),n//4)]; return max(r)
def grava(a,o): subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','44100','-ac','1','-i','-','-c:a','libvorbis','-q:a','5',o],input=(np.clip(a,-1,1)*32767).astype(np.int16).tobytes(),check=True)
def limpa(a,cauda=.02):
    p=np.abs(a).max(); k=np.convolve(np.abs(a),np.ones(220)/220,'same'); q=np.nonzero(k>p*.02)[0]; a=a[max(0,q[0]-60):min(len(a),q[-1]+int(cauda*44100))].copy(); n=min(1200,len(a)); a[-n:]*=np.linspace(1,0,n); a[:44]*=np.linspace(0,1,44); return a
def h(s):
    v=5381
    for c in s: v=(v*33+ord(c))&0xffffffff
    return v
if __name__=='__main__':
    for n in 'mt_fogo_1 mt_gelo_1 mt_raio_0 mt_vento_1 mt_corte_0 mt_luz_1 mt_pedra_1 mt_esmaga_0 fogo_0 gelo_1 raio_1 agua_0 ch_erup_1'.split():
        m,i=n.rsplit('_',1); v=A+'velho/'+m+'.ogg'
        if not os.path.exists(v): os.rename(J+m+'.ogg',v)
        o=le(v); a=limpa(le(A+n+'.mp3')); g=forte(o)/forte(a); g=min(g,.97/np.abs(a).max()) if g*np.abs(a).max()>1.6 else g; a=np.tanh(a*g*1.05)/1.05 if np.abs(a*g).max()>.95 else a*g; grava(a,J+m+'.ogg'); print(m,'%.2f->%.2f s ganho %.2f'%(len(o)/44100,len(a)/44100,g))
    R=[forte(le(f),13230) for f in sorted(glob.glob(J+'voz/ricky_*.ogg'))[:25]]; alvo=float(np.median(R)); print('fala',round(alvo,3))
    F=["UM MILHÃO?! MÃE, OLHA ISSO AQUI!","Opa... tá tudo rodando aqui. Me dá uma mão, chat? Bora mais uma!","É... a live caiu. Mas você ficou, né, gatinho?","Agora esquentou, chat!","Olha a capa do pai!","Tô ligado no duzentos e vinte!","Brrr! Vou gelar geral!","Hater nenhum me arranha!","Modo ninja... ninguém viu nada.","Bora mergulhar, família!","Sai da frente que eu vou quebrar tudo!","Ué, o mundo cresceu ou eu encolhi?","Agora é tamanho família!","Tô nas nuvens, literalmente!","É isso aí, família!","Jogou demais! Clipa isso, chat!","Fase limpa! Deixa o like aí!"]
    for f in F:
        n='v_'+re.sub(r'\W+','_',f).strip('_')[:40]; a=limpa(le(A+n+'.mp3'),.12); g=min(alvo/forte(a,13230),.97/np.abs(a).max()*1.25); a=np.tanh(a*g*1.05)/1.05; grava(a,J+f'voz/ricky_{h(f)}.ogg'); print(f,round(len(a)/44100,2),round(g,2))

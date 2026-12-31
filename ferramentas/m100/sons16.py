from sons15 import *
import numpy as np
for n,v in(('sup_tempestade',.20),('sup_tocha',.16),('sup_nevasca',.17),('sup_terremoto',.30),('sup_furacao',.18),('sup_tsunami',.22),('sup_luz',.13)):
    a=limpa(le(A+n+'_0.mp3'),.05); g=v/forte(a,8820); a=np.tanh(a*g*1.05)/1.05; m=min(len(a),13000); a[-m:]*=np.linspace(1,0,m)**.7; grava(a,J+n+'.ogg'); print(n,round(len(a)/44100,2),round(g,2))
alvo=.191
for f in ["Chuva de like!","Tô pegando fogo!","TEMPESTADE!","Era do gelo!","Mil cortes!","Fortaleza de pedra!","TERREMOTO!","Olha a bomba!","FURACÃO!","TSUNAMI!","Ataque dos minis!","Abre o tempo, São Pedro!"]:
    a=limpa(le(A+'v_'+re.sub(r'\W+','_',f).strip('_')[:40]+'.mp3'),.12); g=min(alvo*1.1/forte(a,13230),.97/np.abs(a).max()*1.3); a=np.tanh(a*g*1.05)/1.05; grava(a,J+f'voz/ricky_{h(f)}.ogg'); print(f,round(len(a)/44100,2))

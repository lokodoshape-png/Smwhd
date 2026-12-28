"""Sons de itens com impacto: feitos na Soundza (IA, uso livre), com um reforco grave na batida e nivelados"""
import subprocess,os,sys,numpy as np
sys.argv=['x']; src=open('/home/claude/rw/tools/sons_soundza.py').read(); exec(src[:src.index("A={n:le")])
D='/home/claude/rw/sza/item93/'
U={'moeda':('cmy6c6csp004508jvhsgas0hy',.55,.62),'poder':('cmy6c6esk004a08jvop46tppz',.8,1.5),'vida':('cmy6c6gv4004g08jvna9l6poc',.74,1.8),'joia':('cmy6c6iwl004m08jv1nfa0jm6',.78,1.35),'item':('cmy6c6kp2004r08jvljdpz7k3',.66,.75),'bandeira':('cmy6c6mnq004v08jvk07hdxfa',.78,1.45),'mola':('cmy6c6of3005008jvw3f7y95e',.72,.6),'pula':('cmy6c6qh7005608jvpg23rhua',.42,.3),'dano':('cmy6c6s4l005c08jvpvwrtrvf',.84,.4),'cura':('cmy6c6ty0005g08jvvqg8uga7',.66,1.),'segredo':('cmy6c6xiq005n08jvrn0rv4lj',.76,1.5),'porta':('cmy6c6zde005t08jvnud5objz',.72,1.1),'confirma':('cmy6c72ju000202l8g8983q78',.55,.4),'bloco':('cmy6c74kl000102nm8p7yig3p',.62,.28),'voo':('cmy6c76g1000502nm23b203y5',.66,.8),'cospe':('cmy6c785r000a02nm9ihj2dgw',.6,.35),'laser':('cmy6c79zp000i02nmks0ruikg',.78,1.1),'agua':('cmy6c7bt2000l02nmtdmjlj0a',.66,.85),'pix':('cmy6c7dus000q02nmccmtzst1',.62,.85),'perde':('cmy6c7fr5000w02nmkbtm5wmv',.7,.85)}
G={'poder':(.3,150,45,.7),'vida':(.2,180,70,.35),'joia':(.28,170,50,.6),'item':(.12,240,90,.4),'bandeira':(.22,150,55,.5),'mola':(.14,260,90,.35),'dano':(.26,170,46,.9),'porta':(.45,110,34,.7),'bloco':(.12,220,80,.55),'laser':(.3,160,44,.5),'agua':(.22,150,50,.45),'moeda':(.05,420,200,.18),'segredo':(.4,100,36,.45)}
for n,(i,v,d) in U.items():
    a=D+n+'.wav'
    if not os.path.exists(a): subprocess.run(['curl','-sL','-o',a,'https://soundza.com/g/'+i],check=True)
    x=fim(le(n),d,min(.35,d*.4))
    if n in G: x=mix((0,x,1.),(0,sub(*G[n][:3]),G[n][3]))
    salva(n,x,v,1.4)
print(len(U))

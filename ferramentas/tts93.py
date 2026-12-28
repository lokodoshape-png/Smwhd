import json,re
D=json.load(open('/home/claude/rw/voz/falas.json'))
R=[('4K','quatro cá'),('404','quatro zero quatro'),('2019','dois mil e dezenove'),('97%','noventa e sete por cento'),('3%','três por cento'),('NÚMERO 1','número um'),('Wi-Fi','uai fai'),('Shadowban','Chédou ban'),('UNFOLLOW','anfólou'),('BotNÉT','botinéti'),('clipe','clipe'),('publi ','públi '),('7','sete'),('Exposed','Ispôuzed'),('LAG','légui'),('PRÉ-LAG','pré-légui'),('HACK','réqui'),('WiFi','uai fai'),('react','riéct'),('link','linque'),('flop','flópi'),('Flopou','Flopou'),('CAPS LOCK','Quépis Lóqui'),('TOP','tópi'),('views','viús'),('Pix','Pix'),('likes','laiques'),('deslike','dislaique'),('dislike','dislaique'),('DISLIKE','dislaique'),('LIVE','láive'),('live','láive'),('lives','láives'),('spam','ispã'),('Print','Prínti'),('SOCORRO','socorro'),('trailer','trêiler')]
def fala(t):
    for a,b in sorted(R,key=lambda z:-len(z[0])): t=re.sub(r'(?<!\w)'+re.escape(a)+r'(?!\w)',b,t)
    o=[]
    for f in re.split(r'(?<=[.!?…])\s+',t):
        if sum(c.isupper() for c in f)>1: f=f.lower()
        f=f.replace('"',''); o.append(f[:1].upper()+f[1:])
    t=' '.join(o); t=re.sub(r'\.\.\.\s*(\w)?',lambda m:', '+(m[1] or '').lower(),t).replace(' ,',',').replace('?,','?').strip(' ,'); return t if t[-1] in '.!?' else t+'.'
T={k:[fala(x).replace('ricky','Ricky').replace('Comentei quem? e','Comentei: quem? E') for x in v] for k,v in D.items()}; json.dump(T,open('/home/claude/rw/voz/tts.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':
    for k,v in T.items(): print(k); print('|'.join(v))

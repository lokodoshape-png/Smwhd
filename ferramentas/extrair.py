"""Separa os elementos do atlas limpo em sprites individuais (RGBA, 2x) com pivô nos pés."""
import cv2,numpy as np
T=cv2.imread('limpo.png',-1)
j=cv2.morphologyEx((T[...,3]>40).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); N,L,S,_=cv2.connectedComponentsWithStats(j)
R=[(0,94),(94,194),(194,256),(256,318),(318,381),(381,442),(442,560),(560,630),(630,695),(695,765),(765,840),(840,940),(940,1024)]
REC={}; VIVO=[]
def pega(lin,x0,x1,so_maior=False):
    """junta todos os pedaços cujo centro cai na faixa (coordenadas do atlas 1x)"""
    a,b=R[lin]; ids=[i for i in range(1,N) if a<=S[i,1]/2+S[i,3]/4<b and x0<=S[i,0]/2+S[i,2]/4<=x1]
    if so_maior: ids=[max(ids,key=lambda i:S[i,4])]
    X0=min(S[i,0] for i in ids); Y0=min(S[i,1] for i in ids); X1=max(S[i,0]+S[i,2] for i in ids); Y1=max(S[i,1]+S[i,3] for i in ids)
    c=T[Y0:Y1,X0:X1].copy(); m=cv2.dilate(np.isin(L[Y0:Y1,X0:X1],ids).astype(np.uint8),np.ones((3,3))); c[...,3]*=m
    REC[id(c)]=(X0,Y0,X1,Y1,c[...,3]); VIVO.append(c); return c
def faixa(lin,xs,**k): return [pega(lin,(a+b)/2-3,(a+b)/2+3,**k) for a,b in xs]
def P(s): return [tuple(map(int,x.split('-'))) for x in s.split()]
def hue(c,d,sat=1,val=1,so=None):
    h=cv2.cvtColor(c[...,:3],cv2.COLOR_BGR2HSV).astype(float); m=np.ones(h.shape[:2],bool)
    if so: m=(((h[...,0]-so[0])%180)<=(so[1]-so[0])%180)&(h[...,1]>70)
    h[...,0]=np.where(m,(h[...,0]+d)%180,h[...,0]); h[...,1]=np.where(m,h[...,1]*sat,h[...,1]); h[...,2]=np.where(m,h[...,2]*val,h[...,2])
    return np.dstack([cv2.cvtColor(h.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR),c[...,3]])
D={}
l0=P('16-58 72-114 126-168 181-224 246-287 295-334 340-380 384-430 442-490 488-536 532-580 578-626 640-681 686-722 726-764 766-805 817-858 864-904 911-946 952-990 1001-1039 1046-1079 1086-1128 1132-1170 1175-1224 1225-1272 1274-1318 1332-1372 1380-1416 1428-1466 1474-1510')
r=faixa(0,l0)
D['ricky_parado']=r[0:4];D['ricky_anda']=r[4:8];D['ricky_corre']=r[8:12];D['ricky_pula']=[r[13],r[14]];D['ricky_cai']=[r[12],r[15]];D['ricky_agacha']=r[16:18];D['ricky_dano']=[r[19]];D['ricky_tonto']=[r[20]];D['ricky_festa']=[r[21],r[22]];D['ricky_rasteja']=r[24:27];D['ricky_escada']=r[27:31]
l1=P('60-109 116-164 173-220 231-282 280-326 326-373 378-421 420-468'); r=faixa(1,l1)
D['dourado_parado']=r[:3];D['dourado_corre']=r[3:6];D['dourado_pula']=[r[6]];D['dourado_cai']=[r[7]]
r=faixa(1,P('481-530 532-581 583-639 642-704 708-770 774-838 842-910')); D['nuvem_plana']=r[3:7]
r=faixa(1,P('924-974 980-1026 1029-1078 1080-1126 1129-1182 1186-1232 1241-1294 1298-1372 1378-1442 1459-1528'),so_maior=True)
D['blindado_parado']=[r[0],r[6]];D['blindado_corre']=[r[1],r[2],r[4],r[5]];D['blindado_pula']=[r[3]];D['blindado_cai']=[r[2]];D['blindado_soco']=[r[7],r[8]]
def ini(nome,lin,pq,gr,cor=None):
    for suf,xs in (('',pq),('G',gr)):
        q=faixa(lin,P(xs)); q[-1]=pega(lin,P(xs)[-1][0],P(xs)[-1][1])
        if cor: q=[cor(c) for c in q]
        D[f'{nome}{suf}_anda']=q[:-1]; D[f'{nome}{suf}_morto']=q[-1:]
ini('cogumelo',2,'8-48 60-98 109-147 158-196 207-248 258-305','328-381 392-446 458-510 523-576 588-639 652-704',None)
ini('besouro',2,'731-776 788-835 847-896 908-956 966-1015 1026-1076','1102-1171 1183-1250 1260-1328 1344-1418 1444-1516')
ini('abelha',3,'10-49 61-100 112-152 163-202 215-254 266-307','335-386 400-453 467-520 534-581 594-636 646-688')
ini('toupeira',3,'732-786 792-842 848-897 902-954 961-1016 1024-1084','1108-1182 1190-1264 1274-1355 1362-1438 1449-1524')
ini('lanterna',4,'16-50 66-101 117-152 166-200 214-252 263-300','338-389 404-454 470-521 538-587 600-646 656-700')
ini('caranguejo',4,'734-780 789-837 848-894 904-958 968-1020 1029-1080','1112-1183 1193-1267 1278-1356 1366-1444 1452-1523')
ini('drone',5,'18-53 68-104 120-156 172-207 218-254 264-298','332-390 404-454 468-522 538-584 600-646 662-701')
ini('vigia',5,'730-778 788-831 844-881 894-930 942-980 993-1030 1042-1080','1101-1181 1189-1264 1274-1356 1364-1439 1445-1527')
r=faixa(6,P('9-115 112-208 210-290 294-386 396-483 487-578 568-666 662-765 782-869 872-956 958-1040 1044-1132 1144-1248 1238-1338 1322-1416 1415-1528'),so_maior=True)
for i,n in enumerate(('guardiao','touro','dragao','imperador')):
    D[n+'_anda']=[r[i*4]];D[n+'_ataca']=[r[i*4+1],r[i*4+2]];D[n+'_morto']=[r[i*4+3]]
r=faixa(7,P('12-53 66-108 122-162 178-218 240-283 312-350 368-410 428-468 488-530 552-594 620-662 673-707 728-764 768-803 806-839 841-876 908-948 961-1000 1050-1109 1154-1266 1302-1366 1418-1474')[:14]+P('908-948 961-1000 1050-1109 1154-1266 1302-1366 1418-1474'))
for n,i in dict(estrela=0,moeda=5,gema_r=6,gema_a=7,gema_v=8,gema_l=9,chave=10,coracao=12,cristal_poder=14,redemoinho=15,vida=16,nuvem_item=17,punho=18,escudo=19).items(): D[n]=[r[i]]
nomes=['colinas','floresta','pedra','deserto','gelo','sombra','lava','ceu','cristal']
xs=[P('10-66 68-120 122-178 186-231 238-288 294-338 350-406 415-453 462-506'),P('520-574 578-630 632-686 690-734 738-798 804-846 854-906 916-954 960-1006'),P('1022-1076 1080-1134 1140-1191 1200-1241 1248-1296 1302-1334 1354-1411 1422-1460 1471-1524')]
xs2=[P('10-66 70-121 124-180 183-230 237-283 296-344 352-408 416-454 461-505'),P('520-574 578-629 631-688 698-736 743-782 790-838 849-905 916-954 960-1006'),P('1022-1076 1080-1134 1136-1189 1196-1243 1246-1287 1293-1342 1354-1411 1422-1460 1472-1522')]
xs3=[P('11-66 69-121 124-180 184-224 229-278 284-345 350-406 415-453 461-506'),None,P('1021-1076 1080-1134 1136-1193 1198-1239 1240-1290 1293-1348 1356-1412 1422-1462 1472-1523')]
for li,X in ((8,xs),(9,xs2),(10,xs3)):
    for k,x in enumerate(X):
        nm=nomes[(li-8)*3+k]
        if x is None:
            D['ceu_deco']=[pega(10,540,552),pega(10,755,765),pega(10,805,815)]; continue
        y0,y1=R[li]
        D[nm+'_tile']=[T[y0*2:y1*2,a*2:b*2].copy() for a,b in x[:3]]
        D[nm+'_deco']=faixa(li,x[3:6]); D[nm+'_escada']=faixa(li,x[7:8]); D[nm+'_espinho']=faixa(li,x[8:9])
r=faixa(11,P('24-99 115-183 201-283 300-382 408-497 526-602 640-705 722-806 830-922 946-1072 1091-1272 1290-1402 1440-1516'))
for i,n in enumerate(['caixa','pedra_bloco','botao_a','botao_v','botao_y','mola','bandeira','porta','portal','ponte','esteira','canhao','cristal_save']): D[n]=[r[i]]
r=faixa(12,P('12-61 160-214 372-424 439-490 504-558 572-636 651-700 717-768 782-826 842-890 904-964 976-1043 1054-1120'))
for i,n in enumerate(['ui_coracao','ui_ricky','ui_moeda','ui_gema','ui_chave','ui_mapa','ui_pausa','ui_ajustes','ui_som','ui_mudo','ui_controle','ui_atlas','ui_mundo']): D[n]=[r[i]]
# reduz o halo dos dourados? mantém: é o efeito da estrela
if __name__=='__main__':
    print(len(D),sum(map(len,D.values())))

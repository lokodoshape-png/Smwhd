#!/usr/bin/env python3
"""Ponte de ida e volta entre fases em texto (cabeçalho chave=valor, linha ---, mapa de letras) e o LDtk (editor de fases 2D, MIT, ldtk.io).
  python3 ldtk_fases.py vai  pasta_fases pasta_ldtk      cria um projeto .ldtk por mundo
  python3 ldtk_fases.py volta pasta_ldtk pasta_fases     traz as fases mexidas de volta (só grava as que mudaram; guarda a anterior em .bak)
  python3 ldtk_fases.py prova pasta_fases                ida e volta em memória: tem de sair idêntico
No LDtk: camada Mapa pinta o terreno; Inimigos e Mecanicas são peças que se arrastam, copiam e apagam; o resto da ficha fica no campo Cabecalho da fase."""
import json,sys,os,re,glob,uuid,hashlib
G=16; V='1.5.3'; NS=uuid.UUID('6f1d7c0e-3f0b-4a53-9a5c-3c1d2f5a7e11')
NOME={'#':'Chao','=':'Plataforma','/':'Rampa_sobe','\\':'Rampa_desce','B':'Tijolo','C':'Caixa','P':'Caixa_P','S':'Pedra','^':'Espinho','~':'Lava','H':'Escada','w':'Agua','c':'Corrente','g':'Gelo','x':'Mato','Y':'Porta','y':'Terminal','R':'Rachada','J':'Terra','m':'Fresta','Z':'Fragil','X':'Portao','b':'Pressao','>':'Esteira_dir','<':'Esteira_esq','u':'Sobe','n':'Fino','f':'Falsa','h':'Chao_f','a':'Pisca_A','e':'Pisca_B','L':'Canhao_esq','r':'Canhao_dir','o':'Moeda','1':'Joia_1','2':'Joia_2','3':'Joia_3','@':'Inicio','G':'Saida','D':'Segredo','K':'Chave','F':'Bandeira','T':'Pedestal','E':'Mola','!':'Jato','M':'Plataforma_lado','V':'Plataforma_sobe','Q':'Plataforma_cai','W':'Roda_gigante'}
COR={'#':'#6B4A2E','=':'#9A6A3C','^':'#E04848','~':'#FF7A1E','w':'#3C8CE0','g':'#9FDFFF','o':'#FFD23C','1':'#5AF07A','2':'#5AC8FF','3':'#FF6AC8','@':'#FFFFFF','G':'#FFE08A','F':'#C85AFF','E':'#FF9AD0'}
iid=lambda *p:str(uuid.uuid5(NS,'|'.join(map(str,p))))
class U:
    n=1
    def t(s): s.n+=1; return s.n-1
def campo(u,nome,tipo,doc=None):
    i,p={'s':('F_String','String'),'t':('F_Text','Multilines'),'i':('F_Int','Int')}[tipo]
    return {"identifier":nome,"doc":doc,"__type":p,"uid":u.t(),"type":i,"isArray":False,"canBeNull":True,"arrayMinLength":None,"arrayMaxLength":None,"editorDisplayMode":"NameAndValue" if nome=='Tipo' else "Hidden","editorDisplayScale":1,"editorDisplayPos":"Above","editorLinkStyle":"StraightArrow","editorDisplayColor":None,"editorAlwaysShow":False,"editorShowInWorld":True,"editorCutLongValues":True,"editorTextSuffix":None,"editorTextPrefix":None,"useForSmartColor":False,"exportToToc":False,"searchable":nome=='Tipo',"min":None,"max":None,"regex":None,"acceptFileTypes":None,"defaultOverride":None,"textLanguageMode":None,"symmetricalRef":False,"autoChainRef":True,"allowOutOfLevelRef":True,"allowedRefs":"OnlySame","allowedRefsEntityUid":None,"allowedRefTags":[],"tilesetUid":None}
def valor(d,v):
    if v is None: real=[]
    elif d['type']=='F_Int': real=[{"id":"V_Int","params":[v]}]
    else: real=[{"id":"V_String","params":[v]}]
    return {"__identifier":d['identifier'],"__type":d['__type'],"__value":v,"__tile":None,"defUid":d['uid'],"realEditorValues":real}
def camada(u,nome,tipo): return {"__type":tipo,"identifier":nome,"type":tipo,"uid":u.t(),"doc":None,"uiColor":None,"gridSize":G,"guideGridWid":0,"guideGridHei":0,"displayOpacity":1,"inactiveOpacity":.6,"hideInList":False,"hideFieldsWhenInactive":True,"canSelectWhenInactive":True,"renderInWorldView":True,"pxOffsetX":0,"pxOffsetY":0,"parallaxFactorX":0,"parallaxFactorY":0,"parallaxScaling":True,"requiredTags":[],"excludedTags":[],"autoTilesKilledByOtherLayerUid":None,"uiFilterTags":[],"useAsyncRender":False,"intGridValues":[],"intGridValuesGroups":[],"autoRuleGroups":[],"autoSourceLayerDefUid":None,"tilesetDefUid":None,"tilePivotX":0,"tilePivotY":0,"biomeFieldUid":None}
def peca(u,nome,cor,w,h,campos): return {"identifier":nome,"uid":u.t(),"tags":[],"exportToToc":False,"allowOutOfBounds":True,"doc":None,"width":w,"height":h,"resizableX":False,"resizableY":False,"minWidth":None,"maxWidth":None,"minHeight":None,"maxHeight":None,"keepAspectRatio":False,"tileOpacity":1,"fillOpacity":.35,"lineOpacity":1,"hollow":False,"color":cor,"renderMode":"Rectangle","showName":False,"tilesetId":None,"tileRenderMode":"FitInside","tileRect":None,"uiTileRect":None,"nineSliceBorders":[],"maxCount":0,"limitScope":"PerLevel","limitBehavior":"MoveLastOne","pivotX":0,"pivotY":0,"fieldDefs":campos}
def inst(d,cx,cy,vals,chave): return {"__identifier":d['identifier'],"__grid":[cx,cy],"__pivot":[0,0],"__tags":[],"__tile":None,"__smartColor":d['color'],"iid":iid('e',chave),"width":d['width'],"height":d['height'],"defUid":d['uid'],"px":[cx*G,cy*G],"fieldInstances":[valor(f,vals.get(f['identifier'])) for f in d['fieldDefs']],"__worldX":cx*G,"__worldY":cy*G}
NUM=r'-?\d+(?:\.\d+)?'
def desloca(s,dx,dy): # engenho: tipo:col:lin[:extra]. Mover a peça move tudo que ela carrega
    if not dx and not dy: return s
    u=s.split(':'); k=u[0]; f=lambda v,d:('%g'%(float(v)+d)) if '.' in v else str(int(v)+d)
    if k in('notas','troca'): u[3]=' '.join(','.join([f(c.split(',')[0],dx),f(c.split(',')[1],dy)]+c.split(',')[2:]) for c in u[3].split(' ')); return ':'.join(u)
    u[1]=f(u[1],dx); u[2]=f(u[2],dy)
    if k in('balanca','espelho'): u[3]=f(u[3],dx); u[4]=f(u[4],dy)
    if k=='roda': u[3]=' '.join(','.join([f(c.split(',')[0],dx),f(c.split(',')[1],dy)]) for c in u[3].split(' '))
    return ':'.join(u)
def lugar(s): u=s.split(':'); return tuple(int(float(v)) for v in (u[3].split(' ')[0].split(',')[:2] if u[0] in('notas','troca') else u[1:3]))
def vai(fases,nome): # fases: {id: texto}
    u=U(); letras=sorted({c for t in fases.values() for c in t.split('\n---\n',1)[1]}-{'\n'}|set(NOME)|{'.',' '},key=lambda c:('. '.find(c)<0,list(NOME).index(c) if c in NOME else 99,c)); vz=[c for c in letras if c in '. ']; cod={c:(i if c!='.' else 0) for i,c in enumerate(['.']+[c for c in letras if c!='.'])}
    lm=camada(u,'Mapa','IntGrid'); lm['intGridValues']=[{"value":v,"identifier":(NOME.get(c) or ('Ceu' if c==' ' else 'Letra_%d'%ord(c))),"color":COR.get(c,'#'+hashlib.sha256(c.encode()).hexdigest()[:6].upper()),"tile":None,"groupUid":0} for c,v in cod.items() if v]
    di=peca(u,'Inimigo','#FF5050',G,G*2,[campo(u,'Tipo','s'),campo(u,'Extra','s'),campo(u,'Ordem','i')]); dm=peca(u,'Mecanica','#50D0FF',G,G,[campo(u,'Tipo','s'),campo(u,'Dados','s'),campo(u,'Ordem','i')]); li=camada(u,'Inimigos','Entities'); le=camada(u,'Mecanicas','Entities'); fc=campo(u,'Cabecalho','t','Ficha da fase. As linhas [[...]] marcam onde entram as peças.'); fl=campo(u,'Codigos','t'); LV=[]; y0=0
    for id in sorted(fases,key=lambda s:[int(x) if x.isdigit() else x for x in re.split(r'(\d+)',s)]):
        h,m=fases[id].split('\n---\n',1); fim='' ; L=m.split('\n'); W=max(map(len,L)); H=len(L); hl=[]; I=[]; E=[]; cur=[len(l) for l in L]
        for l in h.split('\n'):
            a=l[8:].split(' ') if l.startswith('inimigo=') else None
            if a and len(a)>=3 and re.fullmatch(NUM,a[1]) and re.fullmatch(NUM,a[2]): cx,cy=int(float(a[1])),int(float(a[2])); I.append(inst(di,cx,cy,dict(Tipo=a[0],Extra=json.dumps([a[1],a[2],cx,cy,*a[3:]]),Ordem=len(I)),f'{id}i{len(I)}')); hl.append(f'[[inimigo {len(I)-1}]]')
            elif l.startswith('engenhos='):
                for z in l[9:].split(';'): cx,cy=lugar(z); E.append(inst(dm,cx,cy,dict(Tipo=z.split(':')[0],Dados=json.dumps([z,cx,cy]),Ordem=len(E)),f'{id}m{len(E)}'))
                hl.append('[[mecanicas]]')
            else: hl.append(l)
        uid=u.t(); lv={"identifier":'Fase_'+id.replace('-','_'),"iid":iid('l',id),"uid":uid,"worldX":0,"worldY":y0,"worldDepth":0,"pxWid":W*G,"pxHei":H*G,"__bgColor":"#40465B","bgColor":None,"useAutoIdentifier":False,"bgRelPath":None,"bgPos":None,"bgPivotX":.5,"bgPivotY":.5,"__smartColor":"#ADADB5","__bgPos":None,"externalRelPath":None,"fieldInstances":[valor(fc,'\n'.join(hl)),valor(fl,json.dumps(cur))],"__neighbours":[]}; y0+=H*G+64
        def li_(d,**k): return {"__identifier":d['identifier'],"__type":d['type'],"__cWid":W,"__cHei":H,"__gridSize":G,"__opacity":1,"__pxTotalOffsetX":0,"__pxTotalOffsetY":0,"__tilesetDefUid":None,"__tilesetRelPath":None,"iid":iid('c',id,d['identifier']),"levelId":uid,"layerDefUid":d['uid'],"pxOffsetX":0,"pxOffsetY":0,"visible":True,"optionalRules":[],"intGridCsv":[],"autoLayerTiles":[],"seed":int(hashlib.sha256((id+d['identifier']).encode()).hexdigest()[:6],16),"overrideTilesetUid":None,"gridTiles":[],"entityInstances":[],**k}
        for o in I+E: o['__worldY']+=lv['worldY']
        lv['layerInstances']=[li_(le,entityInstances=E),li_(li,entityInstances=I),li_(lm,intGridCsv=[cod[c] for l in L for c in l.ljust(W,'.')])]; LV.append(lv)
    return {"__header__":{"fileType":"LDtk Project JSON","app":"LDtk","doc":"https://ldtk.io/json","schema":"https://ldtk.io/files/JSON_SCHEMA.json","appAuthor":"Sebastien 'deepnight' Benard","appVersion":V,"url":"https://ldtk.io"},"iid":iid('p',nome),"jsonVersion":V,"appBuildId":0,"nextUid":u.n,"identifierStyle":"Free","toc":[],"worldLayout":"Free","worldGridWidth":256,"worldGridHeight":256,"defaultLevelWidth":3200,"defaultLevelHeight":640,"defaultPivotX":0,"defaultPivotY":0,"defaultGridSize":G,"defaultEntityWidth":G,"defaultEntityHeight":G,"bgColor":"#2B2D3A","defaultLevelBgColor":"#40465B","minifyJson":True,"externalLevels":False,"exportTiled":False,"simplifiedExport":False,"imageExportMode":"None","exportLevelBg":True,"pngFilePattern":None,"backupOnSave":True,"backupLimit":10,"backupRelPath":None,"levelNamePattern":"Fase_%idx","tutorialDesc":"Mapa pinta o terreno. Inimigos e Mecanicas se arrastam. Salve e mande o arquivo de volta.","customCommands":[],"flags":[],"defs":{"layers":[le,li,lm],"entities":[di,dm],"tilesets":[],"enums":[],"externalEnums":[],"levelFields":[fc,fl]},"levels":LV,"worlds":[],"dummyWorldIid":iid('w',nome)}
def volta(p): # projeto -> {id: texto}
    lm=next(d for d in p['defs']['layers'] if d['identifier']=='Mapa'); inv={v:k for k,v in {**NOME,' ':'Ceu'}.items()}; de={0:'.'}
    for v in lm['intGridValues']: n=v['identifier']; de[v['value']]=inv.get(n) or chr(int(n.split('_')[1]))
    R={}
    for lv in p['levels']:
        id=lv['identifier'][5:].replace('_','-'); F={f['__identifier']:f['__value'] for f in lv['fieldInstances']}; C={c['__identifier']:c for c in lv['layerInstances']}; m=C['Mapa']; W=m['__cWid']; csv=m['intGridCsv']; cur=json.loads(F.get('Codigos') or '[]'); L=[]
        for y in range(m['__cHei']):
            l=''.join(de[v] for v in csv[y*W:y*W+W]); n=cur[y] if y<len(cur) else W; L.append(l[:n] if not l[n:].strip('.') else l)
        v=lambda o:{f['__identifier']:f['__value'] for f in o['fieldInstances']}; ins={}; novos=[]; mec=[]
        for o in C['Inimigos']['entityInstances']:
            f=v(o); cx,cy=o['px'][0]//G,o['px'][1]//G; a=json.loads(f['Extra']) if f.get('Extra') else [str(cx),str(cy),cx,cy]; s=lambda t,d:t if not d else ('%g'%(float(t)+d)); li=f"inimigo={' '.join([f['Tipo'] or 'sapo',s(a[0],cx-a[2]),s(a[1],cy-a[3]),*a[4:]])}"
            if f.get('Ordem') is None or f['Ordem'] in ins: novos.append(li)
            else: ins[f['Ordem']]=li
        for o in C['Mecanicas']['entityInstances']:
            f=v(o); cx,cy=o['px'][0]//G,o['px'][1]//G; z,a,b=json.loads(f['Dados']) if f.get('Dados') else (f"{f['Tipo']}:{cx}:{cy}",cx,cy); mec.append((999 if f.get('Ordem') is None else f['Ordem'],desloca(z,cx-a,cy-b)))
        mec=[z for _,z in sorted(mec,key=lambda t:t[0])]; H=[]; usou=False; ult=None
        for l in (F.get('Cabecalho') or '').split('\n'):
            q=re.fullmatch(r'\[\[inimigo (\d+)\]\]',l)
            if q:
                if int(q.group(1)) in ins: H.append(ins[int(q.group(1))])
                ult=len(H)
            elif l=='[[mecanicas]]':
                usou=True
                if mec: H.append('engenhos='+';'.join(mec))
            else: H.append(l)
        if novos: k=ult if ult is not None else len(H); H[k:k]=novos
        if mec and not usou: H.append('engenhos='+';'.join(mec))
        R[id]='\n'.join(H)+'\n---\n'+'\n'.join(L)
    return R
def le(p): return {os.path.basename(f)[:-4]:open(f,encoding='utf-8').read() for f in glob.glob(os.path.join(p,'*.txt')) if '\n---\n' in open(f,encoding='utf-8').read()}
def grupos(F): D={}; [D.setdefault(k.split('-')[0] if '-' in k else 'extras',{}).__setitem__(k,v) for k,v in F.items()]; return D
if __name__=='__main__':
    op=sys.argv[1] if len(sys.argv)>1 else ''
    if op=='vai':
        F=le(sys.argv[2]); os.makedirs(sys.argv[3],exist_ok=True)
        for g,S in grupos(F).items(): n=f'Mundo {int(g):02d}' if g.isdigit() else 'Extras'; json.dump(vai(S,n),open(os.path.join(sys.argv[3],n+'.ldtk'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(n,len(S),'fases')
    elif op=='volta':
        n=0
        for f in sorted(glob.glob(os.path.join(sys.argv[2],'*.ldtk'))):
            for id,t in volta(json.load(open(f,encoding='utf-8'))).items():
                d=os.path.join(sys.argv[3],id+'.txt'); a=open(d,encoding='utf-8').read() if os.path.exists(d) else None
                if a!=t:
                    if a is not None: open(d+'.bak','w',encoding='utf-8').write(a)
                    open(d,'w',encoding='utf-8').write(t); n+=1; print('mudou',id)
        print(n,'fases mudaram')
    elif op=='prova':
        F=le(sys.argv[2]); ruim=[]
        for g,S in grupos(F).items(): R=volta(json.loads(json.dumps(vai(S,g)))); ruim+=[k for k in S if R.get(k)!=S[k]]
        print('ida e volta:',len(F)-len(ruim),'de',len(F),'idênticas',ruim[:8]); sys.exit(1 if ruim else 0)
    else: print(__doc__)

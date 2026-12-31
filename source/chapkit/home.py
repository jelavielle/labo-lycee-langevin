import json
CH=[
(1,'matiere','Réactions acide-base',[('Mesurer un pH, diluer une solution','labs/ph-dilution.html')]),
(2,'matiere','Méthodes d’analyse physique',[('Spectrophotométrie (Beer-Lambert)','labs/spectrophotometrie.html'),('Conductimétrie (Kohlrausch)','labs/conductimetrie.html')]),
(3,'matiere','Méthodes d’analyse chimique',[('Titrage pH-métrique','labs/titrage-ph.html'),('Titrage conductimétrique','labs/titrage-conductimetrique.html'),('Titrage colorimétrique : choisir son indicateur','labs/titrage-colorimetrique.html'),('Titrage d’oxydoréduction','labs/titrage-redox.html')]),
(4,'matiere','Radioactivité',[('Décroissance radioactive et demi-vie','labs/radioactivite.html')]),
(5,'matiere','Évolution temporelle d’une transformation',[('Suivi cinétique et t½','labs/cinetique-suivi.html'),('Facteurs cinétiques','labs/cinetique-facteurs.html')]),
(6,'mouvement','Cinématique du point',[('Chronophotographie : vitesse et accélération','labs/chronophotographie.html')]),
(7,'mouvement','Forces et champ uniforme',[('Plan incliné : deuxième loi de Newton','labs/plan-incline.html'),('Tir parabolique','labs/tir-parabolique.html'),('Particule chargée dans un champ électrique','labs/particule-chargee.html')]),
(8,'mouvement','Lois de Kepler',[('Orbites et lois de Kepler','labs/kepler.html')]),
(9,'matiere','Évolution spontanée d’un système',[('Pile Daniell','labs/pile-daniell.html'),('Électrolyse','labs/electrolyse.html')]),
(10,'matiere','Force des acides et des bases',[('Diagramme de distribution et pKi','labs/diagramme-distribution.html')]),
(11,'ondes','Ondes mécaniques et lumineuses',[('Effet Doppler','labs/doppler.html'),('Diffraction','labs/diffraction.html'),('Interférences','labs/interferences.html')]),
(12,'matiere','Structure et optimisation en chimie organique',[('Optimiser une synthèse','labs/synthese-ester.html')]),
(13,'energie','Thermodynamique',[('Calorimétrie','labs/calorimetrie.html'),('Loi de Newton : refroidissement','labs/loi-newton.html')]),
(14,'ondes','Dynamique d’un système électrique',[('Charge d’un condensateur','labs/rc.html#charge'),('Décharge d’un condensateur','labs/rc.html#decharge'),('Charge et décharge en 3D','labs/rc-3d.html#charge'),('Capteur capacitif','labs/capteur-capacitif.html')]),
(15,'ondes','Lunette astronomique',[('Lunette afocale et grossissement','labs/lunette.html')]),
(16,'ondes','La lumière : un flux de photons',[('Effet photoélectrique','labs/photoelectrique.html'),('Panneau photovoltaïque','labs/panneau-pv.html')]),
(17,'mouvement','Mécanique des fluides',[('Poussée d’Archimède','labs/archimede.html'),('Vidange : relation de Bernoulli','labs/vidange-bernoulli.html')])]
PAGES={n:f'chapitres/ch{n:02d}.html' for n in range(1,18)}
import os
P1=[(1,'matiere','La mole'),(2,'matiere','Tableau d’avancement et dosage par étalonnage'),(3,'matiere','Oxydoréduction et titrage'),(4,'ondes','Vision et couleurs'),(5,'ondes','Modèle ondulatoire et particulaire de la lumière'),(6,'ondes','Lentilles minces'),(7,'matiere','Structure et polarité des molécules'),(8,'matiere','Composés organiques'),(9,'ondes','Ondes mécaniques'),(10,'mouvement','Mouvement d’un système'),(11,'energie','Énergie mécanique'),(12,'matiere','Combustion et énergie chimique'),(13,'matiere','Cohésion et solubilité'),(14,'matiere','Synthèse organique'),(15,'mouvement','Interactions et champs'),(16,'energie','Énergie électrique'),(17,'mouvement','Fluides au repos')]
L1={2:[('Spectrophotométrie (Beer-Lambert)','labs/spectrophotometrie.html')],3:[('Titrage colorimétrique','labs/titrage-colorimetrique.html'),('Titrage d’oxydoréduction','labs/titrage-redox.html')],6:[('Lunette astronomique (deux lentilles)','labs/lunette.html')],10:[('Chronophotographie','labs/chronophotographie.html'),('Plan incliné','labs/plan-incline.html'),('Tir parabolique','labs/tir-parabolique.html')],11:[('Plan incliné et énergie','labs/plan-incline.html')],12:[('Calorimétrie','labs/calorimetrie.html')],14:[('Synthèse d’un ester','labs/synthese-ester.html')],15:[('Particule chargée dans un champ uniforme','labs/particule-chargee.html')],16:[('Panneau photovoltaïque','labs/panneau-pv.html')],17:[('Poussée d’Archimède','labs/archimede.html')]}
P2=[(1,'matiere','Corps purs et mélanges'),(2,'matiere','Solutions aqueuses'),(3,'mouvement','Décrire un mouvement'),(4,'mouvement','Modéliser une action mécanique'),(5,'matiere','Les atomes'),(6,'matiere','Structure électronique et stabilité'),(7,'matiere','Compter et transformer la matière'),(8,'ondes','Le son'),(9,'ondes','Optique'),(10,'ondes','Signaux électriques')]
L2={3:[('Chronophotographie','labs/chronophotographie.html')],4:[('Plan incliné : les forces','labs/plan-incline.html')]}
import re as _re
def acts(page):
    if not page or not os.path.exists('../site/'+page):return []
    if page in MAN:return acts_m(page)
    s=open('../site/'+page).read();out=[]
    titles=_re.findall(r"title:'([^']+)',kick:'Paillasse",s);ti=0
    for tid,lab,ty in _re.findall(r"\{id:'([\w-]+)',label:'([^']+)',type:'(\w+)'",s):
        lab=_re.sub(r'\s*[🖐🎲]','',lab).strip()
        if tid=='alea':continue
        if ty=='slides' and tid!='cours':out.append(('anim','Animation : '+lab,page+'#'+tid))
        elif ty=='exo':out.append(('exo',lab,page+'#'+tid))
        elif ty=='manip':out.append(('manip','Paillasse : '+(titles[ti] if ti<len(titles) else lab),page+'#'+tid));ti+=1
        elif ty=='bench':out.append(('manip','Paillasse : préparer une solution par dilution',page+'#'+tid))
    if "id:'alea'" in s or 'addDrills' in s:out.append(('exo','Entraîne-toi : exercices à valeurs aléatoires',page+'#alea'))
    seen=set();res=[]
    for k,l,u in out:
        if u in seen:continue
        seen.add(u);res.append([k,l,u])
    order={'anim':0,'manip':1,'exo':2};res.sort(key=lambda x:order[x[0]])
    return res
def _dj(lv):
    p=f'../chapkit/docs_{lv}.json'
    return json.load(open(p)) if os.path.exists(p) else {}
def lvl(P,L,folder):
    DJ=_dj(folder)
    return [{'n':n,'th':th,'t':t,'labs':L.get(n,[]),'page':(f'{folder}/ch{n:02d}.html' if os.path.exists(f'../site/{folder}/ch{n:02d}.html') else None),'acts':acts(f'{folder}/ch{n:02d}.html'),'docs':dz(folder,n,DJ.get(str(n),[])),'ece':[]} for n,th,t in P]

S1=[('pcm',1,'matiere','Mesure et incertitudes'),('pcm',2,'matiere','Structure des molécules et interactions'),('pcm',3,'matiere','Molécules organiques et chiralité'),('pcm',4,'matiere','Solvants, solutés et solutions'),('pcm',5,'matiere','Acides et bases'),('pcm',6,'matiere','Cinétique d’une transformation'),('pcm',7,'mouvement','Décrire un mouvement'),('pcm',8,'mouvement','Lois de Newton, frottements et viscosité'),('pcm',9,'energie','Énergie cinétique, travail et puissance'),('pcm',10,'ondes','Ondes mécaniques et sonores'),('pcm',11,'ondes','Ondes électromagnétiques et photons'),
 ('spcl',1,'matiere','Sécurité au laboratoire et chimie verte'),('spcl',2,'matiere','Synthèse d’un composé organique'),('spcl',3,'matiere','Réactions de synthèse'),('spcl',4,'matiere','Analyses physico-chimiques'),('spcl',5,'matiere','Dosages par étalonnage'),('spcl',6,'matiere','Dosages par titrage'),('spcl',7,'ondes','Image, couleur et vision'),('spcl',8,'ondes','Lentilles minces et focométrie'),('spcl',9,'ondes','L’appareil photographique numérique'),('spcl',10,'energie','Instruments et chaîne de mesure'),('spcl',11,'energie','Régulation tout ou rien')]
LS1={('pcm',5):[('Mesurer un pH, diluer une solution','labs/ph-dilution.html'),('Diagramme de distribution','labs/diagramme-distribution.html')],('pcm',6):[('Suivi cinétique et t½','labs/cinetique-suivi.html'),('Facteurs cinétiques','labs/cinetique-facteurs.html')],('pcm',7):[('Chronophotographie','labs/chronophotographie.html')],('pcm',8):[('Plan incliné','labs/plan-incline.html'),('Tir parabolique','labs/tir-parabolique.html')],('pcm',9):[('Plan incliné et énergie','labs/plan-incline.html')],('spcl',2):[('Synthèse d’un ester','labs/synthese-ester.html')],('spcl',5):[('Spectrophotométrie (Beer-Lambert)','labs/spectrophotometrie.html')],('spcl',6):[('Titrage pH-métrique','labs/titrage-ph.html'),('Titrage colorimétrique','labs/titrage-colorimetrique.html')],('spcl',8):[('Lunette astronomique (deux lentilles)','labs/lunette.html')]}
S2=[('pcm',1,'matiere','Stéréochimie'),('pcm',2,'matiere','Acides et bases en solution aqueuse'),('pcm',3,'matiere','Oxydoréduction et piles'),('pcm',4,'matiere','Cinétique chimique'),('pcm',5,'matiere','Radioactivité'),('pcm',6,'mouvement','Mouvements et interactions'),('pcm',7,'energie','Énergie mécanique'),('pcm',8,'energie','Énergie chimique'),('pcm',9,'energie','Énergie électrique'),('pcm',10,'ondes','Énergie et ondes'),
 ('spcl',1,'matiere','Dosages : pH-métrie, conductimétrie, potentiométrie'),('spcl',2,'matiere','Solubilité et précipitation'),('spcl',3,'matiere','Synthèses et spectroscopies'),('spcl',4,'matiere','Mécanismes et stéréochimie'),('spcl',5,'ondes','Oscillateurs et ondes'),('spcl',6,'ondes','Des ondes pour mesurer'),('spcl',7,'ondes','Des ondes pour observer'),('spcl',8,'ondes','Transmettre et stocker l’information'),('spcl',9,'energie','Régulation'),('spcl',10,'energie','Transferts thermiques'),('spcl',11,'mouvement','Fluides et distillation')]
SI2=[('c',1,'energie','Puissance et énergie'),('c',2,'energie','Conduction et résistance thermique'),('c',3,'energie','Changements d’état et transferts thermiques'),('c',4,'energie','Énergie transportée par la lumière'),('c',5,'mouvement','Énergie mécanique et rotation'),('c',6,'mouvement','Principe fondamental de la dynamique et forces de frottement'),('c',7,'matiere','Transformation chimique et générateurs électriques'),('c',8,'matiere','Réactions acido-basiques'),('c',9,'matiere','Combustion et énergie thermique'),('c',10,'ondes','Notions d’onde'),('c',11,'ondes','Ondes sonores'),('c',12,'ondes','Ondes électromagnétiques et transmission d’informations'),('c',13,'energie','Signaux et énergie électrique'),('c',14,'matiere','Radioactivité et décroissance radioactive'),('c',15,'energie','Énergie nucléaire'),('c',16,'energie','Transport d’électricité'),('c',17,'mouvement','Statique des fluides')]
SI1=[('c',1,'mouvement','Mesure et incertitudes'),('c',2,'energie','L’énergie et ses enjeux'),('c',3,'matiere','Énergie chimique et combustions'),('c',4,'energie','Circuits électriques en courant continu'),('c',5,'energie','Signaux électriques périodiques'),('c',6,'energie','Énergie interne et transferts thermiques'),('c',7,'mouvement','Mouvements et forces'),('c',8,'mouvement','Énergie mécanique'),('c',9,'energie','Énergie transportée par la lumière'),('c',10,'matiere','Matériaux et organisation de la matière'),('c',11,'matiere','Solutions et sécurité au laboratoire'),('c',12,'matiere','Oxydoréduction, corrosion et piles'),('c',13,'ondes','Notion d’onde'),('c',14,'ondes','Ondes sonores'),('c',15,'ondes','Ondes électromagnétiques')]
LSI1={('c',2):[('Panneau photovoltaïque','labs/panneau-pv.html')],('c',3):[('Calorimétrie','labs/calorimetrie.html')],('c',4):[('Charge d’un condensateur','labs/rc.html#charge')],('c',6):[('Calorimétrie','labs/calorimetrie.html'),('Loi de Newton : refroidissement','labs/loi-newton.html')],('c',7):[('Chronophotographie','labs/chronophotographie.html'),('Tir parabolique','labs/tir-parabolique.html')],('c',8):[('Plan incliné et énergie','labs/plan-incline.html')],('c',9):[('Panneau photovoltaïque','labs/panneau-pv.html'),('Effet photoélectrique','labs/photoelectrique.html')],('c',11):[('Mesurer un pH, diluer une solution','labs/ph-dilution.html')],('c',12):[('Pile Daniell','labs/pile-daniell.html'),('Électrolyse','labs/electrolyse.html')],('c',14):[('Effet Doppler','labs/doppler.html')]}
LSI={('c', 1): [('Panneau photovoltaïque', 'labs/panneau-pv.html')], ('c', 2): [('Calorimétrie', 'labs/calorimetrie.html'), ('Loi de Newton : refroidissement', 'labs/loi-newton.html')], ('c', 3): [('Calorimétrie', 'labs/calorimetrie.html')], ('c', 4): [('Panneau photovoltaïque', 'labs/panneau-pv.html'), ('Effet photoélectrique', 'labs/photoelectrique.html')], ('c', 5): [('Plan incliné et énergie', 'labs/plan-incline.html')], ('c', 6): [('Chronophotographie', 'labs/chronophotographie.html'), ('Tir parabolique', 'labs/tir-parabolique.html')], ('c', 7): [('Pile Daniell', 'labs/pile-daniell.html'), ('Électrolyse', 'labs/electrolyse.html')], ('c', 8): [('Mesurer un pH, diluer une solution', 'labs/ph-dilution.html'), ('Titrage pH-métrique', 'labs/titrage-ph.html')], ('c', 9): [('Calorimétrie', 'labs/calorimetrie.html')], ('c', 11): [('Effet Doppler', 'labs/doppler.html')], ('c', 12): [('Effet photoélectrique', 'labs/photoelectrique.html')], ('c', 13): [('Charge d’un condensateur','labs/rc.html#charge'),('Décharge d’un condensateur','labs/rc.html#decharge')], ('c', 14): [('Décroissance radioactive et demi-vie', 'labs/radioactivite.html')], ('c', 15): [('Décroissance radioactive et demi-vie', 'labs/radioactivite.html')], ('c', 17): [('Poussée d’Archimède', 'labs/archimede.html')]}
LS2={('pcm', 2): [('Mesurer un pH, diluer une solution', 'labs/ph-dilution.html'), ('Diagramme de distribution', 'labs/diagramme-distribution.html')], ('pcm', 3): [('Pile Daniell', 'labs/pile-daniell.html'), ('Électrolyse', 'labs/electrolyse.html')], ('pcm', 4): [('Suivi cinétique et t½', 'labs/cinetique-suivi.html'), ('Facteurs cinétiques', 'labs/cinetique-facteurs.html')], ('pcm', 5): [('Décroissance radioactive et demi-vie', 'labs/radioactivite.html')], ('pcm', 6): [('Tir parabolique', 'labs/tir-parabolique.html'), ('Particule chargée dans un champ uniforme', 'labs/particule-chargee.html')], ('pcm', 7): [('Plan incliné et énergie', 'labs/plan-incline.html')], ('pcm', 8): [('Calorimétrie', 'labs/calorimetrie.html')], ('pcm', 9): [('Panneau photovoltaïque', 'labs/panneau-pv.html')], ('pcm', 10): [('Effet photoélectrique', 'labs/photoelectrique.html')], ('spcl', 1): [('Titrage pH-métrique', 'labs/titrage-ph.html'), ('Titrage conductimétrique', 'labs/titrage-conductimetrique.html'), ('Titrage d’oxydoréduction', 'labs/titrage-redox.html')], ('spcl', 3): [('Synthèse d’un ester', 'labs/synthese-ester.html'), ('Spectrophotométrie (Beer-Lambert)', 'labs/spectrophotometrie.html')], ('spcl', 6): [('Diffraction', 'labs/diffraction.html'), ('Interférences', 'labs/interferences.html'), ('Effet Doppler', 'labs/doppler.html')], ('spcl', 7): [('Lunette astronomique (deux lentilles)', 'labs/lunette.html')], ('spcl', 10): [('Calorimétrie', 'labs/calorimetrie.html'), ('Loi de Newton : refroidissement', 'labs/loi-newton.html')], ('spcl', 11): [('Vidange : relation de Bernoulli', 'labs/vidange-bernoulli.html'), ('Poussée d’Archimède', 'labs/archimede.html')], ('pcm', 1): [], ('spcl', 4): [], ('spcl', 2): [('Conductimétrie (Kohlrausch)', 'labs/conductimetrie.html')]}
LBT={('c',6):[('Charge d’un condensateur','labs/rc.html#charge'),('Décharge d’un condensateur','labs/rc.html#decharge')],('c',7):[('Charge d’un condensateur','labs/rc.html#charge'),('Décharge d’un condensateur','labs/rc.html#decharge')],('c',8):[('Charge d’un condensateur','labs/rc.html#charge'),('Décharge d’un condensateur','labs/rc.html#decharge')]}
SB=[('c',0,'mouvement','Unités, formules littérales et applications numériques'),('c',1,'mouvement','Mesures et incertitudes'),('c',2,'energie','Systèmes électriques en régime continu'),('c',3,'ondes','Caractéristiques et représentations temporelles de signaux'),('c',4,'ondes','Représentations fréquentielles de signaux, systèmes filtrants'),('c',5,'energie','Puissance d’un signal variable, niveaux de puissance, rapport signal sur bruit'),('c',6,'energie','Impédances électriques, adaptations d’impédances'),('c',7,'ondes','Transmittance isochrone (fonction de transfert)'),('c',8,'ondes','Diagramme de Bode d’un système linéaire'),('c',9,'energie','Systèmes comportant un ALI'),('c',10,'ondes','Numérisation d’une tension')]
VID=json.load(open('../chapkit/videos_counts.json')) if os.path.exists('../chapkit/videos_counts.json') else {}
PAJ=json.load(open('../chapkit/physalea.json'))
FLC=json.load(open('../chapkit/flash_counts.json')) if os.path.exists('../chapkit/flash_counts.json') else {}
DISPO=json.load(open('../chapkit/dispo.json')) if os.path.exists('../chapkit/dispo.json') else {}
def dz(lv,n,L):
    D=DISPO.get(lv,{})
    return [d[:2]+([D.get(d[1].split('/')[-1]) or D.get(str(n))] if (D.get(d[1].split('/')[-1]) or D.get(str(n))) else []) for d in L]
LOCK={d[1].replace('docs/',''):d[2] for lv,src in (('terminale','docs_terminale.json'),('bts','docs_bts.json'),('premiere','docs_premiere.json'),('seconde','docs_seconde.json'),('sti2','docs_sti2.json')) if os.path.exists('../chapkit/'+src) for n,L in json.load(open('../chapkit/'+src)).items() for d in dz(lv,n,L) if len(d)>2}
DOCB=json.load(open('../chapkit/docs_bts.json')) if os.path.exists('../chapkit/docs_bts.json') else {}
_MP=[q for q in ['../site/stl-manifest.json','../chapkit/stl-manifest.json'] if os.path.exists(q)]
MAN=json.load(open(_MP[0])) if _MP else {}
def acts_m(page):
    out=[]
    for tid,lab,ty,ti in MAN.get(page,[]):
        lab=_re.sub(r'\s*[🖐🎲]','',lab).strip()
        if tid=='alea':out.append(('exo','Entraîne-toi : exercices à valeurs aléatoires',page+'#alea'));continue
        if ty=='slides' and tid!='cours':out.append(('anim','Animation : '+lab,page+'#'+tid))
        elif ty=='exo':out.append(('exo',lab,page+'#'+tid))
        elif ty=='manip':out.append(('manip','Paillasse : '+(ti or lab),page+'#'+tid))
        elif ty=='bench':out.append(('manip','Paillasse : préparer une solution par dilution',page+'#'+tid))
    order={'anim':0,'manip':1,'exo':2};out.sort(key=lambda x:order[x[0]]);return [list(x) for x in out]
def lvls(P,L,folder,dj=None,lk=None):
    r=[]
    for fam,n,th,t in P:
        pg=f'{folder}/{fam}{n:02d}.html';ok=os.path.exists('../site/'+pg)
        r.append({'n':n,'fam':fam,'th':th,'t':t,'labs':L.get((fam,n),[]),'page':pg if ok else None,'acts':acts_m(pg) if ok else [],'ece':(ECES.get((fam,n),[]) if folder=='terminale-stl' else []),**({'docs':dz(lk,f'{fam}{n:02d}',dj.get(f'{fam}{n:02d}',[]))} if dj is not None else {})})
    return r
TH={'matiere':'Constitution et transformations de la matière','mouvement':'Mouvement et interactions','energie':'L’énergie : conversions et transferts','ondes':'Ondes et signaux'}
_EL=json.load(open('../chapkit/ece_list.json'))
ECEL=[(e['label'],e['href'],[int(x) for x in _re.findall(r'\d+',e['ch'])]) for e in _EL if e['lv']=='tspe']
ECES={}
for e in _EL:
    if e['lv']=='tstl':
        mm=_re.match(r'(\w+) (\d+)',e['ch']);ECES.setdefault((mm.group(1).lower(),int(mm.group(2))),[]).append([e['label'],e['href']])
NTS=len(ECEL);NST=sum(len(v) for v in ECES.values())
DOCS=json.load(open('../chapkit/docs_terminale.json')) if os.path.exists('../chapkit/docs_terminale.json') else {}
data={'terminale':[{'n':n,'th':th,'t':t,'labs':l,'page':PAGES.get(n),'acts':acts(PAGES.get(n)),'docs':dz('terminale',n,DOCS.get(str(n),[])),'ece':[[a,b] for a,b,c in ECEL if n in c]} for n,th,t,l in CH],'premiere':lvl(P1,L1,'premiere'),'seconde':lvl(P2,L2,'seconde'),'stl1':lvls(S1,LS1,'premiere-stl',_dj('stl1'),'stl1'),'stl2':lvls(S2,LS2,'terminale-stl',_dj('stl2'),'stl2'),'sti1':[dict(c,fam=None,docs=dz('sti1',c['n'],_dj('sti1').get(str(c['n']),[]))) for c in lvls(SI1,LSI1,'premiere-sti2d')],'sti2':[dict(c,fam=None,docs=dz('sti2',c['n'],_dj('sti2').get(str(c['n']),[]))) for c in lvls(SI2,LSI,'terminale-sti2d')],'bts':[dict(c,fam=None,docs=dz('bts',c['n'],DOCB.get(str(c['n']),[]))) for c in lvls(SB,LBT,'bts')]}

from urllib.parse import quote as _qq
_PMH=json.load(open('../chapkit/pymap.json'))
_KO={'anim':0,'expl':1,'prog':2};_KL={'anim':'Animation','expl':'Explication','prog':'Programme'}
_PG={'terminale':'chapitres/ch{n:02d}.html','premiere':'premiere/ch{n:02d}.html','seconde':'seconde/ch{n:02d}.html','sti1':'premiere-sti2d/c{n:02d}.html','sti2':'terminale-sti2d/c{n:02d}.html','bts':'bts/c{n:02d}.html','stl1':'premiere-stl/{fam}{n:02d}.html','stl2':'terminale-stl/{fam}{n:02d}.html'}
_LT=json.load(open('../chapkit/labo_terminale.json'));_LT.setdefault('01',{})['themes']=[x for x in _LT['10']['themes']]
_LB={'terminale':_LT,'premiere':json.load(open('../chapkit/labo_premiere.json')),**json.load(open('../chapkit/labo_stl.json'))}
for _lv,_L in data.items():
    for _c in _L:
        _c['lab']=_LB.get(_lv,{}).get(f"{_c.get('fam')}{_c['n']:02d}" if _lv in('stl1','stl2') else f"{_c['n']:02d}",None)
        _key=(f"{_c.get('fam')}{_c['n']:02d}" if _lv in('stl1','stl2') else f"{_c['n']:02d}")
        _it=sorted(_PMH.get(_lv,{}).get(_key,[]),key=lambda x:_KO[x['k']])
        _c['py']=[[_KL[x['k']]+' : '+x['t'],'py/run.html?f='+_qq(x['f'],safe='/')+'&t='+_qq(x['t'],safe='')+'&r='+_qq('../index.html#'+_lv,safe='/#')+('&d='+_qq('|'.join(x['d']),safe='|') if x['d'] else '')] for x in _it]
theme=open('theme.css').read().replace('__FONTS__','fonts');TY=open('frac.js').read()+'\n'+open('typo.js').read()+'\n'+open('mobile.js').read();HERO=open('hero.js').read()
html=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Labo Lycée Langevin · physique-chimie</title><meta name="description" content="Labo Lycée Langevin (Beauvais) : labos virtuels, cours animés, exercices et entraînement aux ECE de physique-chimie pour la Terminale spécialité.">
<link href="assets/fonts.css" rel="stylesheet">
<style>{theme}
.wrap{{max-width:1240px;margin:0 auto;padding:clamp(18px,3vw,40px) max(3vw,14px)}}
header{{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:24px;align-items:center}}
h1{{font-size:clamp(32px,5vw,52px);line-height:1.05;margin:.1em 0 .25em;text-wrap:balance}}
.kick{{color:var(--mut);margin:0;font-weight:700}}
.lead{{color:var(--mut);margin:0;max-width:60ch;font-size:17px}}
.legend{{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}}
.legend span{{display:inline-flex;align-items:center;gap:8px;padding:6px 12px;border-radius:999px;background:var(--card);border:1px solid var(--line);font-size:14px;font-weight:700}}
.legend i{{width:14px;height:14px;border-radius:50%}}
body.bts .legend{{display:none}}.item.off{{opacity:.55;cursor:not-allowed;font-weight:600}}.item.off:hover{{background:var(--soft)}}.item.off span{{font-size:13px}}body.bts .hero{{aspect-ratio:5/2}}
.hero{{position:relative;aspect-ratio:5/4;border-radius:24px;overflow:hidden;background:var(--card);border:1px solid var(--line)}}
.hero svg{{position:absolute;inset:0;width:100%;height:100%}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px;margin-top:28px}}
.tile{{--acc:var(--matiere);position:relative;display:flex;flex-direction:column;gap:10px;text-align:left;padding:16px;min-height:170px;border-radius:20px;border:0;background:var(--card);color:var(--ink);box-shadow:0 1px 0 var(--line),inset 0 0 0 1px var(--line);cursor:pointer;font-weight:400;transition:transform .15s}}
.tile:hover{{transform:translateY(-3px);background:var(--acc-soft);box-shadow:inset 0 0 0 2px var(--acc)}}
.tile .n{{width:56px;height:56px;border-radius:16px;background:var(--acc);color:#fff;display:flex;align-items:center;justify-content:center;font-size:30px}}
.tile b{{font-size:18px;line-height:1.2}}
.tile small{{color:var(--mut);margin-top:auto;font-size:13px}}
.tile .new{{position:absolute;top:14px;right:14px;background:var(--acc);color:#fff;font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px}}
.tile.ece{{--acc:var(--ece);background:color-mix(in srgb,var(--acc) 12%,var(--card))}}
.sec{{grid-column:1/-1;margin:18px 2px 0;font-size:22px}}
.lv{{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 14px;padding:5px;background:var(--card);border:1px solid var(--line);border-radius:999px;width:max-content;max-width:100%}}
.lv button{{border:0;background:none;color:var(--mut);font-weight:700;font-size:16px;padding:9px 18px;border-radius:999px;cursor:pointer}}
.lv button[aria-selected=true]{{background:var(--ink);color:var(--bg)}}
.sub{{display:flex;gap:6px;flex-wrap:wrap;margin:-4px 0 14px 6px}}.sub:empty{{display:none}}
.sub button{{border:1.5px solid var(--line);background:var(--card);color:var(--mut);font-weight:700;font-size:14.5px;padding:6px 14px;min-height:38px;border-radius:999px;cursor:pointer}}
.sub button[aria-selected=true]{{border-color:var(--ink);color:var(--ink);background:var(--soft)}}
.prep{{grid-column:1/-1;margin:6px 0 10px;padding:22px 24px;border:1.5px dashed var(--line);border-radius:18px;background:var(--card);color:var(--mut);font-size:16px}}.prep b{{color:var(--ink)}}
.tile.soon{{opacity:.55;cursor:default}}.tile.soon:hover{{transform:none;background:var(--card);box-shadow:0 1px 0 var(--line),inset 0 0 0 1px var(--line)}}
.ov{{position:fixed;inset:0;background:rgba(10,10,20,.45);display:none;align-items:center;justify-content:center;padding:16px;z-index:9}}
.ov.on{{display:flex}}
.win{{--acc:var(--matiere);width:min(560px,100%);max-height:90vh;overflow:auto;background:var(--card);border-radius:22px;padding:22px;box-shadow:0 20px 60px rgba(0,0,0,.25)}}
.win .head{{display:flex;gap:14px;align-items:center;margin-bottom:12px}}
.win .n{{width:56px;height:56px;border-radius:16px;background:var(--acc);color:#fff;display:flex;align-items:center;justify-content:center;font-size:30px;flex:none}}
.win h2{{margin:0;font-size:22px;line-height:1.15}}.win .th{{color:var(--mut);font-size:13px}}
.win a.item,.item.off{{display:flex;justify-content:space-between;gap:10px;align-items:center;padding:12px 14px;border-radius:14px;background:var(--soft);text-decoration:none;margin:8px 0;font-weight:700}}
.win a.item:hover{{background:var(--acc-soft)}}
.labd{{margin:8px 0;border:1px solid var(--line);border-radius:14px;padding:0 12px}}.labd summary{{cursor:pointer;padding:12px 2px;font-weight:700}}.labd .item{{font-weight:600;font-size:14px;padding:9px 12px}}.labth{{margin:10px 2px 2px;font-size:13px;font-weight:700;color:var(--mut)}}
.win a.big{{background:var(--acc);color:#fff}}
.win a.big:hover{{filter:brightness(1.08);background:var(--acc)}}
.win .x{{margin-left:auto}}
.soon{{color:var(--mut);font-size:14px;margin:10px 2px}}
footer{{color:var(--mut);font-size:14px;margin-top:36px}}
.tabs{{display:flex;gap:6px;background:var(--soft);padding:4px;border-radius:14px;margin:12px 0}}
.tabs{{flex-wrap:wrap}}.tab{{flex:1 1 auto;min-height:40px;border:0;border-radius:11px;background:none;color:var(--ink);font-weight:600;font-size:14px;padding:6px 10px;white-space:nowrap}}
.tab b{{font-weight:600;color:var(--mut);font-size:12px;margin-left:2px}}.tab[aria-selected=true]{{background:var(--card);box-shadow:0 1px 3px #0002}}.tab[aria-selected=true] b{{color:var(--acc-ink)}}
.its{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:8px}}
.it,.rs{{display:flex;flex-direction:column;gap:4px;padding:10px 12px;border-radius:12px;background:var(--bg);box-shadow:inset 0 0 0 1px var(--line);text-decoration:none;color:var(--ink);font-size:14px;font-weight:600;line-height:1.3}}
.it:hover,.rs:hover{{box-shadow:inset 0 0 0 1.5px var(--acc)}}.it.off{{opacity:.6}}.it small,.rs small{{display:block;font-weight:400;color:var(--mut);font-size:12px;margin-top:2px}}
.it .tag,.rs .tag{{font-size:11.5px;font-weight:700;color:var(--acc-ink);background:var(--acc-soft);border-radius:6px;padding:1px 7px;width:fit-content}}
.srch{{margin:14px 0 4px;position:relative}}.srch input{{width:100%;padding:12px 14px;border-radius:14px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-size:15px}}
#res{{display:grid;gap:6px;margin-top:8px;max-height:60vh;overflow:auto}}#res[hidden]{{display:none}}.rs{{flex-direction:row;align-items:center;gap:10px}}.rs .tag{{flex:none}}
.tile.pa{{--acc:var(--ece);grid-column:1/-1;flex-direction:row;align-items:center;gap:18px;min-height:0;padding:18px 20px;text-decoration:none;background:color-mix(in srgb,var(--acc) 14%,var(--card));box-shadow:inset 0 0 0 2px var(--acc)}}
.tile.pa>span:nth-child(2){{flex:1;min-width:0}}.tile.pa b{{display:block;font-size:21px;margin-bottom:3px}}.tile.pa small{{font-size:15px}}.tile.pa .go{{flex:none;background:var(--acc);color:#fff;font-weight:700;font-size:15px;padding:9px 16px;border-radius:999px}}
@media(max-width:560px){{.tile.pa{{flex-wrap:wrap;gap:12px}}.tile.pa .go{{width:100%;text-align:center}}}}
@media(max-width:560px){{.tabs{{display:grid;grid-template-columns:1fr 1fr}}.it{{flex-direction:row;align-items:center;gap:10px;padding:9px 12px}}.it .tag{{flex:none}}}}
@media(max-width:760px){{header{{grid-template-columns:minmax(0,1fr)}}.hero{{aspect-ratio:16/9}}}}
</style></head><body>
<div class="wrap">
<header><div><div class="lv" role="tablist" aria-label="Filière"><button role="tab" data-g="seconde">Seconde</button><button role="tab" data-g="spe">Spé</button><button role="tab" data-g="stl">STL</button><button role="tab" data-g="sti2d">STI2D</button><button role="tab" data-g="bts">BTS</button></div><div class="sub" role="tablist" aria-label="Niveau" id="sub"></div><p class="kick" id="kick">Physique-chimie au lycée Paul Langevin</p><h1>Labo Lycée Langevin</h1>
<div class="srch"><input id="q" type="search" placeholder="Rechercher sur tout le site : titrage, Kepler, dilution, ECE…" aria-label="Rechercher sur le site"><div id="res" hidden></div></div>

<div class="legend">{''.join(f'<span><i style="background:var(--{k})"></i>{v}</span>' for k,v in TH.items())}</div></div>
<div class="hero" aria-hidden="true"><svg viewBox="0 0 500 400" id="heroSvg"></svg></div></header>
<div class="grid" id="grid"></div>
<footer><a href="videos/index.html">Vidéos animées</a> · <a href="flash/index.html">Flashcards</a> · <a href="apropos.html">Crédits, bibliothèques et outils</a> · <a href="mentions-legales.html">Mentions légales et licence</a><br>Site de physique-chimie fait par M. Lavielle, prof au lycée Paul Langevin de Beauvais, avec l’aide de Claude, une IA d’Anthropic. Les simulations sont idéalisées : comparez-les avec vos vraies mesures de TP.<br>Projet libre : contenus sous licence CC BY-SA 4.0, code sous licence MIT.<br>Merci à Thibault Giauffret (<a href="https://www.ensciences.fr/" target="_blank" rel="noopener">enSciences</a>), qui partage librement l’extension LaTeX avec laquelle mes cours sont mis en page. <a href="apropos.html#merci">En savoir plus</a></footer></div>
<div class="ov" id="ov" role="dialog" aria-modal="true" aria-labelledby="wt"><div class="win" id="win"></div></div>
<script>
{{
const VIDS={json.dumps(VID,ensure_ascii=False)},VK={{terminale:'tspe',premiere:'p1spe',seconde:'seconde',stl2:'tstl',stl1:'pstl',sti2:'tsti',sti1:'psti'}},vidid=c=>(c.fam||'')+String(c.n).padStart(2,'0'),vidn=c=>((VIDS[VK[LV]]||{{}})[vidid(c)]||0);const FLC={json.dumps(FLC,ensure_ascii=False)},fln=c=>((FLC[LV]||{{}})[vidid(c)]||0);
const DATA={json.dumps(data,ensure_ascii=False)},TH={json.dumps(TH,ensure_ascii=False)},LN={{seconde:'Seconde',premiere:'Première spécialité',terminale:'Terminale spécialité',stl1:'Première STL',stl2:'Terminale STL',sti1:'Première STI2D',sti2:'Terminale STI2D',bts:'BTS Ciel'}},GR={{seconde:['seconde'],spe:['premiere','terminale'],stl:['stl1','stl2'],sti2d:['sti1','sti2'],bts:['bts']}},SUBL={{premiere:'Première',terminale:'Terminale',stl1:'Première STL',stl2:'Terminale STL',sti1:'Première',sti2:'Terminale'}},GOF=l=>Object.keys(GR).find(k=>GR[k].includes(l)),FAM={{pcm:'Physique-chimie et mathématiques (PCM)',spcl:'Sciences physiques et chimiques en laboratoire (SPCL)',elec:'Électricité',sig:'Ondes et signaux'}};
const PA={json.dumps(PAJ['exos'],ensure_ascii=False,separators=(',',':'))},PAM={json.dumps(PAJ['chapitres'],ensure_ascii=False,separators=(',',':'))},PAN={{'2':'Seconde','1':'Première',T:'Terminale'}},PAL={{seconde:'2',premiere:'1',stl1:'1',sti1:'1',terminale:'T',stl2:'T',sti2:'T'}},PAON=['seconde','premiere','terminale','stl1','stl2','sti1','sti2'],pal=(l,c)=>((PAON.includes(l)&&PAM[l]||{{}})[(c.fam||'')+String(c.n).padStart(2,'0')]||[]).filter(k=>PA[k]).map(k=>({{lab:PA[k][1],url:`https://physalea.ensciences.fr/alea/?uuid=${{PA[k][0]}}&id=${{k}}&n=3&i=1&v=eleve`,niv:PAN[k[0]]&&k[0]!==PAL[l]?'Niveau '+PAN[k[0]]:''}}));
const g=document.getElementById('grid');let D=[],LV='terminale';const lst=a=>a.length>1?a.slice(0,-1).join(', ')+' et '+a[a.length-1]:a[0],cap=x=>x[0].toUpperCase()+x.slice(1),nl=n=>n===1?'un labo':n+' labos';
function render(l){{LV=l;D=DATA[l];document.body.classList.toggle('bts',l==='bts');const G=GOF(l);document.querySelectorAll('.lv button').forEach(b=>b.setAttribute('aria-selected',b.dataset.g===G));try{{localStorage.setItem('niv_'+G,l)}}catch(e){{}}
 const sb=document.getElementById('sub');sb.innerHTML=GR[G].length>1?GR[G].map(k=>`<button role="tab" data-l="${{k}}" aria-selected="${{k===l}}">${{SUBL[k]}}</button>`).join(''):'';sb.querySelectorAll('button').forEach(b=>b.onclick=()=>render(b.dataset.l));document.getElementById('kick').textContent='Physique-chimie en '+LN[l]+', au lycée Paul Langevin';try{{localStorage.setItem('niveau',l)}}catch(e){{}};if(location.hash.slice(1)!==l)history.replaceState(null,'','#'+l);
g.innerHTML=(PAON.includes(l)?`<a class="tile pa" href="https://physalea.ensciences.fr/alea/" target="_blank" rel="noopener"><span class="n num" aria-hidden="true">🎲</span><span><b>PhysAléa : des exercices à refaire autant que tu veux</b><small>De la Seconde à la Terminale. Les valeurs changent à chaque fois.</small></span><span class="go">S’entraîner ↗</span></a>`:'')+(D.length?'':`<p class="prep">${{LN[l]}} : en préparation. Les cours, les paillasses et les exercices arrivent bientôt.</p>`)+D.map((c,i)=>(c.fam&&(i===0||D[i-1].fam!==c.fam)?`<h2 class="sec">${{FAM[c.fam]}}</h2>`:'')+`<button class="tile${{c.page||c.labs.length?'':' soon'}}" data-i="${{i}}" style="--acc:var(--${{c.th}})"${{c.page||c.labs.length?'':' aria-disabled="true"'}}><span class="n num">${{c.n}}</span><b>${{c.t}}</b>${{c.page||c.labs.length?'':'<span class="new" style="background:var(--mut)">bientôt</span>'}}<small>${{c.page?cap(lst(['cours animé',...((c.acts||[]).some(x=>x[0]==='manip')?['paillasse']:[]),'exercices',...(c.labs.length?[nl(c.labs.length)]:[])])):(c.labs.length?cap(nl(c.labs.length))+', le cours arrive bientôt':'Bientôt disponible')}}</small></button>`).join('')+
 (['seconde','terminale','sti2'].includes(l)?`<h2 class="sec">Cours et animations en plus</h2><a class="tile ece" href="https://www.ensciences.fr/cours/${{l==='seconde'?'seconde_pc':l==='sti2'?'terminale_sti2d':'terminale_spe'}}" target="_blank" rel="noopener" style="text-decoration:none;--acc:var(--matiere)"><span class="n num">📚</span><b>Les cours d’enSciences</b><small>Les cours de Thibault Giauffret, prof de physique-chimie, pour la ${{LN[l]}}.</small></a><a class="tile ece" href="https://www.ensciences.fr/anims" target="_blank" rel="noopener" style="text-decoration:none;--acc:var(--ondes)"><span class="n num">▶</span><b>Animations et TP virtuels</b><small>Oscilloscope, lentilles, pile Daniell, titrages, lois de Kepler et beaucoup d’autres.</small></a><a class="tile ece" href="https://www.ensciences.fr/" target="_blank" rel="noopener" style="text-decoration:none;--acc:var(--energie)"><span class="n num">↗</span><b>Le site enSciences</b><small>L’accueil du site, avec les cours, les animations et les applications.</small></a>`:'')+
 `<h2 class="sec">Boîte à outils</h2>`+
 (['terminale','premiere','stl1','stl2'].includes(l)?`<a class="tile ece" href="labolycee/${{l}}.html" style="text-decoration:none;--acc:var(--ondes)"><span class="n num">L</span><b>LaboLycée</b><small>Les annales du bac rangées par chapitre, avec sujets, corrigés et révisions en ligne.</small></a>`:'')+
 (l==='terminale'?`<a class="tile ece" href="ece/index.html" style="text-decoration:none"><span class="n num">E</span><b>S’entraîner aux ECE</b><small>{NTS} sujets, avec le matériel à choisir, les appels et la grille de compétences.</small></a>`:'')+(l==='stl2'?`<a class="tile ece" href="ece/index.html#stl" style="text-decoration:none"><span class="n num">E</span><b>S’entraîner aux ECE de SPCL</b><small>{NST} sujets, avec le matériel, les appels et la grille de compétences.</small></a>`:'')+
 (l==='bts'?'':`<a class="tile ece" href="outils/gestes.html" style="text-decoration:none"><span class="n num">⚗</span><b>Les gestes du labo en vidéo</b><small>Dissolution, dilution, burette et pH-mètre.</small></a>`+
 `<a class="tile ece" href="outils/atelier.html" style="text-decoration:none"><span class="n num">✓</span><b>Atelier verrerie</b><small>Choisis la bonne pipette et la bonne fiole, avec des missions tirées au hasard.</small></a>`)+
 (l==='bts'?`<a class="tile ece" href="outils/maths-bts.html" style="text-decoration:none;--acc:var(--maths)"><span class="n num">∫</span><b>Les maths du technicien</b><small>Les rappels de la Seconde à la Terminale : fonctions, dérivées, ln et exp, suites, intégrales, complexes, décibels et équations différentielles.</small></a>`:(l==='premiere'||l==='stl1')?`<a class="tile ece" href="outils/maths-premiere.html" style="text-decoration:none;--acc:var(--maths)"><span class="n num">∫</span><b>Les maths du physicien</b><small>Vecteurs, projections, fonctions affines, puissances de 10 et isoler une grandeur.</small></a>`:(l==='terminale'||l==='stl2')?`<a class="tile ece" href="outils/maths.html" style="text-decoration:none;--acc:var(--maths)"><span class="n num">∫</span><b>Les maths du physicien</b><small>ln, exp, dérivées, primitives, linéarisation, équations différentielles et mécanique.</small></a>`:`<a class="tile ece" href="outils/maths-seconde.html" style="text-decoration:none;--acc:var(--maths)"><span class="n num">∫</span><b>Les maths du physicien</b><small>Proportionnalité, puissances de 10, conversions, isoler une grandeur, graphiques, vecteurs, sinus et mesures.</small></a>`);
 g.querySelectorAll('button.tile').forEach(b=>{{if(b.classList.contains('soon'))return;b.onclick=()=>{{last=b;open(+b.dataset.i)}}}})}}
const ov=document.getElementById('ov'),win=document.getElementById('win');let last=null;
function open(i){{const c=D[i];win.style.setProperty('--acc',`var(--${{c.th}})`);
 const E=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;'),T={{apprendre:[],methodes:[],labo:[],simu:[],explic:[],entrainer:[]}};
 const add=(t,tag,lab,url,off,niv)=>T[t].push({{tag,lab,url,off,niv}});
 const dl=d=>`docs/lire.html?f=${{encodeURIComponent(d[1].replace(/^docs\//,''))}}&t=${{encodeURIComponent(d[0]==='Cours'?'Cours · chapitre '+c.n+' · '+c.t:d[0])}}`;
 const lock=d=>d[2]&&new Date()<new Date(d[2].length>10?d[2]:d[2]+'T00:00:00')?'disponible le '+new Date(d[2].slice(0,10)+'T12:00:00').toLocaleDateString('fr-FR',{{day:'numeric',month:'long'}})+(d[2].length>10?' à '+(+d[2].slice(11,13))+' h'+(d[2].slice(14,16)!=='00'?d[2].slice(14,16):''):''):'';
 if(typeof vidn==='function'&&vidn(c))add('apprendre','Vidéo',`Rappels et cours en ${{vidn(c)}} vidéo${{vidn(c)>1?'s':''}}`,`videos/index.html#${{VK[LV]}}-${{vidid(c)}}`);
 if(typeof fln==='function'&&fln(c))add('apprendre','Flashcards',`Réviser l’essentiel en ${{fln(c)}} cartes`,`flash/index.html#${{LV}}-${{vidid(c)}}`);
 (c.docs||[]).forEach(d=>{{const L=d[0],o=lock(d);let m;
  if(L==='Cours')add('apprendre','Cours','Cours du chapitre (PDF)',dl(d),o);
  else if(m=L.match(/^Fiche méthode ([\d.]+) : (?:Comment )?(.*?) ?\??$/))add('methodes','Fiche '+m[1],m[2].charAt(0).toUpperCase()+m[2].slice(1),dl(d),o);
  else if(m=L.match(/^Fiche(?: de cours)? : (.*)$/))add('apprendre','Fiche de cours',m[1],dl(d),o);
  else if(m=L.match(/^TP ?: ?(.*)$/))add('labo','TP',m[1],dl(d),o);
  else if(/^(DS|TD|Contrôle|Interro|Évaluation)/.test(L))add('entrainer',L.split(/[ ·]/)[0],L,dl(d),o);
  else add('apprendre','PDF',L,dl(d),o)}});
 pal(LV,c).forEach(x=>add('entrainer','PhysAléa',x.lab,x.url,'',x.niv));
 (c.acts||[]).forEach(x=>{{if(x[0]==='manip')add('labo','Paillasse',x[1].replace('Paillasse : ',''),x[2]);else if(x[0]==='anim')add('labo','Animation',x[1].replace('Animation : ',''),x[2]);else add('entrainer','Exercice',x[1].replace('Entraîne-toi : ',''),x[2])}});
 (c.labs||[]).forEach(l=>add('labo','Labo libre',l[0],l[1]));
 (c.py||[]).forEach(d=>{{const m=d[0].match(/^(Animation|Explication|Programme) : (.*)$/)||[0,'Programme',d[0]];m[1]==='Explication'?add('explic','Explication',m[2],d[1]):add('simu',m[1],m[2],d[1])}});
 (c.ece||[]).forEach(l=>add('entrainer','ECE',l[0],l[1]));
 const NOM={{apprendre:'Apprendre',methodes:'Méthodes',labo:'Labo',simu:'Python · simu',explic:'Python · explications',entrainer:'S’entraîner'}},K=Object.keys(T).filter(k=>T[k].length);
 let cur=null;try{{cur=localStorage.getItem('onglet')}}catch(e){{}}if(!K.includes(cur))cur=K[0];
 const tab=k=>{{cur=k;try{{localStorage.setItem('onglet',k)}}catch(e){{}}win.querySelectorAll('.tab').forEach(b=>b.setAttribute('aria-selected',b.dataset.k===k));
  win.querySelector('.its').innerHTML=T[k].map(x=>x.off?`<span class="it off"><span class="tag">${{E(x.tag)}}</span><span class="lb">${{E(x.lab)}}<small>${{x.off}}</small></span></span>`:`<a class="it" href="${{x.url}}"${{/^http/.test(x.url)?' target="_blank" rel="noopener"':''}}><span class="tag">${{E(x.tag)}}</span><span class="lb">${{E(x.lab)}}${{x.niv?`<small>${{x.niv}}</small>`:''}}</span></a>`).join('')}};
 win.innerHTML=`<div class="head"><span class="n num">${{c.n}}</span><div><div class="th">${{LN[LV]}}${{c.fam?' · '+c.fam.toUpperCase():''}}${{LV==='bts'||!TH[c.th]?'':' · '+TH[c.th]}} · Chapitre ${{c.n}}</div><h2 id="wt">${{c.t}}</h2></div><button class="x" aria-label="Fermer">✕</button></div>`+
 (c.page?`<a class="item big" href="${{c.page}}">Cours animé <span>→</span></a>`:`<p class="soon">Cours animé et exercice de labo guidé : bientôt disponibles.</p>`)+
 (K.length?`<div class="tabs" role="tablist">${{K.map(k=>`<button class="tab" role="tab" data-k="${{k}}">${{NOM[k]}} <b>${{T[k].length}}</b></button>`).join('')}}</div><div class="its"></div>`:'');
 if(K.length){{win.querySelectorAll('.tab').forEach(b=>b.onclick=()=>tab(b.dataset.k));tab(cur)}}
 win.querySelector('.x').onclick=close;ov.classList.add('on');win.querySelector('a,button').focus()}}
function close(){{ov.classList.remove('on');last&&last.focus()}}
document.querySelectorAll('.lv button').forEach(b=>b.onclick=()=>{{const G=b.dataset.g;let l=null;try{{l=localStorage.getItem('niv_'+G)}}catch(e){{}}render(GR[G].includes(l)?l:GR[G][GR[G].length>1&&G!=='spe'&&G!=='sti2d'?0:GR[G].length-1])}});
let l0=location.hash.slice(1);if(!DATA[l0]){{try{{l0=localStorage.getItem('niveau')}}catch(e){{}}}}render(DATA[l0]?l0:'terminale');window.addEventListener('hashchange',()=>{{const h=location.hash.slice(1);if(DATA[h]&&h!==LV)render(h)}});
ov.onclick=e=>{{if(e.target===ov)close()}};document.addEventListener('keydown',e=>{{if(e.key==='Escape')close()}});
{HERO}
(function(){{const q=document.getElementById('q'),R=document.getElementById('res');if(!q)return;
 const N=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(),E=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
 const I=[{{t:'PhysAléa : exercices à valeurs aléatoires',w:'De la Seconde à la Terminale',k:'Exercices',u:'https://physalea.ensciences.fr/alea/'}},{{t:'enSciences : animations et TP virtuels',w:'Seconde, Terminale spécialité et Terminale STI2D',k:'Animation',u:'https://www.ensciences.fr/anims'}},{{t:'enSciences : cours de physique-chimie',w:'Seconde, Terminale spécialité et Terminale STI2D',k:'Cours',u:'https://www.ensciences.fr/'}}];for(const l in DATA)DATA[l].forEach((c,i)=>{{const w=`${{LN[l]}} · ch. ${{c.fam?c.fam.toUpperCase()+' ':''}}${{c.n}}`;
  I.push({{t:c.t,w,k:'Chapitre',l,i}});
  (c.docs||[]).forEach(d=>I.push({{t:d[0]==='Cours'?'Cours · '+c.t:d[0],w,k:/^Fiche méthode/.test(d[0])?'Fiche méthode':/^Fiche/.test(d[0])?'Fiche de cours':/^TP/.test(d[0])?'TP':/^(DS|TD)/.test(d[0])?'DS':'PDF',u:`docs/lire.html?f=${{encodeURIComponent(d[1].replace(/^docs\//,''))}}&t=${{encodeURIComponent(d[0])}}`}}));
  pal(l,c).forEach(x=>I.push({{t:'PhysAléa : '+x.lab,w,k:'Exercices',u:x.url}}));
  (c.acts||[]).forEach(x=>I.push({{t:x[1],w,k:x[0]==='manip'?'Paillasse':x[0]==='anim'?'Animation':'Exercice',u:x[2]}}));
  (c.labs||[]).forEach(x=>I.push({{t:x[0],w,k:'Labo',u:x[1]}}));(c.py||[]).forEach(x=>I.push({{t:x[0],w,k:'Python',u:x[1]}}));(c.ece||[]).forEach(x=>I.push({{t:x[0],w,k:'ECE',u:x[1]}}))}});
 I.forEach(x=>x.n=N(x.t+' '+x.w));
 q.oninput=()=>{{const m=N(q.value).split(/\s+/).filter(x=>x.length>1);if(!m.length){{R.innerHTML='';R.hidden=true;return}}
  const r=I.filter(x=>m.every(y=>x.n.includes(y))).slice(0,40);R.hidden=false;
  R.innerHTML=r.length?r.map((x,j)=>`<a class="rs" href="${{x.u||'#'}}"${{/^http/.test(x.u||'')?' target="_blank" rel="noopener"':''}} data-j="${{j}}"><span class="tag">${{x.k}}</span><span class="lb">${{E(x.t)}}<small>${{E(x.w)}}</small></span></a>`).join(''):'<p class="soon">Aucun résultat.</p>';
  R.querySelectorAll('a.rs').forEach(a=>{{const x=r[+a.dataset.j];if(x.k==='Chapitre')a.onclick=e=>{{e.preventDefault();render(x.l);open(x.i)}}}})}};
 document.addEventListener('keydown',e=>{{if(e.key==='Escape'&&!R.hidden){{R.hidden=true}}}})}})();
}}
</script><script>{TY}</script></body></html>'''
open('../site/index.html','w').write(html);print('home ok')
m={}
for n,th,t,l in CH:
    for name,href in l:
        f=href.split('/')[-1].split('#')[0][:-5];m.setdefault(f,[n,th])
json.dump(m,open('../labkit/chapmap.json','w'),ensure_ascii=False)

_L=open('../chapkit/lire.tpl.html').read().replace('__LOCK__',json.dumps(LOCK)).replace('__THEME__',open('../chapkit/theme.css').read().replace('__FONTS__','../fonts')).replace('__TY__',open('../chapkit/mobile.js').read())
os.makedirs('../site/docs',exist_ok=True);open('../site/docs/lire.html','w').write(_L);print('lire ok')

# ---------- Atelier Python : catalogue de tous les programmes ----------
from urllib.parse import quote as _q
_PM=json.load(open('../chapkit/pymap.json'))
_KD={'anim':(0,'Animation'),'expl':(1,'Explication pas à pas'),'prog':(2,'À étudier ou compléter')}
_LV=[('seconde','Seconde',[(n,t) for n,th,t in P2],'seconde/ch{:02d}.html'),('premiere','Première spécialité',[(n,t) for n,th,t in P1],'premiere/ch{:02d}.html'),('terminale','Terminale spécialité',[(n,t) for n,th,t,l in CH],'chapitres/ch{:02d}.html'),('sti1','Première STI2D',[(n,t) for f_,n,th,t in SI1],'premiere-sti2d/c{:02d}.html'),('sti2','Terminale STI2D',[(n,t) for f_,n,th,t in SI2],'terminale-sti2d/c{:02d}.html'),('bts','BTS Ciel',[(n,t) for f_,n,th,t in SB],'bts/c{:02d}.html')]
_secs=[];_nav=[]
for lv,name,chs,pg in _LV:
    blocks=[]
    for n,t in chs:
        L=sorted(_PM.get(lv,{}).get(f'{n:02d}',[]),key=lambda x:_KD[x['k']][0])
        if not L:continue
        back='../'+pg.format(n)
        li=''.join(f'<li><a href="run.html?f={_q(x["f"],safe="/")}&amp;t={_q(x["t"],safe="")}&amp;r={_q(back+"#python",safe="/#")}'+(f'&amp;d={_q("|".join(x["d"]),safe="|")}' if x['d'] else '')+f'"><span class="k">{_KD[x["k"]][1]}</span>{x["t"]}</a></li>' for x in L)
        blocks.append(f'<details><summary><b>Chapitre {n}</b> · {t} <small>{len(L)} programme{"s" if len(L)>1 else ""}</small></summary><ul>{li}</ul></details>')
    if blocks:
        _nav.append(f'<a href="#{lv}">{name}</a>');_secs.append(f'<section id="{lv}"><h2>{name}</h2>{"".join(blocks)}</section>')
_PI=f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Atelier Python · Labo Lycée Langevin</title><style>{open('../chapkit/theme.css').read().replace('__FONTS__','../fonts')}
.wrap{{max-width:1000px;margin:0 auto;padding:18px 16px 40px}}a.back{{display:inline-block;margin-bottom:10px;color:var(--ink);font-weight:700;text-decoration:none}}
h1{{margin:4px 0 6px;font-size:26px}}p.lead{{color:var(--mut);margin:0 0 14px;line-height:1.5}}
nav.lv{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}}nav.lv a,a.free{{padding:8px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink);font-weight:700;text-decoration:none}}
a.free{{display:inline-block;border-color:var(--ondes);background:var(--ondes);color:#fff;margin:0 0 18px}}
h2{{font-size:20px;margin:22px 0 8px}}details{{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:6px 0;padding:0 14px}}
summary{{cursor:pointer;padding:12px 0;font-size:15px}}summary small{{color:var(--mut);margin-left:6px}}
ul{{list-style:none;margin:0 0 12px;padding:0}}li a{{display:flex;gap:10px;align-items:baseline;padding:7px 4px;border-top:1px solid var(--line);color:var(--ink);text-decoration:none}}li a:hover{{background:var(--soft)}}
.k{{flex:none;min-width:170px;font-size:12px;font-weight:700;color:var(--mut);text-transform:uppercase;letter-spacing:.03em}}
</style></head><body><div class="wrap"><a class="back" href="../index.html">← Accueil</a><h1>Atelier Python</h1>
<p class="lead">Tous les programmes Python du site, rangés par niveau et par chapitre. Chacun s’ouvre dans l’atelier : tu peux le lire, le modifier et l’exécuter directement dans le navigateur, comme dans Thonny, puis télécharger ta version.</p>
<a class="free" href="run.html">▶ Éditeur libre : écrire mon propre programme</a>
<nav class="lv">{''.join(_nav)}</nav>{''.join(_secs)}</div>
<script>{open('../chapkit/mobile.js').read()}</script></body></html>"""
os.makedirs('../site/py',exist_ok=True);open('../site/py/index.html','w').write(_PI);print('py index ok')

# ---------- LaboLycée : panneau à part (catalogue par niveau et chapitre) ----------
import html as _h
def _lbx(e):
    if e.get('s'):  # PDF hébergé : ouverture dans la liseuse
        r=f'<a class="pdf" href="../docs/lire.html?f={_q(e["s"],safe="/")}&amp;t={_q(e["y"]+" "+e["c"]+" · "+e["t"]+" · sujet",safe="")}">Sujet</a>'
        if e.get('k'):r+=f'<a class="pdf" href="../docs/lire.html?f={_q(e["k"],safe="/")}&amp;t={_q(e["y"]+" "+e["c"]+" · "+e["t"]+" · corrigé",safe="")}">Corrigé</a>'
        return r
    return f'<a class="pdf" href="{e["u"]}" target="_blank" rel="noopener">{"Sujet + corrigé" if e["cor"] else "Sujet"} ↗</a>'
_LBV=[('terminale','Terminale spécialité',[(f'{n:02d}',n,t) for n,th,t,l in CH]),('premiere','Première spécialité',[(f'{n:02d}',n,t) for n,th,t in P1]),
      ('stl1','Première STL',[(f'{f_}{n:02d}',n,t) for f_,n,th,t in S1]),('stl2','Terminale STL',[(f'{f_}{n:02d}',n,t) for f_,n,th,t in S2])]
_secs=[];_nav=[]
for lv,name,chs in _LBV:
    blocks=[]
    for key,n,t in chs:
        d=_LB.get(lv,{}).get(key)
        if not d:continue
        ex=d.get('ex',[]);body=''
        th=''.join(f'<a class="chip" href="{u}" target="_blank" rel="noopener">Thème {_h.escape(x)} ↗</a>' for x,u in d.get('themes',[]))
        th+=''.join(f'<a class="chip" href="{u}" target="_blank" rel="noopener">Cours interactif : {_h.escape(x.replace("-"," "))} ↗</a>' for x,u in d.get('cours',[]))
        if th:body+=f'<div class="chips">{th}</div>'
        if d.get('rev'):body+='<p class="sub">Révision en ligne : cartes, QCM, défis</p><ul>'+''.join(f'<li><span class="t">{_h.escape(x)}</span><a class="pdf" href="{u}" target="_blank" rel="noopener">Ouvrir ↗</a></li>' for x,u in d['rev'])+'</ul>'
        for tt in dict.fromkeys(e['th'] for e in ex):
            body+=f'<p class="sub">Annales du bac · {_h.escape(tt)}</p><ul>'+''.join(f'<li><span class="y">{e["y"]}</span><span class="t">{_h.escape(e["c"])} · {_h.escape(e["t"])}{" <em>Python</em>" if e["py"] else ""}</span>{_lbx(e)}</li>' for e in ex if e['th']==tt)+'</ul>'
        if d.get('rec'):body+='<p class="sub">Recueils</p><ul>'+''.join(f'<li><span class="t">{_h.escape(x)}</span><a class="pdf" href="{u}" target="_blank" rel="noopener">Ouvrir ↗</a></li>' for x,u in d['rec'])+'</ul>'
        cnt=f'{len(ex)} exercice{"s" if len(ex)>1 else ""} du bac' if ex else 'thèmes et révisions'
        blocks.append(f'<details id="{lv}-{key}"><summary><b>Chapitre {n}</b> · {_h.escape(t)} <small>{cnt}</small></summary>{body}</details>')
    if blocks:_secs.append((lv,name,''.join(blocks)))
for lv,name,body in _secs:
  _LI=f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LaboLycée · {name} · Labo Lycée Langevin</title><style>{open('../chapkit/theme.css').read().replace('__FONTS__','../fonts')}
.wrap{{max-width:1000px;margin:0 auto;padding:18px 16px 40px}}a.back{{display:inline-block;margin-bottom:10px;color:var(--ink);font-weight:700;text-decoration:none}}
h1{{margin:4px 0 6px;font-size:26px}}p.lead{{color:var(--mut);margin:0 0 14px;line-height:1.5}}
nav.lv{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}}nav.lv a,a.free{{padding:8px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink);font-weight:700;text-decoration:none}}
a.free{{display:inline-block;border-color:var(--ondes);background:var(--ondes);color:#fff;margin:0 0 18px}}
h2{{font-size:20px;margin:22px 0 8px}}details{{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:6px 0;padding:0 14px}}
summary{{cursor:pointer;padding:12px 0;font-size:15px}}summary small{{color:var(--mut);margin-left:6px}}
.chips{{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 8px}}.chip{{padding:6px 11px;border:1.5px solid var(--line);border-radius:10px;color:var(--ink);text-decoration:none;font-weight:600;font-size:13.5px}}.chip:hover{{background:var(--soft)}}
p.sub{{margin:12px 0 2px;font-size:13px;font-weight:700;color:var(--mut);text-transform:uppercase;letter-spacing:.03em}}
ul{{list-style:none;margin:0 0 10px;padding:0}}li{{display:flex;gap:10px;align-items:center;padding:7px 4px;border-top:1px solid var(--line)}}
li .y{{flex:none;font-weight:700;color:var(--mut);min-width:3em}}li .t{{flex:1}}li em{{font-style:normal;font-size:12px;font-weight:700;border:1px solid var(--line);border-radius:6px;padding:1px 6px;margin-left:4px}}
a.pdf{{flex:none;padding:5px 10px;border:1.5px solid var(--line);border-radius:9px;color:var(--ink);text-decoration:none;font-weight:700;font-size:13px}}a.pdf:hover{{background:var(--soft)}}
p.cr{{color:var(--mut);font-size:13px;margin-top:22px;line-height:1.5}}
</style></head><body><div class="wrap"><a class="back" href="../index.html#{lv}">← Accueil · {name}</a><h1>LaboLycée · {name}</h1>
<p class="lead">Les exercices du bac de physique-chimie de LaboLycée, triés par chapitre de ton cours, avec les révisions en ligne (cartes, QCM, défis). Ouvre un chapitre, puis choisis un exercice.</p>
<a class="free" href="https://www.labolycee.org/" target="_blank" rel="noopener">labolycee.org ↗</a>
{body}
<p class="cr">Sujets et corrigés : © LaboLycée (labolycee.org). Ce site ne fait que les trier par chapitre.</p></div>
<script>{open('../chapkit/mobile.js').read()}
(()=>{{const h=location.hash.slice(1);const d=h&&document.getElementById(h);if(d&&d.tagName==='DETAILS')d.open=true}})();</script></body></html>"""
  os.makedirs('../site/labolycee',exist_ok=True);open(f'../site/labolycee/{lv}.html','w').write(_LI);print('labolycee',lv,body.count('<details'))

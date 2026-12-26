import glob,os,re,json
theme=open('theme.css').read().replace('__FONTS__','../fonts');TY=open('frac.js').read()+'\n'+open('typo.js').read()+'\n'+open('mobile.js').read();css=open('chapkit.css').read();g=open('frac.js').read()+'\n'+open('glass.js').read()+'\n'+open('bench.js').read()+'\n'+open('manip.js').read()+'\n'+open('../outils/mathkit.js').read()+'\n'+open('../outils/mathgraph.js').read();import os
LD=''.join(open(p).read()+'\n' for p in ['drills_premiere.js','drills_seconde.js','drills_stl.js','drills_bts.js'] if os.path.exists(p))
k=open('diag.js').read()+'\n'+open('orgakit.js').read()+'\n'+open('chapkit.js').read()+'\n'+open('drills.js').read().replace('/*LEVELDRILLS*/',LD)
FONT='<link href="../assets/fonts.css" rel="stylesheet">'
def inc(t):return re.sub(r'^//@include (\S+)\s*$',lambda m:inc(open(m.group(1)).read()),t,flags=re.M)
def chapsrc(f):
    n=os.path.basename(f)[:-3];d=os.path.dirname(f);md={'chapters':'manips','chapters_premiere':'manips_premiere','chapters_seconde':'manips_seconde'}.get(d,'');src=inc(open(f).read())
    mp=md+'/'+n+'.js'
    if md and os.path.exists(mp):src+='\n'+inc(open(mp).read())
    return src
def use(t):return re.sub(r'^//@use (\w+) (\S+)\s*$',lambda m:f'const {m.group(1)}=(()=>{{const SAVE=window.CHAP;\n'+use(chapsrc(m.group(2)))+f'\nconst R=window.CHAP;window.CHAP=SAVE;return R}})();',t,flags=re.M)

def pytab(src,lv,key,back):
    return src  # onglet Python retiré : les programmes sont listés dans le panneau du chapitre (accueil)
    L=json.load(open('pymap.json')).get(lv,{}).get(key,[])
    if not L:return src
    from urllib.parse import quote
    K={'anim':(0,'Animation interactive : curseurs et boutons'),'expl':(1,'Version expliquée pas à pas (lecture auto)'),'prog':(2,'Programme à étudier ou à compléter')}
    L=sorted(L,key=lambda x:K[x['k']][0])
    items=[{'t':x['t'],'d':K[x['k']][1],'href':'../py/run.html?f='+quote(x['f'],safe='/')+'&t='+quote(x['t'],safe='')+'&r='+quote(back+'#python',safe='/#')+('&d='+quote('|'.join(x['d']),safe='|') if x['d'] else ''),'cta':'Ouvrir'} for x in L]
    return src+'\nwindow.CHAP.tabs.push('+json.dumps({'id':'python','label':'Python','type':'labs','kick':'Python','title':'Les programmes Python du chapitre','html':'Ouvre un programme pour le lire, le modifier et l’exécuter directement dans le navigateur, comme dans Thonny, sans rien installer. Tu peux aussi le télécharger pour Thonny.','items':items},ensure_ascii=False)+');'
STLK=open('stlkit.js').read()
for f,out,md in [(f,'chapitres','manips') for f in sorted(glob.glob('chapters/ch*.js'))]+[(f,'premiere','manips_premiere') for f in sorted(glob.glob('chapters_premiere/ch*.js'))]+[(f,'seconde','manips_seconde') for f in sorted(glob.glob('chapters_seconde/ch*.js'))]:
    n=os.path.basename(f)[:-3];src=chapsrc(f)
    num=re.search(r"num:(\d+)",src).group(1)
    if out=='chapitres':
        MM=json.load(open('mathsmap.json'))['chapitres'].get(num,[])
        items=[{'t':l,'d':'Fiche animée','href':f'../outils/{pg}.html#{i}','cta':'Ouvrir la fiche'} for pg,i,l in MM]+[{'t':'Quel outil pour quel chapitre ?','d':'La carte des outils de Terminale','href':'../outils/maths.html#carte','cta':'Ouvrir'}]
        src+='\nwindow.CHAP.tabs.push('+json.dumps({'id':'maths','label':'Outils maths ∫','type':'labs','kick':'Boîte à outils','title':'Les outils mathématiques de ce chapitre','html':'Ces fiches rappellent les outils de maths utilisés dans ce chapitre.','items':items},ensure_ascii=False)+');'
    if out in('premiere','seconde'):
        MM=json.load(open('mathsmap.json'))[out].get(num,[]);pg='maths-premiere' if out=='premiere' else 'maths-seconde'
        items=[{'t':l,'d':'Fiche animée','href':f'../outils/{pg}.html#{i}','cta':'Ouvrir la fiche'} for i,l in MM]+[{'t':'Toutes les fiches de maths','d':'Avec des exercices à valeurs aléatoires','href':f'../outils/{pg}.html#exercice','cta':'Ouvrir'}]
        src+='\nwindow.CHAP.tabs.push('+json.dumps({'id':'maths','label':'Outils maths ∫','type':'labs','kick':'Boîte à outils','title':'Les outils mathématiques de ce chapitre','html':'Ces fiches rappellent les outils de maths utilisés dans ce chapitre.','items':items},ensure_ascii=False)+');'
    src=pytab(src,{'chapitres':'terminale'}.get(out,out),f'{int(num):02d}',f'../{out}/{n}.html')
    title=re.search(r"title:'([^']*)',tabs",src).group(1)
    html=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{ {'chapitres':'','premiere':'1re spé · ','seconde':'2de · '}[out] }Chapitre {num} · {title}</title>{FONT}<style>{theme}{css}</style></head><body>
<noscript>Cette page nécessite JavaScript.</noscript>
<script>{g}</script><script>{k}</script><script>{src}</script><script>addDrills(window.CHAP);Chap(window.CHAP);</script><script>{TY}</script></body></html>'''
    os.makedirs(f'../site/{out}',exist_ok=True);open(f'../site/{out}/{n}.html','w').write(html);print('built',out,n)

STLN={'stl1':('premiere-stl','1re STL'),'sti1':('premiere-sti2d','1re STI2D'),'stl2':('terminale-stl','Tle STL'),'bts':('bts','BTS Ciel'),'sti2':('terminale-sti2d','Tle STI2D')}
MMS=json.load(open('mathsmap.json'))
for lv,(out,lab) in STLN.items():
    for f in sorted(glob.glob(f'chapters_{lv}/*.js')):
        n=os.path.basename(f)[:-3];src=STLK+'\n'+use(inc(open(f).read()))
        MM=MMS.get(lv,{}).get(n,[])
        if MM:
            items=[{'t':l,'d':'Fiche animée','href':f'../outils/{pg}.html#{i}','cta':'Ouvrir la fiche'} for pg,i,l in MM]
            src+='\nwindow.CHAP.tabs.push('+json.dumps({'id':'maths','label':'Outils maths ∫','type':'labs','kick':'Boîte à outils','title':'Les outils mathématiques de ce chapitre','html':'Ces fiches rappellent les outils de maths utilisés dans ce chapitre.','items':items},ensure_ascii=False)+');'
        if lv in('bts','sti2'):src=pytab(src,lv,n[1:],f'../{out}/{n}.html')
        elif lv in('stl1','stl2'):src=pytab(src,lv,n,f'../{out}/{n}.html')
        title=(re.search(r"window\.CHAP=(?:ST2|S2D|S1D)\(\{n:\d+,(?:f:'\w+',)?th:'\w+',t:'([^']*)'",src) or re.search(r"title:'([^']*)',tabs",src.split('window.CHAP={')[-1] if 'window.CHAP={' in src else src)).group(1)
        fam={'pcm':'PCM','spcl':'SPCL','elec':'','sig':'','c':''}[re.sub(r'\d','',n)];num=int(re.search(r"num:(\d+)",src.split('window.CHAP={')[-1]).group(1)) if lv=='bts' else int(re.sub(r'\D','',n))
        html=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{lab}{' '+fam if fam else ''} · Chapitre {num} · {title}</title>{FONT}<style>{theme}{css}</style></head><body>
<noscript>Cette page nécessite JavaScript.</noscript>
<script>{g}</script><script>{k}</script><script>{src}</script><script>addDrills(window.CHAP);Chap(window.CHAP);</script><script>{TY}</script></body></html>'''
        os.makedirs(f'../site/{out}',exist_ok=True);open(f'../site/{out}/{n}.html','w').write(html);print('built',out,n)

# Lanceur Python (Pyodide auto-hébergé dans site/py/pyodide)
os.makedirs('../site/py',exist_ok=True)
open('../site/py/run.html','w').write(open('pyrun.tpl.html').read().replace('__THEME__',open('theme.css').read().replace('__FONTS__','../fonts')));print('built py/run')

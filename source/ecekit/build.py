import glob,os,re,json
B='../'
theme=open(B+'chapkit/theme.css').read().replace('__FONTS__','../fonts');TY=open(B+'chapkit/frac.js').read()+'\n'+open(B+'chapkit/typo.js').read()+'\n'+open(B+'chapkit/mobile.js').read();css=open(B+'chapkit/chapkit.css').read()+open('ecekit.css').read()
js=open(B+'chapkit/frac.js').read()+'\n'+open(B+'chapkit/glass.js').read()+'\n'+open(B+'outils/mathkit.js').read()+'\n'+open('anim.js').read()+'\n'+open('ecekit.js').read()+'\n'+open('ecegen.js').read()
FONT='<link href="../assets/fonts.css" rel="stylesheet">'
HEAD=lambda t:f'<!DOCTYPE html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title>{FONT}<style>{theme}{css}</style></head><body>'
os.makedirs(B+'site/ece',exist_ok=True)
# sujets : (fichier, chapitres liés, thème couleur, durée, description)
META=json.load(open('meta.json'))
cards=[];cards_stl=[]
for f in sorted(glob.glob('sujets/*.js')):
    name=os.path.basename(f)[:-3];src=open(f).read()
    sid=re.search(r"id:'([^']*)'",src).group(1);n=re.search(r"n:'([^']*)'",src).group(1)
    title=re.search(r"title:'([^']*)',dur",src).group(1);th=re.search(r"theme:'([^']*)'",src).group(1)
    nparts=src.count("kind:'")-1;nap=src.count("kind:'appel'")
    if 'ECEGEN(' in src:nparts=11+('ana2:' in src)+('num2:' in src);nap=2
    html=HEAD(f'ECE {n} · {title}')+f'<noscript>Cette page nécessite JavaScript.</noscript><script>{js}</script><script>{src}</script><script>ECE(window.SUJET);</script><script>{TY}</script></body></html>'
    open(B+f'site/ece/{name}.html','w').write(html);print('built',name)
    m=META.get(sid,{})
    (cards_stl if "lv:'tstl'" in src else cards).append(f'<a class="ec" href="{name}.html" style="--c:var(--{m.get("c","ece")})"><span class="n">ECE {n} · {th}</span><b>{title}</b><p>{m.get("d","")}</p><p>Chapitres : {m.get("ch","")} · {nparts} étapes dont {nap} appels</p><span class="st" data-id="{sid}" data-n="{nparts}"></span></a>')
idx=HEAD('Entraînement aux ECE')+f'''<div class="eidx"><a class="home" href="../index.html" style="text-decoration:none;font-weight:700;color:var(--mut)">← Accueil</a>
<h1>S’entraîner aux ECE</h1><p>Chaque sujet reproduit l’épreuve d’évaluation des compétences expérimentales : <b>1 heure</b>, un problème à résoudre, le <b>matériel à choisir</b> sur l’étagère, des <b>appels</b> à l’examinateur et une <b>grille de compétences</b> à la fin.</p>
<div class="how"><div><b>S’approprier</b>Lire les documents, extraire les données utiles.</div><div><b>Analyser</b>Choisir le matériel, proposer un protocole.</div><div><b>Réaliser</b>Manipuler, mesurer, modéliser.</div><div><b>Valider</b>Exploiter, comparer avec une référence (z-score).</div><div><b>Communiquer</b>Rédiger une conclusion argumentée.</div></div>
<h2 id="tspe" style="margin-top:26px">Terminale spécialité</h2><div class="eg">{"".join(cards)}</div><h2 id="stl" style="margin-top:30px">Terminale STL · SPCL</h2><div class="eg">{"".join(cards_stl)}</div>
<p class="small" style="margin-top:20px">Ta progression reste enregistrée dans ce navigateur. Le chronomètre peut être mis en pause en cliquant dessus.</p></div>
<script>document.documentElement.style.setProperty('--acc','var(--ece)');for(const s of document.querySelectorAll('.st')){{let d=0;try{{const l=JSON.parse(localStorage.getItem('ece.'+s.dataset.id+'.log')||'{{}}');d=Object.values(l).filter(x=>x.done).length}}catch(e){{}}s.textContent=d?(d>=+s.dataset.n?'Terminé ✓':'En cours : '+d+' / '+s.dataset.n):'Commencer ▶'}}</script><script>{TY}</script></body></html>'''
open(B+'site/ece/index.html','w').write(idx);print('built index')

lst=[]
for f in sorted(glob.glob('sujets/*.js')):
    src=open(f).read();name=os.path.basename(f)[:-3];sid=re.search(r"id:'([^']*)'",src).group(1);n=re.search(r"n:'([^']*)'",src).group(1);title=re.search(r"title:'([^']*)',dur",src).group(1)
    lst.append({'lv':'tstl' if "lv:'tstl'" in src else 'tspe','label':f'ECE {n} · {title}','href':f'ece/{name}.html','ch':META.get(sid,{}).get('ch','')})
json.dump(lst,open(B+'chapkit/ece_list.json','w'),ensure_ascii=False,indent=0)

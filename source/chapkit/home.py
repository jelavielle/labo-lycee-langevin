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
TH={'matiere':'Constitution et transformations de la matière','mouvement':'Mouvement et interactions','energie':'L’énergie : conversions et transferts','ondes':'Ondes et signaux'}
ECEL=[('ECE 1 · La solution de Dakin est-elle conforme ?','ece/ece01-dakin.html',[2,3]),('ECE 2 · Le degré d’acidité d’un vinaigre','ece/ece02-vinaigre.html',[3,10]),('ECE 3 · Le condensateur est-il dans la tolérance ?','ece/ece03-condensateur.html',[14]),('ECE 4 · Mesurer le diamètre d’un cheveu','ece/ece04-cheveu.html',[11]),('ECE 5 · Vérifier la deuxième loi de Newton','ece/ece05-chute.html',[6,7]),('ECE 6 · La capacité thermique massique de l’eau','ece/ece06-calorimetrie.html',[13])]
data=[{'n':n,'th':th,'t':t,'labs':l,'page':PAGES.get(n),'ece':[[a,b] for a,b,c in ECEL if n in c]} for n,th,t,l in CH]
theme=open('theme.css').read().replace('__FONTS__','fonts');TY=open('frac.js').read()+'\n'+open('typo.js').read()+'\n'+open('mobile.js').read();HERO=open('hero.js').read()
html=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Labo Lycée Langevin · physique-chimie</title><meta name="description" content="Labo Lycée Langevin (Beauvais) : labos virtuels, cours animés, exercices et entraînement aux ECE de physique-chimie pour la Terminale spécialité.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600&display=swap" rel="stylesheet">
<style>{theme}
.wrap{{max-width:1240px;margin:0 auto;padding:clamp(18px,3vw,40px) max(3vw,14px)}}
header{{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:24px;align-items:center}}
h1{{font-size:clamp(32px,5vw,52px);line-height:1.05;margin:.1em 0 .25em;text-wrap:balance}}
.kick{{color:var(--mut);margin:0;font-weight:700}}
.lead{{color:var(--mut);margin:0;max-width:60ch;font-size:17px}}
.legend{{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}}
.legend span{{display:inline-flex;align-items:center;gap:8px;padding:6px 12px;border-radius:999px;background:var(--card);border:1px solid var(--line);font-size:14px;font-weight:700}}
.legend i{{width:14px;height:14px;border-radius:50%}}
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
.ov{{position:fixed;inset:0;background:rgba(10,10,20,.45);display:none;align-items:center;justify-content:center;padding:16px;z-index:9}}
.ov.on{{display:flex}}
.win{{--acc:var(--matiere);width:min(560px,100%);max-height:90vh;overflow:auto;background:var(--card);border-radius:22px;padding:22px;box-shadow:0 20px 60px rgba(0,0,0,.25)}}
.win .head{{display:flex;gap:14px;align-items:center;margin-bottom:12px}}
.win .n{{width:56px;height:56px;border-radius:16px;background:var(--acc);color:#fff;display:flex;align-items:center;justify-content:center;font-size:30px;flex:none}}
.win h2{{margin:0;font-size:22px;line-height:1.15}}.win .th{{color:var(--mut);font-size:13px}}
.win a.item{{display:flex;justify-content:space-between;gap:10px;align-items:center;padding:12px 14px;border-radius:14px;background:var(--soft);text-decoration:none;margin:8px 0;font-weight:700}}
.win a.item:hover{{background:var(--acc-soft)}}
.win a.big{{background:var(--acc);color:#fff}}
.win a.big:hover{{filter:brightness(1.08);background:var(--acc)}}
.win .x{{margin-left:auto}}
.soon{{color:var(--mut);font-size:14px;margin:10px 2px}}
footer{{color:var(--mut);font-size:14px;margin-top:36px}}
@media(max-width:760px){{header{{grid-template-columns:minmax(0,1fr)}}.hero{{aspect-ratio:16/9}}}}
</style></head><body>
<div class="wrap">
<header><div><p class="kick">Physique-chimie · Terminale spécialité · Lycée Paul Langevin</p><h1>Labo Lycée Langevin</h1>
<p class="lead">Choisis ton chapitre : cours animé, gestes de laboratoire en animation, exercice de labo guidé et labos libres pour t’entraîner. Sans compte, sur ordinateur, tablette ou téléphone.</p>
<div class="legend">{''.join(f'<span><i style="background:var(--{k})"></i>{v}</span>' for k,v in TH.items())}</div></div>
<div class="hero" aria-hidden="true"><svg viewBox="0 0 500 400" id="heroSvg"></svg></div></header>
<div class="grid" id="grid"></div>
<footer>Labo Lycée Langevin : site de physique-chimie réalisé par M. Lavielle, professeur au lycée Paul Langevin de Beauvais. Simulations idéalisées, à confronter aux vraies mesures de TP.<br>Projet libre : contenus sous licence CC BY-SA 4.0, code sous licence MIT.</footer></div>
<div class="ov" id="ov" role="dialog" aria-modal="true" aria-labelledby="wt"><div class="win" id="win"></div></div>
<script>
{{
const D={json.dumps(data,ensure_ascii=False)},TH={json.dumps(TH,ensure_ascii=False)};
const g=document.getElementById('grid');
g.innerHTML=D.map(c=>`<button class="tile" data-n="${{c.n}}" style="--acc:var(--${{c.th}})"><span class="n num">${{c.n}}</span><b>${{c.t}}</b>${{c.page?'<span class="new">cours + exercice</span>':''}}<small>${{c.labs.length}} labo${{c.labs.length>1?'s':''}}${{c.page?' · cours animé · exercice guidé':''}}</small></button>`).join('')+
 `<h2 class="sec">Boîte à outils</h2>`+
 `<a class="tile ece" href="ece/index.html" style="text-decoration:none"><span class="n num">E</span><b>S’entraîner aux ECE</b><small>6 sujets : matériel à choisir, appels, grille de compétences</small></a>`+
 `<a class="tile ece" href="outils/gestes.html" style="text-decoration:none"><span class="n num">⚗</span><b>Les gestes du labo en vidéo</b><small>Dissolution, dilution, burette, pH-mètre</small></a>`+
 `<a class="tile ece" href="outils/atelier.html" style="text-decoration:none"><span class="n num">✓</span><b>Atelier verrerie</b><small>Choisis exactement ta pipette et ta fiole : missions au hasard</small></a>`+
 `<a class="tile ece" href="outils/maths.html" style="text-decoration:none;--acc:var(--maths)"><span class="n num">∫</span><b>Les maths du physicien</b><small>ln, exp, dérivées, primitives, linéarisation, équations différentielles, mécanique</small></a>`;
const ov=document.getElementById('ov'),win=document.getElementById('win');let last=null;
function open(n){{const c=D.find(x=>x.n===n);win.style.setProperty('--acc',`var(--${{c.th}})`);
 win.innerHTML=`<div class="head"><span class="n num">${{c.n}}</span><div><div class="th">${{TH[c.th]}} · Chapitre ${{c.n}}</div><h2 id="wt">${{c.t}}</h2></div><button class="x" aria-label="Fermer">✕</button></div>`+
 (c.page?`<a class="item big" href="${{c.page}}">Cours animé, animations et exercice de labo <span>→</span></a>`:`<p class="soon">Cours animé et exercice de labo guidé : bientôt disponibles.</p>`)+
 `<p class="th" style="margin:14px 2px 4px">Labos libres</p>`+c.labs.map(l=>`<a class="item" href="${{l[1]}}">${{l[0]}} <span>→</span></a>`).join('')+(c.ece.length?`<p class="th" style="margin:14px 2px 4px">S’entraîner à l’ECE</p>`+c.ece.map(l=>`<a class="item" href="${{l[1]}}" style="--acc:var(--ece)">${{l[0]}} <span>→</span></a>`).join(''):'');
 win.querySelector('.x').onclick=close;ov.classList.add('on');win.querySelector('a,button').focus()}}
function close(){{ov.classList.remove('on');last&&last.focus()}}
g.querySelectorAll('button.tile').forEach(b=>b.onclick=()=>{{last=b;open(+b.dataset.n)}});
ov.onclick=e=>{{if(e.target===ov)close()}};document.addEventListener('keydown',e=>{{if(e.key==='Escape')close()}});
{HERO}
}}
</script><script>{TY}</script></body></html>'''
open('../site/index.html','w').write(html);print('home ok')
m={}
for n,th,t,l in CH:
    for name,href in l:
        f=href.split('/')[-1].split('#')[0][:-5];m.setdefault(f,[n,th])
json.dump(m,open('../labkit/chapmap.json','w'),ensure_ascii=False)

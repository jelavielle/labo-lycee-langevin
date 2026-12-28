"""mkmentions.py lycee|college <fichier de sortie> : page « Mentions légales et licence »."""
import sys
site, out = sys.argv[1], sys.argv[2]
LY = site == 'lycee'
NOM = 'Labo Lycée Langevin' if LY else 'Labo Collège'
DEPOT = 'labo-lycee-langevin' if LY else 'labo-college'
URL = f'https://jerlav.forge.apps.education.fr/{DEPOT}/'
A = lambda url, txt=None: f'<a href="{url}" rel="noopener">{txt or url.replace("https://", "")}</a>'
local = ('les flashcards déjà sues, le niveau choisi, les mesures et réglages des labos et des ECE'
         if LY else 'les flashcards déjà sues, le niveau choisi et les records des questions flash')
html = f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mentions légales et licence · {NOM}</title><link href="assets/fonts.css" rel="stylesheet">
<style>
:root{{--ink:#1d2433;--mut:#5b6578;--line:#d8dde6;--acc:#2a6fdb;--bg:#fbfaf7}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "Atkinson Hyperlegible",system-ui,sans-serif}}
main{{max-width:860px;margin:0 auto;padding:28px 20px 60px}}
a{{color:var(--acc)}}h1{{font-size:clamp(28px,5vw,40px);line-height:1.1;margin:10px 0 6px}}h2{{font-size:22px;margin:32px 0 8px}}
.back{{text-decoration:none;font-size:15px}}p.lead{{color:var(--mut);margin:0 0 10px}}
.box{{border:1px solid var(--line);border-radius:10px;padding:12px 18px;background:#fff}}.box p{{margin:6px 0}}
code{{background:#eef1f5;padding:1px 5px;border-radius:4px;font-size:14px}}li{{margin:3px 0}}
</style></head><body><main>
<a class="back" href="index.html">← Retour à l’accueil</a>
<h1>Mentions légales et licence</h1>
<p class="lead">Qui publie ce site, où il est hébergé, ce qu’il fait (et ne fait pas) de vos données, et comment réutiliser ses contenus.</p>

<h2>Éditeur du site</h2>
<div class="box">
<p><b>{NOM}</b> ({A(URL)}) est un site pédagogique gratuit, sans publicité, publié par <b>M. Jérémy Lavielle</b>, professeur de physique-chimie au lycée Paul Langevin de Beauvais, qui en est le directeur de la publication.</p>
<p>Contact : bouton « Signaler · Idée » en bas des pages, ou ticket sur {A(f'https://forge.apps.education.fr/jerlav/{DEPOT}/-/issues', 'La Forge')} (compte de l’Éducation nationale).</p>
</div>

<h2>Hébergement</h2>
<div class="box">
<p>Le site est publié sur <b>La Forge des communs numériques éducatifs</b>, service édité par le ministère de l’Éducation nationale (Direction du numérique pour l’éducation, 110 rue de Grenelle, 75007 Paris) et hébergé par <b>Avenir Télématique</b>, 21 avenue de la Créativité, 59650 Villeneuve-d’Ascq, France ({A('https://projet.apps.education.fr/mentions-legales#forge', 'mentions légales de La Forge')}).</p>
<p>Le code source est aussi déposé sur GitHub (GitHub, Inc., États-Unis) : {A(f'https://github.com/jelavielle/{DEPOT}')}.</p>
</div>

<h2>Données personnelles</h2>
<ul>
<li><b>Aucun compte, aucune inscription, aucun cookie, aucune mesure d’audience, aucune publicité.</b> Les polices, les bibliothèques et les vidéos sont hébergées sur le site lui-même.</li>
<li>Pour garder votre progression ({local}), le navigateur l’enregistre <b>sur votre appareil seulement</b> (stockage local). Rien n’est envoyé : pour l’effacer, videz les données du site dans les réglages du navigateur.</li>
<li>Le bouton <b>« Signaler · Idée »</b> envoie, seulement quand vous cliquez sur « Envoyer », votre message, l’adresse de la page et son contexte (niveau, onglet, étape, téléphone ou ordinateur) à un formulaire <b>Google Forms</b> lu par M. Lavielle. Le message est anonyme : n’y écrivez ni nom, ni adresse, ni téléphone. Comme pour tout envoi sur Internet, Google reçoit techniquement l’adresse IP de l’appareil au moment de l’envoi.</li>
<li>Les liens vers d’autres sites (par exemple Labolycée pour les sujets officiels) ouvrent des sites qui ont leurs propres règles.</li>
<li>Pour faire supprimer un message envoyé, ou pour toute question sur vos données, contactez M. Lavielle (bouton ci-dessus). Vous pouvez aussi saisir la {A('https://www.cnil.fr/fr/plaintes', 'CNIL')}.</li>
</ul>

<h2>Licence et réutilisation</h2>
<div class="box">
<p><b>Contenus pédagogiques</b> (cours, exercices, labos, ECE, flashcards, vidéos, schémas) : licence <b>{A('https://creativecommons.org/licenses/by-sa/4.0/deed.fr', 'Creative Commons BY-SA 4.0')}</b>. Vous pouvez les copier, les distribuer et les modifier, y compris en classe, à condition de citer l’auteur (« Jérémy Lavielle, {NOM} ») et de partager vos versions sous la même licence.</p>
<p><b>Code</b> (pages HTML, JavaScript, CSS, scripts de fabrication) : licence <b>MIT</b> (fichier <code>LICENSE</code> du dépôt).</p>
<p><b>Ce qui n’est pas sous ces licences</b> : les bibliothèques et polices libres gardent leur propre licence (voir {A('apropos.html', 'Crédits, bibliothèques et outils')}) ; les sujets officiels, documents et sites cités en lien restent la propriété de leurs auteurs.</p>
</div>

<h2>Responsabilité</h2>
<p>Les contenus sont relus avec soin mais peuvent contenir des erreurs : merci de les signaler. Une partie du site a été produite avec l’aide d’une intelligence artificielle (Claude, d’Anthropic), puis relue et validée par M. Lavielle (détails sur la page {A('apropos.html', 'Crédits')}).</p>
</main><script src="assets/signaler.js" defer></script></body></html>'''
open(out, 'w', encoding='utf-8').write(html)
print('ok', out)

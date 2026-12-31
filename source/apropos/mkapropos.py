"""mkapropos.py lycee|college <fichier de sortie> : page « Crédits, bibliothèques et outils »."""
import sys
site, out = sys.argv[1], sys.argv[2]
LY = site == 'lycee'
NOM = 'Labo Lycée Langevin' if LY else 'Labo Collège'
DEPOT = 'labo-lycee-langevin' if LY else 'labo-college'
A = lambda url, txt=None: f'<a href="{url}" rel="noopener">{txt or url.replace("https://", "")}</a>'
libs = [('three.js', 'MIT', 'https://github.com/mrdoob/three.js', 'scènes 3D et animations'), ('KaTeX', 'MIT', 'https://github.com/KaTeX/KaTeX', 'écriture des formules et des vecteurs dans les flashcards')]
if LY:
    libs += [('PDF.js', 'Apache 2.0', 'https://github.com/mozilla/pdf.js', 'liseuse des documents PDF'),
             ('Pyodide', 'MPL 2.0', 'https://github.com/pyodide/pyodide', 'Python dans le navigateur, pour les codes du programme'),
             ('NumPy', 'BSD', 'https://github.com/numpy/numpy', 'calcul numérique (dans Pyodide)'),
             ('Matplotlib', 'licence Matplotlib (type BSD)', 'https://github.com/matplotlib/matplotlib', 'tracés et animations Python (dans Pyodide)')]
libs += [('Atkinson Hyperlegible', 'SIL OFL 1.1', 'https://fonts.google.com/specimen/Atkinson+Hyperlegible', 'police de texte, très lisible'),
         ('Fredoka', 'SIL OFL 1.1', 'https://fonts.google.com/specimen/Fredoka', 'police des titres')]
outils = [('Python 3', 'https://github.com/python/cpython', 'génère toutes les pages à partir du dossier source/'),
          ('Manim Community', 'https://github.com/ManimCommunity/manim', 'vidéos animées « style 3Blue1Brown »'),
          ('LaTeX (LuaLaTeX, mhchem)', 'https://tug.org/texlive/', 'formules des vidéos et fiches PDF'),
          ('FFmpeg', 'https://github.com/FFmpeg/FFmpeg', 'compression des vidéos'),
          ('Playwright', 'https://github.com/microsoft/playwright', 'tests automatiques des pages avant publication')]
skills = [('manimce-best-practices', 'https://github.com/adithya-s-k/manim_skill', 'bonnes pratiques Manim Community, pour écrire les vidéos'),
          ('Scientific Agent Skills', 'https://github.com/K-Dense-AI/scientific-agent-skills', 'bibliothèque de skills scientifiques (Python, tracés, unités et incertitudes)'),
          ('Mes skills : tppc, dspc, differenciationpc, animpc, datapc', ('skills/' if LY else 'https://jerlav.forge.apps.education.fr/labo-lycee-langevin/skills/'), 'fiches de TP, DS corrigés, différenciation, animations Python, exploitation de données ; partagés sous licence CC BY-SA 4.0')]
row = lambda cells: '<tr>' + ''.join(f'<td>{c}</td>' for c in cells) + '</tr>'
html = f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Crédits, bibliothèques et outils · {NOM}</title><link href="assets/fonts.css" rel="stylesheet">
<style>
:root{{--ink:#1d2433;--mut:#5b6578;--line:#d8dde6;--acc:#2a6fdb;--bg:#fbfaf7}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "Atkinson Hyperlegible",system-ui,sans-serif}}
main{{max-width:860px;margin:0 auto;padding:28px 20px 60px}}
a{{color:var(--acc)}}h1{{font-size:clamp(28px,5vw,40px);line-height:1.1;margin:10px 0 6px}}h2{{font-size:22px;margin:34px 0 8px}}
.back{{text-decoration:none;font-size:15px}}p.lead{{color:var(--mut);margin:0 0 10px}}
table{{width:100%;border-collapse:collapse;font-size:15px;margin:8px 0}}td,th{{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}}th{{background:#f0f2f6}}
code{{background:#eef1f5;padding:1px 5px;border-radius:4px;font-size:14px}}.box{{border:1px solid var(--line);border-radius:10px;padding:14px 18px;background:#fff}}
</style></head><body><main>
<a class="back" href="index.html">← Retour à l’accueil</a>
<h1>Crédits, bibliothèques et outils</h1>
<p class="lead">Comment ce site est fait et avec quels outils, pour les collègues ou les élèves qui voudraient le reprendre, le corriger ou le compléter.</p>
<h2>Le site et son auteur</h2>
<div class="box"><p>Je suis M. Lavielle, professeur de physique-chimie au lycée Paul Langevin de Beauvais, et j’ai monté ce site {'pour mes élèves' if LY else 'pour les élèves de collège, de la 6e à la 3e'}.</p>
<p>Je l’ai fait avec l’aide de Claude, une IA d’Anthropic ({A('https://claude.ai', 'claude.ai')}). Je lui ai donné mes cours, mes TP et mes DS en LaTeX, mes programmes Python et mes animations. À partir de là, Claude a écrit une grande partie du code, des animations, des vidéos, des exercices et des flashcards, en les adaptant à chaque niveau. J’ai choisi les contenus et la progression, puis j’ai tout relu.</p>
<p>Il reste sûrement des erreurs. Si vous en trouvez une, dites-le moi avec le bouton « Signaler · Idée » en bas des pages.</p></div>
<h2 id="merci">Merci à Thibault Giauffret</h2>
<div class="box"><p>Thibault Giauffret est professeur de physique-chimie et l’auteur du site <a href="https://www.ensciences.fr/" rel="noopener">enSciences</a>. Il partage librement l’<a href="https://www.ensciences.fr/latex" rel="noopener">extension LaTeX</a> qu’il utilise pour ses propres cours, et c’est grâce à elle que mes documents en LuaLaTeX ont cette belle structure. Un grand merci à lui !</p>
<p>Il a aussi créé <a href="https://physalea.ensciences.fr/alea/" rel="noopener">PhysAléa</a>, un générateur d’exercices de physique-chimie à données aléatoires, à partir de MathALÉA de l’association CoopMaths. Son code est ouvert et déposé sur <a href="https://forge.apps.education.fr/thibaultgiauffret/physalea" rel="noopener">La Forge</a>. Je le recommande à {'tous mes élèves' if LY else 'tous les élèves qui préparent la Seconde'}, comme ses <a href="https://www.ensciences.fr/anims" rel="noopener">animations et TP virtuels</a>.</p></div>
<h2>Bibliothèques libres utilisées par les pages</h2>
<p>Elles sont toutes hébergées sur le site lui-même (dossier <code>assets/</code>{', <code>py/</code>' if LY else ''}) : aucune n’est chargée depuis un autre site. Seul l’envoi volontaire d’un message avec le bouton « Signaler · Idée » passe par Google Forms (voir les <a href="mentions-legales.html">mentions légales</a>).</p>
<table><tr><th>Bibliothèque</th><th>Licence</th><th>Rôle</th><th>Code source</th></tr>
{''.join(row([n, l, r, A(u)]) for n, l, u, r in libs)}</table>
<h2>Outils de fabrication</h2>
<p>Ces outils servent seulement à produire le site ; les élèves n’en ont pas besoin.</p>
<table><tr><th>Outil</th><th>Usage</th><th>Lien</th></tr>
{''.join(row([n, r, A(u)]) for n, u, r in outils)}</table>
<h2>Intelligence artificielle et « skills »</h2>
<p>Un <i>skill</i> est un ensemble d’instructions et d’exemples qu’on donne à l’IA pour qu’elle travaille selon des règles précises. Ceux qui ont servi pour ce projet :</p>
<table><tr><th>Skill</th><th>Usage</th><th>Où le trouver</th></tr>
{''.join(row([n, r, A(u)]) for n, u, r in skills)}</table>
<p>Mes skills sont aussi téléchargeables directement, un fichier <code>.zip</code> par skill, à importer dans Claude : {A(('' if LY else 'https://jerlav.forge.apps.education.fr/labo-lycee-langevin/') + 'skills/', 'page des skills')} (mode d’emploi dans {A('https://github.com/jelavielle/labo-lycee-langevin/blob/main/skills/README.md', 'le README des skills')}).</p>
<p>Assistant utilisé : Claude (Anthropic), {A('https://claude.ai', 'claude.ai')}.</p>
<h2>Reprendre ou améliorer le site</h2>
<ul>
<li>Code source : {A(f'https://github.com/jelavielle/{DEPOT}')} et sur La Forge des communs numériques éducatifs : {A(f'https://forge.apps.education.fr/jerlav/{DEPOT}')}.</li>
<li>Licences : code sous licence MIT, contenus pédagogiques sous licence CC BY-SA 4.0 (fichiers <code>LICENSE</code> et <code>LICENCE-CONTENUS.md</code> du dépôt ; détails dans les <a href="mentions-legales.html">mentions légales</a>).</li>
<li>Reconstruire le site : {'<code>sh source/build.sh</code>' if LY else '<code>python3 source/kit/gen.py</code>'} (Python 3 suffit).</li>
<li>Ajouter des flashcards : fichiers texte <code>source/flash/data/*.txt</code>, une carte par ligne au format <code>question :: réponse</code>, puis <code>python3 source/flash/mkflash.py {"lycee" if LY else "college"} flash</code>.</li>
<li>Modifier une vidéo : scripts Manim dans <code>source/videos/</code> (une classe par vidéo).</li>
</ul>
</main><script src="assets/signaler.js" defer></script></body></html>'''
open(out, 'w').write(html)
print('ok', out)

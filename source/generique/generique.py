"""Version générique du site : « Laboratoire PC Lycée » / « Laboratoire PC Collège ».

Même contenu que Labo Lycée Langevin et Labo Collège, sans mention de l'établissement.
Appelé par la chaîne de publication des projets La Forge laboratoire-pc-lycee et
laboratoire-pc-college, sur une copie fraîche du dépôt :

    python3 source/generique/generique.py <dossier_du_site>

1. remplace les fiches méthode par leur version au pied de page générique
   (source/generique/docs/…, mêmes noms de fichiers) ;
2. réécrit le nom du site, les adresses des sites et retire les mentions
   « lycée Paul Langevin » / « Beauvais » dans tous les fichiers texte.
"""
import os, re, shutil, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
HERE = os.path.dirname(os.path.abspath(__file__))

# Remplacements, dans l'ordre (les plus précis d'abord).
R = [
    # nom de l'auteur : initiales seulement sur les sites publics
    ('publié par <b>M. Jérémy Lavielle</b>', 'publié par <b>J. L.</b> (identité communiquée à l’hébergeur, conformément à l’article 6-III-2 de la loi pour la confiance dans l’économie numérique)'),
    ('M. Jérémy Lavielle', 'J. L.'), ('Jérémy Lavielle', 'J. L.'), ('M. Lavielle', 'J. L.'), ('JÉRÉMY LAVIELLE', 'J. L.'),
    # liens qui contiennent le nom (dépôts GitHub et La Forge du site d'origine)
    ('https://github.com/jelavielle/labo-lycee-langevin/blob/main/skills/README.md', 'README.md'),
    ('https://github.com/jelavielle/labo-lycee-langevin/tree/main/skills/tppc', 'tppc/SKILL.md'),
    ('https://github.com/jelavielle/labo-lycee-langevin/tree/main/skills/dspc', 'dspc/SKILL.md'),
    ('https://github.com/jelavielle/labo-lycee-langevin/tree/main/skills/differenciationpc', 'differenciationpc/SKILL.md'),
    ('https://github.com/jelavielle/labo-lycee-langevin/tree/main/skills/animpc', 'animpc/SKILL.md'),
    ('https://github.com/jelavielle/labo-lycee-langevin/tree/main/skills/datapc', 'datapc/SKILL.md'),
    ('(mode d’emploi dans <a href="README.md" rel="noopener">le README des skills</a>)', '(mode d’emploi dans <a href="skills/README.md" rel="noopener">le README des skills</a>)'),
    (', ou ticket sur <a href="https://forge.apps.education.fr/jerlav/labo-lycee-langevin/-/issues" rel="noopener">La Forge</a> (compte de l’Éducation nationale)', ''),
    (', ou ticket sur <a href="https://forge.apps.education.fr/jerlav/labo-college/-/issues" rel="noopener">La Forge</a> (compte de l’Éducation nationale)', ''),
    (', prof au lycée Paul Langevin de Beauvais,', ', prof de lycée,'),
    ("+', au lycée Paul Langevin'", ''),
    ('Physique-chimie au lycée Paul Langevin', 'Physique-chimie au lycée'),
    (', professeur de physique-chimie au lycée Paul Langevin de Beauvais, qui', ', professeur de physique-chimie, qui'),
    ('professeur au lycée Paul Langevin de Beauvais', 'professeur de physique-chimie'),
    (' au lycée Paul Langevin de Beauvais', ''),
    (' Lycée Paul Langevin, Beauvais.', ''),
    (', Lycée Paul Langevin (Beauvais)', ''),
    ("+' · Lycée Paul Langevin'", ''),
    (' · Lycée Paul Langevin', ''),
    (' — Terminale spé, Lycée Paul Langevin.', ' — Terminale spé.'),
    ('Labo Lycée Langevin (Beauvais)', 'Laboratoire PC Lycée'),
    # adresses des sites publiés (le code source reste sur les dépôts d'origine)
    ('jerlav.forge.apps.education.fr/labo-lycee-langevin', 'laboratoire-pc.forge.apps.education.fr/laboratoire-pc-lycee'),
    ('jerlav.forge.apps.education.fr/labo-college', 'laboratoire-pc.forge.apps.education.fr/laboratoire-pc-college'),
    ('data-repo="labo-lycee-langevin"', 'data-repo="laboratoire-pc-lycee"'),
    ('data-repo="labo-college"', 'data-repo="laboratoire-pc-college"'),
    ('Labo Lycée Langevin', 'Laboratoire PC Lycée'),
    ('Labo Lycée', 'Laboratoire PC Lycée'),
    ('Labo Collège', 'Laboratoire PC Collège'),
    ('Labo Prépa', 'Laboratoire PC Prépa'),
]

# Paragraphes et puces qui renvoient aux dépôts au nom de l'auteur
RX = [
    (re.compile(r'<li>Code source : <a href="https://github\.com/jelavielle/[^<]*</a>[^<]*<a href="https://forge\.apps\.education\.fr/jerlav/[^<]*</a>\.</li>'), '<li>Code source : disponible sur demande, avec le bouton « Signaler · Idée ».</li>'),
    (re.compile(r'<p>Le code source est aussi déposé sur GitHub[^<]*<a href="https://github\.com/jelavielle/[^<]*</a>\.</p>'), ''),
]
TEXTE = ('.html', '.htm', '.js', '.mjs', '.json', '.css', '.svg', '.xml', '.txt', '.md', '.webmanifest')
SAUTE = {'.git', 'source', 'node_modules'}

# 1. fiches méthode au pied de page générique
src = os.path.join(HERE, 'docs')
n_pdf = 0
if os.path.isdir(src):
    for d, _, fs in os.walk(src):
        for f in fs:
            if f.endswith('.pdf'):
                rel = os.path.relpath(os.path.join(d, f), src)
                dst = os.path.join(ROOT, 'docs', rel)
                if os.path.exists(dst):
                    shutil.copyfile(os.path.join(d, f), dst); n_pdf += 1

# 2. textes
n_fic = 0
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x not in SAUTE]
    for f in fs:
        if not f.endswith(TEXTE):
            continue
        p = os.path.join(d, f)
        try:
            s = open(p, encoding='utf-8').read()
        except UnicodeDecodeError:
            continue
        t = s
        for a, b in R:
            t = t.replace(a, b)
        for a, b in RX:
            t = a.sub(b, t)
        if t != s:
            open(p, 'w', encoding='utf-8').write(t); n_fic += 1

# 3. PDF : nom de l'auteur -> initiales, « Lycée Paul Langevin » -> nom du site (si PyMuPDF est installé)
try:
    sys.path.insert(0, HERE)
    from anonymise_pdf import anonymise
    site = 'Laboratoire PC Collège' if os.path.exists(os.path.join(ROOT, 'docs', 'c6')) else 'Laboratoire PC Lycée'
    n_an = 0
    for d, ds, fs in os.walk(os.path.join(ROOT, 'docs')):
        for f in fs:
            if f.endswith('.pdf'):
                p = os.path.join(d, f)
                try:
                    if anonymise(p, site=site):
                        os.replace(p + '.tmp', p); n_an += 1
                except Exception as e:
                    print('PDF non traité :', p, e)
    print('%d PDF anonymisés' % n_an)
except ImportError:
    print('PyMuPDF absent : PDF non anonymisés')

# 4. contrôle : il ne doit rester « Langevin » que dans les liens vers le code source
reste = []
ok = re.compile(r'(github\.com/jelavielle|forge\.apps\.education\.fr/jerlav)/labo-(lycee-langevin|college)')
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x not in SAUTE]
    for f in fs:
        if f.endswith(TEXTE):
            p = os.path.join(d, f)
            try:
                for i, l in enumerate(open(p, encoding='utf-8'), 1):
                    if re.search('angevin|avielle|J[ée]r[ée]my|jerlav', ok.sub('', l)):
                        reste.append('%s:%d' % (os.path.relpath(p, ROOT), i))
            except UnicodeDecodeError:
                pass
print('%d fiches PDF remplacées, %d fichiers texte modifiés' % (n_pdf, n_fic))
if reste:
    print('Mentions restantes :', *reste[:30], sep='\n  ')

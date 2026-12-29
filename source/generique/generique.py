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
    ('jerlav.forge.apps.education.fr/labo-lycee-langevin', 'jerlav.forge.apps.education.fr/laboratoire-pc-lycee'),
    ('jerlav.forge.apps.education.fr/labo-college', 'jerlav.forge.apps.education.fr/laboratoire-pc-college'),
    ('data-repo="labo-lycee-langevin"', 'data-repo="laboratoire-pc-lycee"'),
    ('data-repo="labo-college"', 'data-repo="laboratoire-pc-college"'),
    ('Labo Lycée Langevin', 'Laboratoire PC Lycée'),
    ('Labo Collège', 'Laboratoire PC Collège'),
    ('Labo Prépa', 'Laboratoire PC Prépa'),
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
        if t != s:
            open(p, 'w', encoding='utf-8').write(t); n_fic += 1

# 3. contrôle : il ne doit rester « Langevin » que dans les liens vers le code source
reste = []
ok = re.compile(r'(github\.com/jelavielle|forge\.apps\.education\.fr/jerlav)/labo-lycee-langevin')
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x not in SAUTE]
    for f in fs:
        if f.endswith(TEXTE):
            p = os.path.join(d, f)
            try:
                for i, l in enumerate(open(p, encoding='utf-8'), 1):
                    if 'angevin' in ok.sub('', l):
                        reste.append('%s:%d' % (os.path.relpath(p, ROOT), i))
            except UnicodeDecodeError:
                pass
print('%d fiches PDF remplacées, %d fichiers texte modifiés' % (n_pdf, n_fic))
if reste:
    print('Mentions restantes :', *reste[:30], sep='\n  ')

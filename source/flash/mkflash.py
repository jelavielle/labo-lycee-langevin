"""mkflash.py lycee|college <dossier de sortie> : page flashcards (index.html) + counts.json
Une carte par ligne dans data/<niveau>.txt : « question :: réponse » ; « ## clé | titre » ouvre un chapitre."""
import sys, json, re, os, html as H, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
site, out = sys.argv[1], sys.argv[2]
D = os.path.join(HERE, 'data') + '/' if os.path.isdir(os.path.join(HERE, 'data')) else HERE + '/'
def parse(txt):
    lv = {}; cur = None; chap = None
    for line in open(txt, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('# '): continue
        if line.startswith('#> '): cur = line[3:].strip(); lv[cur] = []; continue
        if line.startswith('## '):
            k, t = [x.strip() for x in line[3:].split('|', 1)]
            chap = {'id': k, 't': t, 'c': []}; lv.setdefault(cur, []).append(chap); continue
        q, a = line.split(' :: ', 1); chap['c'].append([q.strip(), a.strip()])
    return lv
def label(k):
    m = re.match(r'([a-z]*)(\d+)$', k); f, n = m.group(1), int(m.group(2))
    return (f.upper() + ' ' if f else 'Ch. ') + str(n)
if site == 'lycee':
    names = [('seconde', 'Seconde'), ('premiere', 'Première spé'), ('terminale', 'Terminale spé'), ('stl1', 'Première STL'), ('stl2', 'Terminale STL'), ('sti1', 'Première STI2D'), ('sti2', 'Terminale STI2D'), ('bts', 'BTS Ciel')]
    data = {k: parse(D + k + '.txt')[None] for k, _ in names}
    title, key = 'Labo Lycée Langevin', 'labo-lycee-flash'
else:
    names = [('c6', '6e'), ('c5', '5e'), ('c4', '4e'), ('c3', '3e'), ('dnb', 'Brevet')]
    data = parse(D + 'college.txt'); title, key = 'Labo Collège', 'labo-college-flash'
MATH = re.compile(r'\$([^$]+)\$')
def katex_all(texts):
    r = subprocess.run(['node', os.path.join(HERE, 'katex', 'render.js')], input=json.dumps(texts), capture_output=True, text=True, check=True)
    o = json.loads(r.stdout)
    if o['err']: sys.exit('Erreurs KaTeX :\n' + '\n'.join(o['err']))
    return dict(zip(texts, o['out']))
segs = sorted({m for v in data.values() for c in v for q in c['c'] for t in q for m in MATH.findall(t)})
KX = katex_all(segs) if segs else {}
BR = '<br>'
def lignes(x, i, n, ans):
    """Retours à la ligne pour la lisibilité : « // » explicite partout ; dans les réponses,
    aussi avant « ; », « d’où », « soit », « avec », et après une formule suivie d’une explication."""
    x = H.escape(x, quote=False).replace(' // ', BR)
    if not ans: return x
    for a, b in ((' ; ', BR), (', d’où ', ','+BR+'d’où '), (', soit ', ','+BR+'soit '), (', avec ', ','+BR+'avec ')):
        x = x.replace(a, b)
    if i > 0 and len(x) > 20:
        for a in (' : ', ', '):
            if x.startswith(a): x = BR + x[len(a)].upper() + x[len(a)+1:]; break
    return x
def rich(t, ans=False):
    parts = MATH.split(t)
    return ''.join(KX[x] if i % 2 else lignes(x, i, len(parts), ans) for i, x in enumerate(parts))
for v in data.values():
    for c in v:
        c['c'] = [[rich(q), rich(a, True)] for q, a in c['c']]
OUT = []; counts = {}
for k, n in names:
    chs = data[k]
    OUT.append({'k': k, 'n': n, 'ch': [{'id': c['id'], 'l': label(c['id']), 't': c['t'], 'c': c['c']} for c in chs]})
    counts[k] = {c['id']: len(c['c']) for c in chs}
os.makedirs(out, exist_ok=True)
html = open(os.path.join(HERE, 'flash.tpl.html')).read().replace('__DATA__', json.dumps(OUT, ensure_ascii=False)).replace('__SITE__', title).replace('__KEY__', key)
open(out + '/index.html', 'w').write(html)
json.dump(counts, open(out + '/counts.json', 'w'))
print(sum(sum(v.values()) for v in counts.values()), 'cartes ;', {k: sum(v.values()) for k, v in counts.items()})

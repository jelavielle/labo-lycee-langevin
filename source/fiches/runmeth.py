import sys, importlib, os, re, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
import methgen
from methgen import build
NIV = {'terminale': 'Terminale spécialité', 'premiere': 'Première spécialité', 'seconde': 'Seconde', 'stl1': 'Première STL', 'stl2': 'Terminale STL', 'sti1': 'Première STI2D', 'sti2': 'Terminale STI2D', 'bts': 'BTS Ciel', 'c6': 'Sixième', 'c5': 'Cinquième', 'c4': 'Quatrième', 'c3': 'Troisième', 'dnb': 'Brevet'}
def slug(t):
    t = re.sub(r'\\[a-zA-Z]+', '', t); t = re.sub(r'[$_{}\\]', '', t)
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '-', t).strip('-')
lv = sys.argv[1]; out = sys.argv[2]; only = [int(x) for x in sys.argv[3:]]
M = importlib.import_module('meth_' + lv)
if getattr(M, 'VEC', '') == 'vec': methgen.PRE = methgen.PRE.replace(r'\newcommand{\V}[1]{\overrightarrow{#1}}', r'\newcommand{\V}[1]{\vec{#1}}')
key = lambda k: (('',) + k if len(k) == 2 else k) if isinstance(k, tuple) else ('', k, 1)
for k, F in sorted(M.F.items(), key=lambda kv: key(kv[0])):
    fam, ch, sub = key(k)
    if only and ch not in only: continue
    F = dict(F, n='%d.%d' % (ch, sub), **({'pied': M.PIED} if hasattr(M, 'PIED') else {}))
    if os.environ.get('PIED'): F['pied'] = os.environ['PIED']
    name = 'Fiche-methode-%s%02d-%d-%s' % (fam, ch, sub, slug(F['titre'].replace('Comment ', '').rstrip(' ?'))[:48])
    ok, pages, over, err = build(F, NIV[lv], out, name)
    print(('OK ' if ok and pages == 1 else 'PB ') + name, 'pages=%s' % pages, 'overfull=%s' % [round(float(o)) for o in over if float(o) > 2], err[-800:] if err else '')

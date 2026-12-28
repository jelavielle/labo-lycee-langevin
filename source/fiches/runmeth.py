import sys, importlib, os, re, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from methgen import build
NIV = {'terminale': 'Terminale spécialité', 'premiere': 'Première spécialité', 'seconde': 'Seconde', 'stl1': 'Première STL', 'stl2': 'Terminale STL', 'sti1': 'Première STI2D', 'sti2': 'Terminale STI2D', 'bts': 'BTS Ciel'}
def slug(t):
    t = re.sub(r'[$_{}\\]', '', t)
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '-', t).strip('-')
lv = sys.argv[1]; out = sys.argv[2]; only = [int(x) for x in sys.argv[3:]]
M = importlib.import_module('meth_' + lv)
for k, F in sorted(M.F.items()):
    if only and k not in only: continue
    name = 'Fiche-methode-ch%02d-%s' % (k, slug(F['titre'].replace('Comment ', '').rstrip(' ?'))[:48])
    ok, pages, over, err = build(F, NIV[lv], out, name)
    print(('OK ' if ok and pages == 1 else 'PB ') + name, 'pages=%s' % pages, 'overfull=%s' % [round(float(o)) for o in over if float(o) > 2], err[-800:] if err else '')

"""Copie les fiches méthode compilées d'un niveau dans docs/<dossier>/fiches-methode et met à jour docs_<niveau>.json.
Usage : python3 integrer.py <niveau> <dossier_pdf> [dossier_docs]"""
import json, glob, os, sys, importlib, shutil, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
lv, src = sys.argv[1], sys.argv[2]; dd = sys.argv[3] if len(sys.argv) > 3 else lv
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
M = importlib.import_module('meth_' + lv)
dst = os.path.join(root, 'docs', dd, 'fiches-methode')
if os.path.isdir(dst): shutil.rmtree(dst)
os.makedirs(dst)
files = {}
for f in sorted(glob.glob(os.path.join(src, 'Fiche-methode-*.pdf'))):
    m = re.match(r'Fiche-methode-([a-z]*)(\d+)-(\d+)-', os.path.basename(f)); shutil.copy(f, dst)
    files[(m[1], int(m[2]), int(m[3]))] = os.path.basename(f)
p = os.path.join(root, 'source', 'chapkit', 'docs_%s.json' % lv)
d = json.load(open(p)) if os.path.exists(p) else {}
for L in d.values(): L[:] = [e for e in L if not e[0].startswith('Fiche méthode')]
key = lambda k: (('',) + k if len(k) == 2 else k) if isinstance(k, tuple) else ('', k, 1)
for k in sorted(M.F, key=key):
    fam, ch, sub = key(k); F = M.F[k]
    L = d.setdefault(('%s%02d' % (fam, ch)) if fam else str(ch), [])
    i = max([j + 1 for j, e in enumerate(L) if e[0].startswith(('Cours', 'Fiche'))] or [0])
    t = re.sub(r'\\textsuperscript\{(.*?)\}', r'\1', F['titre'])
    t = re.sub(r'\\V\{(\w+)\}', '\\1\u20d7', t).replace('\\Delta ', 'Δ').replace('$', '').replace('\\', '')
    L.insert(i, ['Fiche méthode %d.%d : %s' % (ch, sub, t), 'docs/%s/fiches-methode/%s' % (dd, files[(fam, ch, sub)])])
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
print(len(files), 'fiches intégrées dans', dst)

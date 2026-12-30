"""Ajoute le bouton « Signaler · Idée » aux pages HTML qui ne l’ont pas encore d’un site (idempotent).
Usage : python3 inject_signaler.py <racine du site> <nom du dépôt sur La Forge>"""
import os, sys
root, repo = os.path.abspath(sys.argv[1]), sys.argv[2]
SKIP = {'.git', 'source', 'node_modules'}
n = 0
for d, dirs, files in os.walk(root):
    dirs[:] = [x for x in dirs if x not in SKIP]
    for f in files:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f)
        s = open(p, encoding='utf-8').read()
        if 'signaler.js' in s or 'fbbtn' in s or '__fbk' in s: continue
        rel = os.path.relpath(os.path.join(root, 'assets', 'signaler.js'), d).replace(os.sep, '/')
        tag = f'<script src="{rel}" data-repo="{repo}" defer></script>'
        i = s.lower().rfind('</body>')
        s = s[:i] + tag + s[i:] if i >= 0 else s + tag
        open(p, 'w', encoding='utf-8').write(s); n += 1
print(n, 'pages complétées')

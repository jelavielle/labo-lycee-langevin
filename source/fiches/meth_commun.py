"""Reprise d'une fiche méthode d'un autre niveau (même notion), avec un nouvel en-tête de chapitre."""
import copy, importlib, re

def _walk(x, f):
    if isinstance(x, str): return f(x)
    if isinstance(x, (list, tuple)): return type(x)(_walk(y, f) for y in x)
    if isinstance(x, dict): return {a: _walk(b, f) for a, b in x.items()}
    return x

def reprise(module, cle, chap, vec='overrightarrow'):
    f = copy.deepcopy(importlib.import_module(module).F[cle])
    def conv(s):
        s = re.sub(r' ?\(fiche \d+\.\d+\)', '', s)
        s = re.sub(r'de la fiche \d+\.\d+', 'de la fiche méthode associée', s)
        s = re.sub(r'\(fiche \d+\.\d+\)', '', s)
        return s.replace('\\vec{', '\\overrightarrow{') if vec == 'overrightarrow' else s
    f = _walk(f, conv); f['chap'] = chap
    return f

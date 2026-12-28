# Fiches méthode — Première STL (PCM et SPCL)
from meth_commun import reprise
import meth_stl_new as N, copy
T = {('pcm', 1): 'Mesure et incertitudes', ('pcm', 2): 'Structure des molécules et interactions', ('pcm', 3): 'Molécules organiques et chiralité',
     ('pcm', 4): 'Solvants, solutés et solutions', ('pcm', 5): 'Acides et bases', ('pcm', 6): 'Cinétique d’une transformation', ('pcm', 7): 'Décrire un mouvement',
     ('pcm', 8): 'Lois de Newton, frottements et viscosité', ('pcm', 9): 'Énergie cinétique, travail et puissance', ('pcm', 10): 'Ondes mécaniques et sonores',
     ('pcm', 11): 'Ondes électromagnétiques et photons', ('spcl', 1): 'Sécurité au laboratoire et chimie verte', ('spcl', 2): 'Synthèse d’un composé organique',
     ('spcl', 3): 'Réactions de synthèse', ('spcl', 4): 'Analyses physico-chimiques', ('spcl', 5): 'Dosages par étalonnage', ('spcl', 6): 'Dosages par titrage',
     ('spcl', 7): 'Image, couleur et vision', ('spcl', 8): 'Lentilles minces et focométrie', ('spcl', 9): 'L’appareil photographique numérique',
     ('spcl', 10): 'Instruments et chaîne de mesure', ('spcl', 11): 'Régulation tout ou rien'}
chap = lambda f, n: '%s %d · %s' % ('PCM' if f == 'pcm' else 'SPCL', n, T[(f, n)])
SRC = {('pcm', 1, 1): ('meth_sti1', (1, 1)), ('pcm', 2, 1): ('meth_p2', (7, 1)), ('pcm', 2, 2): ('meth_premiere', (7, 2)),
       ('pcm', 3, 1): ('meth_premiere', (8, 1)), ('pcm', 3, 2): ('meth_p2', (8, 2)), ('pcm', 4, 1): ('meth_premiere', (13, 1)),
       ('pcm', 5, 1): ('meth_t1', (1, 1)), ('pcm', 5, 2): ('meth_t1', (1, 2)), ('pcm', 6, 1): ('meth_t1', (5, 1)), ('pcm', 6, 2): ('meth_t1', (5, 2)),
       ('pcm', 7, 1): ('meth_p2', (10, 1)), ('pcm', 8, 1): ('meth_premiere', (10, 2)), ('pcm', 9, 1): ('meth_p2', (11, 1)),
       ('pcm', 10, 1): ('meth_p2', (9, 1)), ('pcm', 10, 2): ('meth_premiere', (9, 2)), ('pcm', 11, 1): ('meth_p2', (5, 1)), ('pcm', 11, 2): ('meth_premiere', (5, 2)),
       ('spcl', 2, 1): ('meth_premiere', (14, 1)), ('spcl', 2, 2): ('meth_p2', (14, 2)), ('spcl', 3, 1): ('meth_t3', (12, 4)),
       ('spcl', 4, 1): ('meth_t1', (2, 3)), ('spcl', 5, 1): ('meth_p2', (2, 2)), ('spcl', 5, 2): ('meth_t1', (2, 2)),
       ('spcl', 6, 1): ('meth_t1', (3, 2)), ('spcl', 6, 2): ('meth_t1', (3, 3)), ('spcl', 7, 1): ('meth_premiere', (4, 1)),
       ('spcl', 8, 1): ('meth_p2', (6, 1)), ('spcl', 8, 2): ('meth_premiere', (6, 2)), ('spcl', 10, 1): ('meth_bts', (1, 2))}
F = {k: reprise(m, c, chap(k[0], k[1])) for k, (m, c) in SRC.items()}
for k, n in {('spcl', 1, 1): 'securite', ('spcl', 9, 1): 'photo', ('spcl', 11, 1): 'regulation'}.items():
    F[k] = dict(copy.deepcopy(N.F[n]), chap=chap(k[0], k[1]))

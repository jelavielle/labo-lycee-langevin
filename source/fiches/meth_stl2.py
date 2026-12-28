# Fiches méthode — Terminale STL (PCM et SPCL)
from meth_commun import reprise
import meth_stl_new as N, copy
T = {('pcm', 1): 'Stéréochimie', ('pcm', 2): 'Acides et bases en solution aqueuse', ('pcm', 3): 'Oxydoréduction et piles', ('pcm', 4): 'Cinétique chimique',
     ('pcm', 5): 'Radioactivité', ('pcm', 6): 'Mouvements et interactions', ('pcm', 7): 'Énergie mécanique', ('pcm', 8): 'Énergie chimique',
     ('pcm', 9): 'Énergie électrique', ('pcm', 10): 'Énergie et ondes', ('spcl', 1): 'Dosages : pH-métrie, conductimétrie, potentiométrie',
     ('spcl', 2): 'Solubilité et précipitation', ('spcl', 3): 'Synthèses et spectroscopies', ('spcl', 4): 'Mécanismes et stéréochimie',
     ('spcl', 5): 'Oscillateurs et ondes', ('spcl', 6): 'Des ondes pour mesurer', ('spcl', 7): 'Des ondes pour observer',
     ('spcl', 8): 'Transmettre et stocker l’information', ('spcl', 9): 'Régulation', ('spcl', 10): 'Transferts thermiques', ('spcl', 11): 'Fluides et distillation'}
chap = lambda f, n: '%s %d · %s' % ('PCM' if f == 'pcm' else 'SPCL', n, T[(f, n)])
SRC = {('pcm', 2, 1): ('meth_t2', (10, 1)), ('pcm', 2, 2): ('meth_t2', (10, 2)), ('pcm', 3, 1): ('meth_t2', (9, 1)), ('pcm', 3, 2): ('meth_t2', (9, 4)),
       ('pcm', 4, 1): ('meth_t1', (5, 3)), ('pcm', 5, 1): ('meth_t1', (4, 1)), ('pcm', 5, 2): ('meth_terminale', (4, 3)),
       ('pcm', 6, 1): ('meth_terminale', (7, 1)), ('pcm', 6, 2): ('meth_terminale', (8, 1)), ('pcm', 7, 1): ('meth_t2', (7, 4)),
       ('pcm', 8, 1): ('meth_premiere', (12, 1)), ('pcm', 8, 2): ('meth_p2', (12, 2)), ('pcm', 9, 1): ('meth_t3', (14, 1)), ('pcm', 9, 2): ('meth_terminale', (14, 2)),
       ('pcm', 10, 1): ('meth_t2', (11, 1)), ('pcm', 10, 2): ('meth_terminale', (16, 1)),
       ('spcl', 1, 1): ('meth_t1', (3, 3)), ('spcl', 1, 2): ('meth_t1', (3, 4)), ('spcl', 3, 1): ('meth_t1', (2, 3)), ('spcl', 3, 2): ('meth_terminale', (12, 2)),
       ('spcl', 4, 1): ('meth_t3', (12, 3)), ('spcl', 5, 1): ('meth_premiere', (9, 2)), ('spcl', 6, 1): ('meth_t2', (11, 4)), ('spcl', 6, 2): ('meth_t2', (11, 2)),
       ('spcl', 7, 1): ('meth_terminale', (15, 1)), ('spcl', 7, 2): ('meth_t2', (11, 3)), ('spcl', 8, 1): ('meth_sti2', (12, 2)), ('spcl', 8, 2): ('meth_bts', (10, 2)),
       ('spcl', 10, 1): ('meth_t3', (13, 3)), ('spcl', 10, 2): ('meth_t3', (13, 4)), ('spcl', 11, 1): ('meth_t3', (17, 3)), ('spcl', 11, 2): ('meth_t3', (17, 4))}
F = {k: reprise(m, c, chap(k[0], k[1])) for k, (m, c) in SRC.items()}
for k, n in {('pcm', 1, 1): 'stereo', ('spcl', 2, 1): 'solubilite', ('spcl', 4, 2): 'stereo', ('spcl', 9, 1): 'regulation'}.items():
    F[k] = dict(copy.deepcopy(N.F[n]), chap=chap(k[0], k[1]))

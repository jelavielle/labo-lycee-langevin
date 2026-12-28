# Fiches méthode — Première STI2D : fiches propres + fiches communes reprises des autres niveaux (mêmes notions)
import copy, importlib
F = {}
T = {1: 'Mesure et incertitudes', 2: 'L’énergie et ses enjeux', 3: 'Énergie chimique et combustions', 4: 'Circuits électriques en courant continu',
     5: 'Signaux électriques périodiques', 6: 'Énergie interne et transferts thermiques', 7: 'Mouvements et forces', 8: 'Énergie mécanique',
     9: 'Énergie transportée par la lumière', 10: 'Matériaux et organisation de la matière', 11: 'Solutions et sécurité au laboratoire',
     12: 'Oxydoréduction, corrosion et piles', 13: 'Notion d’onde', 14: 'Ondes sonores', 15: 'Ondes électromagnétiques'}
chap = lambda n: 'Chapitre %d · %s' % (n, T[n])

def reprise(k, module, cle):
    f = copy.deepcopy(importlib.import_module(module).F[cle])
    conv = lambda s: s.replace('\\vec{', '\\overrightarrow{') if isinstance(s, str) else s
    def walk(x):
        if isinstance(x, str): return conv(x)
        if isinstance(x, (list, tuple)): return type(x)(walk(y) for y in x)
        if isinstance(x, dict): return {a: walk(b) for a, b in x.items()}
        return x
    f = walk(f); f['chap'] = chap(k[0]); F[k] = f

F[(1, 1)] = dict(chap=chap(1), titre='Comment exprimer un résultat de mesure avec son incertitude ?',
etapes=[
('Répéter la mesure', '$n$ mesures indépendantes $x_1$, $x_2$… $x_n$ dans les mêmes conditions.'),
('Calculer la moyenne', '$\\bar{x} = \\dfrac{x_1 + x_2 + \\dots + x_n}{n}$ : c’est la meilleure estimation.'),
('Calculer l’écart-type', '$\\sigma$ : touche de la calculatrice ou fonction du tableur (dispersion des mesures).'),
('CHOIX', 'Quelle incertitude-type ?', [
  ('plusieurs mesures', 'évaluation statistique (type A)', '$u(x) = \\dfrac{\\sigma}{\\sqrt{n}}$'),
  ('une seule mesure', 'appareil (type B)', 'à partir de la notice ou de la graduation')]),
('Écrire le résultat', '$x = \\bar{x} \\pm u(x)$, avec l’unité ; $u$ arrondie à 1 ou 2 chiffres significatifs, $\\bar{x}$ arrondie au même rang.'),
('Comparer à une valeur de référence', 'Écart normalisé : $z = \\dfrac{|\\bar{x} - x_{ref}|}{u(x)}$ ; compatible si $z \\leq 2$.'),
],
exemple=('Huit élèves mesurent la période d’un pendule (en s) : 1,52 ; 1,49 ; 1,55 ; 1,50 ; 1,53 ; 1,48 ; 1,51 ; 1,54.\\\\[2pt]Écrire le résultat de la mesure et le comparer à la valeur théorique 1,50 s.',
[('2', '$\\bar{T} = 1{,}515$ s.'),
 ('3', '$\\sigma = 0{,}024$ s.'),
 ('3', '$u(T) = \\dfrac{0{,}024}{\\sqrt{8}} = 0{,}009$ s.'),
 ('4', '$T = (1{,}515 \\pm 0{,}009)$ s.'),
 ('5', '$z = \\dfrac{|1{,}515 - 1{,}50|}{0{,}009} = 1{,}7 \\leq 2$ : résultat compatible avec la théorie.')],
'\\textbf{À retenir :} plus on fait de mesures, plus l’incertitude-type sur la moyenne est petite.'),
pieges=['Donner trop de chiffres au résultat.', 'Oublier de diviser par $\\sqrt{n}$.', 'Oublier l’unité.'])

F[(10, 1)] = dict(chap=chap(10), titre='Comment choisir un matériau à partir de ses propriétés ?',
etapes=[
('Lister les contraintes', 'Ce qu’on attend de l’objet : léger, isolant, conducteur, résistant…'),
('Associer une grandeur à chaque contrainte', 'Léger : masse volumique $\\rho$ faible ; isolant thermique : $\\lambda$ faible ; conducteur électrique : résistivité faible.'),
('Lire le tableau de données', 'On compare les valeurs, avec leurs unités.'),
('CHOIX', 'Comment trancher ?', [
  ('une seule contrainte', 'valeur extrême', 'la plus petite ou la plus grande'),
  ('plusieurs contraintes', 'compromis', 'on élimine ceux qui ne respectent pas une contrainte')]),
('Relier à la structure', 'Métaux : électrons libres (conducteurs) ; polymères : longues chaînes (isolants, légers) ; céramiques : liaisons fortes (durs, fragiles).'),
('Conclure', 'On justifie le choix par les valeurs.'),
],
exemple=('Pour un dissipateur thermique de processeur, on hésite entre l’aluminium ($\\rho = 2\\,700~\\mathrm{kg.m^{-3}}$, $\\lambda = 237$), le cuivre ($8\\,960$ ; 401) et le PVC ($1\\,400$ ; 0,2) ; $\\lambda$ en $\\mathrm{W.m^{-1}.K^{-1}}$.\\\\[2pt]Quel matériau choisir pour un ordinateur portable ?',
[('1', 'Contraintes : bien conduire la chaleur, rester léger.'),
 ('2', 'Bon conducteur thermique : $\\lambda$ grande ; léger : $\\rho$ faible.'),
 ('3', 'Le PVC est un isolant ($\\lambda = 0{,}2$) : éliminé.'),
 ('3', 'Le cuivre conduit mieux mais il est plus de 3 fois plus lourd que l’aluminium.'),
 ('5', 'Pour un portable, l’\\textbf{aluminium} est le meilleur compromis.')],
'\\textbf{À retenir :} un bon conducteur électrique est en général aussi un bon conducteur thermique (métaux).'),
pieges=['Comparer des valeurs sans regarder les unités.', 'Ne retenir qu’une contrainte.', 'Confondre conductivité thermique et électrique.'])

for k, (m, c) in {(2, 1): ('meth_sti2', (1, 1)), (2, 2): ('meth_sti2', (1, 2)), (3, 1): ('meth_sti2', (9, 1)), (3, 2): ('meth_sti2', (9, 2)),
                 (4, 1): ('meth_seconde', (10, 1)), (4, 2): ('meth_seconde', (10, 2)), (4, 3): ('meth_p2', (16, 1)),
                 (5, 1): ('meth_sti2', (13, 1)), (6, 1): ('meth_sti2', (2, 1)), (6, 2): ('meth_sti2', (3, 1)),
                 (7, 1): ('meth_seconde', (4, 3)), (7, 2): ('meth_sti2', (6, 1)), (8, 1): ('meth_p2', (11, 1)), (8, 2): ('meth_premiere', (11, 2)),
                 (9, 1): ('meth_sti2', (4, 1)), (9, 2): ('meth_sti2', (4, 2)), (11, 1): ('meth_p2', (1, 2)), (11, 2): ('meth_sti2', (8, 1)),
                 (12, 1): ('meth_p2', (3, 1)), (12, 2): ('meth_sti2', (7, 1)), (13, 1): ('meth_p2', (9, 1)), (13, 2): ('meth_premiere', (9, 2)),
                 (14, 1): ('meth_sti2', (11, 1)), (14, 2): ('meth_sti2', (11, 2)), (15, 1): ('meth_sti2', (12, 1))}.items():
    reprise(k, m, c)

import json as _j
for _k in F:
    _t = _j.dumps(F[_k], ensure_ascii=False)
    for _a, _b in (('fiche 2.1', 'fiche 6.1'), ('fiche 2.2', 'fiche 6.2'), ('fiche 9.2', 'fiche 12.2'), ('fiche 7.1', 'fiche 7.2')) if _k[0] in (6, 12) else ():
        _t = _t.replace(_a, _b)
    F[_k] = _j.loads(_t)

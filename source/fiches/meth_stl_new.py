# Fiches méthode propres aux séries STL (numéros d'exemple = position dans la liste des étapes)
F = {}
def fiche(k, titre, etapes, enonce, lignes, retenir, pieges, pt=12):
    reg = lambda r: max(1, sum(1 for e in etapes[:int(r)] if e[0] not in ('CHOIX', 'SCHEMA')))
    F[k] = dict(chap='', titre=titre, etapes=etapes, pt=pt,
                exemple=(enonce, [(str(reg(r)), t) for r, t in lignes], '\\textbf{À retenir :} ' + retenir), pieges=pieges)

fiche('securite', 'Comment travailler en sécurité et évaluer une synthèse « verte » ?',
[('Lire les pictogrammes', 'Inflammable, corrosif, toxique, nocif, dangereux pour l’environnement… et les mentions H (dangers) et P (prudence).'),
 ('Choisir les protections', 'Blouse, lunettes, gants adaptés ; hotte pour les espèces volatiles ou toxiques.'),
 ('Choisir le solvant ou le réactif', 'À efficacité égale, le moins dangereux et le moins polluant.'),
 ('Calculer l’économie d’atomes', '$EA = \\dfrac{M(\\text{produit visé})}{\\sum M(\\text{réactifs})}$ : proportion des atomes des réactifs qui finissent dans le produit.'),
 ('CHOIX', 'Comment améliorer la synthèse ?', [
   ('déchets nombreux', 'meilleure économie d’atomes', 'autre voie de synthèse'),
   ('énergie, solvant', 'catalyseur, solvant moins nocif', 'température plus basse')]),
 ('Gérer les déchets', 'Bidons de récupération adaptés ; rien dans l’évier sauf indication.')],
'Synthèse de l’éthanoate d’isoamyle (arôme de banane) : acide éthanoïque ($M = 60$) $+$ alcool isoamylique ($M = 88$) $\\rightarrow$ ester ($M = 130$) $+$ eau. L’acide éthanoïque pur est corrosif et inflammable.\\\\[2pt]Protections et économie d’atomes ?',
[('1', 'Pictogrammes « corrosif » et « inflammable ».'),
 ('2', 'Blouse, lunettes, gants, manipulation sous la hotte, loin de toute flamme.'),
 ('4', '$EA = \\dfrac{130}{60 + 88} = 0{,}88$, soit 88 % : seule l’eau est un sous-produit.'),
 ('6', 'Récupérer les phases organiques dans le bidon prévu.')],
'une synthèse « verte » limite les déchets, l’énergie et les espèces dangereuses.',
['Négliger les mentions de danger d’un solvant courant.', 'Confondre rendement et économie d’atomes.', 'Jeter les solvants organiques à l’évier.'])

fiche('regulation', 'Comment analyser une régulation tout ou rien ?',
[('Identifier la chaîne', 'Grandeur réglée, capteur, comparateur (consigne), actionneur.'),
 ('Repérer les seuils', 'Seuil bas et seuil haut autour de la consigne : largeur d’hystérésis.'),
 ('Décrire le fonctionnement', 'Sous le seuil bas : actionneur en marche ; au-dessus du seuil haut : arrêt.'),
 ('CHOIX', 'Que se passe-t-il si on resserre les seuils ?', [
   ('hystérésis plus étroite', 'grandeur plus stable', 'mais commutations plus fréquentes'),
   ('hystérésis plus large', 'moins de commutations', 'mais oscillations plus grandes')]),
 ('Lire un enregistrement', 'Période des cycles, amplitude des oscillations, temps de marche.'),
 ('Conclure', 'La régulation est satisfaisante si la grandeur reste dans la tolérance demandée.')],
'Une chambre froide a une consigne de 4 °C, avec un seuil bas à 3 °C et un seuil haut à 5 °C. Le compresseur fonctionne 4 min puis s’arrête 8 min.\\\\[2pt]Décrire la régulation et calculer la fraction du temps de marche.',
[('1', 'Grandeur réglée : température ; capteur : sonde ; actionneur : compresseur.'),
 ('2', 'Hystérésis : de 3 °C à 5 °C, soit 2 °C.'),
 ('3', 'Au-dessus de 5 °C : compresseur en marche jusqu’à 3 °C, puis arrêt.'),
 ('5', 'Cycle de 12 min ; temps de marche $\\dfrac{4}{12} = 33$ %.'),
 ('6', 'La température oscille entre 3 et 5 °C : conforme pour des aliments frais.')],
'une régulation tout ou rien fait toujours osciller la grandeur réglée entre deux seuils.',
['Confondre consigne et seuils.', 'Inverser la commande (chauffage au lieu de froid).', 'Oublier le rôle du capteur.'])

fiche('stereo', 'Comment reconnaître des stéréoisomères ?',
[('Chercher un carbone asymétrique', 'Carbone lié à 4 atomes ou groupes \\textbf{tous différents} (noté C*).'),
 ('Représenter en Cram', 'Deux liaisons dans le plan, une en avant (triangle plein), une en arrière (triangle hachuré).'),
 ('CHOIX', 'Quelle relation entre deux molécules ?', [
   ('images l’une de l’autre dans un miroir, non superposables', 'énantiomères', 'molécule chirale'),
   ('stéréoisomères non images', 'diastéréoisomères', 'ex. Z et E')]),
 ('Double liaison C=C', 'Si chaque C porte deux groupes différents : isomères Z (mêmes côtés) et E (côtés opposés).'),
 ('Conclure', 'Des énantiomères ont les mêmes propriétés physiques usuelles ; des diastéréoisomères, non.')],
'\\textbf{a.} Le butan-2-ol $\\mathrm{CH_3-CH(OH)-CH_2-CH_3}$ est-il chiral ?\\\\[2pt]\\textbf{b.} Le but-2-ène $\\mathrm{CH_3-CH=CH-CH_3}$ présente-t-il des stéréoisomères ?',
[('1', '\\textbf{a.} Le C2 est lié à H, OH, $\\mathrm{CH_3}$ et $\\mathrm{C_2H_5}$ : quatre groupes différents, c’est un C*.'),
 ('3', 'Il existe deux énantiomères : la molécule est chirale.'),
 ('4', '\\textbf{b.} Chaque C de la double liaison porte H et $\\mathrm{CH_3}$ : isomères Z et E.'),
 ('5', 'Le (Z)- et le (E)-but-2-ène sont des diastéréoisomères : températures d’ébullition différentes.')],
'en biologie, deux énantiomères peuvent avoir des effets très différents (odeur, médicament).',
['Compter deux groupes identiques comme différents.', 'Confondre énantiomères et diastéréoisomères.', 'Oublier la double liaison comme source de stéréoisomérie.'])

fiche('solubilite', 'Comment utiliser le produit de solubilité ?',
[('Écrire l’équilibre de dissolution', 'Exemple : $\\mathrm{AgCl(s) \\rightleftharpoons Ag^+(aq) + Cl^-(aq)}$.'),
 ('Écrire le produit de solubilité', '$K_s = [\\mathrm{Ag^+}]_{éq}\\times[\\mathrm{Cl^-}]_{éq}$ (concentrations divisées par $c^\\circ$) ; $\\mathrm{p}K_s = -\\log K_s$.'),
 ('Exprimer la solubilité', '$s$ : quantité dissoute par litre ; ici $[\\mathrm{Ag^+}] = [\\mathrm{Cl^-}] = s$, donc $s = \\sqrt{K_s}$.'),
 ('CHOIX', 'Y a-t-il précipitation ?', [
   ('$Q_r < K_s$', 'pas de précipité', 'solution non saturée'),
   ('$Q_r > K_s$', 'précipité', 'jusqu’à $Q_r = K_s$')]),
 ('Convertir', 'Solubilité massique : $s_m = s\\times M$.')],
'$K_s(\\mathrm{AgCl}) = 1{,}8\\times10^{-10}$ ; $M = 143{,}3~\\mathrm{g.mol^{-1}}$.\\\\[2pt]\\textbf{a.} Calculer la solubilité. \\quad \\textbf{b.} Un précipité se forme-t-il si $[\\mathrm{Ag^+}] = [\\mathrm{Cl^-}] = 1{,}0\\times10^{-3}~\\mathrm{mol.L^{-1}}$ juste après le mélange ?',
[('3', '\\textbf{a.} $s = \\sqrt{1{,}8\\times10^{-10}} = 1{,}3\\times10^{-5}~\\mathrm{mol.L^{-1}}$.'),
 ('5', '$s_m = 1{,}34\\times10^{-5}\\times143{,}3 = 1{,}9\\times10^{-3}~\\mathrm{g.L^{-1}}$ : très peu soluble.'),
 ('4', '\\textbf{b.} $Q_r = 1{,}0\\times10^{-3}\\times1{,}0\\times10^{-3} = 1{,}0\\times10^{-6} > K_s$ : précipité blanc de AgCl.')],
'c’est le principe du test des ions chlorure au nitrate d’argent.',
['Oublier les coefficients en exposant (ex. $\\mathrm{PbI_2}$ : $K_s = s\\,(2s)^2$).', 'Faire figurer le solide dans $K_s$.', 'Confondre $s$ (mol/L) et $s_m$ (g/L).'])

fiche('photo', 'Comment régler la mise au point d’un appareil photo ?',
[('Modéliser l’appareil', 'Objectif = lentille convergente de focale $f’$ ; capteur = écran où doit se former l’image.'),
 ('Placer l’objet', '$\\overline{OA}$ : distance algébrique de l’objet (négative).'),
 ('CHOIX', 'Où est l’objet ?', [
   ('très loin (« à l’infini »)', 'image dans le plan focal', '$\\overline{OA’} = f’$'),
   ('proche', 'image plus loin que $F’$', 'relation de conjugaison')]),
 ('Calculer la position de l’image', '$\\dfrac{1}{\\overline{OA’}} - \\dfrac{1}{\\overline{OA}} = \\dfrac{1}{f’}$ : la mise au point déplace l’objectif.'),
 ('Calculer la taille de l’image', '$\\gamma = \\dfrac{\\overline{OA’}}{\\overline{OA}}$ ; elle doit tenir sur le capteur (24 mm $\\times$ 36 mm en plein format).')],
'Un objectif de focale $f’ = 50$ mm photographie une personne de 1,80 m placée à 2,0 m.\\\\[2pt]De combien faut-il avancer l’objectif par rapport au réglage à l’infini ? La personne tient-elle en hauteur sur le capteur ?',
[('1', 'À l’infini, le capteur est à 50 mm de l’objectif.'),
 ('4', '$\\dfrac{1}{\\overline{OA’}} = \\dfrac{1}{50} + \\dfrac{1}{-2\\,000}$, donc $\\overline{OA’} = 51{,}3$ mm : on avance l’objectif de 1,3 mm.'),
 ('5', '$\\gamma = \\dfrac{51{,}3}{-2\\,000} = -0{,}026$ : image de $0{,}026\\times1\\,800 = 46$ mm.'),
 ('5', '$46 > 36$ mm : elle ne tient pas en entier ; il faut reculer ou choisir une focale plus courte.')],
'plus l’objet est proche, plus il faut éloigner l’objectif du capteur.',
['Oublier le signe de $\\overline{OA}$.', 'Mélanger mm et m.', 'Oublier que l’image est renversée ($\\gamma < 0$).'])

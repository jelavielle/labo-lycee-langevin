# Fiches méthode — collège (6e, 5e, 4e, 3e, brevet) ; numéros d'exemple = position dans la liste des étapes
COL = {'c6': {}, 'c5': {}, 'c4': {}, 'c3': {}, 'dnb': {}}
CH = {'c6': ['La matière qui nous entoure : états, masse et volume', 'Mélanges et solutions', 'Décrire un mouvement', 'L’énergie autour de nous', 'Lumière et son : des signaux'],
      'c5': ['États de la matière et changements d’état', 'Corps purs et mélanges', 'Dissolution et solubilité', 'Séparer les constituants d’un mélange', 'Décrire un mouvement : trajectoire et vitesse', 'Sources et formes d’énergie', 'Le circuit électrique : série et dérivation', 'La lumière : sources et propagation'],
      'c4': ['Molécules et atomes', 'Les transformations chimiques', 'La masse volumique', 'Acides, bases et pH', 'Vitesse et relativité du mouvement', 'Forces et actions mécaniques', 'Intensité et tension : les lois des circuits', 'Le son : émission, propagation, vitesse'],
      'c3': ['Structure de l’atome et ions', 'Identifier des ions, acides et métaux', 'L’Univers et ses éléments chimiques', 'Poids, masse et gravitation', 'Énergie cinétique et énergie de position', 'Résistance et loi d’Ohm', 'Puissance et énergie électriques', 'Signaux lumineux et sonores pour communiquer'],
      'dnb': ['Méthode : rédiger une réponse au brevet']}

def fiche(lv, k, titre, etapes, enonce, lignes, retenir, pieges):
    reg = lambda r: max(1, sum(1 for e in etapes[:int(r)] if e[0] not in ('CHOIX', 'SCHEMA')))
    COL[lv][k] = dict(chap='Chapitre %d · %s' % (k[0], CH[lv][k[0] - 1]), titre=titre, etapes=etapes, pt=12,
                      exemple=(enonce, [(str(reg(r)), t) for r, t in lignes], '\\textbf{À retenir :} ' + retenir), pieges=pieges)

# ---------- 6e ----------
fiche('c6', (1, 1), 'Comment mesurer une masse et un volume ?',
[('Mesurer une masse', 'Balance : on fait la tare (zéro) avec le récipient, puis on pèse. Unité : le gramme (g) ou le kilogramme (kg).'),
 ('Mesurer le volume d’un liquide', 'Éprouvette graduée posée à plat, œil à hauteur du bas du ménisque.'),
 ('Mesurer le volume d’un solide', 'On le plonge dans l’eau : volume du solide = volume final $-$ volume initial.'),
 ('Convertir', '$1~\\mathrm{L} = 1\\,000~\\mathrm{mL}$ ; $1~\\mathrm{mL} = 1~\\mathrm{cm^3}$ ; $1~\\mathrm{kg} = 1\\,000~\\mathrm{g}$.'),
 ('Vérifier', 'On écrit toujours le nombre \\textbf{et} l’unité.')],
'On pose un caillou sur la balance : 34 g. Dans une éprouvette contenant 50 mL d’eau, il fait monter le niveau à 63 mL.\\\\[2pt]Quel est le volume du caillou ?',
[('1', 'Masse du caillou : 34 g.'),
 ('3', 'Volume : $63 - 50 = 13$ mL.'),
 ('4', 'Soit 13 $\\mathrm{cm^3}$.'),
 ('5', 'Masse : 34 g ; volume : 13 mL.')],
'la masse se mesure avec une balance, le volume avec une éprouvette.',
['Lire le haut du ménisque.', 'Oublier de faire la tare.', 'Oublier l’unité.'])

fiche('c6', (2, 1), 'Comment décrire un mélange et une solution ?',
[('Observer', 'On distingue plusieurs constituants à l’œil nu : mélange \\textbf{hétérogène} ; un seul aspect : mélange \\textbf{homogène}.'),
 ('Nommer soluté et solvant', 'Le soluté est dissous dans le solvant (souvent l’eau) : on obtient une solution.'),
 ('CHOIX', 'Le solide disparaît-il dans l’eau ?', [
   ('oui', 'il est soluble', 'il se dissout'),
   ('non', 'il est insoluble', 'mélange hétérogène')]),
 ('Conserver la masse', 'Masse de la solution = masse du solvant $+$ masse du soluté.'),
 ('Vérifier', 'Le soluté n’a pas disparu : il est toujours là, dispersé.')],
'On dissout 10 g de sel dans 200 g d’eau.\\\\[2pt]Nommer le soluté et le solvant. Quelle est la masse de l’eau salée ?',
[('2', 'Soluté : le sel ; solvant : l’eau.'),
 ('3', 'Le sel disparaît : il est soluble, l’eau salée est homogène.'),
 ('4', 'Masse : $200 + 10 = 210$ g.'),
 ('5', 'Le sel est toujours présent : l’eau a un goût salé.')],
'lors d’une dissolution, la masse totale se conserve.',
['Dire que le sel a disparu.', 'Confondre soluté et solvant.', 'Croire que toute eau limpide est pure.'])

fiche('c6', (3, 1), 'Comment décrire un mouvement ?',
[('Choisir l’objet de référence', 'Par rapport à quoi regarde-t-on le mouvement ? (le sol, le train…)'),
 ('Décrire la trajectoire', 'La ligne suivie : \\textbf{rectiligne} (droite), \\textbf{circulaire} (cercle) ou \\textbf{curviligne}.'),
 ('Regarder les écarts entre positions', 'Sur une chronophotographie, les positions sont prises à intervalles de temps égaux.'),
 ('CHOIX', 'Comment évolue la vitesse ?', [
   ('écarts égaux', 'uniforme', 'vitesse constante'),
   ('écarts qui augmentent', 'accéléré', ''),
   ('écarts qui diminuent', 'ralenti', '')]),
 ('Conclure', 'On donne la trajectoire et l’évolution de la vitesse.')],
'Une chronophotographie montre une balle qui roule en ligne droite ; les écarts entre deux positions diminuent.\\\\[2pt]Décrire le mouvement par rapport au sol.',
[('1', 'Objet de référence : le sol.'),
 ('2', 'Ligne droite : trajectoire rectiligne.'),
 ('3', 'Les écarts diminuent : la balle ralentit.'),
 ('5', 'Mouvement rectiligne ralenti.')],
'un mouvement dépend toujours de l’objet de référence choisi.',
['Oublier l’objet de référence.', 'Confondre trajectoire et vitesse.', 'Dire « uniforme » quand la vitesse change.'])

fiche('c6', (4, 1), 'Comment construire une chaîne d’énergie ?',
[('Repérer la source d’énergie', 'D’où vient l’énergie : vent, Soleil, pile, aliments…'),
 ('Repérer le convertisseur', 'L’objet qui transforme l’énergie : éolienne, panneau, moteur, lampe…'),
 ('Nommer les formes d’énergie', 'Électrique, lumineuse, thermique, mécanique (mouvement), chimique.'),
 ('Dessiner la chaîne', 'Source $\\rightarrow$ convertisseur $\\rightarrow$ énergie utile ; une flèche pour l’énergie perdue (souvent thermique).'),
 ('Vérifier', 'L’énergie ne disparaît pas : elle se transforme.')],
'Dessiner la chaîne d’énergie d’une éolienne.',
[('1', 'Source : le vent (énergie de mouvement).'),
 ('2', 'Convertisseur : l’éolienne.'),
 ('3', 'Énergie utile : électrique ; énergie perdue : thermique.'),
 ('4', 'Vent $\\rightarrow$ éolienne $\\rightarrow$ électricité (et un peu de chaleur).')],
'le vent et le Soleil sont des sources d’énergie renouvelables.',
['Confondre la source et le convertisseur.', 'Oublier l’énergie perdue.', 'Dire que l’énergie est « créée ».'])

fiche('c6', (5, 1), 'Comment calculer la distance d’un orage ?',
[('Comparer les vitesses', 'Lumière : très rapide (300\\,000 km/s), on la voit presque tout de suite. Son : 340 m/s dans l’air.'),
 ('Mesurer la durée', 'On compte les secondes entre l’éclair et le tonnerre.'),
 ('Calculer la distance', '$d = v\\times t$ avec la vitesse du son.'),
 ('Convertir', '1 km = 1\\,000 m.'),
 ('Vérifier', 'Environ 1 km tous les 3 s.')],
'On voit un éclair et on entend le tonnerre 6 s plus tard.\\\\[2pt]À quelle distance est l’orage ?',
[('1', 'La lumière arrive presque instantanément.'),
 ('2', '$t = 6$ s.'),
 ('3', '$d = 340\\times6 = 2\\,040$ m.'),
 ('4', 'Soit environ 2 km.')],
'la lumière va beaucoup plus vite que le son.',
['Utiliser la vitesse de la lumière.', 'Oublier l’unité.', 'Croire que le son et la lumière arrivent en même temps.'])

# ---------- 5e ----------
fiche('c5', (1, 1), 'Comment lire une courbe de changement d’état ?',
[('Lire les axes', 'Température (°C) en fonction du temps (min).'),
 ('Repérer le palier', 'Partie horizontale : la température ne change pas pendant le changement d’état.'),
 ('Nommer le changement d’état', 'Fusion (solide $\\rightarrow$ liquide), solidification, vaporisation, liquéfaction.'),
 ('CHOIX', 'Y a-t-il un palier ?', [
   ('oui', 'corps pur', 'température fixe'),
   ('non', 'mélange', 'pas de température fixe')]),
 ('Conserver la masse', 'La masse ne change pas ; le volume, si (la glace prend plus de place que l’eau).')],
'On chauffe de la glace à $-10$ °C. La température monte, reste à 0 °C pendant 5 min, puis remonte.\\\\[2pt]Interpréter la courbe.',
[('2', 'Palier à 0 °C pendant 5 min.'),
 ('3', 'Pendant le palier, la glace fond : c’est la fusion.'),
 ('4', 'Il y a un palier : l’eau est un corps pur, qui fond à 0 °C.'),
 ('5', 'La masse d’eau reste la même pendant toute l’expérience.')],
'pendant un changement d’état d’un corps pur, la température reste constante.',
['Croire que la température monte pendant la fusion.', 'Confondre fusion et dissolution.', 'Dire que la masse change.'])

fiche('c5', (2, 1), 'Comment savoir si un liquide est un corps pur ou un mélange ?',
[('Observer', 'Un mélange homogène ressemble à un corps pur : l’aspect ne suffit pas.'),
 ('Mesurer une température de changement d’état', 'Corps pur : palier à une température fixe (eau pure : 0 °C et 100 °C).'),
 ('CHOIX', 'Quel test ?', [
   ('présence d’eau', 'sulfate de cuivre anhydre', 'blanc $\\rightarrow$ bleu'),
   ('dioxyde de carbone', 'eau de chaux', 'se trouble')]),
 ('Évaporer', 'S’il reste un dépôt après évaporation, le liquide contenait des espèces dissoutes.'),
 ('Conclure', 'On combine les résultats.')],
'Un liquide incolore bleuit le sulfate de cuivre anhydre. Après évaporation, il reste un dépôt blanc.\\\\[2pt]Est-ce de l’eau pure ?',
[('3', 'Le sulfate de cuivre bleuit : le liquide contient de l’eau.'),
 ('4', 'Le dépôt blanc montre des espèces dissoutes (sels minéraux).'),
 ('5', 'C’est un \\textbf{mélange} (par exemple une eau minérale), pas de l’eau pure.')],
'l’eau du robinet est un mélange : elle contient des sels minéraux.',
['Conclure avec l’aspect seulement.', 'Croire que le test au sulfate de cuivre prouve que l’eau est pure.', 'Confondre les deux tests.'])

fiche('c5', (3, 1), 'Comment savoir si une solution est saturée ?',
[('Relever la solubilité', 'Masse maximale de soluté que l’on peut dissoudre dans 1 L de solvant (ex. : sel dans l’eau, 360 g/L).'),
 ('Calculer pour le bon volume', 'Pour 0,5 L : on divise par 2, etc.'),
 ('CHOIX', 'Compare-t-on…', [
   ('masse ajoutée < masse maximale', 'tout se dissout', 'solution non saturée'),
   ('masse ajoutée > masse maximale', 'il reste du solide', 'solution saturée')]),
 ('Calculer ce qui reste', 'Masse non dissoute = masse ajoutée $-$ masse maximale.'),
 ('Concentration en masse', '$C_m = \\dfrac{m_{\\text{dissoute}}}{V}$ en g/L.')],
'On verse 400 g de sel dans 1 L d’eau. Solubilité du sel : 360 g/L.\\\\[2pt]La solution est-elle saturée ? Quelle masse reste au fond ?',
[('1', 'On peut dissoudre au maximum 360 g dans 1 L.'),
 ('3', '$400 > 360$ : la solution est saturée.'),
 ('4', 'Il reste $400 - 360 = 40$ g de sel au fond.'),
 ('5', 'Concentration du sel dissous : 360 g/L.')],
'la solubilité dépend du soluté, du solvant et de la température.',
['Croire qu’on peut dissoudre une quantité illimitée.', 'Oublier d’adapter au volume.', 'Confondre saturée et concentrée.'])

fiche('c5', (4, 1), 'Comment choisir une technique de séparation ?',
[('Observer le mélange', 'Homogène ou hétérogène ? Solide dans un liquide, deux liquides ?'),
 ('CHOIX', 'Quelle technique ?', [
   ('solide en suspension', 'décantation puis filtration', ''),
   ('deux liquides non miscibles', 'ampoule à décanter', ''),
   ('solide dissous ou liquides miscibles', 'distillation, évaporation', '')]),
 ('Décrire le matériel', 'Filtre et entonnoir ; ampoule à décanter ; chauffage et réfrigérant.'),
 ('Nommer ce qu’on obtient', 'Filtrat, distillat, résidu.'),
 ('Vérifier', 'Le liquide obtenu est-il limpide ? homogène ?')],
'Comment obtenir de l’eau limpide à partir d’eau boueuse ? Et de l’eau douce à partir d’eau de mer ?',
[('1', 'Eau boueuse : mélange hétérogène ; eau de mer : homogène (sel dissous).'),
 ('2', 'Eau boueuse : décantation, puis filtration : le filtrat est limpide.'),
 ('2', 'Eau de mer : distillation ; on recueille de l’eau douce (le distillat), le sel reste.'),
 ('4', 'Le filtrat d’eau boueuse peut encore contenir des espèces dissoutes.')],
'une filtration n’enlève pas ce qui est dissous.',
['Filtrer de l’eau salée pour enlever le sel.', 'Confondre filtrat et résidu.', 'Oublier la décantation avant la filtration.'])

fiche('c5', (5, 1), 'Comment calculer une vitesse moyenne ?',
[('Relever la distance et la durée', 'Distance parcourue $d$ et durée du trajet $t$.'),
 ('Calculer', '$v = \\dfrac{d}{t}$ : en m/s si $d$ en m et $t$ en s ; en km/h si $d$ en km et $t$ en h.'),
 ('Convertir', 'De m/s en km/h : $\\times3{,}6$ ; de km/h en m/s : $\\div3{,}6$.'),
 ('Retrouver une distance ou une durée', '$d = v\\times t$ ; $t = \\dfrac{d}{v}$.'),
 ('Vérifier', 'Ordre de grandeur : un piéton marche à environ 5 km/h.')],
'Un cycliste parcourt 120 m en 15 s. Calculer sa vitesse en m/s puis en km/h.',
[('1', '$d = 120$ m ; $t = 15$ s.'),
 ('2', '$v = \\dfrac{120}{15} = 8$ m/s.'),
 ('3', '$8\\times3{,}6 = 28{,}8$ km/h.'),
 ('5', 'Vitesse réaliste pour un vélo.')],
'1 h 30 min = 1,5 h, et pas 1,30 h.',
['Mélanger m et km, s et h.', 'Multiplier au lieu de diviser.', 'Écrire 1 h 30 = 1,30 h.'])

fiche('c5', (6, 1), 'Comment classer une source d’énergie ?',
[('Identifier la source', 'Soleil, vent, eau, charbon, pétrole, gaz, uranium, bois…'),
 ('CHOIX', 'Se renouvelle-t-elle rapidement ?', [
   ('oui', 'renouvelable', 'Soleil, vent, eau, bois'),
   ('non', 'non renouvelable', 'pétrole, gaz, charbon, uranium')]),
 ('Nommer la conversion', 'Forme d’énergie reçue et forme d’énergie produite.'),
 ('Penser à l’environnement', 'Les combustibles fossiles rejettent du dioxyde de carbone.'),
 ('Conclure', 'On compare avantages et inconvénients.')],
'Classer un panneau solaire et une centrale au charbon ; donner leurs conversions d’énergie.',
[('1', 'Sources : le Soleil et le charbon.'),
 ('2', 'Le Soleil est renouvelable ; le charbon ne l’est pas.'),
 ('3', 'Panneau : lumineuse $\\rightarrow$ électrique. Centrale : chimique $\\rightarrow$ thermique $\\rightarrow$ mécanique $\\rightarrow$ électrique.'),
 ('4', 'Le charbon rejette du $\\mathrm{CO_2}$, gaz à effet de serre.')],
'une source renouvelable se reconstitue à l’échelle d’une vie humaine.',
['Croire que l’électricité est une source d’énergie.', 'Classer le bois comme non renouvelable.', 'Oublier les rejets.'])

fiche('c5', (7, 1), 'Comment reconnaître un circuit en série ou en dérivation ?',
[('Suivre le courant', 'On part d’une borne du générateur et on suit les fils.'),
 ('CHOIX', 'Combien de boucles ?', [
   ('une seule boucle', 'série', 'les dipôles sont les uns après les autres'),
   ('plusieurs boucles', 'dérivation', 'les dipôles sont sur des branches')]),
 ('Prévoir ce qui se passe si une lampe grille', 'Série : tout s’éteint ; dérivation : les autres restent allumées.'),
 ('Schématiser', 'Avec les symboles normalisés.'),
 ('Vérifier', 'Un court-circuit (fil aux bornes d’un dipôle) est dangereux.')],
'Dans une maison, quand une lampe grille, les autres restent allumées.\\\\[2pt]Comment sont-elles branchées ?',
[('1', 'Le courant arrive à chaque lampe par une branche différente.'),
 ('2', 'Plusieurs boucles : les lampes sont en \\textbf{dérivation}.'),
 ('3', 'C’est pour cela qu’une lampe grillée n’éteint pas les autres.')],
'une guirlande ancienne s’éteint entièrement quand une ampoule grille : elle est en série.',
['Juger d’après la position des lampes sur le dessin.', 'Oublier les fils de retour.', 'Confondre ouvert et fermé.'])

fiche('c5', (8, 1), 'Comment utiliser la vitesse de la lumière ?',
[('Connaître la propagation', 'Dans un milieu transparent et homogène, la lumière se propage en ligne droite.'),
 ('Connaître la vitesse', 'Dans le vide : environ 300\\,000 km/s.'),
 ('Calculer une durée', '$t = \\dfrac{d}{v}$.'),
 ('Calculer une distance', '$d = v\\times t$.'),
 ('Vérifier', 'Convertir les secondes en minutes si besoin.')],
'Le Soleil est à 150 millions de km de la Terre. Combien de temps met sa lumière pour nous parvenir ?',
[('2', '$v = 300\\,000$ km/s.'),
 ('3', '$t = \\dfrac{150\\,000\\,000}{300\\,000} = 500$ s.'),
 ('5', 'Soit 8 min 20 s : on voit le Soleil tel qu’il était il y a 8 minutes.')],
'une ombre se forme car la lumière se propage en ligne droite.',
['Oublier que les km/s demandent des km.', 'Croire que la lumière arrive instantanément.', 'Mal convertir les secondes.'])

# ---------- 4e ----------
fiche('c4', (1, 1), 'Comment lire une formule chimique ?',
[('Repérer les symboles', 'Chaque lettre majuscule est un atome : H, C, O, N…'),
 ('Lire les indices', 'Le petit chiffre en bas à droite donne le nombre d’atomes (1 n’est pas écrit).'),
 ('Compter', 'On fait la liste des atomes et leur nombre.'),
 ('CHOIX', 'Atome ou molécule ?', [
   ('un seul symbole', 'atome', 'ex. Fe'),
   ('plusieurs atomes liés', 'molécule', 'ex. $\\mathrm{H_2O}$')]),
 ('Vérifier', 'Le nombre devant la formule (coefficient) compte les molécules.')],
'Combien d’atomes de chaque sorte dans une molécule de dioxyde de carbone $\\mathrm{CO_2}$ et de méthane $\\mathrm{CH_4}$ ? Et dans $\\mathrm{2\\,H_2O}$ ?',
[('3', '$\\mathrm{CO_2}$ : 1 carbone et 2 oxygène.'),
 ('3', '$\\mathrm{CH_4}$ : 1 carbone et 4 hydrogène.'),
 ('5', '$\\mathrm{2\\,H_2O}$ : 2 molécules, soit 4 hydrogène et 2 oxygène.')],
'une molécule est un assemblage d’atomes.',
['Lire « Co » (cobalt) au lieu de C et O.', 'Oublier que l’indice 1 n’est pas écrit.', 'Confondre coefficient et indice.'])

fiche('c4', (2, 1), 'Comment écrire l’équation d’une transformation chimique ?',
[('Repérer réactifs et produits', 'Réactifs consommés, produits formés.'),
 ('Écrire avec les formules', 'Réactifs $\\rightarrow$ produits.'),
 ('Ajuster', 'Même nombre d’atomes de chaque sorte de chaque côté : on ajoute des coefficients.'),
 ('Vérifier la masse', 'Masse des réactifs consommés = masse des produits formés.'),
 ('Vérifier', 'On recompte les atomes.')],
'Le méthane brûle dans le dioxygène et donne du dioxyde de carbone et de l’eau.\\\\[2pt]Écrire l’équation. 16 g de méthane réagissent avec 64 g de dioxygène et donnent 44 g de $\\mathrm{CO_2}$ : quelle masse d’eau ?',
[('1', 'Réactifs : méthane et dioxygène ; produits : dioxyde de carbone et eau.'),
 ('3', '$\\mathrm{CH_4 + 2\\,O_2 \\rightarrow CO_2 + 2\\,H_2O}$.'),
 ('4', 'Masse d’eau : $16 + 64 - 44 = 36$ g.'),
 ('5', 'C : 1 = 1 ; H : 4 = 4 ; O : 4 = 4.')],
'les atomes se réarrangent : rien ne se perd, rien ne se crée.',
['Changer une formule pour ajuster.', 'Oublier un produit.', 'Croire que la masse diminue quand un gaz se forme.'])

fiche('c4', (3, 1), 'Comment calculer une masse volumique ?',
[('Mesurer la masse', 'Balance, en g.'),
 ('Mesurer le volume', 'Éprouvette, en mL ($1~\\mathrm{mL} = 1~\\mathrm{cm^3}$).'),
 ('Calculer', '$\\rho = \\dfrac{m}{V}$ en g/mL (ou g/$\\mathrm{cm^3}$).'),
 ('CHOIX', 'Dans l’eau ($\\rho = 1$ g/mL), le corps…', [
   ('$\\rho < 1$ g/mL', 'flotte', ''),
   ('$\\rho > 1$ g/mL', 'coule', '')]),
 ('Identifier', 'On compare à un tableau de valeurs.')],
'50 mL d’huile ont une masse de 46 g. Calculer sa masse volumique. Flotte-t-elle sur l’eau ?',
[('3', '$\\rho = \\dfrac{46}{50} = 0{,}92$ g/mL.'),
 ('4', '$0{,}92 < 1$ : l’huile flotte sur l’eau.'),
 ('5', 'Valeur proche de celle de l’huile d’olive.')],
'1 L d’eau a une masse de 1 kg.',
['Diviser le volume par la masse.', 'Oublier l’unité.', 'Confondre masse et masse volumique.'])

fiche('c4', (4, 1), 'Comment interpréter un pH ?',
[('Mesurer', 'Papier pH ou pH-mètre ; valeur entre 0 et 14.'),
 ('CHOIX', 'Que vaut le pH ?', [
   ('pH < 7', 'solution acide', ''),
   ('pH = 7', 'solution neutre', ''),
   ('pH > 7', 'solution basique', '')]),
 ('Prévoir une dilution', 'En ajoutant de l’eau, le pH se rapproche de 7.'),
 ('Penser à la sécurité', 'Très acide ou très basique : lunettes et gants.'),
 ('Vérifier', 'Plus le pH est loin de 7, plus la solution est acide ou basique.')],
'Le vinaigre a un pH de 3 et l’eau savonneuse un pH de 10.\\\\[2pt]Les classer. Que devient le pH du vinaigre si on le dilue ?',
[('2', 'Vinaigre : acide ; eau savonneuse : basique.'),
 ('3', 'En diluant le vinaigre, son pH augmente et se rapproche de 7.'),
 ('5', 'Il reste acide : son pH ne dépasse pas 7.')],
'les ions $\\mathrm{H^+}$ rendent une solution acide, les ions $\\mathrm{HO^-}$ la rendent basique.',
['Croire qu’un acide dilué devient basique.', 'Confondre acide et basique.', 'Oublier les protections.'])

fiche('c4', (5, 1), 'Comment tenir compte du référentiel ?',
[('Choisir le référentiel', 'Objet par rapport auquel on décrit le mouvement : le sol, un train…'),
 ('Décrire le mouvement', 'Trajectoire et vitesse dans ce référentiel.'),
 ('CHOIX', 'L’objet bouge-t-il par rapport au référentiel ?', [
   ('non', 'immobile', 'dans ce référentiel'),
   ('oui', 'en mouvement', 'on calcule sa vitesse')]),
 ('Calculer la vitesse', '$v = \\dfrac{d}{t}$.'),
 ('Conclure', 'Un même objet peut être immobile dans un référentiel et en mouvement dans un autre.')],
'Un TGV roule à 300 km/h pendant 2 h. Une passagère est assise dans le train.\\\\[2pt]Quelle distance parcourt le train ? La passagère bouge-t-elle ?',
[('1', 'Référentiel terrestre (le sol) et référentiel du train.'),
 ('4', '$d = v\\times t = 300\\times2 = 600$ km.'),
 ('3', 'Dans le référentiel du train : la passagère est immobile.'),
 ('3', 'Dans le référentiel terrestre : elle parcourt 600 km avec le train.')],
'on précise toujours le référentiel avant de décrire un mouvement.',
['Oublier le référentiel.', 'Mélanger km et m.', 'Dire qu’un objet est immobile « tout court ».'])

fiche('c4', (6, 1), 'Comment modéliser une action par une force ?',
[('Faire le diagramme objets-interactions', 'L’objet étudié au centre, les objets qui agissent sur lui autour.'),
 ('CHOIX', 'Quel type d’action ?', [
   ('les objets se touchent', 'action de contact', 'trait plein'),
   ('à distance', 'action à distance', 'pointillé (attraction de la Terre, aimant)')]),
 ('Caractériser la force', 'Point d’application, direction, sens, valeur en newtons (N), mesurée au dynamomètre.'),
 ('Représenter', 'Par une flèche, avec une échelle (1 cm pour 1 N…).'),
 ('Vérifier', 'Un objet immobile : les forces qui s’exercent sur lui se compensent.')],
'Une lampe est suspendue au plafond par un fil. Faire le bilan des actions.',
[('1', 'Objets qui agissent sur la lampe : la Terre et le fil.'),
 ('2', 'La Terre : action à distance (le poids) ; le fil : action de contact.'),
 ('3', 'Poids : vertical vers le bas ; action du fil : verticale vers le haut.'),
 ('5', 'La lampe est immobile : les deux forces se compensent.')],
'une force se mesure en newtons (N).',
['Oublier une action à distance.', 'Dessiner une flèche sans point d’application.', 'Confondre masse (kg) et force (N).'])

fiche('c4', (7, 1), 'Comment utiliser les lois des circuits ?',
[('Repérer le montage', 'Série ou dérivation.'),
 ('CHOIX', 'Quel montage ?', [
   ('série', 'même intensité partout', 'les tensions s’additionnent'),
   ('dérivation', 'même tension', 'les intensités s’additionnent')]),
 ('Mesurer', 'Ampèremètre en série (A) ; voltmètre en dérivation (V).'),
 ('Calculer l’inconnue', 'Une addition ou une soustraction.'),
 ('Vérifier', 'La somme retrouve la valeur totale.')],
'\\textbf{a.} Deux lampes en série sur un générateur de 12 V : $U_1 = 5$ V. Calculer $U_2$.\\\\[2pt]\\textbf{b.} Deux lampes en dérivation : $I = 0{,}5$ A dans le générateur, $I_1 = 0{,}2$ A. Calculer $I_2$.',
[('2', '\\textbf{a.} Série : $U_2 = 12 - 5 = 7$ V.'),
 ('2', '\\textbf{b.} Dérivation : $I_2 = 0{,}5 - 0{,}2 = 0{,}3$ A.'),
 ('5', '$5 + 7 = 12$ V et $0{,}2 + 0{,}3 = 0{,}5$ A.')],
'l’intensité se mesure en ampères (A), la tension en volts (V).',
['Additionner les tensions en dérivation.', 'Brancher le voltmètre en série.', 'Oublier les unités.'])

fiche('c4', (8, 1), 'Comment calculer une distance avec un écho ?',
[('Relever la vitesse du son', 'Air : 340 m/s ; eau : 1\\,500 m/s. Pas de son dans le vide.'),
 ('Relever la durée', 'Entre l’émission et le retour de l’écho.'),
 ('Calculer la distance parcourue', '$d = v\\times t$.'),
 ('Diviser par 2', 'Le son fait l’aller \\textbf{et} le retour.'),
 ('Vérifier', 'Ordre de grandeur réaliste.')],
'Un sonar de bateau reçoit l’écho du fond 0,40 s après l’émission. Le son va à 1\\,500 m/s dans l’eau.\\\\[2pt]Quelle est la profondeur ?',
[('1', '$v = 1\\,500$ m/s.'),
 ('3', 'Distance aller-retour : $1\\,500\\times0{,}40 = 600$ m.'),
 ('4', 'Profondeur : $\\dfrac{600}{2} = 300$ m.')],
'les chauves-souris et les dauphins utilisent l’écho des ultrasons.',
['Oublier l’aller-retour.', 'Prendre la vitesse du son dans l’air pour l’eau.', 'Penser que le son se propage dans le vide.'])

# ---------- 3e ----------
fiche('c3', (1, 1), 'Comment déterminer la composition d’un atome ou d’un ion ?',
[('Lire le numéro atomique $Z$', 'Nombre de protons dans le noyau (tableau périodique).'),
 ('Compter les électrons de l’atome', 'Atome neutre : autant d’électrons que de protons.'),
 ('CHOIX', 'Quel ion ?', [
   ('charge $+$', 'il a perdu des électrons', 'ex. $\\mathrm{Na^+}$ : 1 de moins'),
   ('charge $-$', 'il a gagné des électrons', 'ex. $\\mathrm{Cl^-}$ : 1 de plus')]),
 ('Compter les électrons de l’ion', 'Électrons de l’atome $\\pm$ charge.'),
 ('Vérifier', 'Le nombre de protons ne change jamais.')],
'Le chlore a pour numéro atomique $Z = 17$. Composition de l’atome et de l’ion $\\mathrm{Cl^-}$ ?',
[('1', '17 protons.'),
 ('2', 'Atome : 17 électrons.'),
 ('4', 'Ion $\\mathrm{Cl^-}$ : il a gagné 1 électron, donc 18 électrons et toujours 17 protons.')],
'un ion se forme quand un atome gagne ou perd des électrons.',
['Changer le nombre de protons.', 'Inverser le signe de la charge.', 'Oublier que l’atome est neutre.'])

fiche('c3', (2, 1), 'Comment identifier un ion par un test ?',
[('Prélever un peu de solution', 'Dans un tube à essais.'),
 ('CHOIX', 'Quel réactif ajouter ?', [
   ('soude', 'ions métalliques', 'bleu : $\\mathrm{Cu^{2+}}$ ; vert : $\\mathrm{Fe^{2+}}$ ; rouille : $\\mathrm{Fe^{3+}}$'),
   ('nitrate d’argent', 'ion chlorure $\\mathrm{Cl^-}$', 'précipité blanc qui noircit à la lumière')]),
 ('Observer', 'Couleur du précipité.'),
 ('Conclure', 'On nomme l’ion identifié.'),
 ('Sécurité', 'Lunettes et gants : la soude est corrosive.')],
'On ajoute de la soude à une solution : il se forme un précipité bleu.\\\\[2pt]Quel ion contient la solution ?',
[('2', 'Test à la soude.'),
 ('3', 'Précipité bleu.'),
 ('4', 'La solution contient des ions cuivre $\\mathrm{Cu^{2+}}$.'),
 ('5', 'Manipulation avec lunettes et gants.')],
'un acide qui attaque un métal dégage du dihydrogène (petite détonation à la flamme).',
['Confondre les couleurs des ions du fer.', 'Oublier les protections.', 'Mettre trop de réactif.'])

fiche('c3', (3, 1), 'Comment exprimer de grandes distances dans l’Univers ?',
[('Utiliser les puissances de 10', '$1\\,000 = 10^3$ ; $1\\,000\\,000 = 10^6$…'),
 ('Connaître l’année-lumière', 'Distance parcourue par la lumière en un an : environ $9{,}46\\times10^{12}$ km.'),
 ('Convertir', 'Distance en km = nombre d’années-lumière $\\times\\,9{,}46\\times10^{12}$.'),
 ('Interpréter', 'Voir une étoile à 4 années-lumière, c’est la voir telle qu’elle était il y a 4 ans.'),
 ('Vérifier', 'Écrire le résultat en notation scientifique.')],
'L’étoile la plus proche du Soleil, Proxima du Centaure, est à 4,2 années-lumière.\\\\[2pt]Exprimer cette distance en km.',
[('2', '1 a.l. $= 9{,}46\\times10^{12}$ km.'),
 ('3', '$d = 4{,}2\\times9{,}46\\times10^{12} = 4{,}0\\times10^{13}$ km.'),
 ('4', 'On la voit telle qu’elle était il y a 4,2 ans.')],
'l’année-lumière est une distance, pas une durée.',
['Croire que l’année-lumière est une durée.', 'Se tromper dans les puissances de 10.', 'Oublier l’unité.'])

fiche('c3', (4, 1), 'Comment calculer un poids ?',
[('Distinguer masse et poids', 'Masse en kg (balance), ne change pas ; poids en N (dynamomètre), dépend de l’astre.'),
 ('Relever l’intensité de pesanteur', 'Terre : $g = 9{,}8$ N/kg ; Lune : $g = 1{,}6$ N/kg.'),
 ('Calculer', '$P = m\\times g$ avec $m$ en kg.'),
 ('Représenter', 'Flèche verticale vers le bas, partant du centre de l’objet.'),
 ('Vérifier', 'Le poids est la force d’attraction exercée par l’astre.')],
'Un astronaute a une masse de 60 kg. Calculer son poids sur la Terre puis sur la Lune.',
[('1', 'Sa masse reste 60 kg partout.'),
 ('3', 'Terre : $P = 60\\times9{,}8 = 588$ N. Lune : $P = 60\\times1{,}6 = 96$ N.'),
 ('5', 'Il est environ 6 fois plus léger sur la Lune, mais garde la même masse.')],
'masse et poids sont proportionnels : $P = m\\times g$.',
['Dire « je pèse 60 kg » en physique.', 'Garder la masse en g.', 'Croire que la masse change sur la Lune.'])

fiche('c3', (5, 1), 'Comment calculer une énergie cinétique ?',
[('Convertir la vitesse', 'En m/s : km/h $\\div\\,3{,}6$.'),
 ('Calculer', '$E_c = \\dfrac12\\times m\\times v^2$ ($E_c$ en J, $m$ en kg, $v$ en m/s).'),
 ('CHOIX', 'Que se passe-t-il si la vitesse double ?', [
   ('$v \\times 2$', '$E_c \\times 4$', 'à cause du carré'),
   ('$m \\times 2$', '$E_c \\times 2$', '')]),
 ('Relier à la sécurité routière', 'Plus d’énergie cinétique : distance de freinage plus grande, choc plus violent.'),
 ('Énergie de position', 'Elle augmente avec l’altitude ; en tombant, elle se transforme en énergie cinétique.')],
'Une voiture de 1\\,000 kg roule à 50 km/h, puis à 100 km/h. Comparer ses énergies cinétiques.',
[('1', '$50~\\mathrm{km/h} = 13{,}9$ m/s ; $100~\\mathrm{km/h} = 27{,}8$ m/s.'),
 ('2', '$E_c = \\dfrac12\\times1\\,000\\times13{,}9^2 = 9{,}6\\times10^{4}$ J ; puis $3{,}9\\times10^{5}$ J.'),
 ('3', 'Vitesse doublée : énergie multipliée par 4.'),
 ('4', 'La distance de freinage est elle aussi environ multipliée par 4.')],
'c’est la vitesse au carré qui compte : rouler un peu plus vite augmente beaucoup le danger.',
['Garder la vitesse en km/h.', 'Oublier le carré.', 'Oublier le $\\dfrac12$.'])

fiche('c3', (6, 1), 'Comment utiliser la loi d’Ohm ?',
[('Identifier le dipôle', 'La loi d’Ohm s’applique à une résistance (conducteur ohmique).'),
 ('Écrire la loi', '$U = R\\times I$ ($U$ en V, $R$ en $\\Omega$, $I$ en A).'),
 ('Convertir', '$1$ mA $= 0{,}001$ A ; $1~\\mathrm{k\\Omega} = 1\\,000~\\Omega$.'),
 ('CHOIX', 'Que cherche-t-on ?', [
   ('la tension', '', '$U = R\\times I$'),
   ('l’intensité', '', '$I = \\dfrac{U}{R}$'),
   ('la résistance', '', '$R = \\dfrac{U}{I}$')]),
 ('Vérifier', 'Plus la résistance est grande, plus l’intensité est faible (à tension égale).')],
'Une résistance de 220 $\\Omega$ est traversée par 50 mA. Quelle tension à ses bornes ?',
[('1', 'C’est une résistance : la loi d’Ohm s’applique.'),
 ('3', '$I = 50$ mA $= 0{,}050$ A.'),
 ('2', '$U = 220\\times0{,}050 = 11$ V.')],
'la caractéristique d’une résistance est une droite qui passe par l’origine.',
['Laisser l’intensité en mA.', 'Appliquer la loi à une lampe.', 'Calculer $R = I/U$.'])

fiche('c3', (7, 1), 'Comment calculer une puissance et une énergie électriques ?',
[('Calculer la puissance', '$P = U\\times I$ (W, V, A) ; ou lire la puissance sur l’appareil.'),
 ('Calculer l’énergie', '$E = P\\times t$ : en J avec $t$ en s ; en kWh avec $P$ en kW et $t$ en h.'),
 ('Convertir', '$1$ kWh $= 3\\,600\\,000$ J.'),
 ('Calculer un coût', 'Coût = énergie (kWh) $\\times$ prix du kWh.'),
 ('Vérifier', 'Un appareil puissant consomme beaucoup même pendant peu de temps.')],
'Une bouilloire de 2\\,000 W fonctionne 3 min. Énergie consommée en J et en kWh ?',
[('2', '$E = 2\\,000\\times180 = 360\\,000$ J.'),
 ('3', '$E = \\dfrac{360\\,000}{3\\,600\\,000} = 0{,}1$ kWh.'),
 ('2', 'Autre calcul : $2$ kW $\\times\\,0{,}05$ h $= 0{,}1$ kWh.')],
'le compteur électrique mesure l’énergie en kWh.',
['Laisser le temps en minutes.', 'Confondre puissance (W) et énergie (J).', 'Mal convertir les kWh.'])

fiche('c3', (8, 1), 'Comment calculer une distance avec un signal ?',
[('Choisir la vitesse', 'Lumière : $3{,}0\\times10^{8}$ m/s ; son dans l’air : 340 m/s.'),
 ('Repérer l’aller-retour', 'Si le signal revient (écho, laser réfléchi), on divise par 2.'),
 ('Calculer', '$d = v\\times t$.'),
 ('Convertir', 'En km si besoin.'),
 ('Vérifier', 'Notation scientifique pour les grands nombres.')],
'Un laser envoyé vers la Lune revient 2,56 s plus tard. Quelle est la distance Terre-Lune ?',
[('1', '$v = 3{,}0\\times10^{8}$ m/s.'),
 ('2', 'Aller-retour : on divise la durée par 2, soit 1,28 s.'),
 ('3', '$d = 3{,}0\\times10^{8}\\times1{,}28 = 3{,}84\\times10^{8}$ m.'),
 ('4', 'Soit 384\\,000 km.')],
'les signaux lumineux et sonores servent à communiquer et à mesurer des distances.',
['Oublier l’aller-retour.', 'Prendre la vitesse du son pour un laser.', 'Se tromper de puissance de 10.'])

# ---------- Brevet ----------
fiche('dnb', (1, 1), 'Comment rédiger une réponse au brevet ?',
[('Lire la question', 'Repérer le verbe : calculer, justifier, expliquer, décrire…'),
 ('Relever les données utiles', 'Dans le texte, les tableaux et les documents.'),
 ('Écrire la formule', 'Avec des lettres, avant les nombres.'),
 ('Faire le calcul', 'Remplacer, calculer, mettre l’\\textbf{unité}.'),
 ('Conclure par une phrase', 'Elle répond exactement à la question posée.'),
 ('Vérifier', 'Le résultat est-il réaliste ?')],
'« Un coureur parcourt 100 m en 12,5 s. Calculer sa vitesse moyenne. »\\\\[2pt]Rédiger la réponse attendue.',
[('1', 'Verbe : calculer.'),
 ('2', '$d = 100$ m ; $t = 12{,}5$ s.'),
 ('3', '$v = \\dfrac{d}{t}$'),
 ('4', '$v = \\dfrac{100}{12{,}5} = 8$ m/s.'),
 ('5', '« La vitesse moyenne du coureur est de 8 m/s. »'),
 ('6', 'Soit environ 29 km/h : réaliste pour un sprinteur.')],
'une réponse sans unité ou sans phrase perd des points.',
['Donner un nombre sans unité.', 'Oublier la formule.', 'Ne pas répondre à la question posée.'])

# ======== fiches complémentaires (2e fiche par chapitre, brevet) ========
CH['dnb'] += ['Sujets types : matière et transformations', 'Sujets types : mouvement et forces', 'Sujets types : énergie et électricité', 'Sujets types : signaux lumineux et sonores', 'Épreuve blanche chronométrée (30 min)']
f = fiche
f('c6', (1, 2), 'Comment reconnaître l’état d’un corps ?',
[('Regarder la forme', 'Le corps garde-t-il sa forme quand on le change de récipient ?'),
 ('Regarder le volume', 'Garde-t-il le même volume, ou occupe-t-il tout l’espace disponible ?'),
 ('CHOIX', 'Quel état ?', [('forme et volume propres', 'solide', ''), ('volume propre, pas de forme', 'liquide', 'surface horizontale au repos'), ('ni forme ni volume propres', 'gaz', 'il occupe tout le récipient')]),
 ('Conclure', 'On nomme l’état : solide, liquide ou gazeux.')],
'Donner l’état d’un glaçon, du lait et de l’air contenu dans un ballon.',
[('1', 'Le glaçon garde sa forme : il est \\textbf{solide}.'), ('2', 'Le lait prend la forme du verre mais garde son volume : \\textbf{liquide}.'), ('4', 'L’air remplit tout le ballon : \\textbf{gaz}.')],
'un même corps (l’eau) peut exister dans les trois états.', ['Croire qu’un gaz n’a pas de masse.', 'Dire que le sable est liquide parce qu’il coule.', 'Oublier l’air, qui est invisible.'])
f('c6', (2, 2), 'Comment séparer l’eau et le sable ?',
[('Observer', 'On voit les grains : mélange hétérogène.'), ('Laisser reposer', 'Décantation : le sable tombe au fond.'), ('Verser doucement', 'On récupère l’eau du dessus.'), ('Filtrer', 'Filtre et entonnoir : il retient les petits grains ; le liquide obtenu est le filtrat.'), ('Vérifier', 'Le filtrat est limpide, mais il peut encore contenir des espèces dissoutes.')],
'Comment obtenir de l’eau limpide à partir d’eau boueuse ?',
[('1', 'Eau boueuse : mélange hétérogène.'), ('2', 'On attend : la boue se dépose au fond.'), ('4', 'On filtre le liquide : on obtient une eau limpide.'), ('5', 'Elle n’est pas forcément bonne à boire.')],
'limpide ne veut pas dire pur.', ['Filtrer sans décanter : le filtre se bouche.', 'Croire que le filtrat est de l’eau pure.', 'Remuer avant de verser.'])
f('c6', (3, 2), 'Comment calculer une vitesse ?',
[('Relever la distance', 'En m ou en km.'), ('Relever la durée', 'En s ou en h (30 min = 0,5 h).'), ('Calculer', '$v = \\dfrac{d}{t}$.'), ('Écrire l’unité', 'm/s si $d$ en m et $t$ en s ; km/h si $d$ en km et $t$ en h.'), ('Vérifier', 'Un piéton : environ 5 km/h.')],
'Un élève parcourt 3 km à vélo en 30 min. Calculer sa vitesse.',
[('1', '$d = 3$ km.'), ('2', '$t = 30$ min $= 0{,}5$ h.'), ('3', '$v = \\dfrac{3}{0{,}5} = 6$ km/h.'), ('5', 'Vitesse un peu faible pour un vélo : il roule doucement.')],
'30 min, c’est une demi-heure : 0,5 h.', ['Écrire 30 min = 0,30 h.', 'Oublier l’unité.', 'Diviser la durée par la distance.'])
f('c6', (4, 2), 'Comment comparer la consommation de deux appareils ?',
[('Lire la puissance', 'Elle est écrite sur l’appareil, en watts (W).'), ('Relever la durée d’utilisation', 'En heures.'), ('Calculer l’énergie', 'Énergie (Wh) = puissance (W) $\\times$ durée (h).'), ('Comparer', 'On divise la plus grande énergie par la plus petite.'), ('Conclure', 'L’appareil le moins puissant consomme moins pour la même durée.')],
'Une lampe ancienne de 60 W et une lampe LED de 8 W éclairent toutes les deux 5 h. Comparer leurs consommations.',
[('3', 'Lampe ancienne : $60\\times5 = 300$ Wh ; LED : $8\\times5 = 40$ Wh.'), ('4', '$\\dfrac{300}{40} = 7{,}5$.'), ('5', 'La LED consomme 7,5 fois moins d’énergie.')],
'économiser l’énergie, c’est choisir des appareils peu puissants et les éteindre.', ['Comparer les puissances sans tenir compte de la durée.', 'Confondre W et Wh.', 'Oublier l’unité.'])
f('c6', (5, 2), 'Comment décrire un son ?',
[('Écouter ou observer le signal', 'À l’oreille, ou sur l’écran d’un logiciel.'), ('Hauteur', 'Son \\textbf{aigu} ou \\textbf{grave} : lié au nombre de vibrations par seconde (fréquence).'), ('Intensité', 'Son \\textbf{fort} ou \\textbf{faible} : lié à la hauteur des « bosses » du signal.'), ('CHOIX', 'Deux signaux à comparer', [('plus de vibrations sur la même durée', 'plus aigu', ''), ('bosses plus hautes', 'plus fort', '')]), ('Conclure', 'On décrit le son avec ces deux critères.')],
'Deux enregistrements : le signal A a deux fois plus de vibrations que B pendant la même durée ; les bosses ont la même hauteur.\\\\[2pt]Comparer les sons.',
[('2', 'A vibre plus souvent : A est plus aigu que B.'), ('3', 'Même hauteur des bosses : même intensité.'), ('5', 'A est plus aigu, mais aussi fort que B.')],
'le son a besoin de matière (air, eau, solide) pour se propager.', ['Confondre aigu et fort.', 'Croire que le son se propage dans le vide.', 'Comparer des durées différentes.'])

f('c5', (1, 2), 'Comment savoir ce qui change lors d’un changement d’état ?',
[('Peser avant et après', 'La masse se \\textbf{conserve} : on n’ajoute ni n’enlève de matière.'), ('Mesurer le volume', 'Le volume peut changer : l’eau qui gèle prend plus de place.'), ('CHOIX', 'Quelle grandeur ?', [('la masse', 'conservée', ''), ('le volume', 'peut changer', '')]), ('Conclure', 'On compare les valeurs avant et après.')],
'On met au congélateur une bouteille contenant 1 L d’eau (1 kg). Le lendemain, elle est déformée. Pourquoi ?',
[('1', 'Masse de glace : toujours 1 kg.'), ('2', 'La glace occupe environ 1,09 L : plus que l’eau liquide.'), ('4', 'La glace prend plus de place : elle pousse la bouteille, qui se déforme.')],
'lors d’un changement d’état, la masse se conserve mais pas le volume.', ['Dire que la masse augmente.', 'Confondre fusion et dissolution.', 'Croire que le volume ne change jamais.'])
f('c5', (2, 2), 'Comment lire l’étiquette d’une eau minérale ?',
[('Repérer les espèces dissoutes', 'Calcium, magnésium, sodium… en mg/L.'), ('Comprendre l’unité', 'mg/L : masse dissoute dans 1 L d’eau.'), ('Calculer pour la bouteille', 'Masse = valeur (mg/L) $\\times$ volume (L).'), ('Conclure', 'Une eau minérale est un \\textbf{mélange} homogène.')],
'Une eau contient 80 mg/L de calcium. Quelle masse de calcium dans une bouteille de 1,5 L ?',
[('1', 'Espèce : calcium, 80 mg/L.'), ('3', '$80\\times1{,}5 = 120$ mg.'), ('4', 'L’eau minérale n’est pas un corps pur.')],
'1 g = 1\\,000 mg.', ['Oublier de multiplier par le volume.', 'Confondre mg et g.', 'Dire que l’eau minérale est un corps pur.'])
f('c5', (3, 2), 'Comment préparer une solution de concentration donnée ?',
[('Calculer la masse de soluté', '$m = C_m\\times V$ ($C_m$ en g/L, $V$ en L).'), ('Peser', 'Balance, coupelle, après la tare.'), ('Dissoudre', 'Dans une partie de l’eau, en agitant.'), ('Compléter', 'Jusqu’au volume voulu (fiole jaugée).'), ('Vérifier', 'Plus il y a de soluté dans le même volume, plus la solution est concentrée.')],
'Préparer 250 mL d’eau sucrée à 20 g/L.',
[('1', '$m = 20\\times0{,}250 = 5$ g de sucre.'), ('2', 'On pèse 5 g de sucre.'), ('4', 'On dissout puis on complète jusqu’à 250 mL.')],
'250 mL = 0,250 L.', ['Laisser le volume en mL.', 'Mettre 250 mL d’eau puis ajouter le sucre (le volume final change).', 'Oublier de faire la tare.'])
f('c5', (4, 2), 'Comment exploiter une chromatographie ?',
[('Déposer', 'Une goutte de chaque encre sur une ligne au crayon, en bas du papier.'), ('Faire migrer', 'Le bas du papier trempe dans l’eau (sans toucher les dépôts).'), ('Observer les taches', 'Chaque tache correspond à une espèce.'), ('CHOIX', 'Combien de taches ?', [('une seule', 'corps pur', ''), ('plusieurs', 'mélange', '')]), ('Comparer', 'Deux taches à la même hauteur : même espèce.')],
'Une encre noire donne trois taches : bleue, jaune et rouge. Une encre bleue de référence donne une tache à la même hauteur que la tache bleue.\\\\[2pt]Conclure.',
[('3', 'Trois taches : trois espèces colorées.'), ('4', 'L’encre noire est un \\textbf{mélange}.'), ('5', 'Elle contient le colorant de l’encre bleue.')],
'la chromatographie sépare et identifie les constituants d’un mélange.', ['Tracer la ligne au stylo.', 'Mettre les dépôts dans l’eau.', 'Comparer des taches à des hauteurs différentes.'])
f('c5', (5, 2), 'Comment exploiter une chronophotographie ?',
[('Relever l’intervalle de temps', 'Durée entre deux images.'), ('Mesurer les écarts', 'Distances réelles entre positions successives (échelle).'), ('Décrire', 'Trajectoire ; écarts égaux : vitesse constante.'), ('Calculer la vitesse', '$v = \\dfrac{\\text{écart}}{\\text{durée}}$.'), ('Vérifier', 'Unité et ordre de grandeur.')],
'Une chronophotographie d’un coureur est prise toutes les 0,5 s ; les positions sont alignées et séparées de 1 m.\\\\[2pt]Décrire le mouvement et calculer la vitesse.',
[('1', 'Intervalle : 0,5 s.'), ('3', 'Positions alignées, écarts égaux : mouvement rectiligne uniforme.'), ('4', '$v = \\dfrac{1}{0{,}5} = 2$ m/s.')],
'des écarts égaux pendant des durées égales : vitesse constante.', ['Oublier l’échelle.', 'Confondre la durée totale et l’intervalle.', 'Dire « accéléré » sans comparer les écarts.'])
f('c5', (6, 2), 'Comment calculer l’énergie consommée par un appareil ?',
[('Lire la puissance', 'En W ou en kW (1 kW = 1\\,000 W).'), ('Relever la durée', 'En heures.'), ('Calculer', 'Énergie (kWh) = puissance (kW) $\\times$ durée (h).'), ('Conclure', 'Le compteur électrique compte en kWh.')],
'Un radiateur de 1\\,500 W fonctionne 4 h. Quelle énergie consomme-t-il ?',
[('1', '$P = 1\\,500$ W $= 1{,}5$ kW.'), ('3', '$E = 1{,}5\\times4 = 6$ kWh.'), ('4', 'C’est ce qu’affichera en plus le compteur.')],
'la puissance dit « à quelle vitesse » l’énergie est consommée.', ['Confondre kW et kWh.', 'Laisser la durée en minutes.', 'Oublier de convertir les W en kW.'])
f('c5', (7, 2), 'Comment schématiser un circuit électrique ?',
[('Lister les dipôles', 'Pile, lampe, interrupteur, moteur, DEL…'), ('Utiliser les symboles normalisés', 'Traits droits, angles droits, symbole de chaque dipôle.'), ('Respecter l’ordre', 'Même ordre des dipôles que dans le montage réel.'), ('Indiquer le sens', 'Sens conventionnel du courant : de la borne $+$ vers la borne $-$ à l’extérieur du générateur ; une DEL ne laisse passer le courant que dans un sens.'), ('Vérifier', 'Le circuit forme une boucle fermée ; pas de court-circuit.')],
'Schématiser une pile, un interrupteur et une lampe en série.',
[('1', 'Trois dipôles : pile, interrupteur, lampe.'), ('2', 'Symboles normalisés reliés par des traits droits.'), ('5', 'Une seule boucle : circuit en série ; interrupteur fermé, la lampe brille.')],
'un schéma se lit plus vite qu’un dessin : c’est le langage commun des électriciens.', ['Dessiner les objets au lieu des symboles.', 'Oublier de fermer la boucle.', 'Brancher une DEL dans le mauvais sens.'])
f('c5', (8, 2), 'Comment expliquer une ombre ?',
[('Repérer la source et l’objet', 'Source de lumière, objet opaque, écran.'), ('Tracer des rayons', 'Lignes droites partant de la source et passant par les bords de l’objet.'), ('Repérer les ombres', 'Ombre propre : partie non éclairée de l’objet ; ombre portée : zone sombre sur l’écran.'), ('Conclure', 'L’ombre existe car la lumière se propage en ligne droite.')],
'Une lampe éclaire un ballon devant un mur. Expliquer ce que l’on observe.',
[('1', 'Source : la lampe ; objet opaque : le ballon ; écran : le mur.'), ('3', 'La moitié du ballon tournée vers le mur est sombre (ombre propre) ; une tache sombre se forme sur le mur (ombre portée).'), ('4', 'Les rayons qui frôlent le ballon délimitent l’ombre portée.')],
'les phases de la Lune s’expliquent de la même façon : on voit plus ou moins sa partie éclairée.', ['Tracer des rayons courbes.', 'Confondre ombre propre et ombre portée.', 'Oublier la source.'])

f('c4', (1, 2), 'Comment reconnaître une transformation chimique ?',
[('Observer', 'Effervescence, changement de couleur, dégagement de chaleur, apparition d’un solide…'), ('Identifier les espèces', 'Des réactifs disparaissent, de nouvelles espèces (produits) apparaissent.'), ('Faire un test', 'Eau de chaux pour le dioxyde de carbone, sulfate de cuivre anhydre pour l’eau…'), ('CHOIX', 'De nouvelles espèces apparaissent-elles ?', [('oui', 'transformation chimique', ''), ('non', 'transformation physique', 'changement d’état, dissolution')]), ('Conclure', 'On nomme réactifs et produits.')],
'On verse du vinaigre sur du calcaire : une effervescence apparaît. Le gaz trouble l’eau de chaux.\\\\[2pt]Est-ce une transformation chimique ?',
[('1', 'Effervescence : un gaz se forme.'), ('3', 'Le gaz trouble l’eau de chaux : c’est du dioxyde de carbone.'), ('4', 'Une nouvelle espèce apparaît : transformation chimique.')],
'une fusion ou une dissolution ne sont pas des transformations chimiques.', ['Confondre dissolution et transformation chimique.', 'Conclure sans test.', 'Oublier un réactif.'])
f('c4', (2, 2), 'Comment utiliser la conservation de la masse ?',
[('Écrire l’équation', 'Réactifs $\\rightarrow$ produits, ajustée.'), ('Relever les masses', 'Masse des réactifs consommés.'), ('Appliquer la conservation', 'Masse des réactifs consommés = masse des produits formés.'), ('Penser aux gaz', 'Dans un récipient ouvert, un gaz qui s’échappe fait baisser la masse lue.'), ('Conclure', 'On calcule la masse manquante.')],
'12 g de carbone brûlent avec 32 g de dioxygène : $\\mathrm{C + O_2 \\rightarrow CO_2}$. Quelle masse de dioxyde de carbone se forme ?',
[('1', '$\\mathrm{C + O_2 \\rightarrow CO_2}$ : ajustée.'), ('3', '$m = 12 + 32 = 44$ g de $\\mathrm{CO_2}$.'), ('4', 'À l’air libre, ce gaz s’échappe : la balance ne le voit pas.')],
'rien ne se perd, rien ne se crée, tout se transforme (Lavoisier).', ['Croire que la masse disparaît quand le bois brûle.', 'Oublier le dioxygène de l’air.', 'Oublier le gaz qui s’échappe.'])
f('c4', (3, 2), 'Comment identifier un matériau avec sa masse volumique ?',
[('Calculer le volume', 'Cube : côté $\\times$ côté $\\times$ côté ; sinon, déplacement d’eau.'), ('Peser', 'Masse en g.'), ('Calculer', '$\\rho = \\dfrac{m}{V}$ en $\\mathrm{g/cm^3}$.'), ('Comparer au tableau', 'Aluminium 2,7 ; fer 7,9 ; cuivre 8,9 ; plomb 11,3 $\\mathrm{g/cm^3}$.'), ('Conclure', 'On nomme le matériau.')],
'Un cube de 2 cm de côté a une masse de 21,6 g. En quel métal est-il ?',
[('1', '$V = 2\\times2\\times2 = 8~\\mathrm{cm^3}$.'), ('3', '$\\rho = \\dfrac{21{,}6}{8} = 2{,}7~\\mathrm{g/cm^3}$.'), ('5', 'C’est de l’\\textbf{aluminium}.')],
'la masse volumique ne dépend pas de la taille de l’objet, seulement de la matière.', ['Calculer $V = 2\\times3$.', 'Inverser masse et volume.', 'Comparer avec des unités différentes.'])
f('c4', (4, 2), 'Comment diluer un acide en sécurité ?',
[('Se protéger', 'Blouse, lunettes, gants.'), ('Verser dans le bon ordre', 'On verse l’\\textbf{acide dans l’eau}, jamais l’inverse (risque de projections).'), ('Mesurer le pH', 'Il augmente et se rapproche de 7.'), ('Conclure', 'La solution diluée est moins acide, donc moins dangereuse.')],
'On dilue 10 mL d’acide chlorhydrique (pH = 1) dans 90 mL d’eau. Comment faire ? Le pH va-t-il augmenter ou diminuer ?',
[('1', 'Blouse, lunettes et gants.'), ('2', 'On verse les 10 mL d’acide dans les 90 mL d’eau.'), ('3', 'Le pH augmente (il passe à 2) : la solution reste acide.')],
'« l’eau dans l’acide, c’est l’accident ».', ['Verser l’eau dans l’acide.', 'Croire qu’un acide dilué devient basique.', 'Oublier les lunettes.'])
f('c4', (5, 2), 'Comment convertir une vitesse ?',
[('Repérer l’unité de départ', 'km/h ou m/s.'), ('CHOIX', 'Dans quel sens ?', [('de km/h vers m/s', 'on divise par 3,6', ''), ('de m/s vers km/h', 'on multiplie par 3,6', '')]), ('Calculer', 'On arrondit raisonnablement.'), ('Vérifier', 'Une valeur en km/h est toujours plus grande que la même en m/s.')],
'Convertir 90 km/h en m/s, puis 10 m/s en km/h.',
[('2', '$90\\div3{,}6 = 25$ m/s.'), ('2', '$10\\times3{,}6 = 36$ km/h.'), ('4', '36 > 10 : cohérent.')],
'1 m/s = 3,6 km/h car 1 h = 3\\,600 s et 1 km = 1\\,000 m.', ['Multiplier au lieu de diviser.', 'Diviser par 60.', 'Oublier l’unité.'])
f('c4', (6, 2), 'Comment représenter une force ?',
[('Choisir le point d’application', 'Centre de l’objet pour le poids ; point de contact sinon.'), ('Tracer la direction et le sens', 'Poids : vertical, vers le bas.'), ('Choisir une échelle', 'Par exemple 1 cm pour 10 N.'), ('Calculer la longueur', 'Longueur = valeur $\\div$ échelle.'), ('Nommer', 'Écrire le nom de la force à côté de la flèche.')],
'Représenter le poids d’un cartable de 30 N avec l’échelle 1 cm pour 10 N.',
[('1', 'Point d’application : centre du cartable.'), ('2', 'Vertical, vers le bas.'), ('4', 'Longueur : $\\dfrac{30}{10} = 3$ cm.')],
'une force se représente par une flèche : point de départ, direction, sens, longueur.', ['Oublier l’échelle.', 'Partir d’un mauvais point.', 'Dessiner le poids vers le haut.'])
f('c4', (7, 2), 'Comment mesurer une tension et une intensité ?',
[('CHOIX', 'Que mesure-t-on ?', [('une tension', 'voltmètre', 'en \\textbf{dérivation}, bornes V et COM'), ('une intensité', 'ampèremètre', 'en \\textbf{série}, bornes A (ou mA) et COM')]), ('Choisir le calibre', 'Commencer par le plus grand, puis descendre.'), ('Respecter le sens', 'Le courant entre par V ou A et sort par COM ; sinon la valeur est négative.'), ('Lire et noter', 'Valeur et unité.')],
'Comment brancher les appareils pour mesurer la tension aux bornes d’une lampe et l’intensité qui la traverse ?',
[('1', 'Voltmètre aux bornes de la lampe (dérivation).'), ('1', 'Ampèremètre dans la boucle, avant ou après la lampe (série).'), ('2', 'On commence par le plus grand calibre.')],
'un ampèremètre branché en dérivation peut être détruit.', ['Inverser les branchements.', 'Commencer par un petit calibre.', 'Oublier l’unité.'])
f('c4', (8, 2), 'Comment déterminer la fréquence d’un son ?',
[('Mesurer la période', 'Durée d’un motif qui se répète ; mesurer plusieurs motifs puis diviser.'), ('Calculer la fréquence', '$f = \\dfrac{1}{T}$ ($T$ en s, $f$ en Hz).'), ('CHOIX', 'Est-il audible ?', [('de 20 Hz à 20 kHz', 'audible', ''), ('en dehors', 'infrasons ou ultrasons', '')]), ('Conclure', 'Plus la fréquence est grande, plus le son est aigu.')],
'Sur un enregistrement, 5 motifs durent 10 ms. Calculer la fréquence.',
[('1', '$T = \\dfrac{10}{5} = 2$ ms $= 0{,}002$ s.'), ('2', '$f = \\dfrac{1}{0{,}002} = 500$ Hz.'), ('3', 'Son audible, plutôt aigu.')],
'les chiens entendent des ultrasons que nous n’entendons pas.', ['Laisser la période en ms.', 'Mesurer un seul motif.', 'Confondre fréquence et intensité.'])

f('c3', (1, 2), 'Comment écrire la formule d’un solide ionique ?',
[('Repérer les ions', 'Un ion positif et un ion négatif.'), ('Équilibrer les charges', 'Le solide est neutre : autant de charges $+$ que de charges $-$.'), ('Écrire la formule', 'Ion positif d’abord, sans les charges.'), ('Vérifier', 'On recompte les charges.')],
'Écrire la formule du chlorure de sodium ($\\mathrm{Na^+}$, $\\mathrm{Cl^-}$) et du chlorure de calcium ($\\mathrm{Ca^{2+}}$, $\\mathrm{Cl^-}$).',
[('2', '$\\mathrm{Na^+}$ et $\\mathrm{Cl^-}$ : un de chaque. $\\mathrm{Ca^{2+}}$ : il faut deux $\\mathrm{Cl^-}$.'), ('3', '$\\mathrm{NaCl}$ et $\\mathrm{CaCl_2}$.'), ('4', '$+2 - 2 = 0$ : neutre.')],
'un solide ionique est toujours électriquement neutre.', ['Écrire les charges dans la formule.', 'Oublier d’équilibrer.', 'Mettre l’ion négatif en premier.'])
f('c3', (2, 2), 'Comment décrire l’action d’un acide sur un métal ?',
[('Observer', 'Effervescence, le métal est attaqué.'), ('Identifier le gaz', 'Une flamme approchée provoque une petite détonation : dihydrogène $\\mathrm{H_2}$.'), ('Identifier l’ion formé', 'Test à la soude : vert pour $\\mathrm{Fe^{2+}}$.'), ('Écrire l’équation', '$\\mathrm{Fe + 2\\,H^+ \\rightarrow Fe^{2+} + H_2}$.'), ('Vérifier', 'Atomes et charges conservés.')],
'On verse de l’acide chlorhydrique sur de la paille de fer. Décrire et écrire l’équation.',
[('1', 'Le fer disparaît, des bulles se forment.'), ('2', 'Détonation : dihydrogène.'), ('3', 'Précipité vert avec la soude : ions fer(II).'), ('4', '$\\mathrm{Fe + 2\\,H^+ \\rightarrow Fe^{2+} + H_2}$ ; charges : $+2 = +2$.')],
'les ions $\\mathrm{H^+}$ de l’acide sont responsables de l’attaque du métal.', ['Oublier le 2 devant $\\mathrm{H^+}$.', 'Confondre dihydrogène et dioxygène.', 'Oublier les charges.'])
f('c3', (3, 2), 'Comment comparer des distances avec les puissances de 10 ?',
[('Écrire en notation scientifique', '$a\\times10^n$ avec $1 \\leq a < 10$.'), ('Utiliser la même unité', 'Tout en km, ou tout en m.'), ('Faire le quotient', 'Grande distance $\\div$ petite distance.'), ('Interpréter', '« Combien de fois plus grand ».')],
'Distance Terre-Soleil : $1{,}5\\times10^{8}$ km ; Terre-Lune : $3{,}8\\times10^{5}$ km. Combien de fois le Soleil est-il plus loin ?',
[('1', 'Les deux distances sont en notation scientifique, en km.'), ('3', '$\\dfrac{1{,}5\\times10^{8}}{3{,}8\\times10^{5}} \\approx 390$.'), ('4', 'Le Soleil est environ 390 fois plus loin que la Lune.')],
'diviser des puissances de 10 revient à soustraire les exposants.', ['Mélanger km et m.', 'Soustraire au lieu de diviser.', 'Se tromper d’exposant.'])
f('c3', (4, 2), 'Comment calculer une force d’attraction gravitationnelle ?',
[('Relever les données', 'Masses $m_A$ et $m_B$ (kg), distance $d$ entre les centres (m).'), ('Écrire la formule (donnée au brevet)', '$F = G\\times\\dfrac{m_A\\times m_B}{d^2}$, $G = 6{,}67\\times10^{-11}$ SI.'), ('Calculer', 'Avec les puissances de 10 à la calculatrice.'), ('Interpréter', 'L’attraction est mutuelle et diminue quand la distance augmente.')],
'Calculer la force d’attraction entre la Terre ($6{,}0\\times10^{24}$ kg) et la Lune ($7{,}4\\times10^{22}$ kg), distantes de $3{,}8\\times10^{8}$ m.',
[('2', '$F = 6{,}67\\times10^{-11}\\times\\dfrac{6{,}0\\times10^{24}\\times7{,}4\\times10^{22}}{(3{,}8\\times10^{8})^2}$'), ('3', '$F \\approx 2\\times10^{20}$ N.'), ('4', 'La Lune attire aussi la Terre avec la même force (marées).')],
'le poids d’un objet est l’attraction gravitationnelle de la Terre sur lui.', ['Oublier le carré de la distance.', 'Mettre les distances en km.', 'Croire que seule la Terre attire.'])
f('c3', (5, 2), 'Comment étudier une conversion d’énergie lors d’une chute ?',
[('Énergie de position au départ', '$E_p = m\\times g\\times h$.'), ('Pendant la chute', 'L’énergie de position se transforme en énergie cinétique.'), ('Sans frottement', '$E_c$ en bas = $E_p$ en haut.'), ('Calculer la vitesse', '$v = \\sqrt{\\dfrac{2\\,E_c}{m}}$.'), ('Avec frottements', 'Une partie de l’énergie devient thermique : la vitesse est plus faible.')],
'Une pomme de 0,2 kg tombe d’une branche à 2 m ($g = 9{,}8$ N/kg). Vitesse au sol, sans frottement ?',
[('1', '$E_p = 0{,}2\\times9{,}8\\times2 = 3{,}9$ J.'), ('3', 'Au sol : $E_c = 3{,}9$ J.'), ('4', '$v = \\sqrt{\\dfrac{2\\times3{,}92}{0{,}2}} \\approx 6{,}3$ m/s.')],
'l’énergie ne disparaît pas : elle change de forme.', ['Oublier la racine carrée.', 'Mettre la hauteur en cm.', 'Croire que l’énergie est perdue.'])
f('c3', (6, 2), 'Comment exploiter la caractéristique d’une résistance ?',
[('Tracer $U$ en fonction de $I$', 'Points de mesure, axes gradués avec unités.'), ('Reconnaître la loi d’Ohm', 'Droite passant par l’origine.'), ('Calculer la résistance', 'Un point de la droite : $R = \\dfrac{U}{I}$ (avec $I$ en A).'), ('Prévoir', 'Lire une tension ou une intensité sur la droite.')],
'Mesures : (0 V ; 0 mA), (2 V ; 10 mA), (4 V ; 20 mA). Calculer la résistance.',
[('2', 'Points alignés avec l’origine : loi d’Ohm vérifiée.'), ('3', '$R = \\dfrac{2}{0{,}010} = 200~\\Omega$.'), ('4', 'Sous 6 V : $I = \\dfrac{6}{200} = 0{,}03$ A $= 30$ mA.')],
'plus la pente $\\dfrac{U}{I}$ est grande, plus la résistance est grande.', ['Laisser $I$ en mA.', 'Tracer des points non alignés en droite.', 'Inverser les axes.'])
f('c3', (7, 2), 'Comment calculer le coût de l’électricité ?',
[('Calculer l’énergie', 'Énergie (kWh) = puissance (kW) $\\times$ durée (h).'), ('Additionner sur la période', 'Par jour, puis par mois.'), ('Calculer le coût', 'Coût = énergie (kWh) $\\times$ prix du kWh.'), ('Conclure', 'Comparer avec un autre appareil ou un autre usage.')],
'Une télévision de 100 W fonctionne 4 h par jour pendant 30 jours. Prix : 0,25 € le kWh. Coût ?',
[('1', '$0{,}1\\times4 = 0{,}4$ kWh par jour.'), ('2', '$0{,}4\\times30 = 12$ kWh par mois.'), ('3', '$12\\times0{,}25 = 3$ €.')],
'les appareils en veille consomment aussi.', ['Oublier de convertir W en kW.', 'Oublier le nombre de jours.', 'Confondre puissance et énergie.'])
f('c3', (8, 2), 'Comment calculer la période et la fréquence d’un signal ?',
[('Repérer un motif', 'La plus petite partie qui se répète.'), ('Mesurer la période', 'Sur plusieurs motifs, puis diviser.'), ('Calculer la fréquence', '$f = \\dfrac{1}{T}$.'), ('Situer le signal', 'Son audible : 20 Hz à 20 kHz ; lumière : bien plus grande fréquence.')],
'Un signal sonore a une période de 2,5 ms. Calculer sa fréquence.',
[('2', '$T = 2{,}5$ ms $= 0{,}0025$ s.'), ('3', '$f = \\dfrac{1}{0{,}0025} = 400$ Hz.'), ('4', 'Son audible.')],
'période et fréquence sont inverses l’une de l’autre.', ['Laisser $T$ en ms.', 'Confondre période et durée totale.', 'Oublier l’unité Hz.'])

f('dnb', (2, 1), 'Comment exploiter un document au brevet ?',
[('Identifier le document', 'Texte, tableau, graphique, schéma : de quoi parle-t-il ?'), ('Lire les axes ou les colonnes', 'Grandeurs et unités.'), ('Prélever l’information', 'Lire une valeur précise ou repérer une tendance.'), ('Citer le document', '« D’après le document 2, … ».'), ('Répondre à la question', 'Une phrase qui utilise l’information prélevée.')],
'Un graphique montre la température de l’eau qu’on chauffe : un palier à 100 °C. Que peut-on en conclure ?',
[('2', 'Axes : température (°C) en fonction du temps (min).'), ('3', 'Palier à 100 °C.'), ('5', '« D’après le graphique, l’eau bout à 100 °C : sa température reste constante pendant l’ébullition, c’est un corps pur. »')],
'on cite toujours le document utilisé.', ['Recopier le document sans répondre.', 'Oublier les unités.', 'Lire une mauvaise graduation.'])
f('dnb', (3, 1), 'Comment justifier par un calcul au brevet ?',
[('Repérer ce qu’il faut comparer', 'Une vitesse à une limite, une force à une autre…'), ('Écrire la formule', 'Avant les nombres.'), ('Calculer avec les unités', 'Convertir si besoin pour comparer.'), ('Comparer', 'Plus grand, plus petit, égal.'), ('Conclure par une phrase', 'Qui répond à la question.')],
'Un cycliste parcourt 250 m en 25 s dans une zone limitée à 30 km/h. Est-il en excès de vitesse ?',
[('2', '$v = \\dfrac{d}{t}$'), ('3', '$v = \\dfrac{250}{25} = 10$ m/s $= 36$ km/h.'), ('4', '$36 > 30$.'), ('5', '« Le cycliste roule à 36 km/h : il dépasse la limite de 30 km/h. »')],
'on compare des valeurs dans la \\textbf{même unité}.', ['Comparer des m/s à des km/h.', 'Oublier la phrase de conclusion.', 'Donner le calcul sans formule.'])
f('dnb', (4, 1), 'Comment répondre à une question sur l’énergie au brevet ?',
[('Identifier le convertisseur', 'Lampe, moteur, panneau solaire…'), ('Nommer les formes d’énergie', 'Reçue, utile, perdue.'), ('Dessiner la chaîne', 'Avec des flèches.'), ('Calculer si demandé', 'Énergie perdue = énergie reçue $-$ énergie utile ; $E = P\\times t$.'), ('Conclure', 'Quel appareil gaspille le moins ?')],
'Une lampe reçoit 100 J d’énergie électrique et fournit 5 J d’énergie lumineuse. Le reste ?',
[('1', 'Convertisseur : la lampe.'), ('2', 'Reçue : électrique ; utile : lumineuse ; perdue : thermique.'), ('4', 'Énergie perdue : $100 - 5 = 95$ J.'), ('5', 'Cette lampe chauffe plus qu’elle n’éclaire : une LED serait plus efficace.')],
'l’énergie totale se conserve : reçue = utile + perdue.', ['Oublier l’énergie perdue.', 'Confondre puissance et énergie.', 'Oublier les unités.'])
f('dnb', (5, 1), 'Comment exploiter un enregistrement de signal au brevet ?',
[('Lire les réglages', 'Durée par division sur l’axe horizontal.'), ('Compter les divisions d’une période', 'Sur plusieurs motifs si possible.'), ('Calculer la période', 'Nombre de divisions $\\times$ durée par division.'), ('Calculer la fréquence', '$f = \\dfrac{1}{T}$.'), ('Conclure', 'Son audible ? aigu ou grave ?')],
'Un motif du signal occupe 4 divisions ; réglage : 0,5 ms par division. Fréquence du son ?',
[('2', 'Une période : 4 divisions.'), ('3', '$T = 4\\times0{,}5 = 2$ ms $= 0{,}002$ s.'), ('4', '$f = \\dfrac{1}{0{,}002} = 500$ Hz.'), ('5', 'Son audible.')],
'l’axe horizontal donne le temps, l’axe vertical la tension.', ['Oublier le réglage de l’axe.', 'Compter un demi-motif.', 'Laisser $T$ en ms.'])
f('dnb', (6, 1), 'Comment gérer son temps pendant l’épreuve ?',
[('Lire tout le sujet', '2 à 3 minutes pour repérer les questions faciles.'), ('Répartir le temps', 'Environ 30 min pour la physique-chimie.'), ('Commencer par ce qu’on sait faire', 'On revient ensuite aux questions difficiles.'), ('Ne pas rester bloqué', 'Une question sans réponse : on passe et on y revient.'), ('Garder 3 minutes', 'Pour relire les unités et les phrases de conclusion.')],
'Un sujet comporte 6 questions sur 30 min. Proposer un plan de travail.',
[('1', '3 min : lecture de tout le sujet.'), ('2', 'Environ 4 min par question.'), ('5', '3 min à la fin pour relire.')],
'une réponse rédigée simplement rapporte plus qu’une question laissée blanche.', ['Rester 15 min sur une question.', 'Ne pas lire le sujet en entier.', 'Oublier de relire les unités.'])

---
name: "differenciationpc"
description: Différencier une activité, un exercice ou un TP de physique-chimie (lycée, BTS) et produire les versions élèves en LuaLaTeX compilé en PDF, style maison noir et blanc. Se déclenche dès qu'on veut adapter une activité à des élèves de niveaux différents, même sans dire « différenciation » — ex — « fais 3 versions de cette activité », « ajoute des coups de pouce », « version pour mes élèves en difficulté », « adapte pour un élève dys / PAP / PPS », « des exercices bonus pour les rapides », « rends ça plus accessible », « parcours A/B/C », ou encore « une tâche complexe / situation-problème / résolution de problème / modélisation expérimentale par chapitre ». Couvre Seconde, Terminale STI2D, Terminale spécialité et BTS Ciel. Ne pas utiliser pour une simple correction d'exercice ou pour créer une animation (voir animPC) ou exploiter des données (voir datapC).
---

# DifférenciationPC

Transformer une activité de physique-chimie en un ensemble différencié, prêt à imprimer : versions élèves + corrigé + fiche prof, en un seul PDF compilé avec LuaLaTeX.

## Principes pédagogiques (non négociables)

1. **Même objectif pour tous.** Les parcours diffèrent par l'étayage, jamais par la notion visée. Tous les élèves doivent pouvoir atteindre la question finale (la « tâche commune »), qui est identique dans toutes les versions. C'est elle qui permet la mise en commun.
2. **Aucune hiérarchie visible.** Les parcours sont nommés A, B, C (ou par des symboles), jamais « facile / difficile » ni par des étoiles croissantes. Un élève qui voit qu'il a la « version faible » décroche.
3. **Différencier l'étayage, pas la quantité.** Le parcours guidé n'est pas une version raccourcie : il découpe la démarche en sous-questions, fournit la méthode, des tableaux pré-remplis, des données mises en évidence.
4. **L'approfondissement n'est pas « plus d'exercices ».** Il retire l'étayage (question ouverte, tâche complexe, résolution de problème) et ajoute éventuellement une extension (validation, critique d'un modèle, généralisation).
5. **Rester dans le programme.** Respecter les capacités exigibles du BO du niveau concerné ; ne pas introduire d'outil mathématique hors programme dans le parcours guidé.

## Workflow

### 1. Analyser l'entrée
L'entrée est une activité existante (texte collé, PDF, .tex) ou juste une notion + un niveau. Identifier :
- le niveau et la notion, les capacités exigibles visées ;
- les compétences mobilisées (APP, ANA-RAI, REA, VAL, COM) ;
- **les obstacles probables** : prérequis mathématiques (proportionnalité, puissances de 10, isoler une grandeur), conversions d'unités, lecture de documents longs, lecture graphique, vocabulaire, conceptions erronées classiques. C'est sur ces obstacles que portent les aides.

Si une info essentielle manque (niveau, dispositif voulu), poser une seule question ; sinon choisir par défaut et le signaler.

### 2. Choisir le ou les dispositifs
Par défaut si la demande ne précise pas : **3 parcours + coups de pouce**.

| Dispositif | Quand | Ce que ça produit |
|---|---|---|
| **3 parcours A/B/C** | classe hétérogène, activité documentaire ou exercice long | 3 versions de la même activité |
| **Coups de pouce progressifs** | une seule version mais des blocages prévisibles | cartes à découper ou QR codes, 2-3 niveaux par question |
| **Bonus** | élèves rapides | encadré « Pour aller plus loin » |
| **Version aménagée (DYS/PAP)** | élève à besoins particuliers | version mise en forme selon la section dédiée |

Détails de chaque dispositif : `references/dispositifs.md`. Le lire avant de rédiger.
Pour les tâches complexes, situations-problèmes, résolutions de problème et modélisations expérimentales (banque par chapitre) : `references/types-activites.md`.
Attentes propres à chaque niveau (Seconde, Terminale spécialité, Terminale STI2D, BTS) : `references/niveaux.md`. Le lire aussi.

### 3. Rédiger
Partir du préambule `assets/preambule.tex` (le copier tel quel en tête du fichier, puis `\begin{document}`). Structure du fichier, chaque partie commençant sur une nouvelle page (`\clearpage`) :

1. **Fiche prof** (1 page) : objectif, capacités exigibles, obstacles identifiés, tableau comparatif des parcours (ce qui change d'une version à l'autre), conseils de répartition des élèves, durée estimée.
2. **Version(s) élève**, une par parcours, avec `\entete{titre}{\parcours{A}}`.
3. **Cartes coups de pouce** (si utilisées), en fin de document pour découpage.
4. **Version aménagée** (si demandée), avec `\modeamenage` au début de la page (dans un groupe `{ ... }`).
5. **Corrigé** commun : la tâche commune corrigée en détail, plus les réponses spécifiques à chaque parcours.

### 4. Compiler et vérifier
```bash
lualatex -interaction=nonstopmode fichier.tex && lualatex -interaction=nonstopmode fichier.tex
```
(deux passes pour `lastpage`). Si LuaLaTeX échoue pour une raison d'environnement (`luatexbase.sty` introuvable, police « not loadable »), compiler avec `xelatex` : le préambule est compatible avec les deux moteurs. Le préambule appelle les polices par nom de fichier (TeX Gyre) avec repli sur Latin Modern Math : ne pas le modifier pour cela.

Pièges connus : **tout `%` doit être échappé (`\%`)**, sinon LaTeX coupe la fin de la ligne sans erreur — avant de compiler, chercher les `%` non échappés hors lignes de commentaire (`grep -nP '(?<!\\)%' fichier.tex`) ; dans le titre d'une boîte `doc`, une virgule est acceptée grâce aux accolades du préambule, ne pas les retirer ; ne pas nommer un environnement `document` (conflit) — utiliser `doc` ; ne jamais appeler `\setmainfont` après `\begin{document}` ; `chemfig` est commenté dans le préambule, le décommenter seulement si une molécule développée est nécessaire. Pour des documents répétés dans plusieurs versions, les définir une fois dans une macro (`\newcommand{\docsActivite}{...}`) avant `\begin{document}`. Puis convertir quelques pages en image (`pdftoppm -png -r 60`) et **regarder** le rendu : débordements, boîtes coupées en bas de page, zones de réponse trop petites. Corriger et recompiler.

Livrer le `.tex` **et** le `.pdf`.

**Fichiers autonomes uniquement.** Chaque `.tex` livré doit compiler seul avec LuaLaTeX (préambule complet copié dedans, `\documentclass` à `\begin{document}`). Ne jamais livrer de fragments destinés à être inclus par `\input` : l'utilisateur les compile directement et obtient « Undefined control sequence » sur `\section`.

**Banque = deux livrables.** Pour une banque d'activités, produire (1) un PDF banque complet (un seul `.tex` autonome) et (2) un PDF par activité, nommé `CXX_TYPE_sujet.pdf` (ex. `C03_RP_vitamine-C.pdf`). Ordre dans un PDF d'activité : feuilles élèves (standard puis étayée), cartes coups de pouce, puis une dernière page professeur réunissant la fiche prof et le corrigé. Remettre le tout dans un `.zip` rangé en dossiers `pdf/` et `tex/`. Pour compiler beaucoup de fichiers, lancer la compilation en arrière-plan (script + `nohup`) et vérifier ensuite : une commande trop longue est interrompue.

## Conventions maison

- **Sources obligatoires.** Chaque document (texte, données, graphique, photo, notice, protocole) porte sa source avec `\source{...}` en bas de la boîte `doc` : organisme ou auteur, titre, année, et URL quand elle existe. Vérifier les données et les références par une recherche web dès que c'est possible. **Ne jamais inventer une référence** : si une donnée est simplifiée, arrondie ou simulée, l'écrire (« données adaptées de… », « valeurs simulées »). Pour une manipulation, indiquer l'origine du protocole (protocole classique, sujet de bac, notice d'un fabricant de matériel…).
- **Varier les supports.** Ne pas tout faire en étude documentaire : alterner documents, manipulation, données réelles (agences, observatoires), article de presse, notice de médicament ou fiche technique, vidéo à pointer, simulation.

- **Noir et blanc strict** : texte noir sur fond blanc, bordures grises fines, aucun fond coloré, aucun bloc de couleur. Distinguer les éléments par le trait (plein, pointillé, épaisseur), jamais par la couleur.
- Unités et nombres avec `siunitx` (virgule décimale) : `\qty{2,5}{\cm\cubed}`, `\num{6,02e23}`.
- Formules et équations chimiques avec `mhchem` : `\ce{H2O}`, `\ce{CH4 + 2O2 -> CO2 + 2H2O}` ; molécules développées avec `chemfig`.
- Compétences signalées en fin de question avec `\comp{REA}`.
- Zones de réponse avec `\reponse[n]` : la macro trace **2n lignes pointillées espacées de 7,5 mm** (place généreuse pour l'écriture manuscrite ; le recto-verso est accepté). Choisir n selon la réponse attendue, plus grand dans le parcours A et la version aménagée. Dans les tableaux à remplir, terminer les lignes par `\\[12pt]\hline` pour des cases assez hautes.
- Chiffres significatifs cohérents avec les données dans le corrigé ; les rappeler dans les aides si c'est un objectif.
- Vouvoiement ou tutoiement : tutoiement par défaut pour les consignes élèves en Seconde, vouvoiement en Terminale et BTS, sauf indication contraire.

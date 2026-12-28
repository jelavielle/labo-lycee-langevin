---
name: "tppc"
description: "Créer une fiche de TP de physique-chimie en LuaLaTeX (version élève avec pointillés, version prof corrigée, fiche technicien), noir et blanc, capacités exigibles, grille APP à COM et appels façon ECE."
---

# TPPC

Produire une fiche de TP complète depuis **une seule source LuaLaTeX** : version élève (questions + lignes pointillées), version prof (mêmes pages avec les réponses attendues) et **fiche technicien** (matériel par poste, préparations, sécurité).

## Ce que le professeur précise (et les valeurs par défaut)

- Niveau, chapitre, objectif ou manip visée, durée (défaut 2 h), matériel disponible si connu (Logger Pro / Vernier, Arduino, oscilloscope, spectrophotomètre, pH-mètre, conductimètre, banc d'optique…).
- Par défaut : TP en binôme, 8 postes, vouvoiement en Terminale et BTS, tutoiement en Seconde.
- Partir en priorité des TP du projet ou des dossiers du professeur sur le même chapitre ; garder leur numérotation (« TP 18 ») et leurs choix de matériel.

## Structure d'un TP

1. `\EnteteTP` : titre, code, durée, nom/classe, capacités exigibles du BO (cases à cocher) et grille d'évaluation APP/ANA/RÉA/VAL/COM (A à D).
2. `\contexte{}` (situation concrète) et `\objectif{}`.
3. `\materiel{\item …}` et, si besoin, `\securite{}` (pictogrammes et EPI nommés en toutes lettres, gants, lunettes, hotte, polarité, laser).
4. Documents `\begin{doc}[n --- titre] … \source{…}\end{doc}` : rappels, données, notice d'appareil, schéma du montage.
5. Parties (`\section*{…}`) : questions préliminaires, réalisation (`\begin{protocole}\item …\end{protocole}`), exploitation, validation.
6. Questions : `\question{RÉA}{2} énoncé` puis `\pointilles{n}` (élève) et `\prof{réponse attendue}`.
7. `\appel{…}` aux moments clés (vérification du montage, d'une mesure, d'un résultat), comme aux ECE.
8. `\begin{bilan}\critere{…}\end{bilan}` puis `\rangement`.
9. `\fichetech{postes}{\item matériel…}{préparations, solutions, quantités, sécurité}`, à la fin, dans la version prof et la version technicien.

## Règles de fond

- **Une démarche, pas une recette.** Au moins une question où l'élève propose ou justifie un choix (protocole, calibre, nombre de points, méthode de détermination). Au moins une question de validation chiffrée : écart relatif, ou mieux écart normalisé `z = |x − x_réf| / u(x)` avec l'incertitude-type (type A `u = s/√n`, type B `u = Δ/√3`).
- **Sources obligatoires** : origine de chaque protocole (protocole classique, sujet d'ECE, notice du fabricant, manuel), de chaque donnée de référence (tables, Handbook, fiche de sécurité INRS / fabricant). Vérifier par une recherche web quand c'est possible ; écrire « valeurs indicatives » si elles sont approximatives. Jamais de référence inventée.
- **Faisable au lycée** : quantités, concentrations et matériel réalistes ; préciser les solutions à préparer pour le technicien (concentration, volume total pour 8 postes plus une marge).
- **Lignes de réponse** : beaucoup de place (`\pointilles{n}` trace n lignes espacées de 7,5 mm ; compter 3 à 4 lignes pour une phrase, 6 à 10 pour un calcul ou une justification). Le recto-verso est accepté. Pour un tableau de mesures à remplir, terminer chaque ligne par `\\[12pt]\hline`.
- **Version prof** : chaque `\prof{}` donne la réponse attendue, les valeurs typiques obtenues en classe, les erreurs fréquentes et les réglages conseillés.
- Exploitation numérique : si une régression ou un calcul d'incertitudes est demandé, renvoyer à Python (EduPython, voir le skill datapc) ou au tableur de Logger Pro, et donner le script dans la version prof si c'est utile.

## Mise en forme

- Noir et blanc strict : texte noir, fond blanc, bordures grises, aucune couleur. Distinguer par le trait.
- `siunitx` en locale FR (`\qty{100}{\micro F}`, `\qty{10}{k\ohm}`), `mhchem` pour les équations, `circuitikz` pour les montages électriques, `tikz` pour la verrerie et l'optique. Formules développées : décommenter `chemfig`, doublets non liants en barres.
- Les images (photos de montage) s'incluent avec `\includegraphics` ; si le professeur n'en fournit pas, dessiner le montage en `tikz`/`circuitikz` plutôt que laisser un cadre vide.

## Compiler

```bash
lualatex -interaction=nonstopmode --jobname=TPNN_titre_eleve "\input{TPNN_titre.tex}"
lualatex -interaction=nonstopmode --jobname=TPNN_titre_prof  "\def\isprof{}\input{TPNN_titre.tex}"
lualatex -interaction=nonstopmode --jobname=TPNN_titre_tech  "\def\istech{}\input{TPNN_titre.tex}"
```

Deux passes chacun. Dans le fichier, entourer le corps du TP de `\iftech\else … \fi` et placer `\fichetech{…}` hors de ce bloc (sous `\ifprof … \fi` et sous `\iftech … \fi`) pour que la version technicien ne contienne que la fiche technicien. Si LuaLaTeX échoue pour une raison d'environnement (`luatexbase.sty` introuvable, police « not loadable »), compiler avec `xelatex`. Chaque `.tex` livré compile seul (préambule complet dedans). Échapper tous les `%`.

## Vérifier avant de livrer

1. Refaire en Python les calculs de la version prof (valeurs attendues, incertitudes, écarts).
2. Vérifier que chaque question a des lignes dans la version élève et une réponse dans la version prof.
3. Regarder le rendu (`pdftoppm -png -r 60`) : questions coupées en bas de page, cases trop petites, appel isolé en haut de page.
4. Contrôler la cohérence matériel ↔ protocole ↔ fiche technicien (tout ce qui est utilisé est listé, et réciproquement).

Livrer le `.tex` et les trois PDF (`_eleve`, `_prof`, `_tech`). Si le professeur veut les ranger sur son ordinateur : PDF dans le dossier du chapitre, `.tex` dans le sous-dossier Codes.

## Préambule maison (à copier tel quel en tête du fichier)

```latex
% ============================================================
% Préambule maison fiche TP « lavie » (LuaLaTeX, noir et blanc)
% Une seule source -> version élève, version prof (corrigé), fiche technicien
% ============================================================
\documentclass[11pt,a4paper]{article}
\usepackage{amsmath,amssymb}
\usepackage{fontspec}
\usepackage{polyglossia}
\setmainlanguage{french}
\setmainfont{texgyrepagella}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
\setsansfont{texgyreheros}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]
\usepackage{unicode-math}
\IfFontExistsTF{texgyrepagella-math.otf}{\setmathfont{texgyrepagella-math.otf}}{\setmathfont{latinmodern-math.otf}}
\usepackage[a4paper,top=2cm,bottom=2cm,left=1.8cm,right=1.8cm]{geometry}
\usepackage[locale=FR,separate-uncertainty=true]{siunitx}
\usepackage[version=4]{mhchem}
\usepackage{enumitem,array,tabularx,booktabs,multirow}
\usepackage{graphicx}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,calc}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usepackage{circuitikz}
% \usepackage{chemfig}  % décommenter si formules développées / Lewis
\usepackage{pifont}
\usepackage{qrcode}
\usepackage[most]{tcolorbox}
\usepackage{fancyhdr}
\usepackage{lastpage}
\usepackage{xcolor}
\usepackage{hyperref}
\hypersetup{hidelinks}
\setlength{\headheight}{15pt}
\setlength{\parskip}{4pt}
\setlength{\parindent}{0pt}
\definecolor{gristrait}{gray}{0.55}

% ---------- Métadonnées (à remplir, mêmes noms que extension_cours)
\def\auteur{Prénom Nom}
\def\etablissement{Nom du lycée}
\def\niveau{Terminale spécialité}
\def\theme{Thème}
\def\chapitre{Chapitre N}
\def\code{TP N}
\def\titre{Titre du TP}
\def\duree{2 h}
\def\competences{\item Capacité exigible 1.}

% ---------- Bascule élève / prof / technicien
%   Élève      : lualatex --jobname=TPN_eleve "\input{TPN.tex}"
%   Prof       : lualatex --jobname=TPN_prof  "\def\isprof{}\input{TPN.tex}"
%   Technicien : lualatex --jobname=TPN_tech  "\def\istech{}\input{TPN.tex}"
\newif\ifprof\proffalse  \ifdefined\isprof\proftrue\fi
\newif\iftech\techfalse  \ifdefined\istech\techtrue\fi
\newcommand{\eleve}[1]{\ifprof\else#1\fi}
\newcommand{\prof}[1]{\ifprof\par\begin{tcolorbox}[enhanced,breakable,colback=white,colframe=black,
  boxrule=0.4pt,leftrule=2.5pt,sharp corners,left=7pt,top=3pt,bottom=3pt,fontupper=\itshape]#1\end{tcolorbox}\fi}

% ---------- En-tête / pied
\pagestyle{fancy}\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\small\sffamily\chapitre{} --- \theme}
\fancyhead[R]{\small\sffamily\code{} --- \titre}
\fancyfoot[L]{\scriptsize\sffamily\etablissement\\\niveau}
\fancyfoot[C]{\scriptsize\sffamily\auteur}
\fancyfoot[R]{\small\sffamily\bfseries\thepage/\pageref{LastPage}}

% ---------- Entête du TP : titre, capacités, auto-évaluation des compétences
\newcommand{\caseA}{\ding{113}}
\newcommand{\EnteteTP}{%
  \begin{tcolorbox}[enhanced,colback=white,colframe=black,boxrule=1.2pt,sharp corners,top=6pt,bottom=6pt]
    {\sffamily\Large\bfseries\titre}\hfill{\sffamily\Large\code}\\[3pt]
    {\small\sffamily Durée : \duree\hfill Nom : \makebox[4.5cm]{\dotfill}\quad Classe : \makebox[2cm]{\dotfill}}
  \end{tcolorbox}
  \begin{tcolorbox}[enhanced,colback=white,colframe=gristrait,boxrule=0.5pt,sharp corners,
    sidebyside,sidebyside align=top seam,lefthand width=0.55\linewidth,sidebyside gap=6mm,fontupper=\small,fontlower=\small]
    {\sffamily\bfseries Capacités exigibles}
    \begin{itemize}[label=\caseA,leftmargin=1.4em,itemsep=1pt,topsep=2pt]\competences\end{itemize}
    \tcblower
    {\sffamily\bfseries Évaluation des compétences}\par\smallskip
    \renewcommand{\arraystretch}{1.15}%
    \begin{tabular}{@{}l|c|c|c|c@{}}
      & A & B & C & D\\\hline
      S'approprier (APP) & & & & \\\hline
      Analyser (ANA) & & & & \\\hline
      Réaliser (RÉA) & & & & \\\hline
      Valider (VAL) & & & & \\\hline
      Communiquer (COM) & & & & \\
    \end{tabular}
  \end{tcolorbox}}

% ---------- Boîtes
\newcommand{\boiteTP}[2]{\begin{tcolorbox}[enhanced,breakable,colback=white,colframe=gristrait,boxrule=0.5pt,arc=2pt,
  fonttitle=\sffamily\bfseries\small,coltitle=black,colbacktitle=white,title={#1},
  attach boxed title to top left={xshift=6pt,yshift=-2mm},
  boxed title style={colframe=gristrait,boxrule=0.5pt,arc=1pt}]#2\end{tcolorbox}}
\newcommand{\objectif}[1]{\boiteTP{Objectif}{#1}}
\newcommand{\contexte}[1]{\boiteTP{Contexte}{#1}}
\newcommand{\materiel}[1]{\boiteTP{Matériel (par poste)}{\begin{itemize}[label=\caseA,leftmargin=1.4em,itemsep=0pt]#1\end{itemize}}}
\newcommand{\securite}[1]{\begin{tcolorbox}[enhanced,colback=white,colframe=black,boxrule=0.8pt,
  arc=0pt,left=6pt,fontupper=\small]{\sffamily\bfseries\ding{55}~Sécurité --- }#1\end{tcolorbox}}
\newtcolorbox{doc}[1][]{enhanced,breakable,colback=white,colframe=gristrait,boxrule=0.5pt,arc=2pt,
  fonttitle=\sffamily\bfseries\small,coltitle=black,colbacktitle=white,title={Document #1},
  attach boxed title to top left={xshift=6pt,yshift=-2mm},
  boxed title style={colframe=gristrait,boxrule=0.5pt,arc=1pt}}
\newcommand{\source}[1]{\par\smallskip\hfill{\scriptsize\itshape Source : #1}}
\newenvironment{protocole}{\begin{tcolorbox}[enhanced,breakable,colback=white,colframe=black,boxrule=0.5pt,
  leftrule=2.5pt,arc=0pt,fontupper=\small,before upper={\textsf{\textbf{Protocole}}\par}]
  \begin{enumerate}[label=\arabic*.,leftmargin=1.6em,itemsep=1pt]}{\end{enumerate}\end{tcolorbox}}
% Appel professeur (comme aux ECE)
\newcounter{appel}
\newcommand{\appel}[1]{\stepcounter{appel}\begin{tcolorbox}[enhanced,colback=white,colframe=black,
  boxrule=1pt,arc=3pt,left=40pt,overlay={\node[font=\sffamily\bfseries\small,align=center] at
  ([xshift=20pt]frame.west){APPEL\\n°\theappel};\draw[black,line width=0.6pt]([xshift=38pt]frame.north west)--([xshift=38pt]frame.south west);}]
  #1\end{tcolorbox}}

% ---------- Questions : \question{REA}{2} -> « Q3 [RÉA] (2 pts) »
\newcounter{qtp}
\newcommand{\question}[2]{\stepcounter{qtp}\par\medskip\noindent
  {\sffamily\bfseries Q\theqtp}\enspace{\scriptsize\sffamily[#1]}\enspace{\scriptsize\sffamily(#2~pt)}\enspace}
% Lignes de réponse : \pointilles{n} = n lignes espacées de 7,5 mm (version élève seulement)
\newcommand{\pointilles}[1]{\ifprof\else\par\vspace{2pt}\foreach \i in {1,...,#1}{\noindent
  \rule{0pt}{7.5mm}\makebox[\linewidth]{\color{gristrait}\dotfill}\par}\fi}
% ---------- Fin d'activité
\newcommand{\rangement}{\begin{center}\fbox{\sffamily\bfseries Défaire le montage et ranger la paillasse}\end{center}}
\newenvironment{bilan}{\par\medskip{\sffamily\bfseries Après ce TP, je sais :}\par
  \renewcommand{\arraystretch}{1.35}\begin{tabular}{@{}p{0.6\linewidth} c@{}}\toprule
  \textbf{Critère de réussite} & \textbf{Autoévaluation}\\\midrule}
 {\bottomrule\end{tabular}}
\newcommand{\critere}[1]{#1 & \ding{109}\,A\quad\ding{109}\,B\quad\ding{109}\,C\quad\ding{109}\,D\\}

% ---------- Fiche technicien (page à part) : \fichetech{postes}{liste}{préparation}
\newcommand{\fichetech}[3]{\clearpage
  \begin{tcolorbox}[enhanced,colback=white,colframe=black,boxrule=1.2pt,sharp corners]
  {\sffamily\Large\bfseries Fiche technicien --- \code{} : \titre}\\[2pt]
  {\small\sffamily\niveau{} --- \chapitre{} --- Nombre de postes : #1}\end{tcolorbox}
  \boiteTP{Matériel par poste}{\begin{itemize}[label=\caseA,leftmargin=1.4em,itemsep=0pt]#2\end{itemize}}
  \boiteTP{Préparations, produits et sécurité}{#3}}
```
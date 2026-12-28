---
name: "dspc"
description: "Créer un DS de physique-chimie avec corrigé détaillé et barème en LuaLaTeX (PDF noir et blanc, commandes maison \\titreSujet, \\Qbac, Rep), y compris sujet B et version aménagée, de la Seconde au BTS."
---

# DSPC

Produire un DS prêt à imprimer à partir des chapitres indiqués : **sujet + corrigé détaillé avec barème**, depuis **une seule source LuaLaTeX**, plus en option un sujet B et une version aménagée.

## Ce que le professeur précise (et les valeurs par défaut)

- Chapitres ou TP couverts, durée, niveau. Optionnel : difficulté, nombre d'exercices, thème de contexte, type (DS classique, sujet type bac, DS au choix).
- Par défaut : 20 points, 3 à 4 exercices indépendants pour 2 h (2 exercices pour 1 h), calculatrice en mode examen, vouvoiement.
- S'il manque les chapitres ou la durée, poser une seule question ; sinon choisir et le signaler en une ligne.

## Règles de fond (non négociables)

1. **Uniquement ce qui a été vu.** Lire les cours et TP fournis par le professeur (par exemple dans un projet Claude) pour les chapitres demandés, et n'utiliser que les notions, notations et méthodes qui y figurent. Reprendre le vocabulaire du cours (ex. « temps caractéristique τ », « écart normalisé z »).
2. **S'appuyer sur les DS existants** (anciens DS fournis par le professeur, en .tex ou en PDF) pour le ton, la longueur des énoncés et le découpage des questions.
3. **Contexte réel et sourcé.** Chaque exercice part d'une situation concrète (produit ménager, satellite, sport, médicament, vin…). Les données réelles sont vérifiées par une recherche web quand c'est possible ; une donnée simplifiée ou simulée est écrite comme telle (« valeurs simulées », « d'après… »). Jamais de référence inventée. Les documents portent `\source{...}`.
4. **Progressivité dans chaque exercice** : questions de restitution, puis application, puis au moins une question ouverte ou de validation (écart relatif, écart normalisé, regard critique). Indiquer la compétence visée dans le corrigé si utile (APP, ANA-RAI, RÉA, VAL, COM).
5. **Barème juste.** Points par question en multiples de 0,5. La somme de chaque exercice est égale au nombre annoncé dans `\titreExo`, et la somme des exercices est égale à `\totalDS`. **Vérifier par un script** avant de livrer (voir Vérifier).
6. **Corrigé complet** : chaque calcul posé littéralement, puis application numérique, puis résultat encadré avec `\Res{}` et le bon nombre de chiffres significatifs. Ajouter `\critere{...}` quand le barème d'une question se découpe (ex. « 0,5 relation ; 0,5 AN ; 0,5 unité et CS »).
7. **Calculs** : en Terminale et au-delà, rédiger les équations horaires et conditions initiales en systèmes à accolades, sans surcharger une même ligne.
8. **Courbes et données numériques cohérentes** : générer les points d'une courbe à partir du modèle et des valeurs du corrigé (par un petit script Python si besoin), pour que la lecture graphique donne bien la valeur attendue.

## Mise en forme

- Noir et blanc strict : texte noir, fond blanc, bordures grises. Les courbes `pgfplots` sont en noir (`bleuDS` vaut noir dans le préambule, les anciens DS compilent donc tels quels).
- `siunitx` en locale FR : `\qty{2,5}{mol.L^{-1}}`, `\num{6,02e23}` (l'ancienne syntaxe `\SI` marche aussi). Équations chimiques avec `mhchem` : `\ce{CH3COOH + H2O <=> CH3COO- + H3O+}`.
- Schémas électriques avec `circuitikz`. Formules développées : décommenter `chemfig` ; doublets non liants en barres (notation française).
- Par défaut les élèves répondent sur copie : pas de lignes. Pour un **sujet-copie** (répondre sur le sujet, utile en Seconde ou pour une interro), mettre `\copietrue` avant `\begin{document}` et placer `\zone[n]` après chaque question (2n lignes pointillées espacées de 7,5 mm, être généreux, le recto-verso est accepté).
- **Version aménagée** (PAP, dys, tiers temps) : compiler avec `\def\isamenage{}` (police sans empattement 13 pt, interligne large). Réduire le nombre de questions ou le signaler pour le tiers temps, découper les questions longues, mettre les données importantes en gras ; garder les mêmes notions.
- **Sujet B** (rattrapage, absents, anti-triche) : mêmes questions dans le même ordre, autre contexte ou autres valeurs numériques. Le corrigé B est complet lui aussi.

## Structure du fichier

```
préambule (copié tel quel, ci-dessous)
\begin{document}
\ifcorrige\else
  \titreSujet{titre}{Chapitres … --- notions}{durée}
  \titreExo{titre de l'exercice}{6 points}
  texte, \begin{donnees}\item …\end{donnees}, courbe ou tableau
  \Qbac{énoncé de la question}{1,5}   (\zone[n] si sujet-copie)
  …
\fi
\ifcorrige
  \setcounter{exonum}{0}
  \titreCorrige{titre}{Terminale spécialité}
  \titreExo{même titre}{6 points}
  \Qbac{rappel court de la question}{1,5}
  \begin{Rep} … \Res{…} \critere{…} \end{Rep}
  …
\fi
\end{document}
```

Mettre `\clearpage` entre deux exercices quand un exercice commencerait en bas de page.

## Compiler

Un seul `.tex`, deux PDF (trois avec la version aménagée) :

```bash
lualatex -interaction=nonstopmode --jobname=DS_titre_sujet   "\input{DS_titre.tex}"
lualatex -interaction=nonstopmode --jobname=DS_titre_corrige "\def\iscorrige{}\input{DS_titre.tex}"
lualatex -interaction=nonstopmode --jobname=DS_titre_amenage "\def\isamenage{}\input{DS_titre.tex}"
```

Deux passes chacun (pour `lastpage`). Si LuaLaTeX échoue pour une raison d'environnement (`luatexbase.sty` introuvable, police « not loadable »), compiler avec `xelatex` : le préambule marche avec les deux. Chaque `.tex` livré doit compiler seul (préambule complet dedans, jamais de fragment pour `\input`).

Pièges : échapper tous les `%` (`\%`) ; une virgule décimale dans `\Qbac{…}{1,5}` est acceptée ; ne jamais appeler `\setmainfont` après `\begin{document}`.

## Vérifier avant de livrer

1. **Barème** : enregistrer ce script sous `bareme.py` et le lancer (`python3 bareme.py DS_titre.tex`). Il additionne les points des `\Qbac` du sujet entre deux `\titreExo`, les compare au nombre annoncé et donne le total, qui doit égaler `\totalDS`. Corriger tout écart signalé.
   ```python
   import re,sys
   s=open(sys.argv[1],encoding='utf-8').read()
   s=s[s.find('\\begin{document}'):]
   if '\\titreCorrige{' in s: s=s[:s.find('\\titreCorrige{')]
   def grp(s,i):                      # lit le groupe {…} qui commence à s[i]
       while s[i]!='{': i+=1
       d=0
       for j in range(i,len(s)):
           d+=(s[j]=='{')-(s[j]=='}')
           if d==0: return s[i+1:j],j+1
   num=lambda x:float(re.sub(r'[^\d,.]','',x).replace(',','.') or 0)
   tot,cur,ann,titre=0,None,0,''
   def bilan():
       if cur is not None: print(f"{titre[:45]:45} questions = {cur:g} / annoncé {ann:g}", '' if abs(cur-ann)<1e-9 else '  <-- ÉCART')
   for m in re.finditer(r'\\(titreExo|Qbac)\b',s):
       a,i=grp(s,m.end());b,_=grp(s,i)
       if m.group(1)=='titreExo': bilan();titre,ann,cur=a,num(b),0
       else: cur+=num(b);tot+=num(b)
   bilan();print('TOTAL =',f'{tot:g}')
   ```
2. **Calculs** : refaire chaque application numérique du corrigé en Python et vérifier les chiffres significatifs.
3. **Rendu** : `pdftoppm -png -r 60` sur quelques pages et regarder : questions coupées en bas de page, courbe illisible, boîtes qui débordent.
4. **Durée** : compter environ 1 point pour 5 à 6 minutes en Terminale ; alléger si le sujet est trop long.

Livrer le `.tex`, le PDF sujet et le PDF corrigé (et l'aménagé si demandé), nommés `DS_<thème>_sujet.pdf`, `DS_<thème>_corrige.pdf`.

## Préambule maison (à copier tel quel en tête du fichier)

```latex
% ============================================================
% Préambule maison DS « lavie » (LuaLaTeX, noir et blanc)
% Commandes maison des DS : \titreSujet, \titreExo,
% \Qbac, donnees, Rep, \Res, \titreCorrige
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
\usepackage[a4paper,top=2.2cm,bottom=2cm,left=2.2cm,right=2.2cm]{geometry}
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
\usepackage[most]{tcolorbox}
\usepackage{fancyhdr}
\usepackage{lastpage}
\usepackage{setspace}
\usepackage{xcolor}
\usepackage{hyperref}
\hypersetup{hidelinks}
\setlength{\headheight}{15pt}
\setlength{\parskip}{4pt}
\setlength{\parindent}{0pt}

% ---------- Charte noir et blanc
\definecolor{gristrait}{gray}{0.55}
\colorlet{bleuDS}{black}   % compatibilité avec les anciens DS : courbes en noir
\pgfplotsset{every axis/.append style={grid style={line width=0.2pt,draw=gray!35},
  major grid style={line width=0.4pt,draw=gray!60},tick label style={font=\small},label style={font=\small}}}

% ---------- Réglages du DS (à remplir)
\newcommand{\niveauDS}{Terminale spécialité}
\newcommand{\etablissement}{Nom du lycée}
\newcommand{\totalDS}{20}
\newcommand{\calculatrice}{Calculatrice autorisée (mode examen)}

% ---------- Bascule sujet / corrigé (deux PDF depuis un seul fichier)
%   Sujet   : lualatex --jobname=DS_sujet   "\input{DS.tex}"
%   Corrigé : lualatex --jobname=DS_corrige "\def\iscorrige{}\input{DS.tex}"
%   Aménagé : lualatex --jobname=DS_amenage "\def\isamenage{}\input{DS.tex}"
\newif\ifcorrige\corrigefalse
\ifdefined\iscorrige\corrigetrue\fi
\newif\ifamenage\amenagefalse
\ifdefined\isamenage\amenagetrue\fi
\newif\ifcopie\copiefalse      % \copietrue : sujet-copie avec lignes de réponse

% ---------- En-tête / pied
\pagestyle{fancy}\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\small\sffamily\niveauDS{} --- Physique-chimie}
\fancyhead[R]{\small\sffamily\etablissement}
\fancyfoot[C]{\small\sffamily Page \thepage/\pageref{LastPage}}

% ---------- Compteurs
\newcounter{exonum}
\newcounter{qnum}[exonum]

% ---------- Titre du sujet : #1 titre, #2 chapitres, #3 durée
\newcommand{\titreSujet}[3]{%
  \begin{tcolorbox}[enhanced,colback=white,colframe=black,boxrule=1.2pt,sharp corners,
    halign=center,top=8pt,bottom=8pt]
    {\sffamily\LARGE\bfseries DS --- #1}\\[4pt]
    {\sffamily\large #2}
  \end{tcolorbox}
  \begin{tcolorbox}[enhanced,colback=white,colframe=gristrait,boxrule=0.5pt,sharp corners,
    halign=center,top=3pt,bottom=3pt]
    \sffamily\textbf{Durée : #3}\quad$\bullet$\quad\textbf{\calculatrice}\quad$\bullet$\quad\textbf{\totalDS{} points}
  \end{tcolorbox}
  \ifcopie{\sffamily Nom : \makebox[5.5cm]{\dotfill}\quad Prénom : \makebox[4cm]{\dotfill}\quad Classe : \makebox[2cm]{\dotfill}}\par\fi
  {\small\itshape La rédaction, la justification des calculs, les unités et le nombre de chiffres
  significatifs sont pris en compte dans la notation. Les exercices sont indépendants.\par}
  \vspace{4pt}}

% ---------- Titre d'exercice : #1 titre, #2 points
\newcommand{\titreExo}[2]{%
  \stepcounter{exonum}\setcounter{qnum}{0}\vspace{8pt}\par\noindent
  \begin{tcolorbox}[enhanced,colback=white,colframe=black,boxrule=0pt,toprule=1.2pt,bottomrule=0.5pt,
    sharp corners,left=2pt,right=2pt,top=3pt,bottom=3pt,breakable=false]
    \sffamily\bfseries\large Exercice \theexonum{} --- #1\hfill\normalsize\mdseries #2
  \end{tcolorbox}\vspace{2pt}}

% ---------- Question : #1 texte, #2 points (« 0,5 », « 1 », « 1,5 »…)
\newcommand{\Qbac}[2]{%
  \stepcounter{qnum}\par\vspace{5pt}\noindent
  \begin{minipage}[t]{\dimexpr\linewidth-1.9cm}
  \hangindent=2.1em\hangafter=1
  \makebox[2.1em][l]{\sffamily\bfseries Q\theqnum.}#1
  \end{minipage}\hfill\makebox[1.7cm][r]{\sffamily\small(#2~pt)}\par\vspace{2pt}}

% ---------- Zone de réponse (sujet-copie) : \zone[n] trace 2n lignes espacées de 7,5 mm
\newcommand{\zone}[1][3]{\ifcopie\ifcorrige\else\par\vspace{2pt}%
  \pgfmathtruncatemacro{\nblignes}{2*#1}%
  \foreach \i in {1,...,\nblignes}{\noindent\rule{0pt}{7.5mm}\makebox[\linewidth]{\color{gristrait}\dotfill}\par}\fi\fi}

% ---------- Données
\newenvironment{donnees}{%
  \begin{tcolorbox}[enhanced,colback=white,colframe=gristrait,boxrule=0.5pt,arc=2pt,
    fonttitle=\sffamily\bfseries\small,coltitle=black,colbacktitle=white,title={Données},
    attach boxed title to top left={xshift=6pt,yshift=-2mm},
    boxed title style={colframe=gristrait,boxrule=0.5pt,arc=1pt},left=6pt,right=6pt,top=4pt,bottom=3pt]
  \begin{itemize}[leftmargin=1.3em,itemsep=2pt,topsep=0pt,parsep=0pt]}
 {\end{itemize}\end{tcolorbox}}

% ---------- Document (avec source obligatoire)
\newtcolorbox{doc}[1][]{enhanced,colback=white,colframe=gristrait,boxrule=0.5pt,arc=2pt,
  fonttitle=\sffamily\bfseries\small,coltitle=black,colbacktitle=white,title={Document #1},
  attach boxed title to top left={xshift=6pt,yshift=-2mm},
  boxed title style={colframe=gristrait,boxrule=0.5pt,arc=1pt}}
\newcommand{\source}[1]{\par\smallskip\hfill{\scriptsize\itshape Source : #1}}

% ---------- Corrigé : réponse et résultat encadré
\newenvironment{Rep}{\begin{tcolorbox}[enhanced,breakable,colback=white,colframe=black,
  boxrule=0.4pt,leftrule=2.5pt,sharp corners,left=8pt,right=8pt,top=5pt,bottom=5pt]}
 {\end{tcolorbox}\vspace{2pt}}
\newcommand{\Res}[1]{\begin{center}$\displaystyle\boxed{#1}$\end{center}}
% Critère de notation dans le corrigé (en marge du barème)
\newcommand{\critere}[1]{\par{\small\sffamily\itshape Barème : #1}\par}

% ---------- Titre du corrigé : #1 titre, #2 niveau
\newcommand{\titreCorrige}[2]{%
  \begin{tcolorbox}[enhanced,colback=white,colframe=black,boxrule=1.2pt,sharp corners,
    halign=center,top=8pt,bottom=8pt,
    borderline={0.4pt}{2pt}{black}]
    {\sffamily\LARGE\bfseries CORRIGÉ}\\[4pt]
    {\sffamily\large DS --- #1}\\[2pt]{\sffamily\normalsize #2 --- \etablissement}
  \end{tcolorbox}\vspace{4pt}}

% ---------- Version aménagée (DYS / PAP / tiers temps)
\newcommand{\modeamenage}{\renewcommand{\familydefault}{\sfdefault}\normalfont
  \fontsize{13pt}{20pt}\selectfont\setstretch{1.35}\setlength{\parskip}{8pt}\raggedright}
\ifamenage\AtBeginDocument{\modeamenage}\fi
```
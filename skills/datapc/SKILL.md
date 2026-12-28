---
name: dataPC
description: >
  Analyser, tracer et modéliser des données expérimentales de physique-chimie en
  Python (EduPython), surtout les exports Logger Pro (Vernier). Se déclenche pour :
  import CSV/tabulé en locale française (décimales à la virgule, unités), régression
  linéaire ou ajustement de courbe, incertitudes (type A, type B, incertitude élargie
  U = k·u, propagation), tracés soignés avec barres d'erreur, écriture correcte d'un
  résultat mesuré, comparaison à une valeur de référence (écart normalisé) — ex :
  "exploite mes données Logger Pro", "régression linéaire", "incertitude sur la
  pente", "vérifie la loi". Ne pas utiliser pour créer une animation (voir animPC).
---

# dataPC — Analyse de données expérimentales (Logger Pro)

Skill pour exploiter des mesures de TP, principalement issues de **Logger Pro**
(Vernier), en Python, dans l'environnement **EduPython**.

## Contrainte d'environnement — IMPÉRATIVE

- **EduPython uniquement.** Base : **numpy + matplotlib** (toujours présents).
- **scipy est OPTIONNEL** : `scipy.optimize.curve_fit` n'est pas garanti dans toutes
  les installations EduPython. Donc :
  - régression **linéaire** → `numpy.polyfit(x, y, 1, cov=True)` (jamais scipy) ;
  - ajustement **non linéaire** → tenter `scipy.optimize.curve_fit` dans un
    `try/except ImportError`, et prévoir une solution de repli (linéarisation +
    `polyfit`, ou moindres carrés manuels avec numpy) si scipy est absent.
- Aucun web/JS. Script autonome, libellés en français.

## Quand se déclencher

Dès qu'il faut **traiter des mesures** : import Logger Pro / CSV, régression, ajustement,
tracé avec barres d'erreur, calcul et écriture d'incertitudes, vérification d'une loi,
comparaison à une valeur tabulée.

## Procédure

1. **Import** — lire `references/loggerpro.md` : exports tabulés/`;`/`,`, en-têtes avec
   unités entre parenthèses, et surtout **décimales à la virgule** (locale FR). Toujours
   prévoir `decimal=','` et détecter le séparateur ; gérer cellules/colonnes vides.
2. **Modélisation** — `numpy.polyfit(..., cov=True)` pour le linéaire (incertitudes =
   racines de la diagonale de la covariance). Non linéaire : scipy si dispo, sinon repli.
3. **Incertitudes** — lire `references/incertitudes.md` : type A, type B, composition,
   incertitude élargie U = k·u (k = 2), propagation, écriture du résultat (arrondi
   cohérent, 1–2 chiffres significatifs sur l'incertitude), incertitude relative,
   écart normalisé pour comparer à une référence.
4. **Tracé** — partir de `assets/squelette_analyse.py` : points + barres d'erreur +
   courbe de modèle + équation et R² (ou paramètres ± incertitude). Style **clair et
   imprimable** par défaut (fond blanc, spines discrètes, grille légère, une couleur
   d'accent) pour les comptes rendus.
5. **Conclusion** — écriture correcte du résultat ; si une valeur de référence existe,
   écart normalisé E_N et conclusion (compatible si E_N ≤ 2, sinon écart significatif).

## Bonnes pratiques

- Jamais plus de chiffres significatifs que l'incertitude ne l'autorise.
- Axes toujours étiquetés grandeur + unité.
- Distinguer nettement mesures (points + barres) et modèle (courbe).
- Rappeler les hypothèses (linéarité, domaine de validité) en conclusion.

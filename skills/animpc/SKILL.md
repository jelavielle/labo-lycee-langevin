---
name: animPC
description: >
  Créer, modifier ou corriger des animations et simulations interactives de
  physique-chimie en Python (matplotlib, style maison "lavie", EduPython, niveau
  lycée/prépa). Se déclenche dès qu'on veut animer ou visualiser un phénomène de
  physique ou de chimie, ou écrire un script matplotlib avec sliders/boutons — même
  sans dire "animation" (ex : "anime l'effet Doppler", "simu des lois de Kepler",
  "montre la diffraction", "ajoute un curseur"). Applique l'en-tête normalisé, la
  palette, la structure en sections, FuncAnimation + widgets, le panneau d'infos, un
  rendu soigné (dégradés, halo, panneaux arrondis, widgets stylés) et la section
  pédagogique "PISTES D'EXPLORATION".
---

# animPC — Animations de physique-chimie (charte maison + finition moderne)

Ce skill produit des animations Python cohérentes avec la bibliothèque existante de
l'utilisateur (professeur de physique-chimie) ET plus soignées visuellement, pour se
rapprocher du rendu « appli moderne » (type phyzik.store) **dans les limites de
matplotlib**.

## Contrainte d'environnement — IMPÉRATIVE

- **EduPython uniquement.** Cible : la distribution EduPython utilisée en classe
  (Python 3, matplotlib, numpy ; scipy parfois présent). Le code doit tourner tel
  quel dans EduPython.
- **Python + matplotlib + numpy seulement.** JAMAIS de web/JS/HTML, ni manim, pygame,
  plotly, PyQt, dash… Ne rien importer qui ne soit pas dans EduPython.
- N'utiliser que `matplotlib.pyplot`, `matplotlib.animation.FuncAnimation`,
  `matplotlib.widgets` (Slider, Button, RadioButtons), `matplotlib.patches`,
  `matplotlib.gridspec`, et numpy. Ces briques suffisent à tout le rendu soigné.
- Script **autonome et exécutable** (`python fichier.py` ouvre la fenêtre), se
  terminant par `plt.show()`. Commentaires et libellés **en français**.

> Note à assumer avec l'utilisateur si besoin : matplotlib ne donnera pas exactement
> le « feel » d'une appli web (60 fps garantis, UI web, PWA sur téléphone). Mais avec
> les techniques de `references/style_moderne.md` on s'en rapproche nettement sans
> quitter EduPython. Ne jamais proposer de basculer en HTML si l'utilisateur a dit
> ne disposer que d'EduPython.

## Quand se déclencher

Dès qu'il s'agit de **visualiser un phénomène de physique ou de chimie en Python** :
nouvelle animation, modification/débogage d'une existante, ajout d'un curseur, d'un
graphique secondaire, d'un panneau d'infos, etc. Physique (ondes, méca, optique,
électricité, thermo, astro) comme chimie (cinétique, dosages, pH, conductimétrie…).

## Procédure

1. **Lire `references/charte_graphique.md`** — en-tête « lavie », palette, structure
   des sections, format des « PISTES D'EXPLORATION ». C'est la base identitaire.
2. **Lire `references/style_moderne.md`** — techniques concrètes pour le rendu soigné
   (bloc `rcParams`, dégradés de fond, courbes avec halo, panneaux arrondis
   `FancyBboxPatch`, widgets stylés, animation fluide). À appliquer systématiquement.
3. **Partir de `assets/squelette_animation.py`** — modèle complet et testé qui
   applique déjà charte + finition. Le copier puis l'adapter au phénomène demandé.
4. **Adapter le contenu physique/chimique** (équations, paramètres, éléments
   graphiques) en gardant la mise en forme, la palette et la fluidité.
5. **Toujours terminer par « PISTES D'EXPLORATION »** : questions guidées + au moins
   une vérification à la main avec le calcul attendu.
6. Renseigner l'en-tête : titre, description/équations, `Niveau :`,
   `Environnement : EduPython / Python 3 + matplotlib`, liste `FONCTIONNALITÉS`.

## Règles de style (résumé — détail dans les deux références)

- Structure imposée en sections balisées : PARAMÈTRES → FIGURE → SETUP AXES →
  ÉTAT (dict `etat`) → CRÉATION DES ÉLÉMENTS → CALLBACKS → UPDATE → LANCEMENT →
  PISTES D'EXPLORATION.
- Palette maison (sombre) par défaut ; variante « violet clair » disponible dans
  `style_moderne.md` pour un rendu proche de phyzik.store.
- Finition : bloc `rcParams` en tête, halo sur les courbes clés, panneaux d'infos
  arrondis, sliders/boutons stylés, `interval` bas (~25 ms) et mise à jour par
  `set_data`/`set_*` (pas de `cla()` à chaque frame) pour la fluidité.
- `FuncAnimation(fig, update, interval=25, blit=False, cache_frame_data=False)`.

Objectif : une animation **reconnaissable comme "maison"** mais visiblement plus
soignée que le matplotlib brut.

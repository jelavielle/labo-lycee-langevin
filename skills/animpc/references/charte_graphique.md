# Charte graphique — animations de physique-chimie

Référence exacte du style « maison ». À appliquer intégralement.

## 1. En-tête normalisé

Tout fichier commence par :

```python
# Créé par lavie, le JJ/MM/AAAA en Python 3.7
# ============================================================
# TITRE DE L'ANIMATION EN MAJUSCULES
# (description courte du phénomène, équations clés)
#   éq. 1 ...
#   éq. 2 ...
# Niveau : Terminale, STL, CPGE, Licence   (selon le cas)
# Environnement : EduPython / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - ...
#   - Slider ... (plage)
#   - Bouton Rejouer
#   - Graphique secondaire ...
# ============================================================
```

## 2. Palette de couleurs (fixe)

Fonds :
- Figure : `#0a0a1a` (ou `#0a0a18`)
- Zone d'animation principale : `#080818`
- Panneaux (info, graphes) : `#0d0d2b`

Tracés / objets (utiliser dans cet ordre pour distinguer les séries) :
- Bleu    `#3498db`
- Vert    `#2ecc71`  (souvent l'élément « mis en avant » / accent de titre)
- Jaune   `#f1c40f`
- Rouge   `#e74c3c`
- Orange  `#f39c12` ou `#e67e22`
- Violet  `#9b59b6`
- Cyan    `#00bfff`

Neutres :
- Texte secondaire / ticks / labels : `#aaa`
- Grilles : `color='#333', alpha=0.2`
- Spines (contours d'axes) : `#333`
- Blanc `#ffffff` / `white` : contours de marqueurs, texte d'emphase

## 3. Mise en forme des axes

```python
fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a1a')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')

ax.set_facecolor('#080818')
ax.set_aspect('equal')        # pour les scènes spatiales
ax.axis('off')                # zone d'animation : souvent sans axes

# Panneaux / graphes :
ax_g.set_facecolor('#0d0d2b')
ax_g.tick_params(colors='#aaa', labelsize=7)
ax_g.grid(True, alpha=0.2, color='#333')
for sp in ax_g.spines.values():
    sp.set_edgecolor('#333')
ax_g.set_xlabel("...", fontsize=8, color='#aaa')
ax_g.set_ylabel("...", fontsize=8, color='#aaa')
ax_g.set_title("...", fontsize=9, color='#2ecc71', fontweight='bold')

# Légendes lisibles sur fond sombre :
ax_g.legend(fontsize=7, facecolor='#1a1a2e', labelcolor='white',
            edgecolor='#333', loc='upper right')
```

Marqueurs :
```python
ax.plot([], [], 'o', color='#f1c40f', ms=13,
        markeredgecolor='white', markeredgewidth=1.5, zorder=10)
```

Disposition : soit `fig.add_axes([x, y, w, h])` (placement libre), soit
`gridspec.GridSpec(...)`. Les deux sont utilisés selon la complexité. Réserver le
bas de la figure aux sliders/boutons.

## 4. Structure du fichier (ordre imposé)

Bandeaux de section :
```python
# ============================================================
# NOM DE LA SECTION
# ============================================================
```

Ordre :
1. **PARAMÈTRES** — constantes physiques, valeurs initiales, bornes, dictionnaires
   de configuration (`ORDRES`, `COULEURS_...`, etc.).
2. **FIGURE** — création `fig`, axes, sliders, boutons.
3. **SETUP AXES** — fonction `setup_axes()` qui (re)configure fonds, titres, grilles,
   courbes de référence.
4. **ÉTAT** — un dictionnaire `etat = {...}` regroupant tout l'état mutable
   (temps, historiques, positions, drapeaux `running`, etc.).
5. **CRÉATION DES ÉLÉMENTS** — `creer_elements()` renvoyant un dict d'artistes
   matplotlib (`el['source']`, `el['cercles']`, panneaux de texte…).
6. **CALLBACKS / LOGIQUE** — fonctions physiques + callbacks sliders/boutons
   (`on_slider`, `rejouer`, etc.).
7. **UPDATE** — fonction `update(frame)` appelée par l'animation ; met à jour les
   artistes à partir de `etat` et des valeurs de sliders.
8. **LANCEMENT** :
   ```python
   ani = animation.FuncAnimation(
       fig, update, interval=40, blit=False, cache_frame_data=False)
   plt.show()
   ```
9. **PISTES D'EXPLORATION** — voir §5.

## 5. Section « PISTES D'EXPLORATION » (obligatoire)

En commentaire, en fin de fichier. Des questions guidées + au moins un calcul à
faire à la main avec le résultat attendu, pour l'exploitation en classe :

```python
# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Que se passe-t-il si ... ?
# 2. Augmentez ... : comment évolue ... ?
# 3. Vérification à la main : pour X = ..., calculez Y.
#    Y = ...  ≈ (valeur attendue)
# 4. Comparez ... : la relation ... est-elle vérifiée ?
```

## 6. Interactivité (widgets)

- `Slider` pour les paramètres continus (vitesse, fréquence, [A]₀, k…).
- `Button` « Rejouer » qui réinitialise `etat` et relance.
- `RadioButtons` pour choisir un mode/ordre/cas.
- Callbacks reliés via `.on_changed(...)` / `.on_clicked(...)`, qui appellent
  `setup_axes()` et réinitialisent les historiques si besoin.

## 7. Panneau d'infos temps réel

Un axe dédié (`ax.axis('off')`) contenant des `ax.text(...)` mis à jour dans
`update` : valeurs courantes, écarts, formules numériques. Titre du panneau en
`#aaa`, valeurs en blanc ou en couleur d'accent.

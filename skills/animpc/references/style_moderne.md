# Rendu moderne en matplotlib (EduPython)

But : rapprocher les animations d'un rendu « appli moderne » (type phyzik.store) sans
sortir de matplotlib/EduPython. Toutes les techniques ci-dessous n'utilisent que
matplotlib + numpy.

## 1. Bloc rcParams (à mettre juste après les imports)

```python
import matplotlib as mpl
mpl.rcParams.update({
    'figure.dpi'        : 110,          # netteté à l'écran
    'savefig.dpi'       : 200,
    'font.family'       : 'DejaVu Sans',# toujours présent dans matplotlib
    'font.size'         : 10,
    'axes.titlesize'    : 11,
    'axes.titleweight'  : 'bold',
    'axes.linewidth'    : 1.0,
    'lines.antialiased' : True,
    'lines.solid_capstyle': 'round',    # extrémités arrondies -> plus doux
    'patch.antialiased' : True,
    'text.color'        : 'white',
    'axes.labelcolor'   : '#b9b6d6',
    'xtick.color'       : '#8f8cae',
    'ytick.color'       : '#8f8cae',
})
```

## 2. Palettes

### Palette « Nuit » (défaut maison, raffinée)
- Fond figure `#0a0a1a`, zone `#080818`, panneaux `#141430`
- Bordures discrètes `#2a2a55`, texte secondaire `#8f8cae`
- Accents : violet `#7c4dff`, cyan `#22d3ee`, vert `#2ecc71`, rose `#e5288f`,
  jaune `#f1c40f`, rouge `#e74c3c`

### Palette « Violet clair » (proche phyzik.store)
- Fond figure `#f4f2fb`, panneaux `#ffffff`, bordures `#e6e3f4`
- Texte `#1a1830`, secondaire `#726f88`
- Accent principal violet `#7000e0` (couleur de marque phyzik), accent secondaire
  `#e5288f`
- Pour ce thème, remettre `text.color`/`labelcolor`/ticks en tons sombres.

## 3. Dégradé de fond (au lieu d'un aplat)

```python
import numpy as np
grad = np.linspace(0, 1, 256).reshape(-1, 1)          # dégradé vertical
ax.imshow(grad, extent=[XMIN, XMAX, YMIN, YMAX], aspect='auto',
          cmap=mpl.colors.LinearSegmentedColormap.from_list(
              'fond', ['#0b0b1e', '#161634']),
          zorder=0, alpha=0.9)
```

## 4. Courbe avec halo (glow)

Tracer la même courbe plusieurs fois, épaisse et transparente dessous, fine et nette
dessus. Mettre à jour toutes les couches dans `update`.

```python
glow = []
for lw, a in [(9, 0.05), (6, 0.09), (3.5, 0.14)]:
    ln, = ax.plot([], [], '-', color='#7c4dff', lw=lw, alpha=a, zorder=4)
    glow.append(ln)
ligne, = ax.plot([], [], '-', color='#b39dff', lw=2.0, zorder=6)   # trait net

# dans update :
for ln in glow: ln.set_data(x, y)
ligne.set_data(x, y)
```

## 5. Panneaux arrondis translucides (FancyBboxPatch)

```python
from matplotlib.patches import FancyBboxPatch
panneau = FancyBboxPatch(
    (0.03, 0.03), 0.94, 0.94,
    boxstyle="round,pad=0.0,rounding_size=0.04",
    transform=ax_info.transAxes,
    facecolor='#141430', edgecolor='#2a2a55', lw=1.2, alpha=0.92, zorder=0)
ax_info.add_patch(panneau)
ax_info.axis('off')
```

Petite ombre portée : ajouter un second FancyBboxPatch identique, légèrement décalé
(ex. (0.045, 0.015)), `facecolor='#000000', alpha=0.25, edgecolor='none'`, zorder plus
bas.

## 6. Widgets stylés (Slider, Button)

```python
from matplotlib.widgets import Slider, Button
ax_sl.set_facecolor('#20204a')                     # rail du slider
sl = Slider(ax_sl, "f (Hz)", 0.1, 2.0, valinit=0.5,
            color='#7c4dff', initcolor='none')
sl.label.set_color('white'); sl.label.set_fontsize(10)
sl.valtext.set_color('#b9b6d6')
for sp in ax_sl.spines.values(): sp.set_visible(False)

btn = Button(ax_btn, "Rejouer", color='#20204a', hovercolor='#7c4dff')
btn.label.set_color('white')
for sp in ax_btn.spines.values(): sp.set_visible(False)
```

## 7. Fluidité de l'animation

- `FuncAnimation(fig, update, interval=25, blit=False, cache_frame_data=False)`
  (≈ 40 fps ; descendre `interval` à 20 si la machine suit).
- **Ne pas** appeler `ax.cla()` / `setup_axes()` à chaque frame : créer les artistes
  une fois, puis les mettre à jour avec `set_data`, `set_text`, `set_alpha`,
  `set_center`, `set_radius`… C'est le principal gain de fluidité.
- `set_aspect('equal')` seulement pour les scènes spatiales (sinon coûteux).
- Limiter le nombre d'artistes redessinés (réutiliser des pools d'objets, comme la
  liste de cercles des fronts d'onde dans l'effet Doppler).
- `blit=True` est possible (update doit renvoyer la liste des artistes modifiés) mais
  se marie mal avec les sliders/textes qui changent de taille ; rester en
  `blit=False` par défaut, c'est plus robuste.

## 8. Détails qui font « pro »

- Marges généreuses et cohérentes : `fig.subplots_adjust(...)` ou placement explicite
  via `fig.add_axes([...])`.
- Masquer les spines inutiles : `for sp in ax.spines.values(): sp.set_visible(False)`.
- Grille très discrète : `ax.grid(True, alpha=0.15, color='#ffffff', lw=0.6)`.
- Titres en `mathtext` pour de vraies formules : `r"$F = \dfrac{v}{v - v_s}\,F_0$"`.
- Valeurs numériques en `font-variant` stable : formater avec largeur fixe
  (ex. `f"{val:6.2f}"`) pour éviter que le texte « saute ».
- Une seule couleur d'accent forte par animation ; le reste en tons neutres.

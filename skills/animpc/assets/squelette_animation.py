# Créé par lavie, le JJ/MM/AAAA en Python 3.7
# ============================================================
# SQUELETTE D'ANIMATION — MODÈLE À ADAPTER (rendu soigné)
# Exemple support : onde progressive  y(x,t) = A sin(2π (x/λ − f t))
# Montre : rcParams, dégradé de fond, courbe avec halo, panneau arrondi,
#          widgets stylés, animation fluide (set_data, interval bas).
# Remplacer la physique par le phénomène voulu, GARDER structure + finition.
# Niveau : Première, Terminale
# Environnement : EduPython / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Onde progressive vers la droite, tracé avec halo
#   - Sliders A / f / λ stylés, bouton Rejouer
#   - Point marqueur suivant l'élongation en x = 0
#   - Panneau d'infos arrondi (célérité, période...)
# ============================================================

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.widgets import Slider, Button
from matplotlib.patches import FancyBboxPatch

# ---- Finition globale --------------------------------------
mpl.rcParams.update({
    'figure.dpi'          : 110,
    'font.family'         : 'DejaVu Sans',
    'font.size'           : 10,
    'axes.titleweight'    : 'bold',
    'lines.antialiased'   : True,
    'lines.solid_capstyle': 'round',
    'patch.antialiased'   : True,
    'text.color'          : 'white',
    'axes.labelcolor'     : '#b9b6d6',
    'xtick.color'         : '#8f8cae',
    'ytick.color'         : '#8f8cae',
})

# ============================================================
# PARAMÈTRES
# ============================================================

A_INIT, F_INIT, LAMBDA_INIT = 1.0, 0.5, 2.0
XMIN, XMAX = 0.0, 10.0
YMIN, YMAX = -2.2, 2.2
DT_SIM = 0.04
ACCENT, ACCENT_CLAIR = '#7c4dff', '#b39dff'

# ============================================================
# FIGURE
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a1a')
titre = fig.suptitle(r"Onde progressive   $y(x,t)=A\,\sin(2\pi(x/\lambda - f\,t))$",
                     fontsize=13, fontweight='bold', color='white')

ax      = fig.add_axes([0.06, 0.32, 0.62, 0.58])
ax_info = fig.add_axes([0.72, 0.32, 0.25, 0.58])
ax_sl_A = fig.add_axes([0.15, 0.20, 0.45, 0.03])
ax_sl_f = fig.add_axes([0.15, 0.14, 0.45, 0.03])
ax_sl_L = fig.add_axes([0.15, 0.08, 0.45, 0.03])
ax_btn  = fig.add_axes([0.72, 0.14, 0.10, 0.06])

# ---- Sliders stylés ----------------------------------------
def styler_slider(axs, label, vmin, vmax, vinit, col):
    axs.set_facecolor('#20204a')
    s = Slider(axs, label, vmin, vmax, valinit=vinit, color=col, initcolor='none')
    s.label.set_color('white'); s.valtext.set_color('#b9b6d6')
    if hasattr(s, 'track'):          # rail sombre (matplotlib récent)
        s.track.set_facecolor('#2a2a55')
    for sp in axs.spines.values(): sp.set_visible(False)
    return s

sl_A = styler_slider(ax_sl_A, "A (m)",  0.1, 2.0, A_INIT,      '#22d3ee')
sl_f = styler_slider(ax_sl_f, "f (Hz)", 0.1, 2.0, F_INIT,      '#2ecc71')
sl_L = styler_slider(ax_sl_L, u"λ (m)", 0.5, 5.0, LAMBDA_INIT, '#f1c40f')

ax_btn.set_facecolor('#20204a')
btn = Button(ax_btn, "Rejouer", color='#20204a', hovercolor=ACCENT)
btn.label.set_color('white')
for sp in ax_btn.spines.values(): sp.set_visible(False)

# ============================================================
# SETUP AXES (une seule fois)
# ============================================================

def setup_axes():
    ax.set_xlim(XMIN, XMAX); ax.set_ylim(YMIN, YMAX)
    ax.set_facecolor('#080818')
    ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
    ax.tick_params(labelsize=8)
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.grid(True, alpha=0.15, color='#ffffff', lw=0.6)
    ax.axhline(0, color='#ffffff', lw=0.6, alpha=0.18, ls='--', zorder=1)
    # Dégradé de fond
    grad = np.linspace(0, 1, 256).reshape(-1, 1)
    cmap = mpl.colors.LinearSegmentedColormap.from_list('fond', ['#0b0b1e', '#161634'])
    ax.imshow(grad, extent=[XMIN, XMAX, YMIN, YMAX], aspect='auto',
              cmap=cmap, zorder=0, alpha=0.9)

    # Panneau info arrondi (+ ombre)
    ax_info.axis('off')
    ombre = FancyBboxPatch((0.045, 0.015), 0.94, 0.94,
                           boxstyle="round,pad=0.0,rounding_size=0.04",
                           transform=ax_info.transAxes,
                           facecolor='#000000', alpha=0.25, edgecolor='none', zorder=0)
    panneau = FancyBboxPatch((0.03, 0.03), 0.94, 0.94,
                             boxstyle="round,pad=0.0,rounding_size=0.04",
                             transform=ax_info.transAxes,
                             facecolor='#141430', edgecolor='#2a2a55', lw=1.2,
                             alpha=0.95, zorder=1)
    ax_info.add_patch(ombre); ax_info.add_patch(panneau)
    ax_info.text(0.5, 0.90, "Valeurs en temps réel", ha='center',
                 color='#8f8cae', fontsize=10, transform=ax_info.transAxes, zorder=3)

# ============================================================
# ÉTAT
# ============================================================

etat = {'running': True, 't': 0.0}

# ============================================================
# CRÉATION DES ÉLÉMENTS
# ============================================================

def creer_elements():
    setup_axes()
    el = {'glow': []}
    for lw, a in [(9, 0.05), (6, 0.09), (3.5, 0.14)]:
        ln, = ax.plot([], [], '-', color=ACCENT, lw=lw, alpha=a, zorder=4)
        el['glow'].append(ln)
    el['onde'],  = ax.plot([], [], '-', color=ACCENT_CLAIR, lw=2.0, zorder=6)
    el['point'], = ax.plot([], [], 'o', color='#f1c40f', ms=13,
                           markeredgecolor='white', markeredgewidth=1.6, zorder=10)
    T = dict(transform=ax_info.transAxes, zorder=3)
    el['i_c']  = ax_info.text(0.10, 0.72, "", color='white', fontsize=12, **T)
    el['i_T']  = ax_info.text(0.10, 0.58, "", color='#b9b6d6', fontsize=12, **T)
    el['i_y0'] = ax_info.text(0.10, 0.44, "", color='#22d3ee', fontsize=12, **T)
    return el

elems = creer_elements()

# ============================================================
# CALLBACKS
# ============================================================

def rejouer(event):
    etat['t'] = 0.0; etat['running'] = True
btn.on_clicked(rejouer)

# ============================================================
# UPDATE (mise à jour par set_data — pas de cla)
# ============================================================

x = np.linspace(XMIN, XMAX, 700)

def update(frame):
    if etat['running']:
        etat['t'] += DT_SIM
    A, f, lam, t = sl_A.val, sl_f.val, sl_L.val, etat['t']

    y = A * np.sin(2*np.pi * (x/lam - f*t))
    for ln in elems['glow']: ln.set_data(x, y)
    elems['onde'].set_data(x, y)

    y0 = A * np.sin(2*np.pi * (-f*t))
    elems['point'].set_data([0.0], [y0])

    c = lam * f
    elems['i_c'].set_text(f"c = λ·f = {c:5.2f} m/s")
    elems['i_T'].set_text(f"T = 1/f = {1/f:5.2f} s")
    elems['i_y0'].set_text(f"y(0, t) = {y0:+5.2f} m")
    return []

# ============================================================
# LANCEMENT
# ============================================================

ani = animation.FuncAnimation(
    fig, update, interval=25, blit=False, cache_frame_data=False)
plt.show()

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Fixez f et augmentez λ : la célérité c = λ·f augmente-t-elle ?
# 2. Doublez f à λ constant : la période T = 1/f est-elle divisée par 2 ?
# 3. Vérification à la main : pour λ = 2 m et f = 0,5 Hz, calculez c.
#    c = λ·f = 2 × 0,5 = 1 m/s.
# 4. Le point en x = 0 décrit-il bien un mouvement sinusoïdal dans le temps ?

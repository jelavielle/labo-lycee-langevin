# Créé par lavie, le 03/10/2026 en Python 3.14
# ============================================================
# DILUTION ET pH : PROTOCOLE ET ÉVOLUTION DU pH
# Chapitre 1 - parties VI et VII du cours
#   Conservation de la quantité de soluté :  C₁·V₁ = C₂·V₂
#   Facteur de dilution :  F = C₁/C₂ = V₂/V₁
#   Acide fort : [H₃O⁺] divisée par F  =>  pH augmente de log F (+1 si F = 10)
#   Base forte : pH diminue de log F
#   Limites : acide faible (dissociation partielle), solution très diluée
#   (autoprotolyse de l'eau : le pH tend vers 7)
# Niveau : Terminale spécialité
# Environnement : Thonny (ou EduPython) / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel) : ~40-50 images/s même sous
#     Thonny (seuls les éléments qui bougent sont redessinés)
#   - Protocole animé : pipette jaugée, fiole jaugée, eau distillée aux 2/3,
#     homogénéisation, trait de jauge, mesure au pH-mètre
#   - Couleur des solutions donnée par un indicateur universel
#   - Dilutions successives (bouton "Diluer") : points de mesure sur le graphe
#   - Graphe pH = f(log F_total) : modèle exact, règle "±log F", pH = 7
#   - Choix du soluté (acide fort, acide faible, base forte)
#   - Sliders C₀, F, V₂ et vitesse ; panneau de calcul C₁V₁ = C₂V₂
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon
from matplotlib.transforms import Affine2D, Bbox

# ---- Finition globale --------------------------------------
mpl.rcParams.update({
    'figure.dpi'          : 100,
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

KE = 1.0e-14                     # produit ionique de l'eau (25 °C)
KA_ETH = 10 ** (-4.76)           # constante d'acidité de CH3COOH / CH3COO-
SOLUTES = ["Acide fort (HCl)", "Acide faible (CH₃COOH)", "Base forte (NaOH)"]
FACTEURS = [2, 5, 10, 20, 50, 100]
VOLUMES = [50, 100, 200, 250, 500]           # volumes de fioles (mL)
LOGC0_INIT, IDX_F_INIT, IDX_V_INIT = -2, 2, 1
VITESSE_INIT = 1.0
XMAX_G = 8.0                     # log du facteur de dilution total max (graphe)

CMAP_PH = mpl.colors.LinearSegmentedColormap.from_list('pH', [
    (0 / 14, '#e3262b'), (3 / 14, '#f7941d'), (5 / 14, '#f5e026'),
    (7 / 14, '#3cb44b'), (9 / 14, '#1aa6a6'), (11 / 14, '#2b4cc4'),
    (14 / 14, '#5b2a9e')])
COUL_EAU = '#9fd3ff'
ACCENT = '#2ecc71'

# Géométrie de la scène (unités arbitraires)
BECHER_M = (0.4, 2.6, 0.6, 3.6, 2.8)   # x0, x1, bas, haut, niveau liquide
BECHER_F = (7.4, 9.4, 0.6, 3.0, 2.0)
FIOLE_C, FIOLE_R, COL_W = (5.0, 1.9), 1.3, 0.25
COL_HAUT, Y_JAUGE = 7.4, 6.4
PIP_REPOS  = np.array([1.5, 4.4])      # position de la pointe de la pipette
PIP_DANS   = np.array([1.5, 1.0])
PIP_FIOLE  = np.array([5.0, 7.0])
SONDE_X, SONDE_HAUT, SONDE_BAS = 8.4, 3.6, 1.0   # bas de la sonde : repos / mesure

# Chronologie d'une dilution (s, à vitesse 1)
ETAPES = [
    (0.0, 2.6,  "Prélever V₁ de solution mère\n    avec une pipette jaugée"),
    (2.6, 4.6,  "Verser dans la fiole jaugée"),
    (4.6, 6.0,  "Compléter aux 2/3 avec de l'eau\n    distillée"),
    (6.0, 7.0,  "Boucher et homogénéiser"),
    (7.0, 8.6,  "Compléter jusqu'au trait de jauge"),
    (8.6, 9.6,  "Homogénéiser"),
    (9.6, 12.0, "Mesurer le pH (pH-mètre étalonné,\n    électrode rincée)"),
]
DUREE = 12.3

# ============================================================
# MOTEUR D'ANIMATION FLUIDE (blitting)
# Redessiner toute la fenêtre à chaque image est très lent (~200 ms : 5 i/s).
# Ici le décor fixe est dessiné UNE fois et gardé en mémoire ; à chaque image
# on ne redessine que les éléments "mobiles" qui ont changé (et ceux qu'ils
# chevauchent), puis on ne recopie à l'écran que ces petits rectangles.
# Les éléments "lents" (textes qui changent rarement) font partie du décor
# mémorisé : ils ne sont redessinés que lorsqu'ils ont changé.
# Le temps est mesuré en temps réel : la vitesse ne dépend pas de l'ordinateur.
# ============================================================


class Animateur:
    def __init__(self, fig, intervalle=5):
        self.fig, self.canvas = fig, fig.canvas
        self.intervalle = intervalle
        self.mobiles, self.lents = [], []
        self.pret = False      # décor mémorisé à jour ?
        self.ext = {}          # dernière place (en pixels) de chaque élément mobile
        self.signature = None
        self.maj = None
        self.timer = None
        self.n_images = 0
        self._txt = {}         # texte affiché, date, texte demandé
        self._images = {}      # images de textes déjà rendus
        self._brouillon = None
        self.canvas.mpl_connect('draw_event', self._sur_dessin)
        self.canvas.mpl_connect('close_event', self._sur_fermeture)

    def _sur_fermeture(self, event):
        if self.timer is not None:
            self.timer.stop()

    def ajouter(self, *artistes, lent=False):
        liste = self.lents if lent else self.mobiles
        for a in artistes:
            a.set_animated(True)
            liste.append(a)

    def retirer(self, *artistes):
        for a in artistes:
            for liste in (self.mobiles, self.lents):
                if a in liste:
                    liste.remove(a)

    def remplacer(self, anciens, nouveaux, lent=False):
        """Après avoir recréé des éléments : oublie les anciens, suit les nouveaux."""
        self.retirer(*anciens)
        self.ajouter(*nouveaux, lent=lent)
        self.tout_redessiner()

    def curseur(self, s):
        """Slider redessiné par l'animateur (sans redessiner toute la figure)."""
        s.drawon = False
        self.ajouter(s.poly)
        if hasattr(s, '_handle'):
            self.ajouter(s._handle)
        self.ajouter(s.valtext, lent=True)

    def tout_redessiner(self):
        """À appeler quand un élément du décor fixe a changé."""
        self.pret = False
        self.canvas.draw_idle()

    def _limiter_textes(self, t, periode=0.1):
        """Les textes changent au plus 10 fois par seconde (valeurs numériques
        lisibles, et beaucoup moins de rendus de texte, qui sont lents)."""
        for a in self.mobiles + self.lents:
            if type(a) is not mpl.text.Text:
                continue
            voulu = a.get_text()
            suivi = self._txt.get(id(a))
            if suivi is None:
                self._txt[id(a)] = [voulu, t, voulu]
                continue
            if voulu != suivi[0]:
                suivi[2] = voulu
            if suivi[2] != suivi[0] and t - suivi[1] >= periode:
                suivi[0], suivi[1] = suivi[2], t      # on affiche la nouvelle valeur
            if a.get_text() != suivi[0]:
                a.set_text(suivi[0])                  # sinon on garde l'ancienne

    def _dessiner(self, liste):
        r = self.canvas.get_renderer()
        for a in sorted(liste, key=lambda x: x.get_zorder()):
            alpha = a.get_alpha()
            if a.get_visible() and (alpha is None or alpha > 0.01):
                if type(a) is mpl.text.Text:
                    try:
                        self._texte(a, r)
                    except Exception:            # par prudence : rendu normal
                        self.fig.draw_artist(a)
                else:
                    self.fig.draw_artist(a)
            a.stale = False

    def _texte(self, a, r):
        """Dessine un texte en réutilisant son image s'il a déjà été rendu
        (le rendu d'un texte par matplotlib est lent : ~1 ms par ligne)."""
        b = self._boite(a, r)
        if b is None:
            return
        x0, y0 = int(np.floor(b.x0)) - 2, int(np.floor(b.y0)) - 2
        fx = int((b.x0 - np.floor(b.x0)) * 4)     # position au quart de pixel près
        fy = int((b.y0 - np.floor(b.y0)) * 4)
        p = a.get_bbox_patch()
        cle = (a.get_text(), hash(a.get_fontproperties()), str(a.get_color()),
               a.get_alpha(), a.get_rotation(), a.get_ha(), a.get_va(),
               getattr(a, '_multialignment', None), getattr(a, '_linespacing', None),
               fx, fy, r.dpi,
               None if p is None else (str(p.get_facecolor()), str(p.get_edgecolor()),
                                       p.get_linewidth(), str(p.get_boxstyle()),
                                       round(p.get_width(), 2), round(p.get_height(), 2)))
        img = self._images.get(cle)
        if img is None:                 # première fois : rendu dans un tampon à part
            W, H = (int(v) for v in r.get_canvas_width_height())
            if self._brouillon is None or self._brouillon.get_canvas_width_height() != (W, H):
                self._brouillon = type(r)(W, H, r.dpi)
                self._vide = self._brouillon.copy_from_bbox(self.fig.bbox)
            br = self._brouillon
            x1, y1 = int(np.ceil(b.x1)) + 2, int(np.ceil(b.y1)) + 2
            xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if xb <= xa or yb <= ya:
                return
            br.restore_region(self._vide, bbox=(xa, H - yb, xb, H - ya), xy=(0, 0))
            a.draw(br)
            tampon = np.asarray(br.buffer_rgba())
            # (draw_image attend les lignes de bas en haut : on retourne l'image)
            img = (xa - x0, ya - y0, tampon[H - yb:H - ya, xa:xb][::-1].copy())
            if len(self._images) > 1500:              # on oublie les plus anciennes
                for k in list(self._images)[:500]:
                    del self._images[k]
            self._images[cle] = img
        dx, dy, im = img
        gc = r.new_gc()
        r.draw_image(gc, x0 + dx, y0 + dy, im)
        gc.restore()

    @staticmethod
    def _boite_patch(p, r):
        """Encadrement rapide d'un patch par ses points de contrôle."""
        v = p.get_transform().transform(p.get_path().vertices)
        v = v[np.all(np.isfinite(v), axis=1)]
        if len(v) == 0:
            return Bbox.null()
        e = (p.get_linewidth() or 0) * r.dpi / 72
        return Bbox.from_extents(v[:, 0].min() - e, v[:, 1].min() - e,
                                 v[:, 0].max() + e, v[:, 1].max() + e)

    def _boite(self, a, r):
        """Rectangle (en pixels) d'un élément, cadre et flèche compris."""
        if isinstance(a, mpl.collections.Collection):
            return a.axes.bbox               # nuage de points : tout l'axe
        if isinstance(a, mpl.text.Text):
            if not a.get_text():
                return None
            a.update_bbox_position_size(r)   # cadre placé à la position actuelle
        if isinstance(a, mpl.patches.Patch):
            boites = [self._boite_patch(a, r)]
        else:
            boites = [a.get_window_extent(r)]
        if isinstance(a, mpl.text.Text):
            if a.get_bbox_patch() is not None:
                boites.append(self._boite_patch(a.get_bbox_patch(), r))
            fleche = getattr(a, 'arrow_patch', None)
            if fleche is not None:
                boites.append(self._boite_patch(fleche, r))
        boites = [b for b in boites if np.all(np.isfinite(b.get_points()))]
        return Bbox.union(boites) if boites else None

    def _etendue(self, a, r):
        try:
            b = self._boite(a, r)
        except Exception:
            return None
        if b is None:
            return None
        x0, y0, x1, y1 = b.extents        # rectangle (x0, y0, x1, y1) en pixels
        return (int(np.floor(x0)) - 3, int(np.floor(y0)) - 3,
                int(np.ceil(x1)) + 3, int(np.ceil(y1)) + 3)

    @staticmethod
    def _chevauche(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def _fusion(self, boites):
        """Regroupe les rectangles qui se chevauchent."""
        res = []
        for b in boites:
            encore = True
            while encore:
                encore = False
                for c in res:
                    if self._chevauche(b, c):
                        res.remove(c)
                        b = (min(b[0], c[0]), min(b[1], c[1]),
                             max(b[2], c[2]), max(b[3], c[3]))
                        encore = True
                        break
            res.append(b)
        return res

    def _signature(self):
        s = []
        for a in self.lents:
            if isinstance(a, mpl.text.Text):
                s.append((a.get_text(), a.get_alpha(), str(a.get_color()),
                          a.get_fontweight(), a.get_position(), a.get_visible()))
            else:
                s.append((a.get_alpha(), a.get_visible()))
        return str(s)

    def _sur_dessin(self, event):
        r = event.renderer
        if getattr(self.canvas, '_is_saving', False):    # image enregistrée
            for a in self.lents + self.mobiles:
                alpha = a.get_alpha()
                if a.get_visible() and (alpha is None or alpha > 0.01):
                    a.draw(r)
            self.pret = False          # l'écran sera entièrement redessiné
            return
        self.taille = r.get_canvas_width_height()
        self.fond_decor = self.canvas.copy_from_bbox(self.fig.bbox)
        self._dessiner(self.lents)
        self.fond = self.canvas.copy_from_bbox(self.fig.bbox)
        self.signature = self._signature()
        self._dessiner(self.mobiles)
        self.ext = {id(a): self._etendue(a, r) for a in self.mobiles}
        self.pret = True
        if self.timer is None:
            self.t_prec = time.perf_counter()
            self.timer = self.canvas.new_timer(interval=self.intervalle)
            self.timer.add_callback(self._image)
            self.timer.start()

    def _image(self):
        if self.fig.canvas is not self.canvas:      # fenêtre fermée
            self.timer.stop()
            return
        t = time.perf_counter()
        dt, self.t_prec = min(max(t - self.t_prec, 0.0), 0.1), t
        self.maj(dt)
        self._limiter_textes(t)
        self.n_images += 1
        if not self.pret:
            if not getattr(self.canvas, '_is_saving', False):
                self.canvas.draw_idle()
            return
        r = self.canvas.get_renderer()
        if r.get_canvas_width_height() != self.taille:
            self.tout_redessiner()     # fenêtre redimensionnée ou image enregistrée
            return
        sig = self._signature()
        if sig != self.signature:      # un élément "lent" a changé : nouveau décor
            self.canvas.restore_region(self.fond_decor)
            self._dessiner(self.lents)
            self.fond = self.canvas.copy_from_bbox(self.fig.bbox)
            self.signature = sig
            self._dessiner(self.mobiles)
            self.ext = {id(a): self._etendue(a, r) for a in self.mobiles}
            self.canvas.blit(self.fig.bbox)
            return
        sales = [a for a in self.mobiles if a.stale]
        if not sales:
            return
        # Rectangles à refaire : ancienne et nouvelle place des éléments modifiés
        boites = []
        for a in sales:
            e = self._etendue(a, r)
            boites += [x for x in (e, self.ext.get(id(a))) if x is not None]
            self.ext[id(a)] = e
        boites = self._fusion(boites)
        # + les éléments immobiles qui chevauchent ces rectangles
        a_dessiner = {id(a) for a in sales}
        restants = [(a, self.ext.get(id(a))) for a in self.mobiles
                    if id(a) not in a_dessiner and self.ext.get(id(a)) is not None]
        encore = True
        while encore and restants:
            encore = False
            for a, e in restants:
                if any(self._chevauche(e, b) for b in boites):
                    a_dessiner.add(id(a))
                    boites = self._fusion(boites + [e])
                    encore = True
            restants = [(a, e) for a, e in restants if id(a) not in a_dessiner]
        W, H = (int(v) for v in self.taille)
        finales = []
        for x0, y0, x1, y1 in boites:   # on reste dans la fenêtre
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if x1 > x0 and y1 > y0:
                finales.append((x0, y0, x1, y1))
        for x0, y0, x1, y1 in finales:  # restauration partielle (y compté depuis le haut)
            self.canvas.restore_region(self.fond, bbox=(x0, H - y1, x1, H - y0), xy=(0, 0))
        self._dessiner([a for a in self.mobiles if id(a) in a_dessiner])
        for b in finales:
            self.canvas.blit(Bbox.from_extents(*b))

    def lancer(self, maj):
        self.maj = maj
        plt.show()


def sans_blit(widget, *args, **kwargs):
    """Crée un bouton / bouton radio qui redessine toute la figure quand on
    clique (le décor mémorisé reste ainsi à jour)."""
    try:
        return widget(*args, useblit=False, **kwargs)
    except TypeError:                       # anciennes versions de matplotlib
        return widget(*args, **kwargs)


# ============================================================
# FIGURE
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a1a')
fig.suptitle(r"Dilution d'une solution :   $C_1\,V_1 = C_2\,V_2$   et évolution du pH",
             fontsize=15, fontweight='bold', color='white')
anim = Animateur(fig)

ax       = fig.add_axes([0.01, 0.03, 0.46, 0.88])
ax_g     = fig.add_axes([0.52, 0.48, 0.25, 0.42])
ax_info  = fig.add_axes([0.79, 0.43, 0.20, 0.49])
ax_meth  = fig.add_axes([0.49, 0.03, 0.26, 0.36])
ax_radio = fig.add_axes([0.77, 0.25, 0.22, 0.15])
ax_slC   = fig.add_axes([0.83, 0.205, 0.12, 0.022])
ax_slF   = fig.add_axes([0.83, 0.170, 0.12, 0.022])
ax_slV   = fig.add_axes([0.83, 0.135, 0.12, 0.022])
ax_slS   = fig.add_axes([0.83, 0.100, 0.12, 0.022])
ax_dil   = fig.add_axes([0.77, 0.02, 0.105, 0.06])
ax_raz   = fig.add_axes([0.885, 0.02, 0.105, 0.06])


def styler_slider(axs, label, vmin, vmax, vinit, col, pas=None, fmt='%.1f'):
    axs.set_facecolor('#20204a')
    s = Slider(axs, label, vmin, vmax, valinit=vinit, color=col,
               initcolor='none', valstep=pas, valfmt=fmt)
    s.label.set_color('white'); s.label.set_fontsize(10)
    s.valtext.set_color('#b9b6d6')
    if hasattr(s, 'track'):
        s.track.set_facecolor('#2a2a55')
    for sp in axs.spines.values(): sp.set_visible(False)
    return s


def styler_bouton(axb, texte):
    axb.set_facecolor('#20204a')
    b = sans_blit(Button, axb, texte, color='#20204a', hovercolor='#7c4dff')
    b.label.set_color('white'); b.label.set_fontsize(11)
    for sp in axb.spines.values(): sp.set_visible(False)
    return b


sl_C = styler_slider(ax_slC, "log C₀", -3, 0, LOGC0_INIT, '#f39c12', 1, '%.0f')
sl_F = styler_slider(ax_slF, "F", 0, len(FACTEURS) - 1, IDX_F_INIT, '#22d3ee', 1)
sl_V = styler_slider(ax_slV, "V₂ (mL)", 0, len(VOLUMES) - 1, IDX_V_INIT, '#9b59b6', 1)
sl_S = styler_slider(ax_slS, "Vitesse", 0.3, 3.0, VITESSE_INIT, '#7c4dff')
sl_F.valtext.set_text(str(FACTEURS[IDX_F_INIT]))
sl_V.valtext.set_text(str(VOLUMES[IDX_V_INIT]))
for curseur in (sl_C, sl_F, sl_V, sl_S):
    anim.curseur(curseur)
btn_dil = styler_bouton(ax_dil, "Diluer")
btn_raz = styler_bouton(ax_raz, "Recommencer")

ax_radio.set_facecolor('#141430')
for sp in ax_radio.spines.values(): sp.set_edgecolor('#2a2a55')
radio = sans_blit(RadioButtons, ax_radio, SOLUTES, active=0, activecolor=ACCENT)
for lab in radio.labels:
    lab.set_color('white'); lab.set_fontsize(10)

# ============================================================
# SETUP AXES
# ============================================================


def panneau(axp, titre):
    axp.set_xlim(0, 1); axp.set_ylim(0, 1); axp.axis('off')
    axp.add_patch(FancyBboxPatch((0.015, 0.0), 0.975, 0.98,
                  boxstyle="round,pad=0.0,rounding_size=0.03",
                  transform=axp.transAxes, facecolor='#000000', alpha=0.25,
                  edgecolor='none', zorder=0))
    axp.add_patch(FancyBboxPatch((0.005, 0.015), 0.975, 0.98,
                  boxstyle="round,pad=0.0,rounding_size=0.03",
                  transform=axp.transAxes, facecolor='#141430',
                  edgecolor='#2a2a55', lw=1.2, alpha=0.95, zorder=1))
    axp.text(0.5, 0.93, titre, ha='center', va='center', color=ACCENT,
             fontsize=12, fontweight='bold', transform=axp.transAxes, zorder=3)


def setup_axes():
    # --- Scène
    ax.set_xlim(-0.2, 10.2); ax.set_ylim(-0.4, 12.6)
    ax.set_aspect('equal'); ax.axis('off')
    grad = np.linspace(0, 1, 256).reshape(-1, 1)
    cmap = mpl.colors.LinearSegmentedColormap.from_list('fond', ['#0b0b1e', '#161634'])
    ax.imshow(grad, extent=[-0.2, 10.2, -0.4, 12.6], aspect='auto',
              cmap=cmap, zorder=0, alpha=0.9, origin='lower')
    ax.plot([-0.2, 10.2], [0.55, 0.55], color='#2a2a55', lw=2, zorder=1)  # paillasse

    # --- Graphe
    ax_g.set_facecolor('#0d0d2b')
    ax_g.set_xlim(0, XMAX_G); ax_g.set_ylim(0, 14)
    ax_g.set_xlabel(r"$\log\,F_{total}$   (= nombre de dilutions par 10)", fontsize=10)
    ax_g.set_ylabel("pH", fontsize=10)
    ax_g.set_title("pH de la solution au fil des dilutions", fontsize=11, color=ACCENT)
    ax_g.tick_params(labelsize=9)
    ax_g.grid(True, alpha=0.15, color='#ffffff', lw=0.6)
    for sp in ax_g.spines.values(): sp.set_edgecolor('#2a2a55')
    ax_g.axhline(7, color='white', lw=1, ls=':', alpha=0.5)
    ax_g.text(XMAX_G - 0.1, 7.25, "pH de l'eau pure", ha='right', fontsize=8, color='#aaa')

    panneau(ax_info, "Le calcul")
    panneau(ax_meth, "Méthodes 4 et 5 : dilution et mesure du pH")


setup_axes()

# ============================================================
# ÉTAT
# ============================================================

etat = {
    't': 0.0, 'running': False,
    'solute': 0, 'C0': 10.0 ** LOGC0_INIT, 'C': 10.0 ** LOGC0_INIT,
    'points': [],                       # (log F_total, pH mesuré)
    'cyc': None,                        # données de la dilution en cours
    'cache': {},                        # dernières valeurs dessinées
}

# ============================================================
# CHIMIE
# ============================================================


def pH_solution(C, solute):
    """pH exact (eau à 25 °C) d'une solution de concentration apportée C."""
    if C <= 0:
        return 7.0
    if solute == 0:                                  # acide fort
        h = (C + np.sqrt(C * C + 4 * KE)) / 2
    elif solute == 2:                                # base forte
        ho = (C + np.sqrt(C * C + 4 * KE)) / 2
        h = KE / ho
    else:                                            # acide faible
        r = np.roots([1.0, KA_ETH, -(KA_ETH * C + KE), -KA_ETH * KE])
        h = max(z.real for z in r if abs(z.imag) < 1e-12 * max(1, abs(z.real)))
    return -np.log10(h)


def couleur(C, solute):
    return CMAP_PH(np.clip(pH_solution(C, solute), 0, 14) / 14)


def nouveau_cycle():
    F = FACTEURS[int(sl_F.val)]
    V2 = VOLUMES[int(sl_V.val)]
    Cm = etat['C']
    etat['cyc'] = {'Cm': Cm, 'Cf': Cm / F, 'F': F, 'V2': V2, 'V1': V2 / F,
                   'pHm': pH_solution(Cm, etat['solute']),
                   'pHf': pH_solution(Cm / F, etat['solute'])}


nouveau_cycle()

# ============================================================
# CRÉATION DES ÉLÉMENTS
# ============================================================


def contour_fiole():
    cx, cy = FIOLE_C
    phi = np.arccos(COL_W / FIOLE_R)
    a = np.linspace(np.pi - phi, 2 * np.pi + phi, 80)
    arc = np.column_stack([cx + FIOLE_R * np.cos(a), cy + FIOLE_R * np.sin(a)])
    gauche = [[cx - COL_W, COL_HAUT], [cx - COL_W, cy + FIOLE_R * np.sin(phi)]]
    droite = [[cx + COL_W, cy + FIOLE_R * np.sin(phi)], [cx + COL_W, COL_HAUT]]
    return np.vstack([gauche, arc, droite])


def contour_pipette():
    """Pipette jaugée, pointe en (0, 0)."""
    w, b = 0.07, 0.28
    t = np.linspace(-np.pi / 2, np.pi / 2, 30)
    bulbe_d = np.column_stack([b * np.cos(t), 2.0 + 0.6 * np.sin(t)])
    bulbe_g = bulbe_d[::-1] * [-1, 1]
    return np.vstack([[[-0.025, 0], [0.025, 0], [w, 0.35], [w, 1.4]], bulbe_d,
                      [[w, 2.6], [w, 4.6], [-w, 4.6], [-w, 2.6]], bulbe_g,
                      [[-w, 1.4], [-w, 0.35]]])


def becher(x0, x1, bas, haut, z=3):
    ax.plot([x0 - 0.1, x0, x0, x1, x1, x1 + 0.1],
            [haut + 0.08, haut, bas, bas, haut, haut + 0.08],
            color='#d0d0e0', lw=2.2, zorder=z)


def creer_elements():
    el = {}
    kw_lab = dict(ha='center', va='center', fontsize=10, color='#b9b6d6', zorder=6)

    # --- Bécher de solution mère
    x0, x1, bas, haut, niv = BECHER_M
    el['liq_m'] = Rectangle((x0, bas), x1 - x0, niv - bas, alpha=0.8, zorder=2)
    ax.add_patch(el['liq_m'])
    becher(x0, x1, bas, haut)
    el['lab_m'] = ax.text((x0 + x1) / 2, 0.1, "", **kw_lab)

    # --- Bécher de solution fille
    x0, x1, bas, haut, niv = BECHER_F
    el['liq_f'] = Rectangle((x0, bas), x1 - x0, 0, alpha=0.8, zorder=2)
    ax.add_patch(el['liq_f'])
    becher(x0, x1, bas, haut)
    ax.text((x0 + x1) / 2, 0.1, "Solution fille", **kw_lab)

    # --- Fiole jaugée (tout est attaché à une transformation pour l'agiter)
    el['tr_fiole'] = Affine2D()
    trf = el['tr_fiole'] + ax.transData
    pts = contour_fiole()
    el['fiole_clip'] = Polygon(pts, closed=True, facecolor='#ffffff', alpha=0.04,
                               edgecolor='none', transform=trf, zorder=1)
    ax.add_patch(el['fiole_clip'])
    el['liq_fiole'] = Rectangle((3.5, 0.0), 3.0, 0.0, alpha=0.8, zorder=2, transform=trf)
    ax.add_patch(el['liq_fiole'])
    el['liq_fiole'].set_clip_path(el['fiole_clip'])
    el['fiole'], = ax.plot(pts[:, 0], pts[:, 1], color='#d0d0e0', lw=2.2,
                           zorder=3, transform=trf)
    cx = FIOLE_C[0]
    el['jauge'], = ax.plot([cx - COL_W - 0.12, cx + COL_W + 0.12], [Y_JAUGE, Y_JAUGE],
                           color='#ff6b6b', lw=1.6, zorder=4, transform=trf)
    el['lab_jauge'] = ax.text(cx - COL_W - 0.2, Y_JAUGE, "trait de jauge", ha='right',
                              va='center', fontsize=9, color='#ff6b6b', transform=trf)
    el['bouchon'] = Rectangle((cx - COL_W - 0.05, COL_HAUT - 0.1), 2 * COL_W + 0.1, 0.45,
                              color='#e0e0e0', alpha=0.0, zorder=4, transform=trf)
    ax.add_patch(el['bouchon'])
    el['lab_fiole'] = ax.text(cx, 0.1, "", **kw_lab)

    # --- Pipette jaugée (déplacée par une transformation)
    el['tr_pip'] = Affine2D()
    trp = el['tr_pip'] + ax.transData
    pts = contour_pipette()
    el['pip_clip'] = Polygon(pts, closed=True, facecolor='#ffffff', alpha=0.05,
                             edgecolor='none', transform=trp, zorder=7)
    ax.add_patch(el['pip_clip'])
    el['liq_pip'] = Rectangle((-0.4, 0.0), 0.8, 0.0, alpha=0.8, zorder=7, transform=trp)
    ax.add_patch(el['liq_pip'])
    el['liq_pip'].set_clip_path(el['pip_clip'])
    el['pip'], = ax.plot(pts[:, 0], pts[:, 1], color='#d0d0e0', lw=1.6, zorder=8,
                         transform=trp)
    el['pip_trait'], = ax.plot([-0.14, 0.14], [3.8, 3.8], color='#ff6b6b', lw=1.4,
                               zorder=8, transform=trp)
    el['lab_pip'] = ax.text(0.4, 3.1, "", ha='left', va='center', fontsize=9,
                            color='#f1c40f', transform=trp, zorder=8)

    # --- Pissette d'eau distillée
    ax.add_patch(FancyBboxPatch((6.2, 8.7), 0.9, 1.3,
                 boxstyle="round,pad=0.0,rounding_size=0.25",
                 facecolor=COUL_EAU, alpha=0.25, edgecolor='#d0d0e0', lw=1.5, zorder=3))
    ax.plot([6.65, 6.65, 5.15], [10.0, 10.5, 9.6], color='#d0d0e0', lw=2, zorder=3)
    ax.text(6.65, 8.4, "eau distillée", ha='center', fontsize=9, color=COUL_EAU)
    el['jet'], = ax.plot([], [], color=COUL_EAU, lw=2, ls=(0, (1, 1.5)), zorder=5)

    # --- pH-mètre et sonde
    ax.add_patch(FancyBboxPatch((7.4, 5.6), 2.4, 1.5,
                 boxstyle="round,pad=0.0,rounding_size=0.2",
                 facecolor='#20204a', edgecolor='#7c4dff', lw=1.5, zorder=3))
    ax.add_patch(Rectangle((7.6, 6.15), 2.0, 0.65, facecolor='#06130a',
                           edgecolor='#2a2a55', zorder=4))
    ax.text(8.6, 5.85, "pH-mètre", ha='center', va='center', fontsize=9, color='#b9b6d6')
    el['ecran'] = ax.text(8.6, 6.47, "- - -", ha='center', va='center', fontsize=15,
                          color='#39ff88', family='DejaVu Sans Mono', zorder=5)
    el['sonde'] = Rectangle((SONDE_X - 0.1, SONDE_HAUT), 0.2, 1.8, facecolor='#8f8cae',
                            edgecolor='white', lw=0.8, zorder=6)
    ax.add_patch(el['sonde'])
    el['cable'], = ax.plot([], [], color='#8f8cae', lw=1.5, zorder=5)

    # --- Légende de l'étape en cours
    el['legende'] = ax.text(5.0, 12.2, "", ha='center', va='center', fontsize=12,
                            color='white', zorder=9,
                            bbox=dict(boxstyle='round,pad=0.4', fc='#141430',
                                      ec='#2a2a55', alpha=0.9))

    # --- Graphe
    el['courbe'], = ax_g.plot([], [], color=ACCENT, lw=2.2, zorder=4,
                              label="modèle (avec l'eau)")
    el['regle'], = ax_g.plot([], [], color='#f39c12', lw=1.5, ls='--', zorder=3,
                             label="règle  ±log F")
    el['pts'] = ax_g.scatter([], [], s=60, color='#f1c40f', edgecolors='white',
                             zorder=6, label="mesures")
    ax_g.legend(fontsize=8, facecolor='#1a1a2e', labelcolor='white',
                edgecolor='#333', loc='upper left')

    # --- Panneau de calcul
    T = dict(transform=ax_info.transAxes, zorder=3, va='center', fontsize=11)
    el['info'] = [ax_info.text(0.06, 0.84 - 0.072 * i, "", **T) for i in range(11)]

    # --- Méthode (liste des étapes)
    T = dict(transform=ax_meth.transAxes, zorder=3, va='center', fontsize=11)
    el['etapes'] = []
    for i, (_, _, s) in enumerate(ETAPES):
        el['etapes'].append(ax_meth.text(0.05, 0.81 - 0.118 * i, f"{i + 1}. {s}", **T))
    return el


elems = creer_elements()
# Mobiles : redessinés à chaque image ; lents : seulement quand ils changent
anim.ajouter(*[elems[k] for k in (
    'liq_m', 'liq_f', 'fiole_clip', 'liq_fiole', 'fiole', 'jauge', 'lab_jauge',
    'bouchon', 'pip_clip', 'liq_pip', 'pip', 'pip_trait', 'lab_pip', 'jet',
    'ecran', 'sonde', 'cable')])
anim.ajouter(elems['legende'], elems['lab_m'], elems['lab_fiole'],
             *elems['info'], *elems['etapes'], lent=True)

# ============================================================
# CALLBACKS
# ============================================================


def tracer_courbes():
    x = np.linspace(0, XMAX_G, 250)
    C0, s = etat['C0'], etat['solute']
    y = [pH_solution(C0 / 10 ** u, s) for u in x]
    elems['courbe'].set_data(x, y)
    pH0 = pH_solution(C0, s)
    sens = -1 if s == 2 else 1
    elems['regle'].set_data(x, np.clip(pH0 + sens * x, -1, 15))
    pts = etat['points']
    elems['pts'].set_offsets(np.array(pts) if pts else np.empty((0, 2)))
    anim.tout_redessiner()          # le graphe fait partie du décor fixe


def recommencer(event=None):
    etat['C0'] = 10.0 ** sl_C.val
    etat['C'] = etat['C0']
    etat['points'] = [(0.0, pH_solution(etat['C0'], etat['solute']))]
    etat['t'] = 0.0
    etat['running'] = False
    nouveau_cycle()
    tracer_courbes()


def diluer(event):
    if etat['running']:
        return
    if etat['t'] >= DUREE:          # la fille de la dilution précédente devient la mère
        etat['C'] = etat['cyc']['Cf']
    nouveau_cycle()
    etat['t'] = 0.0
    etat['running'] = True


def choisir_solute(label):
    etat['solute'] = SOLUTES.index(label)
    recommencer()


def changer_F(val):
    sl_F.valtext.set_text(str(FACTEURS[int(val)]))
    if not etat['running'] and etat['t'] == 0.0:
        nouveau_cycle()


def changer_V(val):
    sl_V.valtext.set_text(str(VOLUMES[int(val)]))
    if not etat['running'] and etat['t'] == 0.0:
        nouveau_cycle()


btn_dil.on_clicked(diluer)
btn_raz.on_clicked(recommencer)
radio.on_clicked(choisir_solute)
sl_C.on_changed(lambda v: recommencer())
sl_F.on_changed(changer_F)
sl_V.on_changed(changer_V)
recommencer()

# ============================================================
# UPDATE
# ============================================================


def lisse(t, t0, t1):
    u = np.clip((t - t0) / (t1 - t0), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def virgule(x, n=2):
    return f"{x:.{n}f}".replace('.', ',')


def sci(c, n=2):
    mant, ex = f"{c:.{n - 1}e}".split('e')
    return rf"${mant.replace('.', '{,}')}\times10^{{{int(ex)}}}$"


def niveau_fiole(f):
    """Hauteur du liquide dans la fiole pour une fraction f du volume V₂."""
    bas = FIOLE_C[1] - FIOLE_R
    col = FIOLE_C[1] + FIOLE_R * np.sin(np.arccos(COL_W / FIOLE_R))
    if f <= 0.93:
        return bas + (col - bas) * f / 0.93
    return col + (Y_JAUGE - col) * (f - 0.93) / 0.07


def position_pipette(t):
    if t < 0.8:
        return PIP_REPOS + (PIP_DANS - PIP_REPOS) * lisse(t, 0, 0.8)
    if t < 1.9:
        return PIP_DANS
    if t < 2.6:
        return PIP_DANS + (PIP_REPOS - PIP_DANS) * lisse(t, 1.9, 2.2)
    if t < 4.6:
        k = lisse(t, 2.6, 3.5)
        p = PIP_REPOS + (PIP_FIOLE - PIP_REPOS) * k
        return p + np.array([0, 1.2 * np.sin(np.pi * k)])
    k = lisse(t, 4.6, 5.4)
    p = PIP_FIOLE + (PIP_REPOS - PIP_FIOLE) * k
    return p + np.array([0, 1.2 * np.sin(np.pi * k)])


def change(cle, valeur):
    """Vrai si la valeur a changé depuis l'image précédente (évite de
    redessiner ce qui n'a pas bougé)."""
    if etat['cache'].get(cle, 'rien') == valeur:
        return False
    etat['cache'][cle] = valeur
    return True


def update(dt):
    el, cyc, s = elems, etat['cyc'], etat['solute']
    if etat['running']:
        etat['t'] += dt * sl_S.val
        if etat['t'] >= DUREE:
            etat['t'] = DUREE
            etat['running'] = False
            logF = np.log10(etat['C0'] / cyc['Cf'])
            etat['points'].append((logF, cyc['pHf']))
            tracer_courbes()
    t = etat['t']
    r = cyc['V1'] / cyc['V2']

    # --- Pipette : remplissage g (1 = trait de jauge)
    g = 1.15 * lisse(t, 0.8, 1.9) - 0.15 * lisse(t, 2.2, 2.6) - lisse(t, 3.5, 4.5)
    p = position_pipette(t)
    if change('pip', (p[0], p[1], g, cyc['Cm'], s)):
        el['tr_pip'].clear().translate(p[0], p[1])
        el['liq_pip'].set_height(3.8 * g)
        el['liq_pip'].set_color(couleur(cyc['Cm'], s))
        el['lab_pip'].set_text(f"V₁ = {virgule(cyc['V1'], 1)} mL")
        for k in ('pip_clip', 'liq_pip', 'pip', 'pip_trait', 'lab_pip'):
            el[k].stale = True                 # la pipette entière a bougé

    # --- Fiole : fraction f de V₂
    f = r * lisse(t, 3.5, 4.5)
    f += (2 / 3 - r) * lisse(t, 4.8, 5.9) if r < 2 / 3 else 0
    f += (1 - max(r, 2 / 3)) * lisse(t, 7.1, 8.4)
    agite = lisse(t, 6.0, 6.2) - lisse(t, 6.8, 7.0) + lisse(t, 8.6, 8.8) - lisse(t, 9.4, 9.6)
    dx = 0.18 * agite * np.sin(2 * np.pi * 4 * t)
    if change('fiole', (f, dx, agite, cyc['Cm'], s)):
        el['liq_fiole'].set_height(niveau_fiole(f) if f > 0 else 0.0)
        if f > 0:
            el['liq_fiole'].set_color(couleur(cyc['Cm'] * r / f, s))
        el['tr_fiole'].clear().translate(dx, 0)
        el['bouchon'].set_alpha(agite)
        for k in ('fiole_clip', 'liq_fiole', 'fiole', 'jauge', 'lab_jauge', 'bouchon'):
            el[k].stale = True                 # la fiole entière a bougé
    el['lab_fiole'].set_text(f"Fiole jaugée  V₂ = {cyc['V2']} mL")

    # --- Jet d'eau distillée
    jet = (t > 4.8 and t < 5.9 and r < 2 / 3) or (t > 7.1 and t < 8.4)
    y_jet = niveau_fiole(f) + 0.05 if jet else None
    if change('jet', y_jet):
        if jet:
            el['jet'].set_data([5.15, 5.0, 5.0], [9.6, 9.0, y_jet])
        else:
            el['jet'].set_data([], [])

    # --- Bécher mère et bécher fille
    if change('becher_m', (cyc['Cm'], s)):
        el['liq_m'].set_color(couleur(cyc['Cm'], s))
    el['lab_m'].set_text("Solution mère")
    x0, x1, bas, haut, niv = BECHER_F
    h_f = (niv - bas) * lisse(t, 9.6, 10.4)
    if change('becher_f', (h_f, cyc['Cf'], s)):
        el['liq_f'].set_height(h_f)
        el['liq_f'].set_color(couleur(cyc['Cf'], s))

    # --- Sonde du pH-mètre et affichage (valeur rafraîchie 8 fois/s)
    yb = SONDE_HAUT + (SONDE_BAS - SONDE_HAUT) * lisse(t, 10.4, 11.0)
    if change('sonde', yb):
        el['sonde'].set_y(yb)
        el['cable'].set_data([SONDE_X, SONDE_X, 8.6], [yb + 1.8, 5.2, 5.6])
    if t >= 11.0:
        tq = np.floor(t * 8) / 8
        bruit = 0.3 * (1 - lisse(tq, 11.0, 11.8)) * np.sin(23 * tq)
        el['ecran'].set_text(f"pH {cyc['pHf'] + bruit:5.2f}")
    else:
        el['ecran'].set_text("- - -")

    # --- Légende et méthode
    active = -1
    for i, (t0, t1, _) in enumerate(ETAPES):
        if etat['running'] and t0 <= t < t1:
            active = i
    if etat['running'] and active >= 0:
        el['legende'].set_text(f"Étape {active + 1} : " + ETAPES[active][2].replace("\n    ", " "))
    elif t >= DUREE:
        el['legende'].set_text("Mesure terminée : cliquez sur « Diluer » pour diluer encore")
    else:
        el['legende'].set_text("Cliquez sur « Diluer » pour lancer le protocole")
    for i, txt in enumerate(el['etapes']):
        fait = t >= ETAPES[i][1]
        txt.set_color('white' if i == active else (ACCENT if fait else '#6f6c8e'))
        txt.set_fontweight('bold' if i == active else 'normal')

    # --- Panneau de calcul
    pHm, pHf, F = cyc['pHm'], cyc['pHf'], cyc['F']
    mesure = t >= 11.8
    dpH = pHf - pHm
    if not mesure:
        msg, col = "", 'white'
    elif s == 1:
        msg, col = "Acide faible : ΔpH < log F\n(dissociation partielle)", '#f39c12'
    elif abs(abs(dpH) - np.log10(F)) < 0.05:
        msg, col = ("Acide fort : pH + log F" if s == 0 else "Base forte : pH − log F"), ACCENT
    else:
        msg, col = "Très dilué : l'eau n'est plus\nnégligeable, pH → 7", '#ff6b6b'
    lignes = [
        ("Solution mère :", '#8f8cae'),
        ("   C₁ = " + sci(cyc['Cm']) + " mol/L", 'white'),
        (f"   pH₁ = {virgule(pHm)}", 'white'),
        (f"Facteur F = {F}  ;  V₂ = {cyc['V2']} mL", '#22d3ee'),
        (r"$C_1V_1 = C_2V_2 \Rightarrow V_1 = \dfrac{C_2\,V_2}{C_1} = \dfrac{V_2}{F}$", '#f1c40f'),
        (f"   V₁ = {cyc['V2']} / {F} = {virgule(cyc['V1'], 1)} mL", '#f1c40f'),
        ("Solution fille : C₂ = C₁ / F", '#8f8cae'),
        ("   C₂ = " + sci(cyc['Cf']) + " mol/L", 'white'),
        (f"   pH₂ = {virgule(pHf)}" if mesure else "   pH₂ = ? (à mesurer)", 'white'),
        (f"ΔpH = {dpH:+.2f}   (log F = {np.log10(F):.2f})".replace('.', ',')
         if mesure else "", 'white'),
        (msg, col),
    ]
    for txt, (st, c) in zip(el['info'], lignes):
        txt.set_text(st); txt.set_color(c)
    el['info'][-1].set_va('top')

# ============================================================
# LANCEMENT
# ============================================================


anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Acide fort, C₀ = 10⁻² mol/L, F = 10 : cliquez 3 fois sur "Diluer".
#    De combien augmente le pH à chaque dilution ? Est-ce conforme au cours ?
# 2. Continuez à diluer (6 ou 7 fois) : le pH peut-il dépasser 7 ? Pourquoi
#    les mesures s'écartent-elles de la droite orange "règle ±log F" ?
# 3. Choisissez "Acide faible (CH₃COOH)" : de combien le pH augmente-t-il
#    pour F = 10 ? La relation "pH + 1" est-elle encore valable ?
# 4. Choisissez "Base forte (NaOH)" : dans quel sens le pH évolue-t-il ?
# 5. Vérification à la main (exercice 5 du cours) : préparer V₂ = 250 mL de HCl
#    à C₂ = 5,0×10⁻² mol/L à partir de C₁ = 1,0 mol/L.
#    V₁ = C₂·V₂ / C₁ = 5,0×10⁻² × 250 / 1,0 = 12,5 mL   (F = C₁/C₂ = 20)
#    Réglez C₀ = 10⁰, F = 20, V₂ = 250 mL et vérifiez V₁.
# 6. Pourquoi faut-il remplir la fiole aux 2/3 puis homogénéiser AVANT
#    d'ajuster au trait de jauge ?

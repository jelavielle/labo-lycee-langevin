# Créé par lavie, le 03/10/2026 en Python 3.14
# ============================================================
# pH ET CONCENTRATION EN IONS OXONIUM H₃O⁺
# Chapitre 1 - partie II du cours
#   pH = −log([H₃O⁺])        <=>      [H₃O⁺] = 10^(−pH)   (en mol/L)
#   Solution acide : [H₃O⁺] > [HO⁻] (pH < 7) ; neutre : pH = 7 ; basique : pH > 7
#   Le pH s'écrit avec autant de DÉCIMALES que [H₃O⁺] a de CHIFFRES SIGNIFICATIFS
#   pH diminue de 1  <=>  [H₃O⁺] multipliée par 10
# Niveau : Terminale spécialité
# Environnement : Thonny (ou EduPython) / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel) : ~40-50 images/s même sous
#     Thonny (seuls les éléments qui bougent sont redessinés)
#   - Échelle de pH colorée, alignée sur les puissances de 10 de [H₃O⁺] et [HO⁻]
#   - Deux solutions A et B (curseurs animés) : comparaison des concentrations
#   - Béchers "microscopiques" : nombre d'ions H₃O⁺ proportionnel à [H₃O⁺]
#   - Diagramme en barres (échelle log) de [H₃O⁺] et [HO⁻] pour la solution A
#   - Panneau de calcul : chiffres significatifs, encadrement, nature de la solution
#   - Sliders pH(A) et pH(B), choix du nombre de décimales, boutons pH − 1 / pH + 1
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.transforms import Bbox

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

PH_A_INIT, PH_B_INIT = 2.60, 4.00
KE = 1.0e-14                    # produit ionique de l'eau à 25 °C
N0 = 6                          # ions dessinés dans le bécher le moins concentré
NMAX = 450                      # nombre maximal d'ions dessinés
COUL_A, COUL_B = '#f1c40f', '#22d3ee'
COUL_H3O, COUL_HO = '#f39c12', '#3498db'
# Couleurs de l'indicateur universel (approximation)
CMAP_PH = mpl.colors.LinearSegmentedColormap.from_list('pH', [
    (0 / 14, '#e3262b'), (3 / 14, '#f7941d'), (5 / 14, '#f5e026'),
    (7 / 14, '#3cb44b'), (9 / 14, '#1aa6a6'), (11 / 14, '#2b4cc4'),
    (14 / 14, '#5b2a9e')])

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
fig.suptitle(r"pH et concentration en ions oxonium :   $pH = -\log\,[H_3O^+]$"
             r"     $\Leftrightarrow$     $[H_3O^+] = 10^{-pH}$",
             fontsize=15, fontweight='bold', color='white')
anim = Animateur(fig)

ax_ech   = fig.add_axes([0.03, 0.66, 0.65, 0.25])
ax_bar   = fig.add_axes([0.06, 0.07, 0.17, 0.50])
ax_bech  = fig.add_axes([0.27, 0.04, 0.41, 0.58])
ax_info  = fig.add_axes([0.70, 0.33, 0.28, 0.60])
ax_slA   = fig.add_axes([0.75, 0.25, 0.19, 0.03])
ax_slB   = fig.add_axes([0.75, 0.20, 0.19, 0.03])
ax_radio = fig.add_axes([0.71, 0.02, 0.12, 0.13])
ax_moins = fig.add_axes([0.85, 0.105, 0.12, 0.06])
ax_plus  = fig.add_axes([0.85, 0.03, 0.12, 0.06])


def styler_slider(axs, label, vmin, vmax, vinit, col):
    axs.set_facecolor('#20204a')
    s = Slider(axs, label, vmin, vmax, valinit=vinit, color=col,
               initcolor='none', valfmt='%.3f')
    s.label.set_color('white'); s.label.set_fontsize(11)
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


sl_A = styler_slider(ax_slA, "pH de A", 0.0, 14.0, PH_A_INIT, COUL_A)
sl_B = styler_slider(ax_slB, "pH de B", 0.0, 14.0, PH_B_INIT, COUL_B)
anim.curseur(sl_A); anim.curseur(sl_B)
btn_moins = styler_bouton(ax_moins, "pH(A) − 1")
btn_plus  = styler_bouton(ax_plus,  "pH(A) + 1")

ax_radio.set_facecolor('#141430')
for sp in ax_radio.spines.values(): sp.set_edgecolor('#2a2a55')
radio = sans_blit(RadioButtons, ax_radio, ["1 décimale", "2 décimales", "3 décimales"],
                  active=1, activecolor='#2ecc71')
for lab in radio.labels:
    lab.set_color('white'); lab.set_fontsize(10)
ax_radio.set_title("Précision du pH", fontsize=10, color='#2ecc71')

# ============================================================
# SETUP AXES
# ============================================================


def panneau(axp, titre, y_titre=0.95):
    axp.set_xlim(0, 1); axp.set_ylim(0, 1); axp.axis('off')
    axp.add_patch(FancyBboxPatch((0.015, 0.0), 0.975, 0.98,
                  boxstyle="round,pad=0.0,rounding_size=0.03",
                  transform=axp.transAxes, facecolor='#000000', alpha=0.25,
                  edgecolor='none', zorder=0))
    axp.add_patch(FancyBboxPatch((0.005, 0.015), 0.975, 0.98,
                  boxstyle="round,pad=0.0,rounding_size=0.03",
                  transform=axp.transAxes, facecolor='#141430',
                  edgecolor='#2a2a55', lw=1.2, alpha=0.95, zorder=1))
    axp.text(0.5, y_titre, titre, ha='center', va='center', color='#2ecc71',
             fontsize=12, fontweight='bold', transform=axp.transAxes, zorder=3)


def setup_axes():
    # --- Échelle de pH
    ax_ech.set_xlim(-1.9, 14.4); ax_ech.set_ylim(0, 1); ax_ech.axis('off')
    grad = np.linspace(0, 14, 512).reshape(1, -1)
    ax_ech.imshow(grad, extent=[0, 14, 0.50, 0.72], aspect='auto',
                  cmap=CMAP_PH, vmin=0, vmax=14, zorder=1)
    ax_ech.add_patch(Rectangle((0, 0.50), 14, 0.22, fill=False,
                               ec='#ffffff', lw=0.8, alpha=0.4, zorder=2))
    for k in range(15):
        ax_ech.plot([k, k], [0.47, 0.50], color='#8f8cae', lw=0.8)
        ax_ech.text(k, 0.40, str(k), ha='center', va='center', fontsize=10,
                    color='white', fontweight='bold' if k == 7 else 'normal')
        ax_ech.text(k, 0.22, rf"$10^{{{-k}}}$", ha='center', va='center',
                    fontsize=10, color=COUL_H3O)
        ax_ech.text(k, 0.06, rf"$10^{{{k - 14}}}$", ha='center', va='center',
                    fontsize=10, color=COUL_HO)
    ax_ech.text(-0.5, 0.40, "pH", ha='right', va='center', fontsize=11,
                color='white', fontweight='bold')
    ax_ech.text(-0.5, 0.22, r"$[H_3O^+]$", ha='right', va='center', fontsize=11,
                color=COUL_H3O)
    ax_ech.text(-0.5, 0.06, r"$[HO^-]$", ha='right', va='center', fontsize=11,
                color=COUL_HO)
    ax_ech.text(14.35, 0.14, "mol/L", ha='right', va='center', fontsize=8,
                color='#8f8cae')
    ax_ech.text(3.5, 0.95, "ACIDE   [H₃O⁺] > [HO⁻]", ha='center', fontsize=10,
                color='#ff8a80', va='center')
    ax_ech.text(7.0, 0.95, "NEUTRE", ha='center', fontsize=10,
                color='#7ee08a', va='center')
    ax_ech.text(10.5, 0.95, "BASIQUE   [H₃O⁺] < [HO⁻]", ha='center',
                fontsize=10, color='#8fb4ff', va='center')
    ax_ech.plot([7, 7], [0.50, 0.90], color='white', lw=0.8, ls=':', alpha=0.6)

    # --- Diagramme en barres (échelle logarithmique)
    ax_bar.set_facecolor('#0d0d2b')
    ax_bar.set_yscale('log')
    ax_bar.set_ylim(1e-15, 10); ax_bar.set_xlim(-0.7, 1.7)
    ax_bar.set_xticks([0, 1])
    ax_bar.set_xticklabels([r"$[H_3O^+]$", r"$[HO^-]$"], fontsize=11)
    ax_bar.set_yticks([10.0 ** (-k) for k in range(0, 15, 2)])
    ax_bar.tick_params(labelsize=8)
    ax_bar.set_ylabel("concentration (mol/L) - échelle log", fontsize=9)
    ax_bar.set_title("Solution A", fontsize=11, color=COUL_A)
    ax_bar.grid(True, axis='y', alpha=0.15, color='#ffffff', lw=0.6)
    for sp in ax_bar.spines.values(): sp.set_edgecolor('#2a2a55')
    ax_bar.axhline(1e-7, color='white', lw=0.8, ls='--', alpha=0.4)
    ax_bar.text(1.68, 1.6e-7, "10⁻⁷ (neutre)", ha='right', fontsize=7,
                color='#aaa')

    # --- Béchers
    ax_bech.set_xlim(0, 1); ax_bech.set_ylim(0, 1); ax_bech.axis('off')
    panneau(ax_info, "Le calcul")


setup_axes()

# ============================================================
# ÉTAT
# ============================================================

rng = np.random.default_rng(1)
BECHERS = {'A': (0.06, 0.44), 'B': (0.56, 0.94)}   # abscisses gauche / droite
Y_BAS, Y_HAUT = 0.10, 0.66                         # fond et surface du liquide


def positions_initiales(x0, x1):
    return np.column_stack([rng.uniform(x0 + 0.02, x1 - 0.02, NMAX),
                            rng.uniform(Y_BAS + 0.02, Y_HAUT - 0.02, NMAX)])


etat = {
    'pA': PH_A_INIT, 'pB': PH_B_INIT,       # valeurs affichées (animées)
    'N': 2,                                 # nombre de décimales du pH
    'pos': {k: positions_initiales(*v) for k, v in BECHERS.items()},
}

# ============================================================
# CRÉATION DES ÉLÉMENTS
# ============================================================


def creer_elements():
    el = {}
    # Curseurs sur l'échelle
    for nom, col in (('A', COUL_A), ('B', COUL_B)):
        el['trait' + nom], = ax_ech.plot([], [], color=col, lw=2.5, zorder=4)
        el['tri' + nom], = ax_ech.plot([], [], 'v', color=col, ms=13,
                                       markeredgecolor='white', zorder=5)
        el['lab' + nom] = ax_ech.text(0, 0.83, nom, ha='center', va='center',
                                      fontsize=11, fontweight='bold', color=col)
    # Barres
    el['bars'] = ax_bar.bar([0, 1], [1e-7, 1e-7], bottom=1e-15, width=0.6,
                            color=[COUL_H3O, COUL_HO], alpha=0.85,
                            edgecolor='white', lw=0.8)
    el['comp'] = ax_bar.text(0.5, 3e-15, "", ha='center', va='bottom',
                             fontsize=22, fontweight='bold', color='white')
    # Béchers
    for nom, (x0, x1) in BECHERS.items():
        col = COUL_A if nom == 'A' else COUL_B
        el['liq' + nom] = Rectangle((x0, Y_BAS), x1 - x0, Y_HAUT - Y_BAS,
                                    color='#3cb44b', alpha=0.55, zorder=1)
        ax_bech.add_patch(el['liq' + nom])
        ax_bech.plot([x0 - 0.01, x0, x0, x1, x1, x1 + 0.01],
                     [0.80, 0.78, Y_BAS - 0.01, Y_BAS - 0.01, 0.78, 0.80],
                     color='#d0d0e0', lw=2.5, zorder=3)
        el['pts' + nom] = ax_bech.scatter([], [], s=26, color=COUL_H3O,
                                          edgecolors='white', linewidths=0.4,
                                          zorder=2)
        el['tit' + nom] = ax_bech.text((x0 + x1) / 2, 0.83, "", ha='center',
                                       va='center', fontsize=12, color=col,
                                       fontweight='bold')
        el['nb' + nom] = ax_bech.text((x0 + x1) / 2, 0.04, "", ha='center',
                                      va='center', fontsize=10, color='#b9b6d6')
    el['ratio'] = ax_bech.text(0.5, 0.96, "", ha='center', va='center',
                               fontsize=13, color='white', fontweight='bold')
    ax_bech.text(0.5, 0.905, "●  = ion H₃O⁺ (vue symbolique)", ha='center',
                 fontsize=9, color=COUL_H3O, alpha=0.8)
    # Panneau de calcul
    T = dict(transform=ax_info.transAxes, zorder=3, va='center', fontsize=12)
    el['info'] = [ax_info.text(0.06, 0.87 - 0.065 * i, "", **T) for i in range(13)]
    return el


elems = creer_elements()
# Mobiles : redessinés à chaque image ; lents : seulement quand ils changent
anim.ajouter(elems['traitA'], elems['triA'], elems['labA'],
             elems['traitB'], elems['triB'], elems['labB'],
             *elems['bars'], elems['ptsA'], elems['ptsB'], elems['liqA'], elems['liqB'])
anim.ajouter(elems['comp'], elems['titA'], elems['titB'], elems['nbA'], elems['nbB'],
             elems['ratio'], *elems['info'], lent=True)

# ============================================================
# CALLBACKS / LOGIQUE
# ============================================================


def virgule(x, n):
    return f"{x:.{n}f}".replace('.', ',')


def sci(c, n):
    """c écrit en notation scientifique avec n chiffres significatifs (mathtext)."""
    mant, ex = f"{c:.{n - 1}e}".split('e')
    mant = mant.replace('.', '{,}')
    return rf"${mant}\times10^{{{int(ex)}}}$"


def ratio_txt(r):
    if 0.01 <= r < 1000:
        return f"{r:.3g}".replace('.', ',')
    return sci(r, 2)


def moins_un(event):
    sl_A.set_val(max(0.0, sl_A.val - 1.0))


def plus_un(event):
    sl_A.set_val(min(14.0, sl_A.val + 1.0))


def choisir_decimales(label):
    etat['N'] = int(label[0])


btn_moins.on_clicked(moins_un)
btn_plus.on_clicked(plus_un)
radio.on_clicked(choisir_decimales)

# ============================================================
# UPDATE
# ============================================================


def remplir_info(pH_A, pH_B, N):
    c = 10 ** (-pH_A)
    d = 0.5 * 10 ** (-N)
    c_haut, c_bas = 10 ** (-(pH_A - d)), 10 ** (-(pH_A + d))
    ho = KE / c
    if abs(pH_A - 7) < 1e-9:
        nature, col = "NEUTRE : [H₃O⁺] = [HO⁻]", '#7ee08a'
    elif pH_A < 7:
        nature, col = "ACIDE : [H₃O⁺] > [HO⁻]", '#ff8a80'
    else:
        nature, col = "BASIQUE : [H₃O⁺] < [HO⁻]", '#8fb4ff'
    dpH = pH_B - pH_A
    r = 10 ** dpH
    lignes = [
        ("SOLUTION A", COUL_A, 'bold'),
        (f"pH = {virgule(pH_A, N)}     ({N} décimale{'s' * (N > 1)})", 'white', 'normal'),
        (r"$[H_3O^+] = 10^{-pH}$ = " + sci(c, N) + " mol/L", COUL_H3O, 'bold'),
        (f"   → {N} chiffre{'s' * (N > 1)} significatif{'s' * (N > 1)}", '#b9b6d6', 'normal'),
        (f"pH entre {virgule(pH_A - d, N + 1)} et {virgule(pH_A + d, N + 1)} :", '#8f8cae', 'normal'),
        ("   [H₃O⁺] entre " + sci(c_bas, N + 1) + " et " + sci(c_haut, N + 1), '#8f8cae', 'normal'),
        (r"$[HO^-] = K_e\,/\,[H_3O^+]$ = " + sci(ho, N) + " mol/L", COUL_HO, 'normal'),
        (nature, col, 'bold'),
        ("", 'white', 'normal'),
        ("COMPARAISON A / B", COUL_B, 'bold'),
        (f"pH(B) − pH(A) = {virgule(dpH, N)}", 'white', 'normal'),
        (r"$[H_3O^+]_A\,/\,[H_3O^+]_B = 10^{pH_B - pH_A}$ ≈ " + ratio_txt(r), 'white', 'normal'),
        ("Règle : pH − 1   ⇔   [H₃O⁺] × 10", '#2ecc71', 'bold'),
    ]
    for txt, (s, col, fw) in zip(elems['info'], lignes):
        txt.set_text(s); txt.set_color(col); txt.set_fontweight(fw)


def update(dt):
    el = elems
    N = etat['N']
    cible_A, cible_B = round(sl_A.val, N), round(sl_B.val, N)
    # Les valeurs affichées rejoignent les cibles en douceur
    k = 1 - np.exp(-5.0 * dt)
    for cle, cible in (('pA', cible_A), ('pB', cible_B)):
        etat[cle] += k * (cible - etat[cle])
        if abs(cible - etat[cle]) < 1e-4:
            etat[cle] = cible
    pA, pB = etat['pA'], etat['pB']

    # --- Curseurs et barres : seulement s'ils ont bougé
    if (pA, pB) != etat.get('dessine'):
        etat['dessine'] = (pA, pB)
        for nom, p in (('A', pA), ('B', pB)):
            el['trait' + nom].set_data([p, p], [0.48, 0.74])
            el['tri' + nom].set_data([p], [0.775])
            el['lab' + nom].set_position((p, 0.86))
        cH, cHO = 10 ** (-pA), KE / 10 ** (-pA)
        el['bars'][0].set_height(cH - 1e-15)
        el['bars'][1].set_height(cHO - 1e-15)
    el['comp'].set_text('>' if cible_A < 7 else ('<' if cible_A > 7 else '='))

    # --- Béchers : nombre d'ions proportionnel à [H₃O⁺]
    r = 10 ** (pB - pA)                       # [H3O+]_A / [H3O+]_B (animé)
    n = {'A': N0 * max(r, 1.0), 'B': N0 * max(1.0 / r, 1.0)}
    rc = 10 ** (cible_B - cible_A)            # rapport final
    n_final = {'A': N0 * max(rc, 1.0), 'B': N0 * max(1.0 / rc, 1.0)}
    agitation = 0.015 * np.sqrt(dt)           # mouvement brownien
    for nom, p, pc in (('A', pA, cible_A), ('B', pB, cible_B)):
        x0, x1 = BECHERS[nom]
        P = etat['pos'][nom]
        P += rng.normal(0, agitation, P.shape)
        P[:, 0] = np.clip(P[:, 0], x0 + 0.015, x1 - 0.015)
        P[:, 1] = np.clip(P[:, 1], Y_BAS + 0.015, Y_HAUT - 0.015)
        k = int(round(min(n[nom], NMAX)))
        el['pts' + nom].set_offsets(P[:k])
        el['liq' + nom].set_color(CMAP_PH(np.clip(p, 0, 14) / 14))
        el['tit' + nom].set_text(f"Solution {nom}   pH = {virgule(pc, N)}")
        nf = n_final[nom]
        if nf > NMAX:
            el['nb' + nom].set_text(f"≈ {ratio_txt(nf)} ions : {NMAX} dessinés")
        else:
            el['nb' + nom].set_text(f"{int(round(nf))} ions dessinés")

    if abs(cible_B - cible_A) < 1e-9:
        el['ratio'].set_text("A et B ont la même concentration en ions H₃O⁺")
    elif rc > 1:
        el['ratio'].set_text(f"A contient ≈ {ratio_txt(rc)} fois PLUS d'ions H₃O⁺ que B")
    else:
        el['ratio'].set_text(f"A contient ≈ {ratio_txt(1 / rc)} fois MOINS d'ions H₃O⁺ que B")

    remplir_info(cible_A, cible_B, N)

# ============================================================
# LANCEMENT
# ============================================================


anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Placez A à pH = 3 et B à pH = 4, puis cliquez sur "pH(A) − 1" : par combien
#    est multiplié le nombre d'ions H₃O⁺ dans A ? Et après un deuxième clic ?
# 2. Sur l'échelle, lisez [H₃O⁺] sous chaque valeur entière du pH : quel lien
#    entre le pH et l'exposant de la puissance de 10 ?
# 3. Vérification à la main (exercice 2 du cours) : [H₃O⁺] = 2,5×10⁻³ mol/L.
#    pH = −log(2,5×10⁻³) = −log(2,5) + 3 = −0,40 + 3 = 2,60
#    Réglez pH(A) = 2,60 et vérifiez la concentration affichée.
# 4. Chiffres significatifs : passez de "2 décimales" à "1 décimale" pour
#    pH = 2,6 : comment évolue l'encadrement de [H₃O⁺] ? Pourquoi écrire pH = 2,6
#    serait-il une perte de précision pour une concentration à 2 CS ?
# 5. Pluies acides (exercice 7) : A à pH = 4,2 et B à pH = 5,6.
#    rapport = 10^(5,6 − 4,2) = 10^1,4 ≈ 25 : vérifiez sur l'animation.
# 6. Placez A à pH = 7 : que valent [H₃O⁺] et [HO⁻] ? Puis à pH = 10 : la
#    solution contient-elle encore des ions H₃O⁺ ?

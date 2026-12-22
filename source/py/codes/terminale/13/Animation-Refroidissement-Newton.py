# ============================================================
# LOI DE NEWTON — Refroidissement / Rechauffement
# T(t) = T_ext + (T0 - T_ext) * exp(-t / tau)
# Niveau : Terminale, STL, Prepa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide (décor construit une seule fois),
#   flèche de transfert thermique, pistes d'exploration
# ============================================================
#
# LOI : dT/dt = -k * (T - T_ext)
#   => T(t) = T_ext + (T0 - T_ext) * exp(-k*t)
#   => T(t) = T_ext + (T0 - T_ext) * exp(-t/tau)
#   tau = 1/k : constante de temps (s)
#
# Signification de tau :
#   A t = tau  : T - T_ext = (T0 - T_ext) / e  (~37% restant)
#   A t = 5tau : equilibre atteint a ~1%
#
# FONCTIONNALITES :
#   - Animation fluide (blitting, temps réel)
#   - Sliders : T0, T_ext, tau, t_max
#   - Animation de la courbe T(t)
#   - Affichage de la tangente en t=0 (pente = -(T0-T_ext)/tau)
#   - Marqueur t=tau, t=2tau, t=5tau
#   - Panneau numerique
#   - Courbe de la derivee dT/dt
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

DUREE_BALAYAGE = 15.0   # durée réelle (s) pour parcourir toute la courbe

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
            demande = getattr(a, '_demande', False)   # texte redemandé par un Calque
            a._demande = False
            suivi = self._txt.get(id(a))
            if suivi is None:
                self._txt[id(a)] = [voulu, t, voulu]
                continue
            if voulu != suivi[0] or demande:   # (retour à la valeur affichée :
                suivi[2] = voulu               #  la valeur en attente est oubliée)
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


class Calque:
    """Dessins qui changent avec les réglages, SANS effacer l'axe (pas de cla()) :
    à chaque mise à jour on réutilise les mêmes traits, flèches et textes,
    et l'animateur ne redessine que ce qui a changé.
    Utilisation :  c.debut() ; c.ligne(...) ; c.fleche(...) ; c.texte(...) ; c.fin()"""
    ALIAS = {'lw': 'linewidth', 'ls': 'linestyle', 'ms': 'markersize',
             'mew': 'markeredgewidth', 'mec': 'markeredgecolor', 'c': 'color'}

    def __init__(self, anim, ax):
        self.anim, self.ax = anim, ax
        self.res = {'ligne': [], 'fleche': [], 'texte': [], 'polygone': []}
        self.i = {k: 0 for k in self.res}

    def debut(self):
        self.i = {k: 0 for k in self.res}

    def fin(self):
        """Cache les éléments de la réserve qui n'ont pas servi cette fois."""
        for genre, liste in self.res.items():
            for a in liste[self.i[genre]:]:
                if a.get_visible():
                    a.set_visible(False)

    def _prendre(self, genre, creer):
        liste, k = self.res[genre], self.i[genre]
        self.i[genre] += 1
        if k == len(liste):
            a = creer()
            liste.append(a)
            self.anim.ajouter(a)
        a = liste[k]
        if not a.get_visible():
            a.set_visible(True)
        return a

    @staticmethod
    def _inchange(a, *args, **kw):
        """Vrai si l'élément a déjà exactement ces réglages (rien à refaire)."""
        sig = repr([np.asarray(v).tobytes() if isinstance(v, (list, tuple, np.ndarray))
                    else v for v in args] +
                   sorted((k, id(v) if k == 'transform' else repr(v)) for k, v in kw.items()))
        if getattr(a, '_sig_calque', None) == sig:
            return True
        a._sig_calque = sig
        return False

    def _kw(self, kw):
        return {self.ALIAS.get(k, k): v for k, v in kw.items()}

    def ligne(self, x, y, fmt=None, **kw):
        """Équivalent de ax.plot(x, y, fmt, **kw) (fmt : 'o', 'x', '--', 'o-'...)."""
        a = self._prendre('ligne', lambda: self.ax.plot([], [])[0])
        if self._inchange(a, x, y, fmt, **kw):
            return a
        p = dict(color='white', linewidth=1.5, linestyle='-', alpha=None, marker='None',
                 markersize=6, markeredgewidth=1.0, zorder=2, transform=self.ax.transData,
                 markerfacecolor='auto', markeredgecolor='auto')
        if fmt:
            for m in 'ox^vDs+*.|d':
                if m in fmt:
                    p['marker'] = m
            p['linestyle'] = ('--' if '--' in fmt else ':' if ':' in fmt else
                              '-' if '-' in fmt else 'None')
        p.update(self._kw(kw))
        if 'color' in p and 'markerfacecolor' not in self._kw(kw):
            p['markerfacecolor'] = p['color']
        if 'color' in p and 'markeredgecolor' not in self._kw(kw):
            p['markeredgecolor'] = p['color']
        a.set_data(np.atleast_1d(x), np.atleast_1d(y))
        a.update(p)
        return a

    def hligne(self, y, **kw):
        """Équivalent de ax.axhline(y)."""
        return self.ligne([0, 1], [y, y], transform=self.ax.get_yaxis_transform(), **kw)

    def vligne(self, x, **kw):
        """Équivalent de ax.axvline(x)."""
        return self.ligne([x, x], [0, 1], transform=self.ax.get_xaxis_transform(), **kw)

    def fleche(self, x0, y0, x1, y1, style='->', color='white', lw=1.5, taille=12,
               ls='-', alpha=None, zorder=4):
        """Flèche de (x0, y0) vers (x1, y1) (remplace ax.annotate("", ...))."""
        def creer():
            f = mpl.patches.FancyArrowPatch((0, 0), (1, 1), shrinkA=0, shrinkB=0)
            self.ax.add_patch(f)
            return f
        a = self._prendre('fleche', creer)
        if self._inchange(a, x0, y0, x1, y1, style, color, lw, taille, ls, alpha, zorder):
            return a
        a.set_positions((x0, y0), (x1, y1))
        a.set_arrowstyle(style)
        a.set_mutation_scale(taille)
        a.set_color(color); a.set_linewidth(lw); a.set_linestyle(ls)
        a.set_alpha(alpha); a.set_zorder(zorder)
        return a

    def polygone(self, xy, facecolor='white', edgecolor='none', lw=0.0, alpha=None,
                 zorder=2):
        """Polygone plein (remplace fill_between, Rectangle, Polygon...)."""
        def creer():
            p = mpl.patches.Polygon([[0, 0]], closed=True)
            self.ax.add_patch(p)
            return p
        a = self._prendre('polygone', creer)
        if self._inchange(a, np.asarray(xy, dtype=float), facecolor, edgecolor, lw, alpha,
                          zorder):
            return a
        a.set_xy(np.asarray(xy, dtype=float))
        a.set_facecolor(facecolor); a.set_edgecolor(edgecolor)
        a.set_linewidth(lw); a.set_alpha(alpha); a.set_zorder(zorder)
        return a

    def rectangle(self, x, y, l, h, **kw):
        return self.polygone([[x, y], [x + l, y], [x + l, y + h], [x, y + h]], **kw)

    def texte(self, x, y, s, **kw):
        """Équivalent de ax.text(x, y, s, **kw)."""
        a = self._prendre('texte', lambda: self.ax.text(0, 0, ""))
        if self._inchange(a, x, y, s, **kw):
            return a
        p = dict(color='white', fontsize=mpl.rcParams['font.size'], fontweight='normal',
                 ha='left', va='baseline', rotation=0, alpha=None, zorder=3,
                 transform=self.ax.transData, fontstyle='normal',
                 fontfamily=mpl.rcParams['font.family'])
        kw = dict(kw)
        if 'style' in kw: kw['fontstyle'] = kw.pop('style')
        if 'family' in kw: kw['fontfamily'] = kw.pop('family')
        bbox = kw.pop('bbox', None)
        p.update(self._kw(kw))
        a.set_position((x, y))
        a.set_text(s)
        a._demande = True
        a.update(p)
        a.set_bbox(bbox)
        return a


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
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.05, right=0.99,
                       top=0.92, bottom=0.22,
                       wspace=0.32, hspace=0.40)

ax_sol    = fig.add_subplot(gs[:, 0])    # schema becher
ax_courbe = fig.add_subplot(gs[0, 1:])  # courbe T(t)
ax_deriv  = fig.add_subplot(gs[1, 1])   # courbe dT/dt
ax_info   = fig.add_subplot(gs[1, 2])   # panneau numerique

# Sliders
ax_sT0   = fig.add_axes([0.20, 0.18, 0.22, 0.025])
ax_sText = fig.add_axes([0.20, 0.13, 0.22, 0.025])
ax_stau  = fig.add_axes([0.20, 0.08, 0.22, 0.025])
ax_stmax = fig.add_axes([0.20, 0.03, 0.22, 0.025])

for ax_s in [ax_sT0, ax_sText, ax_stau, ax_stmax]:
    ax_s.set_facecolor('#0d0d20')

sl_T0   = Slider(ax_sT0,   'T initiale T0 (C)',  0,   200, valinit=90,  valstep=1,   color='#e74c3c')
sl_Text = Slider(ax_sText, 'T ambiante T_ext (C)', -20, 100, valinit=20,  valstep=1,   color='#3498db')
sl_tau  = Slider(ax_stau,  'Constante tau (s)',   10,  600, valinit=120, valstep=10,  color='#f39c12')
sl_tmax = Slider(ax_stmax, 'Duree affichee (s)', 60, 3000, valinit=600, valstep=60,  color='#2ecc71')

for sl in [sl_T0, sl_Text, sl_tau, sl_tmax]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

# Bouton reset
ax_rst = fig.add_axes([0.47, 0.06, 0.07, 0.06])
btn_rst = sans_blit(Button, ax_rst, 'Reset', color='#1a1a2e', hovercolor='#2a2a4e')
btn_rst.label.set_color('white')

etat = {'t_anim': 0.0, 'p': None, 'el': {}, 'mobiles': []}

# ============================================================
# DÉCOR FIXE DU BÉCHER
# ============================================================

ax_sol.set_facecolor('#060612')
ax_sol.set_xlim(0, 10); ax_sol.set_ylim(0, 14)
ax_sol.axis('off')
ax_sol.set_title("Schema de la solution", fontsize=10, color='white', pad=5)
ax_sol.add_patch(patches.Polygon([(2,1),(2,9),(3,9),(3,1.5),(7,1.5),(7,9),(8,9),(8,1)],
                                 closed=False, fill=False, edgecolor='#7f8c8d', lw=2.5))
ax_sol.add_patch(patches.Rectangle((5.5, 2), 0.5, 5.5, color='#ecf0f1', alpha=0.9, zorder=3))
c_sol = Calque(anim, ax_sol)
c_info = Calque(anim, ax_info)
ax_info.axis('off')
ax_info.set_title("Grandeurs caracteristiques", fontsize=9, color='#f1c40f', pad=4)
ax_info.text(0.50, 0.04, "T(t) = T_ext + (T0-T_ext).exp(-t/tau)", transform=ax_info.transAxes,
             fontsize=7.5, color='#f1c40f', ha='center',
             bbox=dict(boxstyle='round', facecolor='#1a1800', edgecolor='#f1c40f', alpha=0.85))

# ============================================================
# COURBES (reconstruites quand un réglage change)
# ============================================================

def style(ax, titre_ax, xlabel, ylabel, taille=8):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=taille - 1)
    ax.grid(True, alpha=0.15, color='#333')
    for sp in ax.spines.values():
        sp.set_edgecolor('#333')
    ax.set_xlabel(xlabel, fontsize=taille + 1, color='#aaa')
    ax.set_ylabel(ylabel, fontsize=taille + 1, color='#aaa')
    ax.set_title(titre_ax, fontsize=taille + 1, color='white', pad=4)

def construire(val=None):
    T0, T_ext, tau, t_max = sl_T0.val, sl_Text.val, sl_tau.val, sl_tmax.val
    etat['p'] = (T0, T_ext, tau, t_max)
    if etat['t_anim'] > t_max:
        etat['t_anim'] = 0.0
    el = {}
    t_arr = np.linspace(0, t_max, 500)
    T_arr = T_ext + (T0 - T_ext) * np.exp(-t_arr / tau)
    etat['t_arr'], etat['T_arr'] = t_arr, T_arr

    ax_courbe.cla()
    style(ax_courbe, "T(t) = T_ext + (T0 - T_ext) * exp(-t/tau)   —   Loi de Newton",
          "Temps t (s)", "Temperature T (C)")
    ax_courbe.set_xlim(0, t_max)
    T_min, T_max = min(T0, T_ext) - 5, max(T0, T_ext) + 10
    ax_courbe.set_ylim(T_min, T_max)
    ax_courbe.plot(t_arr, T_arr, color='#555', lw=1.5, linestyle='--', alpha=0.6,
                   label="T(t) theorique")
    el['prog'], = ax_courbe.plot([], [], color='#e74c3c', lw=2.5, label="T(t) anime")
    ax_courbe.axhline(y=T_ext, color='#3498db', lw=1.5, linestyle='--', alpha=0.8,
                      label=f"T_ext = {T_ext:.0f} C")
    pente = -(T0 - T_ext) / tau
    t_tang = np.array([0, min(tau*1.5, t_max)])
    ax_courbe.plot(t_tang, T0 + pente * t_tang, color='#f1c40f', lw=1.5, linestyle='-.',
                   alpha=0.7, label=f"Tangente en t=0  (pente={pente:.2f} C/s)")
    for mult, col, label in [(1, '#2ecc71', 'tau'), (2, '#9b59b6', '2tau'), (5, '#e67e22', '5tau')]:
        t_m = mult * tau
        if t_m <= t_max:
            T_m = T_ext + (T0 - T_ext) * np.exp(-mult)
            ax_courbe.plot(t_m, T_m, 'D', color=col, markersize=9, zorder=5)
            ax_courbe.plot([t_m, t_m], [T_min, T_m], color=col, lw=1, linestyle=':', alpha=0.6)
            ax_courbe.text(t_m + t_max*0.01, T_m + 1.5, label, color=col, fontsize=8)
    el['pt'], = ax_courbe.plot([], [], 'o', color='white', markersize=11, zorder=6)
    ax_courbe.legend(fontsize=7.5, facecolor='#0d0d20', labelcolor='white',
                     edgecolor='#333', loc='upper right')

    ax_deriv.cla()
    style(ax_deriv, "Vitesse de refroidissement dT/dt", "t (s)", "dT/dt (C/s)", 7)
    dT_dt = -(T0 - T_ext) / tau * np.exp(-t_arr / tau)
    ax_deriv.set_xlim(0, t_max)
    ax_deriv.plot(t_arr, dT_dt, color='#9b59b6', lw=2)
    ax_deriv.axhline(y=0, color='#555', lw=1)
    ax_deriv.text(t_max*0.6, dT_dt[0]*0.7, f"dT/dt(0) = {dT_dt[0]:.3f} C/s",
                  color='#9b59b6', fontsize=8)
    el['pt_d'], = ax_deriv.plot([], [], 'o', color='white', markersize=9, zorder=5)

    mobiles = list(el.values())
    anim.remplacer(etat['mobiles'], mobiles)
    etat['el'], etat['mobiles'] = el, mobiles

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    T0, T_ext, tau, t_max = etat['p']
    el = etat['el']
    etat['t_anim'] = (etat['t_anim'] + dt * t_max / DUREE_BALAYAGE) % t_max
    t_cur = etat['t_anim']
    T_cur = T_ext + (T0 - T_ext) * np.exp(-t_cur / tau)
    dT_cur = -(T0 - T_ext) / tau * np.exp(-t_cur / tau)

    i = np.searchsorted(etat['t_arr'], t_cur, side='right')
    el['prog'].set_data(etat['t_arr'][:i], etat['T_arr'][:i])
    el['pt'].set_data([t_cur], [T_cur])
    el['pt_d'].set_data([t_cur], [dT_cur])

    # Bécher
    c = c_sol
    c.debut()
    t_min, t_maxT = min(T0, T_ext) - 5, max(T0, T_ext) + 5
    frac = max(0, min(1, (T_cur - t_min) / max(t_maxT - t_min, 1)))
    col_liq = '#{:02x}{:02x}{:02x}'.format(int(30 + 200*frac), int(100 - 60*frac),
                                           int(220 - 180*frac))
    c.rectangle(3, 1.5, 4, 6, facecolor=col_liq, alpha=0.45, zorder=1)
    if T_cur > 95:                                  # ébullition proche
        rng = np.random.RandomState(int(t_cur * 4) % 1000)
        for _ in range(int((T_cur - 95) / 2) + 1):
            bx, by = rng.uniform(3.2, 6.8), rng.uniform(2, 7)
            th = np.linspace(0, 2*np.pi, 12)
            c.polygone(np.column_stack([bx + 0.12*np.cos(th), by + 0.12*np.sin(th)]),
                       facecolor='white', alpha=0.4, zorder=2)
        for k in range(5):
            vx = 3.5 + k * 0.7
            c.ligne([vx, vx+0.3], [9, 10.5], color='#dfe6e9', lw=1.5, alpha=0.4)
    t_frac = max(0.02, min(0.98, frac))
    c.rectangle(5.6, 2.1, 0.3, 5.3*t_frac, facecolor='#e74c3c', alpha=0.9, zorder=4)
    c.texte(5, 0.4, f"T = {T_cur:.1f} C", ha='center', color='#f1c40f', fontsize=11,
            fontweight='bold', bbox=dict(boxstyle='round', facecolor='#1a1800',
                                         edgecolor='#f1c40f', alpha=0.9))
    c.texte(5, 10.5, f"T_ext = {T_ext:.0f} C", ha='center', color='#3498db', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='#001830', edgecolor='#3498db', alpha=0.8))
    # Transfert thermique : du plus chaud vers le plus froid
    if T_cur > T_ext + 1:
        c.fleche(2.2, 5.5, 0.6, 5.5, color='#e74c3c', lw=2.5, taille=16)
        c.texte(1.4, 6.1, "Q", color='#e74c3c', fontsize=10, fontweight='bold', ha='center')
        c.texte(1.4, 4.6, "cede a\nl'exterieur", color='#e74c3c', fontsize=7, ha='center',
                va='center')
    elif T_cur < T_ext - 1:
        c.fleche(0.6, 5.5, 2.2, 5.5, color='#3498db', lw=2.5, taille=16)
        c.texte(1.4, 6.1, "Q", color='#3498db', fontsize=10, fontweight='bold', ha='center')
        c.texte(1.4, 4.6, "recu de\nl'exterieur", color='#3498db', fontsize=7, ha='center',
                va='center')
    c.fin()

    # Panneau numérique
    c = c_info
    c.debut()
    T_tau = T_ext + (T0 - T_ext) / np.e
    lignes = [
        ("T initiale T0",    f"{T0:.1f} C",           '#e74c3c'),
        ("T ambiante T_ext", f"{T_ext:.1f} C",         '#3498db'),
        ("Constante tau",    f"{tau:.0f} s",            '#f39c12'),
        ("",                 "",                        'white'),
        ("t actuel",         f"{t_cur:.1f} s",          'white'),
        ("T(t actuel)",      f"{T_cur:.2f} C",          '#e74c3c'),
        ("dT/dt actuel",     f"{dT_cur:.4f} C/s",       '#9b59b6'),
        ("",                 "",                        'white'),
        ("T(tau) = T_ext+(T0-T_ext)/e", f"{T_tau:.2f} C", '#2ecc71'),
        ("Demi-vie tau.ln2", f"{tau*np.log(2):.1f} s",  '#e67e22'),
        ("Equilibre (5*tau)", f"{5*tau:.0f} s",          '#f39c12'),
    ]
    y = 0.95; pas = 0.082
    Tr = ax_info.transAxes
    for (label, val, col) in lignes:
        if label == '':
            y -= pas*0.4; continue
        c.texte(0.02, y, label, transform=Tr, fontsize=7.5, color='#aaa', va='center')
        c.texte(0.98, y, val, transform=Tr, fontsize=8, color=col, va='center',
                fontweight='bold', ha='right')
        y -= pas
    c.fin()

    sens = "refroidissement" if T0 > T_ext else "rechauffement"
    titre.set_text(f"Loi de Newton — {sens}  |  "
                   f"t = {t_cur:.0f} s   T = {T_cur:.1f} C   tau = {tau:.0f} s")

def on_reset(event):
    for sl, v in ((sl_T0, 90), (sl_Text, 20), (sl_tau, 120), (sl_tmax, 600)):
        sl.eventson = False; sl.set_val(v); sl.eventson = True
    etat['t_anim'] = 0.0
    construire()

btn_rst.on_clicked(on_reset)
for sl in [sl_T0, sl_Text, sl_tau, sl_tmax]:
    sl.on_changed(construire)

construire()
anim.ajouter(titre)
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Relevez T à t = tau : vérifiez que T - T_ext = (T0 - T_ext)/e (37 % de l'écart).
# 2. La tangente à l'origine coupe l'asymptote T_ext à t = tau : vérifiez-le.
# 3. Doublez tau : le refroidissement est-il deux fois plus lent ?
# 4. Placez T_ext au-dessus de T0 : que se passe-t-il ? (réchauffement)
# 5. Pourquoi dT/dt est-elle maximale (en valeur absolue) au début ?
#    (le transfert thermique est proportionnel à l'écart T - T_ext)
# 6. Vérification à la main : T0 = 90 °C, T_ext = 20 °C, tau = 120 s
#    T(120 s) = 20 + 70/e ≈ 45,8 °C ;  T(600 s) = 20 + 70.e^-5 ≈ 20,5 °C

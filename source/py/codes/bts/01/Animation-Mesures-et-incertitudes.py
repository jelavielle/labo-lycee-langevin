# ============================================================
# ANIMATION : Mesures et incertitudes — type A, type B, écart normalisé
# Niveau : BTS CIEL (C1 : mesures et incertitudes)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Une classe mesure la même résistance R (valeur de référence 22,0 kΩ).
# Les mesures arrivent une à une et remplissent l'histogramme.
#   Type A : x_exp = moyenne ;  u(x) = écart-type ;  u(x̄) = u(x) / √N
#   Type B : une seule mesure, précision ±a  →  u(x) = a / √3
#   Écriture : u arrondie à 2 chiffres significatifs PAR EXCÈS, x_exp avec
#   le même nombre de décimales.
#   Écart normalisé : E_N = |x_exp − x_réf| / u  ;  compatible si E_N ≤ 2
#   Justesse (biais) et fidélité (dispersion) : la cible.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

R_REF = 22.0                      # kΩ
U_REF = 0.10                      # incertitude-type de la référence (kΩ)
C_M, C_G, C_R = '#f1c40f', '#2ecc71', '#e74c3c'
rng = np.random.default_rng(4)

def arrondi_exces(u):
    """u arrondie à 2 chiffres significatifs, par excès."""
    if u <= 0:
        return 0.0, 2
    e = int(np.floor(np.log10(u))) - 1
    v = np.ceil(u / 10**e - 1e-9) * 10**e
    return v, max(-e, 0)

def fmt(v, n=2):
    return f"{v:.{n}f}".replace('.', ',')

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
# FIGURE ET AXES
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("Mesures et incertitudes : type A, type B, écart normalisé", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_h = fig.add_axes([0.05, 0.42, 0.50, 0.49])
ax_c = fig.add_axes([0.57, 0.50, 0.17, 0.41])
ax_m = fig.add_axes([0.05, 0.22, 0.50, 0.12])
ax_i = fig.add_axes([0.77, 0.05, 0.22, 0.86])
ax_h.set_facecolor('#080818')
ax_h.tick_params(colors='#aaa', labelsize=8)
ax_h.grid(True, alpha=0.15, color='#444')
for sp in ax_h.spines.values(): sp.set_edgecolor('#333')
ax_h.set_xlabel("R mesurée (kΩ)", fontsize=9, color='#aaa', labelpad=1)
ax_h.set_ylabel("nombre de mesures", fontsize=9, color='#aaa')
ax_h.set_title("Histogramme des mesures de la classe (type A)", fontsize=10, color='white', pad=4)
ax_c.set_facecolor('#080818'); ax_c.set_xticks([]); ax_c.set_yticks([])
ax_c.set_xlim(-1.2, 1.2); ax_c.set_ylim(-1.2, 1.2); ax_c.set_aspect('equal')
for sp in ax_c.spines.values(): sp.set_edgecolor('#333')
ax_c.set_title("Justesse et fidélité", fontsize=10, color='white', pad=4)
for rr, col in ((1.0, '#1c2833'), (0.75, '#212f3d'), (0.5, '#283747'), (0.25, '#7b241c')):
    ax_c.add_patch(mpl.patches.Circle((0, 0), rr, facecolor=col, edgecolor='#555', lw=1))
ax_m.set_facecolor('#080818'); ax_m.set_yticks([])
ax_m.tick_params(colors='#aaa', labelsize=8)
for sp in ax_m.spines.values(): sp.set_edgecolor('#333')
ax_m.set_title("Comparaison à la valeur de référence (barres : ± 2u)", fontsize=9.5, color='white', pad=3)
ax_m.set_ylim(0, 3)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c_h, c_c, c_m, c_i = (Calque(anim, a) for a in (ax_h, ax_c, ax_m, ax_i))

# ============================================================
# WIDGETS
# ============================================================

def curseur(rect, nom, a, b, v0, pas, col):
    ax = fig.add_axes(rect); ax.set_facecolor('#0d0d20')
    s = Slider(ax, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white')
    anim.curseur(s)
    return s

sl_sig = curseur([0.13, 0.13, 0.17, 0.022], 'dispersion (kΩ)', 0.02, 0.6, 0.15, 0.01, C_M)
sl_bia = curseur([0.13, 0.09, 0.17, 0.022], 'biais (kΩ)', -0.6, 0.6, 0.0, 0.01, C_R)
sl_N = curseur([0.13, 0.05, 0.17, 0.022], 'N max', 5, 200, 60, 1, '#bbb')
sl_a = curseur([0.45, 0.13, 0.15, 0.022], 'précision a (kΩ)', 0.01, 0.5, 0.12, 0.01, '#9b59b6')
boutons = {}
for k, (cle, txt) in enumerate([('nouveau', 'Nouvelle série'), ('pause', 'Pause'), ('rapide', 'Rapide : non')]):
    axb = fig.add_axes([0.36 + 0.09 * k, 0.04, 0.08, 0.045])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'mesures': [], 'chrono': 0.0, 'pause': False, 'rapide': False, 'chute': None}

def nouveau(event=None):
    etat['mesures'] = []
    etat['brut'] = rng.normal(0, 1, 400)
    etat['chrono'] = 0.0
    lim = 1.3
    ax_h.set_xlim(R_REF - lim, R_REF + lim)
    ax_m.set_xlim(R_REF - lim, R_REF + lim)
    anim.tout_redessiner()

def mesure(k):
    return R_REF + sl_bia.val + sl_sig.val * etat['brut'][k]

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    N = len(etat['mesures'])
    if not etat['pause'] and N < int(sl_N.val):
        etat['chrono'] += dt
        pas = 0.05 if etat['rapide'] else 0.35
        while etat['chrono'] > pas and len(etat['mesures']) < int(sl_N.val):
            etat['chrono'] -= pas
            etat['mesures'].append(len(etat['mesures']))
    x = np.array([mesure(k) for k in etat['mesures']])
    N = len(x)
    bins = np.linspace(R_REF - 1.3, R_REF + 1.3, 53)
    h = np.histogram(x, bins)[0] if N else np.zeros(52)
    ymax = max(8, h.max() * 1.3)
    if abs(ax_h.get_ylim()[1] - ymax) > 0.5 and (ax_h.get_ylim()[1] < ymax or ymax < ax_h.get_ylim()[1] * 0.6):
        ax_h.set_ylim(0, ymax * 1.2)
        anim.tout_redessiner()

    moy = x.mean() if N else np.nan
    s = x.std(ddof=1) if N > 1 else np.nan
    uA = s / np.sqrt(N) if N > 1 else np.nan

    c = c_h
    c.debut()
    larg = bins[1] - bins[0]
    for k in range(52):
        if h[k]:
            c.rectangle(bins[k], 0, larg * 0.9, h[k], facecolor=C_M, alpha=0.8)
    if N:
        c.ligne([x[-1]], [h[np.clip(np.searchsorted(bins, x[-1]) - 1, 0, 51)] - 0.5], 'o', color='white',
                ms=7, zorder=5)
    c.vligne(R_REF, color=C_G, lw=1.5, ls='--')
    c.texte(R_REF, ax_h.get_ylim()[1] * 0.97, ' référence', color=C_G, fontsize=8.5, va='top')
    if N > 1:
        c.vligne(moy, color='white', lw=1.8)
        c.texte(moy, ax_h.get_ylim()[1] * 0.88, ' moyenne', color='white', fontsize=8.5, va='top')
        xs = np.linspace(R_REF - 1.3, R_REF + 1.3, 200)
        g = N * larg / (s * np.sqrt(2 * np.pi)) * np.exp(-0.5 * ((xs - moy) / s)**2)
        c.ligne(xs, g, color='#e67e22', lw=1.5)
        yb = ax_h.get_ylim()[1] * 0.75
        c.fleche(moy - s, yb, moy + s, yb, style='<->', color='#e67e22', lw=1.3, taille=10)
        c.texte(moy, yb * 1.02, '2 u(x)', color='#e67e22', fontsize=8.5, ha='center', va='bottom')
    c.fin()

    # --- Cible : chaque mesure est un impact (écart → distance au centre)
    c = c_c
    c.debut()
    if N:
        ang = 2 * np.pi * etat['brut'][::-1][:N] * 0.37
        dev = (x - R_REF) / 1.3
        px = dev + 0.0 * ang
        py = sl_sig.val / 1.3 * etat['brut'][200:200 + N]
        c.ligne(px, py, 'o', color='#f1c40f', ms=4, mec='black', mew=0.4)
    juste = abs(sl_bia.val) < 0.1
    fidele = sl_sig.val <= 0.15 + 1e-9
    c.texte(0, -1.15, ("juste" if juste else "non juste") + " et " + ("fidèle" if fidele else "non fidèle"),
            color=C_G if juste and fidele else '#e67e22', fontsize=9.5, ha='center', va='bottom', fontweight='bold')
    c.fin()

    # --- Comparaison (type A et type B) à la référence
    a = sl_a.val
    uB = a / np.sqrt(3)
    xB = mesure(0)
    c = c_m
    c.debut()
    c.vligne(R_REF, color=C_G, lw=1.5, ls='--')
    c.fleche(R_REF - 2 * U_REF, 2.4, R_REF + 2 * U_REF, 2.4, style='|-|', color=C_G, lw=1.5, taille=6)
    c.texte(R_REF - 1.28, 2.4, 'référence', color=C_G, fontsize=8, va='center')
    if N > 1:
        c.fleche(moy - 2 * uA, 1.5, moy + 2 * uA, 1.5, style='|-|', color='white', lw=1.5, taille=6)
        c.ligne([moy], [1.5], 'o', color='white', ms=6)
        c.texte(R_REF - 1.28, 1.5, f'type A (N = {N})', color='white', fontsize=8, va='center')
    c.fleche(xB - 2 * uB, 0.6, xB + 2 * uB, 0.6, style='|-|', color='#9b59b6', lw=1.5, taille=6)
    c.ligne([xB], [0.6], 'o', color='#9b59b6', ms=6)
    c.texte(R_REF - 1.28, 0.6, 'type B (1 mesure)', color='#9b59b6', fontsize=8, va='center')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lignes = [("Type A : série de N mesures", C_M, 10.5, 'bold', False),
              (f"N = {N} mesures", 'white', 9.5, 'normal', False)]
    if N > 1:
        u_r, d = arrondi_exces(uA)
        EN = abs(moy - R_REF) / np.sqrt(uA**2 + U_REF**2)
        lignes += [
            (r"$\bar{x} = %s\ \mathrm{k\Omega}$" % fmt(moy, 4), 'white', 12, 'normal', True),
            (r"$u(x) = \sqrt{\dfrac{\sum (x_i - \bar x)^2}{N-1}} = %s$" % fmt(s, 4), 'white', 11.5, 'normal', True),
            (r"$u(\bar{x}) = \dfrac{u(x)}{\sqrt{N}} = %s\ \mathrm{k\Omega}$" % fmt(uA, 4), 'white', 12, 'normal',
             True),
            ("Résultat (2 CS par excès) :", '#ccc', 9.5, 'normal', False),
            (f"R = {fmt(moy, d)} kΩ ; u = {fmt(u_r, d)} kΩ", C_M, 10.5, 'bold', False),
            (r"$E_N = \dfrac{|\bar x - x_{réf}|}{\sqrt{u(\bar x)^2 + u_{réf}^2}} = %s$" % fmt(EN), 'white', 12,
             'normal', True),
            ("E_N ≤ 2 : COMPATIBLE ✔" if EN <= 2 else "E_N > 2 : non compatible ✘",
             C_G if EN <= 2 else C_R, 10, 'bold', False),
        ]
    uBr, dB = arrondi_exces(uB)
    lignes += [
        ("", None, 0, '', False),
        ("Type B : une seule mesure", '#9b59b6', 10.5, 'bold', False),
        (r"$u(x) = \dfrac{a}{\sqrt{3}} = \dfrac{%s}{\sqrt{3}} = %s\ \mathrm{k\Omega}$" % (fmt(a, 2), fmt(uB, 4)),
         'white', 12, 'normal', True),
        (f"R = {fmt(xB, dB)} kΩ ; u = {fmt(uBr, dB)} kΩ", '#9b59b6', 10, 'bold', False),
        ("", None, 0, '', False),
        ("Le biais décale la moyenne (justesse) ;", '#aaa', 9, 'normal', False),
        ("la dispersion élargit l'histogramme (fidélité).", '#aaa', 9, 'normal', False),
        ("Plus N est grand, plus u(x̄) est petite.", '#aaa', 9, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.075 if maths else 0.042
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def basculer(cle):
    if cle == 'nouveau':
        nouveau()
        return
    etat[cle] = not etat[cle]
    if cle == 'pause':
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')
    else:
        boutons['rapide'].label.set_text('Rapide : ' + ('oui' if etat['rapide'] else 'non'))

for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

nouveau()
anim.ajouter(titre)
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Comment évoluent u(x) et u(x̄) quand N augmente ?
# 2. Ajoutez un biais de 0,3 kΩ : la moyenne est-elle encore compatible avec
#    la référence ? (E_N)
# 3. Réglez la cible pour obtenir « fidèle mais non juste ».
# 4. Type B : avec a = 0,12 kΩ, que vaut u ? Comparez à u(x̄) en type A.
# 5. Écrivez le résultat de la mesure avec le bon nombre de chiffres.

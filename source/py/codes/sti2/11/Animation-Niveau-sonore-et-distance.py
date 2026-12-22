# ============================================================
# ANIMATION : Intensité sonore, niveau sonore en dB, distance et isolation
# Niveau : Terminale STI2D (Chap. 11 : ondes sonores)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Une source de puissance P rayonne dans toutes les directions :
#     I = P / (4π R²)    (W/m²)  → I divisée par 4 si R doublée
# - Niveau d'intensité sonore :  L = 10 log(I / I₀)   (dB),  I₀ = 10⁻¹² W/m²
#   ⇔  I = I₀ × 10^(L/10)
# - Les intensités de N sources identiques s'ajoutent :
#     L_N = L₁ + 10 log N   (+3 dB quand on double le nombre de sources)
# - Une paroi réfléchit et absorbe une partie du son : le niveau transmis
#   est diminué de l'affaiblissement de la paroi (en dB).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

I0 = 1e-12
SOURCES = {'lion (3,16 W)': 3.16, 'loup (0,02 W)': 0.020, 'voix (10⁻⁵ W)': 1e-5, 'enceinte (30 W)': 30.0}
PAROIS = {'pas de paroi': 0, 'simple vitrage': 25, 'double vitrage': 35, 'mur en béton': 50}
R_MUR = 5.0
RMIN, RMAX = 0.5, 100.0

def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

def sci(v, n=2):
    e = int(np.floor(np.log10(v)))
    return r"%s \times 10^{%d}" % (fmt(v / 10 ** e, n), e)

def xpos(R):
    return np.log10(R / RMIN) / np.log10(RMAX / RMIN)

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
titre = fig.suptitle("Intensité sonore et niveau sonore : distance, nombre de sources et isolation", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.03, 0.62, 0.65, 0.28])
ax_g = fig.add_axes([0.06, 0.22, 0.62, 0.33])
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.87])
for a in (ax_s, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlim(-0.06, 1.02); ax_s.set_ylim(-0.5, 0.5)
ax_s.set_title("propagation (distances sur une échelle logarithmique)", fontsize=10, color='white', pad=4)
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
ax_g.set_facecolor('#080818'); ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444', which='both')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
ax_g.set_xscale('log'); ax_g.set_xlim(RMIN, RMAX); ax_g.set_ylim(0, 140)
ax_g.set_xlabel("distance à la source R (m)", fontsize=9, color='#aaa', labelpad=1)
ax_g.set_ylabel("niveau sonore L (dB)", fontsize=9, color='#aaa')
ax_g.axhline(85, color='#e67e22', lw=1, ls='--')
ax_g.axhline(120, color='#e74c3c', lw=1, ls='--')
ax_g.text(RMAX * 0.95, 86, "85 dB : seuil de danger (exposition prolongée)", color='#e67e22', fontsize=8.5, ha='right')
ax_g.text(RMAX * 0.95, 121, "120 dB : seuil de douleur", color='#e74c3c', fontsize=8.5, ha='right')
RR = np.logspace(np.log10(RMIN), np.log10(RMAX), 300)
courbe, = ax_g.plot([], [], color='#f1c40f', lw=2.5)
courbe1, = ax_g.plot([], [], color='#888', lw=1.2, ls=':')
anim.ajouter(courbe, courbe1)
c_s, c_g, c_i = Calque(anim, ax_s), Calque(anim, ax_g), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def radio_(rect, noms, t):
    a = fig.add_axes(rect); a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_title(t, fontsize=8.5, color='white', pad=2)
    r = sans_blit(RadioButtons, a, noms, active=0, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(9)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio_s = radio_([0.03, 0.02, 0.13, 0.13], list(SOURCES), 'source')
radio_p = radio_([0.18, 0.02, 0.13, 0.13], list(PAROIS), f'paroi à {fmt(R_MUR, 0)} m')

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_lR = curseur([0.44, 0.10, 0.22, 0.022], 'log₁₀ R (R en m)', -0.3, 2, 0, 0.01, '#2ecc71')
sl_N = curseur([0.44, 0.05, 0.22, 0.022], 'nombre de sources N', 1, 20, 1, 1, '#e67e22')

etat = {'ph': 0.0}

def niveau(R, P, N, A):
    I = N * P / (4 * np.pi * R ** 2)
    L = 10 * np.log10(I / I0)
    return I, np.where(R > R_MUR, L - A, L)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    P = SOURCES[radio_s.value_selected]
    A = PAROIS[radio_p.value_selected]
    N = int(sl_N.val)
    R = 10 ** sl_lR.val
    I, L = niveau(R, P, N, A)
    I, L = float(I), float(L)
    I_av = N * P / (4 * np.pi * R ** 2)
    L_av = 10 * np.log10(I_av / I0)
    _, LL = niveau(RR, P, N, A)
    courbe.set_data(RR, LL)
    _, L1 = niveau(RR, P, 1, A)
    courbe1.set_data(RR, L1 if N > 1 else np.full_like(RR, np.nan))
    etat['ph'] = (etat['ph'] + dt * 0.25) % 0.25

    # --- Scène
    c_s.debut()
    xm = xpos(R_MUR)
    for k in range(4):
        u = etat['ph'] + 0.25 * k            # position des fronts d'onde (0 → 1)
        Rk = RMIN * (RMAX / RMIN) ** u
        _, Lk = niveau(np.array([Rk]), P, N, A)
        alpha = float(np.clip((Lk[0] - 20) / 110, 0.05, 1.0))
        tt = np.linspace(-1.2, 1.2, 30)
        c_s.ligne(u - 0.03 * (1 - np.cos(tt)), 0.42 * np.sin(tt), '-', color='#5dade2', lw=2.5, alpha=alpha)
    if A > 0:
        c_s.rectangle(xm - 0.008, -0.45, 0.016, 0.9, facecolor='#95a5a6', edgecolor='white', lw=1)
        c_s.texte(xm, 0.47, radio_p.value_selected, color='#bdc3c7', fontsize=8.5, ha='center', va='top')
    c_s.ligne([-0.03], [0], marker='$♫$', color='#f1c40f', ms=22, ls='none')
    c_s.texte(-0.03, -0.3, f"N = {N}", color='#e67e22', fontsize=9, ha='center')
    xr = xpos(R)
    c_s.ligne([xr], [0.0], marker='$☺$', color='#2ecc71', ms=24, ls='none')
    c_s.texte(xr, -0.33, f"{fmt(L, 1)} dB", color='#2ecc71', fontsize=11, ha='center', va='center',
              fontweight='bold', bbox=dict(boxstyle='round', fc='#17202a', ec='#2ecc71'))
    for Rt in (1, 10, 100):
        c_s.texte(xpos(Rt), -0.5, f"{Rt} m", color='#666', fontsize=8, ha='center', va='bottom')
    c_s.fin()

    # --- Graphe
    c_g.debut()
    c_g.ligne([R], [L], 'o', color='white', ms=9)
    if A > 0:
        c_g.vligne(R_MUR, color='#95a5a6', lw=1, ls=':')
    if N > 1:
        c_g.texte(RMIN * 1.1, 5, "pointillés : une seule source", color='#888', fontsize=8.5)
    c_g.fin()

    # --- Panneau
    Ldiff = 10 * np.log10(N) if N > 1 else 0.0
    c_i.debut()
    T = ax_i.transAxes
    lignes = [
        ("Intensité sonore", '#f1c40f', 11, 'bold', False),
        (r"$I = \dfrac{N \times P}{4\pi R^2}$", 'white', 14, 'normal', True),
        (r"$I = \dfrac{%d \times %s}{4\pi \times %s^2} = %s\ \mathrm{W/m^2}$" % (N, fmt(P, 2) if P >= 0.01 else
                                                                               sci(P, 0), fmt(R, 1), sci(I_av)),
         '#5dade2', 12, 'normal', True),
        ("Doubler la distance divise I par 4 (−6 dB).", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Niveau d'intensité sonore", '#f1c40f', 11, 'bold', False),
        (r"$L = 10 \log\left(\dfrac{I}{I_0}\right) \qquad I_0 = 10^{-12}\ \mathrm{W/m^2}$", 'white', 13, 'normal',
         True),
        (f"L = {fmt(L_av, 1)} dB à {fmt(R, 1)} m (sans paroi)", '#2ecc71', 10, 'bold', False),
        (f"N sources : L = L₁ + 10 log N = L₁ + {fmt(Ldiff, 1)} dB", '#e67e22', 10, 'normal', False),
        ("Doubler le nombre de sources ajoute 3 dB.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Transmission à travers une paroi", '#f1c40f', 11, 'bold', False),
        ((f"{radio_p.value_selected} : affaiblissement de {A} dB" if A else "aucune paroi entre la source et vous"),
         '#bdc3c7', 10, 'normal', False),
        ((f"L transmis = {fmt(L_av, 1)} − {A} = {fmt(L, 1)} dB" if (A and R > R_MUR) else
          ("vous êtes du même côté que la source" if A else "")), '#2ecc71', 10, 'bold', False),
        ("", None, 0, '', False),
        (("DANGER : plus de 120 dB" if L >= 120 else "risque pour l'audition : plus de 85 dB" if L >= 85 else
          "niveau sans danger"), '#e74c3c' if L >= 85 else '#2ecc71', 11, 'bold', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.046
    c_i.fin()

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Calculez l'intensité sonore à 1 m du lion, puis le niveau sonore.
# 2. À quelle distance du lion le niveau descend-il à 85 dB ?
# 3. Combien de loups faut-il pour égaler un lion à 1 m ?
# 4. Comparez l'efficacité d'un simple et d'un double vitrage.

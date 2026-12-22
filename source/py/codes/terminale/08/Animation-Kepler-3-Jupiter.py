# ============================================================
# KEPLER 3eme LOI — Lunes galileennes de Jupiter
#   a^3 / T^2 = G.M_Jupiter / (4 pi^2)  : même valeur pour les 4 lunes
# Niveau : Terminale
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide (blitting, temps réel)
# ============================================================

import time
import matplotlib as mpl
from matplotlib.transforms import Bbox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, Slider
import matplotlib.gridspec as gridspec

LUNES = {
    'Io'      : {'a': 421800,  'T': 1.769,  'col': '#f39c12'},
    'Europe'  : {'a': 671100,  'T': 3.551,  'col': '#74b9ff'},
    'Ganymede': {'a': 1070400, 'T': 7.155,  'col': '#b0b0b0'},
    'Callisto': {'a': 1882700, 'T': 16.689, 'col': '#a29bfe'},
}

G        = 6.674e-11
M_jup    = 1.898e27
G_km3_j2 = G * 1e-9 * 86400**2
K_TH_km3_j2 = G_km3_j2 * M_jup / (4 * np.pi**2)

# Unites du graphique : a en 10^5 km, T en jours
# => T2 en j², a3 en (10^5 km)^3 => valeurs lisibles sans exposant
FACT_A = 1e5   # 1 unite = 10^5 km

noms  = list(LUNES.keys())
T_arr = np.array([LUNES[n]['T'] for n in noms])
a_arr = np.array([LUNES[n]['a'] / FACT_A for n in noms])   # en 10^5 km
cols  = [LUNES[n]['col'] for n in noms]
T2    = T_arr**2
a3    = a_arr**3

k_norm   = np.sum(T2 * a3) / np.sum(T2**2)          # (10^5 km)^3 / j^2
k_reg_km = k_norm * FACT_A**3                         # km^3 / j^2
M_calc   = k_reg_km * 4*np.pi**2 / G_km3_j2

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

fig = plt.figure(figsize=(17, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=11, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 2, figure=fig,
                       left=0.05, right=0.99,
                       top=0.92, bottom=0.18,
                       wspace=0.32, hspace=0.42)

ax_sys  = fig.add_subplot(gs[:, 0])
ax_kepl = fig.add_subplot(gs[0, 1])
ax_info = fig.add_subplot(gs[1, 1])

ax_sl = fig.add_axes([0.10, 0.09, 0.35, 0.025])
ax_sl.set_facecolor('#0d0d20')
sl_vit = Slider(ax_sl, 'Vitesse anim.', 0.5, 15.0,
                valinit=3.0, valstep=0.5, color='#2ecc71')
sl_vit.label.set_color('white')
sl_vit.valtext.set_color('white')
anim.curseur(sl_vit)

ax_btn = fig.add_axes([0.50, 0.06, 0.08, 0.06])
btn = sans_blit(Button, ax_btn, 'Pause', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white')

etat = {'angles': {n: 0.0 for n in LUNES}, 'pause': False}

# ============================================================
# GRAPHIQUE — trace UNE SEULE FOIS
# ============================================================

ax_kepl.set_facecolor('#080818')
ax_kepl.tick_params(colors='#aaa', labelsize=8)
ax_kepl.grid(True, alpha=0.20, color='#444')
for sp in ax_kepl.spines.values():
    sp.set_edgecolor('#555')
ax_kepl.set_title("a^3 = f(T^2) — Lunes galileennes de Jupiter",
                   fontsize=9, color='white', pad=4)
ax_kepl.set_xlabel("T^2  (jours^2)", fontsize=9, color='#aaa')
ax_kepl.set_ylabel("a^3  (unite : (10^5 km)^3)", fontsize=9, color='#aaa')

ax_kepl.set_xlim(0, T2.max() * 1.15)
ax_kepl.set_ylim(0, a3.max() * 1.15)

T2_fit = np.linspace(0, T2.max() * 1.15, 300)
ax_kepl.plot(T2_fit, k_norm * T2_fit,
             color='white', lw=2.2, linestyle='--', alpha=0.85,
             )

for i, nom in enumerate(noms):
    ax_kepl.plot(T2[i], a3[i], 'o', color=cols[i], markersize=12, zorder=5)
    ax_kepl.text(T2[i] + T2.max()*0.02,
                 a3[i] + a3.max()*0.01,
                 nom, color=cols[i], fontsize=9, fontweight='bold')

ax_kepl.text(0.50, 0.97,
             f"k mesure = {k_reg_km:.3e} km^3/j^2"
             f"   k theorique = {K_TH_km3_j2:.3e} km^3/j^2\n"
             f"M_Jupiter = {M_calc:.3e} kg"
             f"   (NASA = 1.898e+27 kg)",
             transform=ax_kepl.transAxes,
             color='#f1c40f', fontsize=8, ha='center', va='top',
             bbox=dict(boxstyle='round', facecolor='#1a1800',
                       edgecolor='#f1c40f', alpha=0.9))


# ============================================================
# TABLEAU — trace UNE SEULE FOIS
# ============================================================

ax_info.axis('off')
ax_info.set_facecolor('#080818')
ax_info.set_title("a^3/T^2 par lune  (= GM_J/4pi^2 = constante)",
                   fontsize=8, color='#f1c40f', pad=4)

y = 0.88; pas = 0.18
for xpos, label in [(0.02,'Lune'), (0.28,'T (j)'),
                     (0.50,'a (10^3 km)'), (0.72,'a^3/T^2 (km^3/j^2)'),
                     (0.99,'ecart %')]:
    ax_info.text(xpos, y, label, transform=ax_info.transAxes,
                 fontsize=7.5, color='#aaa', fontweight='bold',
                 ha='right' if xpos > 0.9 else 'left')
y -= 0.06

k_vals = []
for nom in noms:
    l = LUNES[nom]
    k_val = l['a']**3 / l['T']**2
    k_vals.append(k_val)
    ecart   = (k_val - K_TH_km3_j2) / K_TH_km3_j2 * 100
    col_val = '#2ecc71' if abs(ecart) < 1.5 else '#f39c12'
    signe   = '+' if ecart >= 0 else ''
    ax_info.text(0.02, y, nom,
                 transform=ax_info.transAxes,
                 fontsize=9, color=l['col'], va='center', fontweight='bold')
    ax_info.text(0.28, y, f"{l['T']:.3f}",
                 transform=ax_info.transAxes,
                 fontsize=8, color='white', va='center')
    ax_info.text(0.50, y, f"{l['a']/1000:.0f}",
                 transform=ax_info.transAxes,
                 fontsize=8, color='white', va='center')
    ax_info.text(0.72, y, f"{k_val:.3e}",
                 transform=ax_info.transAxes,
                 fontsize=8, color=col_val, va='center', fontweight='bold')
    ax_info.text(0.99, y, f"{signe}{ecart:.2f}%",
                 transform=ax_info.transAxes,
                 fontsize=8, color=col_val, va='center', ha='right')
    y -= pas

ax_info.text(0.02, y,
             f"k moyen = {np.mean(k_vals):.3e} km^3/j^2",
             transform=ax_info.transAxes,
             fontsize=9, color='#f1c40f', fontweight='bold')

# ============================================================
# ANIMATION — seul ax_sys est redessine a chaque frame
# ============================================================

def dessiner_systeme():
    """Décor fixe (une seule fois) + une lune animée par satellite."""
    ax_sys.set_facecolor('#060612')
    ax_sys.set_aspect('equal')
    r_max = 2100000
    ax_sys.set_xlim(-r_max, r_max)
    ax_sys.set_ylim(-r_max, r_max)
    ax_sys.set_title("Lunes galileennes de Jupiter",
                      fontsize=10, color='white', pad=5)
    ax_sys.set_xlabel("x (km)", fontsize=9, color='#aaa')
    ax_sys.set_ylabel("y (km)", fontsize=9, color='#aaa')
    ax_sys.tick_params(colors='#aaa', labelsize=8)
    ax_sys.grid(True, alpha=0.08, color='#222')
    for sp in ax_sys.spines.values():
        sp.set_edgecolor('#333')

    rng = np.random.RandomState(99)
    ax_sys.scatter(rng.uniform(-r_max, r_max, 100),
                   rng.uniform(-r_max, r_max, 100),
                   s=rng.uniform(0.3, 1.5, 100),
                   color='white', alpha=0.3, zorder=0)

    ax_sys.plot(0, 0, 'o', color='#c0874d', markersize=35, zorder=6)
    ax_sys.text(0, -200000, 'Jupiter', ha='center',
                color='#c0874d', fontsize=9)

    pts = {}
    for nom, lune in LUNES.items():
        a = lune['a']; col = lune['col']
        th = np.linspace(0, 2*np.pi, 300)
        ax_sys.plot(a*np.cos(th), a*np.sin(th),
                    color=col, lw=0.8, alpha=0.25, zorder=1)
        pts[nom], = ax_sys.plot([], [], 'o', color=col, markersize=12, zorder=5)
        # Label fixe au-dessus de l'orbite, pas sur la lune
        ax_sys.text(0, a + 60000, nom,
                    ha='center', color=col, fontsize=8,
                    fontweight='bold', zorder=7)
    return pts

lunes_pts = dessiner_systeme()
anim.ajouter(*lunes_pts.values())
titre.set_text(
    "3eme loi de Kepler — Lunes de Jupiter  |  "
    f"a^3/T^2 = GM_J/4pi^2 = {K_TH_km3_j2:.3e} km^3/j^2  |  "
    f"M_Jupiter = {M_calc:.3e} kg"
)

def update(dt):
    if not etat['pause']:
        vit = sl_vit.val
        for nom, l in LUNES.items():
            omega = (2 * np.pi / l['T']) * 0.08 * vit   # rad par 0,4 s
            etat['angles'][nom] = (etat['angles'][nom] + omega * dt / 0.4) % (2*np.pi)
    for nom, l in LUNES.items():
        th = etat['angles'][nom]
        lunes_pts[nom].set_data([l['a'] * np.cos(th)], [l['a'] * np.sin(th)])

def on_btn(event):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

btn.on_clicked(on_btn)
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Comptez les tours : pendant qu'Io fait 4 tours, Europe en fait 2 et
#    Ganymède 1 (résonance 1:2:4).
# 2. Le rapport a^3/T^2 est-il le même pour les quatre lunes (tableau) ?
# 3. Les points (T², a³) sont-ils alignés avec l'origine ? Que représente
#    le coefficient directeur ?
# 4. Vérification à la main (Io) : a = 4,218×10^5 km, T = 1,769 j
#    a³/T² = (4,218×10^5)³ / 1,769² ≈ 2,40×10^16 km³/j²
#    M = 4π² a³ / (G T²) avec a en m et T en s :
#    M = 4π² (4,218×10^8)³ / (6,674×10^-11 × (1,769×86400)²) ≈ 1,90×10^27 kg
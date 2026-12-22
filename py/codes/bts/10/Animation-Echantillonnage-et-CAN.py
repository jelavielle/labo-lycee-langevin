# ============================================================
# ANIMATION : Numériser une tension — échantillonnage et quantification
# Niveau : BTS CIEL (C10 : numériser une tension)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Chaîne de numérisation : signal analogique → échantillonneur (f_e)
# → bloqueur → CAN n bits (pleine échelle PE) → code binaire.
#   - T_e = 1 / f_e ;  N = f_e / f échantillons par motif
#   - Spectre du signal échantillonné : raies à f et à k f_e ± f
#   - Condition de Shannon : f_e ≥ 2 f_max ; sinon REPLIEMENT : on
#     « voit » une fréquence apparente |f − k f_e|
#   - Quantum q = PE / 2ⁿ ; erreur de quantification ≤ q
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

F_LIST = [200, 500, 1000, 2000, 3000, 4000, 4500, 5000, 6000, 8000, 9000, 10000]   # Hz
FE_LIST = [1000, 2000, 5000, 8000, 10000, 20000, 44100, 50000, 100000]             # Hz
PE = 5.0                       # pleine échelle du CAN (V)
U0, UM = 2.5, 2.0              # signal : U0 + UM cos(2π f t)
C_A, C_E, C_Q, C_R = '#3498db', '#f39c12', '#2ecc71', '#e74c3c'

def fmt_f(f):
    return (f"{f / 1e3:.4g} kHz" if f >= 1e3 else f"{f:.4g} Hz").replace('.', ',')

def fmt_t(s):
    return (f"{s * 1e3:.4g} ms" if s >= 1e-3 else f"{s * 1e6:.4g} µs").replace('.', ',')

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
titre = fig.suptitle("Numériser une tension : échantillonnage, Shannon, quantification", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_t = fig.add_axes([0.05, 0.53, 0.58, 0.38])
ax_s = fig.add_axes([0.05, 0.20, 0.58, 0.24])
ax_i = fig.add_axes([0.67, 0.05, 0.32, 0.86])
for ax in (ax_t, ax_s):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_t.set_ylim(-0.2, PE + 0.3)
ax_t.set_ylabel("u (V)", fontsize=9, color='#aaa')
ax_t.set_title("Représentation temporelle", fontsize=10, color='white', pad=4)
ax_s.set_ylabel("amplitude (V)", fontsize=9, color='#aaa')
ax_s.set_title("Spectre du signal échantillonné", fontsize=10, color='white', pad=4)
ax_s.set_ylim(0, 2.6)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

analog, = ax_t.plot([], [], color=C_A, lw=1.8, label='signal analogique')
blo, = ax_t.plot([], [], color=C_E, lw=1.5, drawstyle='steps-post', label='échantillonné-bloqué')
quant, = ax_t.plot([], [], color=C_Q, lw=1.5, drawstyle='steps-post', label='quantifié')
alias, = ax_t.plot([], [], color=C_R, lw=1.5, ls='--', label='signal reconstruit')
ax_t.legend(fontsize=8, loc='upper right', facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
            ncol=4)
anim.ajouter(analog, blo, quant, alias)
c_t, c_s, c_i = Calque(anim, ax_t), Calque(anim, ax_s), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def curseur(rect, nom, n, v0, col):
    a = fig.add_axes(rect)
    a.set_facecolor('#0d0d20')
    s = Slider(a, nom, 0, n - 1, valinit=v0, valstep=1, color=col)
    s.label.set_color('white'); s.valtext.set_visible(False)
    anim.curseur(s)
    return s

sl_f = curseur([0.12, 0.11, 0.22, 0.022], 'f du signal', len(F_LIST), 2, C_A)
sl_fe = curseur([0.12, 0.07, 0.22, 0.022], 'f_e', len(FE_LIST), 4, C_E)
a_n = fig.add_axes([0.12, 0.03, 0.22, 0.022]); a_n.set_facecolor('#0d0d20')
sl_n = Slider(a_n, 'n (bits)', 1, 10, valinit=3, valstep=1, color=C_Q)
sl_n.label.set_color('white'); sl_n.valtext.set_visible(False)
anim.curseur(sl_n)
etiq = {k: fig.text(0.345, y, '', color='white', fontsize=9, va='center')
        for k, y in (('f', 0.121), ('fe', 0.081), ('n', 0.041))}
for t_ in etiq.values():
    anim.ajouter(t_, lent=True)
boutons = {}
for k, (cle, txt) in enumerate([('bloqueur', 'Bloqueur : oui'), ('quant', 'Quantification : oui'),
                                ('recons', 'Reconstruction : oui'), ('pause', 'Pause')]):
    axb = fig.add_axes([0.42 + 0.105 * (k % 2), 0.075 - 0.05 * (k // 2), 0.10, 0.04])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'bloqueur': True, 'quant': True, 'recons': True, 'pause': False, 'k': 0.0}

def cadrer(v=None):
    f, fe, D = fenetre()
    ax_t.set_xlim(0, D * 1e3)
    ax_s.set_xlim(0, 3.3 * fe / 1e3)
    anim.tout_redessiner()

def fenetre():
    f, fe = F_LIST[int(sl_f.val)], FE_LIST[int(sl_fe.val)]
    fa = abs(f - round(f / fe) * fe)
    fv = min(f, fa) if fa > 0 else f         # on affiche 4 périodes du signal « vu »
    return f, fe, min(4.0 / fv, 80 / fe)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    f, fe, D = fenetre()
    n = int(sl_n.val)
    q = PE / 2**n
    Te = 1 / fe
    t = np.linspace(0, D, 1500)
    analog.set_data(t * 1e3, U0 + UM * np.cos(2 * np.pi * f * t))
    tk = np.arange(0, D + Te, Te)
    uk = U0 + UM * np.cos(2 * np.pi * f * tk)
    codes = np.clip(np.floor(uk / q), 0, 2**n - 1)
    uq = codes * q
    if not etat['pause']:
        etat['k'] = (etat['k'] + dt * min(8.0, len(tk) / 4)) % max(len(tk) - 1, 1)
    k = int(etat['k'])
    blo.set_data(tk * 1e3, uk) if etat['bloqueur'] else blo.set_data([], [])
    quant.set_data(tk * 1e3, uq) if etat['quant'] else quant.set_data([], [])
    fa = abs(f - round(f / fe) * fe)           # fréquence apparente (reconstruite)
    if etat['recons']:
        alias.set_data(t * 1e3, U0 + UM * np.cos(2 * np.pi * fa * t * np.sign(f - round(f / fe) * fe or 1)))
    else:
        alias.set_data([], [])
    shannon = fe >= 2 * f

    c = c_t
    c.debut()
    if len(tk) < 400:
        for x_, y_ in zip(tk * 1e3, uk):
            c.ligne([x_, x_], [0, y_], color=C_E, lw=0.8, alpha=0.5)
        c.ligne(tk * 1e3, uk, 'o', color=C_E, ms=4, zorder=5)
    if etat['quant'] and n <= 5:
        for j in range(2**n + 1):
            c.hligne(j * q, color=C_Q, lw=0.5, alpha=0.3)
    if k < len(tk):
        c.vligne(tk[k] * 1e3, color='white', lw=1, alpha=0.6)
        c.ligne([tk[k] * 1e3], [uk[k]], 'o', color='white', ms=9, mec=C_E, mew=2, zorder=7)
    c.hligne(PE, color='#888', lw=1, ls=':')
    c.texte(D * 1e3 * 0.005, PE + 0.05, 'PE = 5 V', color='#888', fontsize=8)
    c.fin()

    # --- Spectre
    fmax_aff = 3.3 * fe
    c = c_s
    c.debut()
    c.rectangle(0, 0, fe / 2e3, 2.6, facecolor='#2ecc71', alpha=0.07)
    c.texte(fe / 4e3, 2.4, '[0 ; f_e/2]', color='#2ecc71', fontsize=8, ha='center')
    c.ligne([f / 1e3, f / 1e3], [0, UM], color=C_A, lw=3)
    c.texte(f / 1e3, UM + 0.08, 'f', color=C_A, fontsize=9, ha='center')
    for m in range(1, 4):
        for s_ in (-1, 1):
            fr = m * fe + s_ * f
            if 0 < fr < fmax_aff:
                gene = fr < fe / 2
                c.ligne([fr / 1e3, fr / 1e3], [0, UM * 0.9], color=C_R if gene else C_E, lw=2.5)
                c.texte(fr / 1e3, UM * 0.9 + 0.08, f"{m}f_e{'+' if s_ > 0 else '−'}f", color=C_R if gene else C_E,
                        fontsize=7.5, ha='center')
        c.vligne(m * fe / 1e3, color='#666', lw=0.8, ls=':')
        c.texte(m * fe / 1e3, 0.08, f' {m}f_e' if m > 1 else ' f_e', color='#888', fontsize=8)
    c.vligne(fe / 2e3, color='#2ecc71', lw=1.2, ls='--')
    c.fin()

    etiq['f'].set_text(fmt_f(f))
    etiq['fe'].set_text(fmt_f(fe))
    etiq['n'].set_text(f"{n} bits")

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    code = int(codes[k]) if k < len(codes) else 0
    lignes = [
        ("1. Échantillonnage", C_E, 11, 'bold', False),
        (r"$T_e = \dfrac{1}{f_e} = %s \qquad N = \dfrac{f_e}{f} = %s$"
         % (fmt_t(Te).replace('µ', r'\mu '), fmt(fe / f, 1)), 'white', 13, 'normal', True),
        ("échantillons par période du signal", '#aaa', 9, 'normal', False),
        ("", None, 0, '', False),
        ("2. Condition de Shannon", C_E, 11, 'bold', False),
        (r"$f_e \geq 2\,f_{max} \quad : \quad %s %s %s$"
         % (fmt_f(fe), r'\geq' if shannon else '<', fmt_f(2 * f)), 'white', 13, 'normal', True),
        ("✔ échantillonnage correct : le signal peut être reconstruit" if shannon else
         "✘ REPLIEMENT DE SPECTRE : la raie f_e − f tombe sous f_e/2", '#2ecc71' if shannon else C_R, 10,
         'bold', False),
        (f"fréquence reconstruite : {fmt_f(fa)}" + ("" if shannon else f"  (au lieu de {fmt_f(f)} !)"),
         '#2ecc71' if shannon else C_R, 10, 'normal', False),
        ("Filtre anti-repliement : passe-bas, f_max < f_c < f_e − f_max", '#aaa', 9, 'normal',
         False),
        ("", None, 0, '', False),
        ("3. Quantification par un CAN de n bits", C_Q, 11, 'bold', False),
        (r"$q = \dfrac{PE}{2^n} = \dfrac{5\ \mathrm{V}}{2^{%d}} = %s\ \mathrm{mV} \qquad %d\ \mathrm{niveaux}$"
         % (n, fmt(q * 1e3, 1), 2**n), 'white', 13, 'normal', True),
        (f"échantillon en cours : u = {fmt(uk[k] if k < len(uk) else 0, 3)} V  →  code {code}", 'white', 10,
         'bold', False),
        ("en binaire : " + format(code, f'0{n}b'), C_Q, 13, 'bold', False),
        (f"erreur de quantification : {fmt((uk[k] - uq[k]) * 1e3 if k < len(uk) else 0, 1)} mV  (< q)",
         '#aaa', 9.5, 'normal', False),
        (f"débit binaire : n × f_e = {n * fe / 1e3:.4g} kbit/s".replace('.', ','), '#aaa', 9.5, 'normal',
         False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.072 if maths else 0.045
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def basculer(cle):
    etat[cle] = not etat[cle]
    noms = {'bloqueur': 'Bloqueur', 'quant': 'Quantification', 'recons': 'Reconstruction'}
    if cle == 'pause':
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')
    else:
        boutons[cle].label.set_text(noms[cle] + ' : ' + ('oui' if etat[cle] else 'non'))

for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))
sl_f.on_changed(cadrer)
sl_fe.on_changed(cadrer)

# ============================================================
# LANCEMENT
# ============================================================

ax_t.set_xlabel("t (ms)", fontsize=9, color='#aaa', labelpad=1)
ax_s.set_xlabel("f (kHz)", fontsize=9, color='#aaa', labelpad=1)
cadrer()
anim.ajouter(titre)
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. f = 1 kHz, f_e = 10 kHz : combien d'échantillons par période ?
# 2. Augmentez f jusqu'à dépasser f_e / 2 : que devient le signal
#    reconstruit ? Où est passée la raie rouge du spectre ?
# 3. f = 9 kHz et f_e = 10 kHz : quelle fréquence « voit-on » ?
# 4. Comment évolue le quantum q quand on ajoute un bit ?
# 5. Qualité CD : f_e = 44,1 kHz, n = 16 bits. Pourquoi 44,1 kHz ?
#    (l'oreille entend jusqu'à 20 kHz)

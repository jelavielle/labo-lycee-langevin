# ============================================================
# ANIMATION : Valeur efficace, puissance, dBm et rapport signal sur bruit
# Niveau : BTS CIEL (C5 : puissance et bruit)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
#   Valeur efficace : U_eff = √⟨u²⟩  (méthode de l'aire : U_eff = √(A'/T))
#     sinus alternatif U_m/√2 ; triangle U_m/√3 ; carré U_m
#     avec une composante continue : U_eff = √(⟨u⟩² + U_alt,eff²)
#   Puissance moyenne dans un conducteur ohmique : ⟨P⟩ = U_eff² / R
#   Niveau de puissance : N = 10 log(⟨P⟩ / 1 mW)   (en dBm)
#   Rapport signal sur bruit : SNR_dB = 10 log(P_signal / P_bruit)
#                                     = 20 log(U_eff,signal / U_eff,bruit)
# Le curseur blanc parcourt une période : l'aire sous u²(t) s'accumule
# et sa moyenne converge vers ⟨u²⟩.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

FORMES = ['sinusoïdal', 'triangulaire', 'carré', 'rectangulaire']
F0 = 1000.0
T = 1 / F0
C_U, C_U2, C_B = '#f1c40f', '#ff6b81', '#95a5a6'
rng = np.random.default_rng(1)
BRUIT = rng.normal(0, 1, 2000)

def motif(forme, ph, r):
    if forme == 'sinusoïdal':
        return np.cos(2 * np.pi * ph)
    if forme == 'triangulaire':
        return 1 - 4 * np.abs(np.mod(ph, 1) - 0.5)
    if forme == 'carré':
        return np.where(np.mod(ph, 1) < 0.5, 1.0, -1.0)
    return np.where(np.mod(ph, 1) < r, 1.0, -1.0)

def fmt(v, n=2):
    return f"{v:.{n}f}".replace('.', ',')

def pfmt(p):
    for k, u in ((1, 'W'), (1e-3, 'mW'), (1e-6, 'µW'), (1e-9, 'nW')):
        if p >= k * 0.999:
            return f"{p / k:.3g} {u}".replace('.', ',')
    return f"{p:.2e} W".replace('.', ',')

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
titre = fig.suptitle("Valeur efficace, puissance, dBm et rapport signal sur bruit", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_u = fig.add_axes([0.05, 0.62, 0.58, 0.29])
ax_c = fig.add_axes([0.05, 0.30, 0.58, 0.26])
ax_d = fig.add_axes([0.05, 0.19, 0.58, 0.05])
ax_i = fig.add_axes([0.67, 0.05, 0.32, 0.86])
for ax in (ax_u, ax_c):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_u.set_xlim(0, 2); ax_u.set_ylabel("u (V)", fontsize=9, color='#aaa')
ax_u.set_title("Signal u(t) (deux périodes)", fontsize=10, color='white', pad=4)
ax_u.tick_params(labelbottom=False)
ax_c.set_xlim(0, 2); ax_c.set_ylabel("u² (V²)", fontsize=9, color='#aaa')
ax_c.set_xlabel("t / T", fontsize=9, color='#aaa', labelpad=1)
ax_c.set_title("u²(t) : l'aire sous la courbe sur une période donne ⟨u²⟩", fontsize=10, color='white', pad=4)
ax_d.set_facecolor('#080818'); ax_d.set_yticks([])
ax_d.set_xlim(-40, 40); ax_d.set_ylim(0, 1)
ax_d.tick_params(colors='#aaa', labelsize=8)
ax_d.set_xlabel("niveau de puissance N (dBm)", fontsize=8.5, color='#aaa', labelpad=1)
for sp in ax_d.spines.values(): sp.set_edgecolor('#333')
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

lu, = ax_u.plot([], [], color=C_U, lw=2, zorder=4)
lb, = ax_u.plot([], [], color=C_B, lw=0.8, alpha=0.9)
lc, = ax_c.plot([], [], color=C_U2, lw=2)
anim.ajouter(lu, lb, lc)
c_u, c_c, c_d, c_i = (Calque(anim, a) for a in (ax_u, ax_c, ax_d, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.05, 0.02, 0.10, 0.13]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, FORMES, active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, pas, col):
    ax = fig.add_axes(rect); ax.set_facecolor('#0d0d20')
    s = Slider(ax, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white')
    anim.curseur(s)
    return s

sl_um = curseur([0.22, 0.125, 0.15, 0.022], 'U_m (V)', 0.1, 6, 3.0, 0.1, C_U)
sl_off = curseur([0.22, 0.085, 0.15, 0.022], '⟨u⟩ (V)', -3, 3, 0.0, 0.1, C_U)
sl_r = curseur([0.22, 0.045, 0.15, 0.022], 'r', 0.1, 0.9, 0.25, 0.05, C_U)
sl_R = curseur([0.47, 0.125, 0.15, 0.022], 'R (Ω)', 8, 1000, 50, 1, '#bbb')
sl_snr = curseur([0.47, 0.085, 0.15, 0.022], 'SNR (dB)', 0, 40, 20, 1, C_B)
axb = fig.add_axes([0.47, 0.025, 0.07, 0.04])
btn = sans_blit(Button, axb, 'Bruit : non', color='#2c2c54', hovercolor='#2c2c54')
btn.label.set_color('white'); btn.label.set_fontsize(9)
anim.ajouter(btn.label, lent=True)
axb2 = fig.add_axes([0.55, 0.025, 0.07, 0.04])
btn2 = sans_blit(Button, axb2, 'Pause', color='#2c2c54', hovercolor='#2c2c54')
btn2.label.set_color('white'); btn2.label.set_fontsize(9)
anim.ajouter(btn2.label, lent=True)

etat = {'forme': 'sinusoïdal', 'bruit': False, 'pause': False, 'x': 0.0}
X = np.linspace(0, 2, 2000)

def valeurs():
    um, off, r = sl_um.val, sl_off.val, sl_r.val
    u = off + um * motif(etat['forme'], X, r)
    return u, u**2, np.mean(u[X < 1]), np.mean(u[X < 1]**2)

def recalculer(v=None):
    u, u2, moy, m2 = valeurs()
    ax_u.set_ylim(min(u.min(), 0) * 1.3 - 0.5, max(u.max(), 0) * 1.3 + 0.5)
    ax_c.set_ylim(0, u2.max() * 1.25 + 0.1)
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    if not etat['pause']:
        etat['x'] = (etat['x'] + dt / 4) % 1.25          # balayage d'une période en 4 s
    xc = min(etat['x'], 1.0)
    u, u2, moy, m2 = valeurs()
    ueff = np.sqrt(m2)
    lu.set_data(X, u)
    lc.set_data(X, u2)
    snr = sl_snr.val
    ueff_b = ueff / 10**(snr / 20)
    if etat['bruit']:
        lb.set_data(X, u + ueff_b * BRUIT)
    else:
        lb.set_data([], [])
    R = sl_R.val
    P = m2 / R
    N = 10 * np.log10(P / 1e-3)

    c = c_u
    c.debut()
    c.hligne(moy, color='#e74c3c', lw=1.2, ls='--')
    c.texte(1.99, moy, ' ⟨u⟩', color='#e74c3c', fontsize=9, va='bottom', ha='right')
    c.hligne(ueff, color='#2ecc71', lw=1.4, ls='-.')
    c.texte(1.99, ueff, ' U_eff', color='#2ecc71', fontsize=9, va='bottom', ha='right')
    c.fin()

    c = c_c
    c.debut()
    m = X <= xc
    c.polygone(np.column_stack([np.r_[X[m], xc, 0], np.r_[u2[m], 0, 0]]), facecolor=C_U2, alpha=0.3)
    c.vligne(xc, color='white', lw=1)
    run = np.mean(u2[m]) if m.sum() > 1 else u2[0]
    c.hligne(m2, color='#2ecc71', lw=1.4, ls='--')
    c.texte(1.99, m2, ' ⟨u²⟩', color='#2ecc71', fontsize=9, va='bottom', ha='right')
    c.ligne([0, xc], [run, run], color='white', lw=1.2, ls=':')
    c.texte(xc, ax_c.get_ylim()[1] * 0.95, f"  aire / durée = {fmt(run)} V²", color='white', fontsize=9,
            va='top')
    c.vligne(1.0, color='#888', lw=0.8, ls=':')
    c.fin()

    c = c_d
    c.debut()
    for x0, x1, col in ((-40, 0, '#2471a3'), (0, 40, '#c0392b')):
        c.rectangle(x0, 0, x1 - x0, 1, facecolor=col, alpha=0.35)
    c.ligne([min(max(N, -40), 40)] * 2, [0, 1], color='white', lw=3)
    c.texte(min(max(N, -40), 39) + 0.8, 0.5, f"{fmt(N, 1)} dBm", color='white', fontsize=9.5,
            ha='left', va='center', fontweight='bold')
    c.texte(-39, 0.5, '0 dBm = 1 mW', color='#ddd', fontsize=8, ha='left', va='center')
    c.fin()

    # --- Panneau
    c = c_i
    Tr = ax_i.transAxes
    c.debut()
    f = etat['forme']
    alt = {'sinusoïdal': (r"U_m/\sqrt{2}", sl_um.val / np.sqrt(2)),
           'triangulaire': (r"U_m/\sqrt{3}", sl_um.val / np.sqrt(3)),
           'carré': (r"U_m", sl_um.val)}.get(f)
    lignes = [
        ("Valeur efficace", C_U2, 11, 'bold', False),
        (r"$U_{eff} = \sqrt{\langle u^2 \rangle} = \sqrt{\dfrac{A'_{totale}}{T}}$", 'white', 13, 'normal', True),
        (f"⟨u²⟩ = {fmt(m2, 3)} V²   →   U_eff = {fmt(ueff, 3)} V", 'white', 10.5, 'bold', False),
    ]
    if alt:
        lignes.append((r"$U_{alt,eff} = %s = %s\ \mathrm{V}$" % (alt[0], fmt(alt[1], 3)), 'white', 12.5,
                       'normal', True))
        if abs(sl_off.val) > 1e-9:
            lignes.append((r"$U_{eff} = \sqrt{\langle u\rangle^2 + U_{alt,eff}^2} = %s\ \mathrm{V}$"
                           % fmt(np.sqrt(sl_off.val**2 + alt[1]**2), 3), 'white', 12.5, 'normal', True))
    else:
        lignes.append(("motif rectangulaire : on utilise la méthode de l'aire", '#ccc', 9.5, 'normal', False))
    lignes += [
        ("", None, 0, '', False),
        ("Puissance moyenne dans R", C_U2, 11, 'bold', False),
        (r"$\langle P \rangle = \dfrac{U_{eff}^2}{R} = \dfrac{%s^2}{%d} = %s$"
         % (fmt(ueff, 2), int(R), pfmt(P).replace('µ', r'\mu ')), 'white', 13, 'normal', True),
        (r"$N = 10\log\left(\dfrac{\langle P\rangle}{1\ \mathrm{mW}}\right) = %s\ \mathrm{dBm}$" % fmt(N, 1),
         'white', 13, 'normal', True),
        ("", None, 0, '', False),
        ("Rapport signal sur bruit", C_B, 11, 'bold', False),
        (r"$SNR_{dB} = 10\log\dfrac{P_{signal}}{P_{bruit}} = 20\log\dfrac{U_{eff,signal}}{U_{eff,bruit}}$",
         'white', 12, 'normal', True),
        (f"SNR = {snr:.0f} dB  →  U_eff,bruit = {fmt(ueff_b, 3)} V   (P_s / P_b = {10**(snr / 10):.4g})"
         .replace('.', ','), '#ccc', 9.5, 'normal', False),
        ("Activez le bruit puis diminuez le SNR : le signal disparaît.", '#888', 9, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.04, y, txt, transform=Tr, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.048
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_forme(label):
    etat['forme'] = label
    recalculer()

def bruit(event=None):
    etat['bruit'] = not etat['bruit']
    btn.label.set_text('Bruit : ' + ('oui' if etat['bruit'] else 'non'))

def pause(event=None):
    etat['pause'] = not etat['pause']
    btn2.label.set_text('Reprendre' if etat['pause'] else 'Pause')

radio.on_clicked(on_forme)
for s_ in (sl_um, sl_off, sl_r):
    s_.on_changed(recalculer)
btn.on_clicked(bruit)
btn2.on_clicked(pause)

# ============================================================
# LANCEMENT
# ============================================================

recalculer()
anim.ajouter(titre)
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Sinus de U_m = 3 V : vérifiez U_eff = U_m/√2. Et pour le triangle, le carré ?
# 2. Ajoutez ⟨u⟩ = 2 V : U_eff augmente-t-elle ? Vérifiez la formule.
# 3. Pour quelle valeur de U_m obtient-on 0 dBm dans R = 50 Ω ?
# 4. Doublez U_m : de combien de dB le niveau N augmente-t-il ?
# 5. Bruit : pour quel SNR le signal reste-t-il bien reconnaissable ?

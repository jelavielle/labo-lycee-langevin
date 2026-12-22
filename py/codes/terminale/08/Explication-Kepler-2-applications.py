# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : 2e loi de Kepler (loi des aires) — applications
# Niveau : Terminale spécialité (chapitre 8 : lois de Kepler)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Loi des aires : le segment astre central – objet balaie des AIRES ÉGALES
# pendant des DURÉES ÉGALES. Conséquence : l'objet va vite au périhélie
# (près de l'astre central) et lentement à l'aphélie :
#       r_p × v_p = r_a × v_a
#
# Trois applications réelles :
#   - la Terre : les saisons n'ont pas la même durée (l'été boréal dure
#     93,6 jours, l'hiver 89,0 jours) car la Terre passe au périhélie début
#     janvier ;
#   - la comète de Halley : 54 km/s au périhélie, moins de 1 km/s à
#     l'aphélie ; elle passe l'essentiel de ses 75 ans loin du Soleil ;
#   - les satellites russes Molniya : orbite très allongée, ils passent
#     près de 9 h sur 12 h du côté de l'apogée, au-dessus de la Russie.
#
# (Pour le professeur : le mouvement est calculé exactement avec l'équation
#  de Kepler M = E − e sin E ; vitesse par v² = GM(2/r − 1/a).)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

UA = 1.496e11
CAS = {
    'La Terre et les saisons': dict(a=1.0 * UA, e=0.0167, T=365.256 * 86400, GM=1.327e20,
                                    unite=UA, nom_u='UA', centre='Soleil', objet='Terre',
                                    peri='périhélie', apo='aphélie', duree_anim=24.0),
    'La comète de Halley': dict(a=17.83 * UA, e=0.967, T=75.3 * 365.25 * 86400, GM=1.327e20,
                                unite=UA, nom_u='UA', centre='Soleil', objet='Halley',
                                peri='périhélie', apo='aphélie', duree_anim=26.0),
    'Un satellite Molniya': dict(a=26554e3, e=0.72, T=43080.0, GM=3.986e14, unite=1e3,
                                 nom_u='km', centre='Terre', objet='Molniya', peri='périgée',
                                 apo='apogée', duree_anim=20.0),
}
PLANETES = [(1.0, 'Terre'), (5.20, 'Jupiter'), (9.54, 'Saturne'), (19.2, 'Uranus'), (30.1, 'Neptune')]
VARPI = np.radians(102.95)                 # longitude du périhélie de la Terre
SAISONS = [('printemps', 0, '#2ecc71'), ('été', 90, '#f1c40f'), ('automne', 180, '#e67e22'),
           ('hiver', 270, '#5dade2')]
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre',
        'octobre', 'novembre', 'décembre']
JOURS_MOIS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
N_SECT = 12

def kepler(M, e):
    """Anomalie excentrique E telle que M = E − e sin E (méthode de Newton)."""
    E = M + e * np.sin(M) if e < 0.8 else np.pi * np.ones_like(M)
    for _ in range(40):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def position(C, t):
    """Position (x, y) en m, rayon r, anomalie vraie ν à la date t (t = 0 au périhélie)."""
    a, e = C['a'], C['e']
    M = 2 * np.pi * np.asarray(t, float) / C['T']
    E = kepler(np.mod(M, 2 * np.pi), e)
    x = a * (np.cos(E) - e)
    y = a * np.sqrt(1 - e**2) * np.sin(E)
    return x, y, np.hypot(x, y), np.arctan2(y, x)

def date_anomalie(C, nu):
    """Date (s, depuis le périhélie) du passage à l'anomalie vraie ν."""
    e = C['e']
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    M = E - e * np.sin(E)
    return np.mod(M, 2 * np.pi) / (2 * np.pi) * C['T']

def vitesse(C, r):
    return np.sqrt(C['GM'] * (2 / r - 1 / C['a']))

def date_texte(jours):
    j = (jours + 3.0) % 365.25                    # périhélie le 3 janvier
    for k, n in enumerate(JOURS_MOIS):
        if j < n:
            return f"{int(j) + 1} {MOIS[k]}"
        j -= n
    return "31 décembre"

def num(v, n=1):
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
# VISITE GUIDÉE (version expliquée)
# Un bandeau en bas de la fenêtre présente les étapes de l'explication :
# un titre, un texte, l'équation correspondante. Chaque étape règle
# elle-même l'animation (curseurs, boutons) pour montrer ce qu'elle explique,
# et peut entourer l'endroit à regarder.
#   Boutons : ◀ étape précédente   ▶ étape suivante   lecture automatique
#   Clavier : flèches gauche / droite, barre d'espace (lecture automatique)
# ============================================================

import textwrap


class Guide:
    def __init__(self, anim, etapes, bande=2.0, largeur_texte=112):
        """etapes : liste de dictionnaires
             titre, texte, eq (équation entre $...$, facultative),
             action (fonction appelée en arrivant sur l'étape, facultative),
             cible (fonction renvoyant (axe, x, y) : endroit à entourer, facultative),
             duree (secondes en lecture automatique, 12 par défaut)"""
        self.anim, self.fig, self.etapes = anim, anim.fig, etapes
        self.largeur_texte = largeur_texte
        self.k, self.auto, self.chrono, self.phase = 0, False, 0.0, 0.0
        fig = self.fig
        # 1) On agrandit la fenêtre vers le bas et on remonte tout le contenu
        W, H = fig.get_size_inches()
        H2 = H + bande
        b, f = bande / H2, H / H2
        for ax in fig.axes:
            p = ax.get_position(original=True)
            ax.set_position([p.x0, b + p.y0 * f, p.width, p.height * f])
        for t in fig.texts:
            x, y = t.get_position()
            t.set_position((x, b + y * f))
        fig.set_size_inches(W, H2)
        self._adapter_a_l_ecran(W, H2)
        # 2) Le bandeau d'explication
        ax = fig.add_axes([0.008, 0.01, 0.984, b - 0.02])
        ax.set_facecolor('#11112a'); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor('#f1c40f'); sp.set_linewidth(1.5)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        self.ax = ax
        self.t_num = ax.text(0.008, 0.93, '', color='#aaa', fontsize=9, va='top')
        self.t_titre = ax.text(0.008, 0.80, '', color='#f1c40f', fontsize=13.5,
                               fontweight='bold', va='top')
        self.t_texte = ax.text(0.008, 0.60, '', color='white', fontsize=10.5, va='top',
                               linespacing=1.3)
        self.t_eq = ax.text(0.775, 0.52, '', color='#f9e79f', fontsize=21, ha='center',
                            va='center')
        ax.plot([0.585, 0.585], [0.08, 0.92], color='#333355', lw=1)
        self.points, = ax.plot([], [], 'o', ms=6, ls='none')
        self.point_actif, = ax.plot([], [], 'o', color='#f1c40f', ms=8, ls='none')
        anim.ajouter(self.t_num, self.t_titre, self.t_texte, self.t_eq, lent=True)
        anim.ajouter(self.points, self.point_actif)
        # 3) Boutons
        from matplotlib.widgets import Button
        hb = (b - 0.04) / 3.3
        def bouton(i, txt, rappel):
            axb = fig.add_axes([0.932, 0.018 + i * (hb + 0.006), 0.055, hb])
            bt = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
            bt.label.set_color('white'); bt.label.set_fontsize(10)
            bt.on_clicked(rappel)
            return bt
        self.b_auto = bouton(0, 'lecture auto', lambda e: self.basculer_auto())
        self.b_suiv = bouton(1, 'suivant ▶', lambda e: self.aller(self.k + 1))
        self.b_prec = bouton(2, '◀ précédent', lambda e: self.aller(self.k - 1))
        anim.ajouter(self.b_auto.label, lent=True)
        fig.canvas.mpl_connect('key_press_event', self._clavier)
        # 4) Cercles qui montrent l'endroit à regarder (un par axe, créés à la demande)
        self.cercles = {}
        self.aller(0)

    def _adapter_a_l_ecran(self, W, H):
        """Réduit la résolution si la fenêtre ne tient pas dans l'écran (tout est
        réduit dans les mêmes proportions : rien ne se chevauche)."""
        try:
            fen = self.fig.canvas.manager.window
            hs, ws = fen.winfo_screenheight(), fen.winfo_screenwidth()
            dpi = min(self.fig.dpi, 0.86 * hs / H, 0.98 * ws / W)
            self.fig.set_dpi(dpi)
            self.fig.set_size_inches(W, H, forward=True)
        except Exception:
            pass

    def _clavier(self, event):
        if event.key == 'right':
            self.aller(self.k + 1)
        elif event.key == 'left':
            self.aller(self.k - 1)
        elif event.key == ' ':
            self.basculer_auto()

    def basculer_auto(self):
        self.auto = not self.auto
        self.chrono = 0.0
        self.b_auto.label.set_text('pause' if self.auto else 'lecture auto')

    def aller(self, k):
        k = max(0, min(k, len(self.etapes) - 1))
        self.k, self.chrono = k, 0.0
        e = self.etapes[k]
        n = len(self.etapes)
        self.t_num.set_text(f'Étape {k + 1} / {n}')
        self.t_titre.set_text(e.get('titre', ''))
        texte = '\n'.join(textwrap.fill(par, self.largeur_texte)
                          for par in e.get('texte', '').split('\n'))
        self.t_texte.set_text(texte)
        eq = e.get('eq', '')
        self.t_eq.set_text(eq)
        self.t_eq.set_fontsize(max(14, 21 - max(0, len(eq) - 55) / 10))   # longue : plus petite
        xs = 0.008 + np.arange(n) * 0.016
        self.points.set_data(xs + 0.004, [0.06] * n)
        self.points.set_color('#555577')
        self.point_actif.set_data([xs[k] + 0.004], [0.06])
        if e.get('action'):
            e['action']()

    def _cercle(self, ax):
        ancien = self.cercles.get(ax)
        if ancien is not None and ancien not in ax.get_lines():   # l'axe a été effacé (cla)
            self.anim.retirer(ancien)
            del self.cercles[ax]
            self.anim.tout_redessiner()          # efface la trace de l'ancien cercle
        if ax not in self.cercles:
            c, = ax.plot([], [], 'o', mfc='none', mec='#f1c40f', mew=3, ms=40, zorder=50,
                         scalex=False, scaley=False)
            self.anim.ajouter(c)
            self.cercles[ax] = c
        return self.cercles[ax]

    def envelopper(self, maj):
        """Fonction d'animation complète : animation + lecture auto + cercle de repère."""
        def maj_guidee(dt):
            maj(dt)
            if self.auto:
                self.chrono += dt
                if self.chrono > self.etapes[self.k].get('duree', 12):
                    if self.k < len(self.etapes) - 1:
                        self.aller(self.k + 1)
                    else:
                        self.basculer_auto()
            self.phase = (self.phase + dt) % 1.2
            cible = self.etapes[self.k].get('cible')
            vise = cible() if cible else None
            for ax, c in list(self.cercles.items()):
                if c not in ax.get_lines():          # axe effacé (cla) : on oublie ce cercle
                    self.anim.retirer(c)
                    del self.cercles[ax]
                    self.anim.tout_redessiner()
                elif vise is None or vise[0] is not ax:
                    if len(c.get_xdata()):
                        c.set_data([], [])
            if vise is not None:
                ax, x, y = vise[:3]
                if len(vise) > 3 and vise[3] == 'axes':      # position en fraction de l'axe
                    x, y = ax.transData.inverted().transform(ax.transAxes.transform((x, y)))
                c = self._cercle(ax)
                c.set_data([x], [y])
                c.set_markersize(34 + 10 * abs(np.sin(np.pi * self.phase / 1.2)))
        return maj_guidee

    def lancer(self, maj):
        self.anim.lancer(self.envelopper(maj))


# ============================================================
# FIGURE ET AXES
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_o = fig.add_axes([0.02, 0.24, 0.58, 0.68])
ax_v = fig.add_axes([0.25, 0.05, 0.35, 0.14])
ax_i = fig.add_axes([0.63, 0.05, 0.36, 0.87])
ax_o.set_facecolor('#05050f'); ax_o.set_xticks([]); ax_o.set_yticks([])
ax_o.set_aspect('equal', adjustable='box')
for sp in ax_o.spines.values(): sp.set_edgecolor('#333')
ax_v.set_facecolor('#080818')
ax_v.tick_params(colors='#aaa', labelsize=8)
ax_v.grid(True, alpha=0.15, color='#444')
for sp in ax_v.spines.values(): sp.set_edgecolor('#333')
ax_v.set_ylabel("v (km/s)", fontsize=8.5, color='#aaa')
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

orbite, = ax_o.plot([], [], color='#888', lw=1.2, zorder=2)
astre, = ax_o.plot([], [], 'o', color='#3498db', ms=10, mec='white', zorder=8)
courbe_v, = ax_v.plot([], [], color='#2ecc71', lw=1.8)
pt_v, = ax_v.plot([], [], 'o', color='white', ms=6)
anim.ajouter(astre, pt_v)
c_o, c_v, c_i = Calque(anim, ax_o), Calque(anim, ax_v), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.05, 0.20, 0.14])
ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(CAS), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
boutons = {}
for k, (cle, txt) in enumerate([('pause', 'Pause'), ('secteurs', 'Aires égales : oui')]):
    axb = fig.add_axes([0.02 + 0.105 * k, 0.195, 0.095, 0.035])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'cas': list(CAS)[0], 't': 0.0, 'pause': False, 'secteurs': True}

def choisir(nom):
    etat['cas'] = nom
    etat['t'] = 0.0
    C = CAS[nom]
    u = C['unite']
    ts = np.linspace(0, C['T'], 721)
    x, y, r, nu = position(C, ts)
    orbite.set_data(x / u, y / u)
    rp, ra = C['a'] * (1 - C['e']) / u, C['a'] * (1 + C['e']) / u
    b = C['a'] * np.sqrt(1 - C['e']**2) / u
    ax_o.set_xlim(-ra * 1.12, rp * 1.3)
    ax_o.set_ylim(-b * 1.25, b * 1.25)
    V = vitesse(C, r) / 1e3
    jours = C['T'] / 86400
    tt = ts / C['T'] * (jours if jours < 1000 else jours / 365.25)
    courbe_v.set_data(tt, V)
    ax_v.set_xlim(0, tt[-1]); ax_v.set_ylim(0, V.max() * 1.12)
    ax_v.set_xlabel("t (" + ('jours' if 1 < jours < 1000 else 'années' if jours >= 1000 else
                             'h') + ") depuis le " + C['peri'], fontsize=8.5, color='#aaa',
                    labelpad=1)
    if jours <= 1:
        courbe_v.set_data(ts / 3600, V)
        ax_v.set_xlim(0, C['T'] / 3600)
    titre.set_text("2e loi de Kepler — " + nom)
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    C = CAS[etat['cas']]
    u = C['unite']
    if not etat['pause']:
        etat['t'] = (etat['t'] + dt * C['T'] / C['duree_anim']) % C['T']
    t = etat['t']
    x, y, r, nu = (float(q) for q in position(C, t))
    v = vitesse(C, r)
    astre.set_data([x / u], [y / u])
    jours = C['T'] / 86400
    tg = t / 3600 if jours <= 1 else t / 86400 if jours < 1000 else t / 86400 / 365.25
    pt_v.set_data([tg], [v / 1e3])
    rp, ra = C['a'] * (1 - C['e']), C['a'] * (1 + C['e'])
    vp, va = vitesse(C, rp), vitesse(C, ra)
    terre = etat['cas'].startswith('La Terre')

    c = c_o
    c.debut()
    if C['centre'] == 'Soleil':
        c.ligne([0], [0], 'o', color='#f39c12', ms=26 if terre else 9, alpha=0.3, zorder=3)
        c.ligne([0], [0], 'o', color='#f1c40f', ms=16 if terre else 6, zorder=4)
    else:
        th = np.linspace(0, 2 * np.pi, 80)
        R = 6371e3 / u
        c.polygone(np.column_stack([R * np.cos(th), R * np.sin(th)]), facecolor='#2e86c1',
                   edgecolor='#85c1e9', lw=1, zorder=4)
    if etat['cas'].startswith('La comète'):
        th = np.linspace(0, 2 * np.pi, 120)
        for ap, nom in PLANETES:
            c.ligne(ap * np.cos(th), ap * np.sin(th), color='#34495e', lw=0.8, ls=':', zorder=1,
                    clip_on=True)
            c.texte(-ap, 0.3, nom, color='#5d6d7e', fontsize=7.5, ha='center', clip_on=True)
    # secteurs balayés pendant des durées égales (T / 12)
    if terre:
        for k, (nom, lam, col) in enumerate(SAISONS):
            # longitude héliocentrique de la Terre = longitude du Soleil vu de la Terre + 180°
            nu0, nu1 = np.radians(lam + 180) - VARPI, np.radians(lam + 270) - VARPI
            t0, t1 = date_anomalie(C, nu0), date_anomalie(C, nu1)
            if t1 < t0:
                t1 += C['T']
            ts = np.linspace(t0, t1, 40)
            xs, ys, _, _ = position(C, ts)
            c.polygone(np.column_stack([np.r_[0, xs / u, 0], np.r_[0, ys / u, 0]]), facecolor=col,
                       alpha=0.25 if etat['secteurs'] else 0.0, zorder=1)
            xm, ym, _, _ = position(C, (t0 + t1) / 2)
            c.texte(float(xm) / u * 0.62, float(ym) / u * 0.62,
                    f"{nom}\n{num((t1 - t0) / 86400)} j", color=col, fontsize=10, ha='center',
                    va='center', fontweight='bold', zorder=5)
            xa, ya, _, _ = position(C, t0)
            c.ligne([0, float(xa) / u * 1.08], [0, float(ya) / u * 1.08], color=col, lw=0.8,
                    ls='--', zorder=2)
    elif etat['secteurs']:
        for k in range(N_SECT):
            ts = np.linspace(k, k + 1, 30) * C['T'] / N_SECT
            xs, ys, _, _ = position(C, ts)
            c.polygone(np.column_stack([np.r_[0, xs / u, 0], np.r_[0, ys / u, 0]]),
                       facecolor='#f1c40f' if k % 2 else '#3498db', alpha=0.22, zorder=1)
        xs, ys, _, _ = position(C, np.arange(N_SECT) * C['T'] / N_SECT)
        c.ligne(xs / u, ys / u, 'o', color='white', ms=4, zorder=5)
    c.ligne([0, x / u], [0, y / u], color='white', lw=1, alpha=0.7, zorder=6)
    # vecteur vitesse
    x2, y2, _, _ = position(C, t + C['T'] * 1e-4)
    d = np.array([x2 - x, y2 - y]); d /= np.linalg.norm(d)
    L = 0.18 * ra / u * v / vp
    c.fleche(x / u, y / u, x / u + d[0] * L, y / u + d[1] * L, color='#2ecc71', lw=2.2, taille=13,
             zorder=9)
    c.texte(rp / u, 0, f"  {C['peri']}", color='#ccc', fontsize=8.5, va='center', zorder=5)
    c.texte(-ra / u, 0, f"{C['apo']}  ", color='#ccc', fontsize=8.5, va='center', ha='right',
            zorder=5)
    if terre:
        c.texte(x / u, y / u + 0.12, date_texte(t / 86400), color='white', fontsize=9.5,
                ha='center', fontweight='bold', zorder=9)
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lignes = [
        ("Loi des aires", '#f1c40f', 11, 'bold', False),
        ("Le segment " + C['centre'] + " – " + C['objet'] + " balaie des aires égales", 'white', 9.5,
         'normal', False),
        ("pendant des durées égales.", 'white', 9.5, 'normal', False),
        (r"$\dfrac{\mathrm{aire\ balay\acute ee}}{\mathrm{dur\acute ee}} = \mathrm{constante}"
         r"\quad\Rightarrow\quad r_p\,v_p = r_a\,v_a$".replace(r'\acute e', 'é'), 'white', 13,
         'normal', True),
        ("", None, 0, '', False),
        (f"{C['peri']} : r = {num(rp / C['unite'], 3 if C['unite'] == UA else 0)} {C['nom_u']}   "
         f"v = {num(vp / 1e3, 2)} km/s", '#2ecc71', 10, 'bold', False),
        (f"{C['apo']} : r = {num(ra / C['unite'], 3 if C['unite'] == UA else 0)} {C['nom_u']}   "
         f"v = {num(va / 1e3, 2)} km/s", '#e67e22', 10, 'bold', False),
        (f"rapport : v_p / v_a = r_a / r_p = {num(ra / rp, 2)}", 'white', 10, 'normal', False),
        (f"en ce moment : r = {num(r / C['unite'], 3 if C['unite'] == UA else 0)} {C['nom_u']},  "
         f"v = {num(v / 1e3, 2)} km/s", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
    ]
    if terre:
        durees = []
        for nom, lam, col in SAISONS:
            t0 = date_anomalie(C, np.radians(lam + 180) - VARPI)
            t1 = date_anomalie(C, np.radians(lam + 270) - VARPI)
            durees.append(((t1 - t0) % C['T']) / 86400)
        lignes += [
            ("Application : des saisons de durées inégales", '#f1c40f', 10.5, 'bold', False),
            ("Chaque saison correspond à un quart de tour (90°) autour du Soleil.", '#ccc', 9.5,
             'normal', False),
            ("La Terre passe au périhélie vers le 3 janvier : elle va plus vite", '#ccc', 9.5,
             'normal', False),
            ("en hiver (boréal), plus lentement en été.", '#ccc', 9.5, 'normal', False),
            (f"printemps {num(durees[0])} j   été {num(durees[1])} j   automne {num(durees[2])} j   "
             f"hiver {num(durees[3])} j", 'white', 9.5, 'bold', False),
            (f"printemps + été = {num(durees[0] + durees[1])} j  >  automne + hiver = "
             f"{num(durees[2] + durees[3])} j", '#2ecc71', 10, 'bold', False),
            ("(excentricité e = 0,0167 : l'orbite paraît circulaire, mais l'écart", '#888', 9,
             'normal', False),
            ("de durée atteint 7 jours ; il est mesuré depuis Kepler.)", '#888', 9, 'normal', False),
        ]
    elif etat['cas'].startswith('La comète'):
        lignes += [
            ("Application : la comète de Halley (e = 0,967)", '#f1c40f', 10.5, 'bold', False),
            ("Période 75,3 ans ; dernier passage au périhélie en 1986, prochain en 2061.", '#ccc',
             9.5, 'normal', False),
            ("Points blancs : positions tous les T/12 ≈ 6,3 ans. Elles sont serrées loin", '#ccc',
             9.5, 'normal', False),
            ("du Soleil : la comète y passe presque tout son temps.", '#ccc', 9.5, 'normal', False),
            ("Elle ne reste qu'environ 1 an à moins de 2 UA du Soleil : c'est là", '#ccc', 9.5,
             'normal', False),
            ("qu'elle développe sa queue et devient visible.", '#ccc', 9.5, 'normal', False),
        ]
    else:
        fr = 0.5 + C['e'] / np.pi
        lignes += [
            ("Application : les satellites Molniya (e = 0,72)", '#f1c40f', 10.5, 'bold', False),
            ("Satellites de télécommunication russes, période 12 h environ.", '#ccc', 9.5,
             'normal', False),
            ("Lents à l'apogée (≈ 40 000 km d'altitude) placée au-dessus de la Russie,", '#ccc',
             9.5, 'normal', False),
            ("rapides au périgée : ils restent longtemps visibles des hautes latitudes,", '#ccc',
             9.5, 'normal', False),
            ("où les satellites géostationnaires sont trop bas sur l'horizon.", '#ccc', 9.5,
             'normal', False),
            (f"Temps passé dans la moitié côté apogée : {num(100 * fr, 0)} % "
             f"≈ {num(fr * C['T'] / 3600)} h sur {num(C['T'] / 3600)} h", '#2ecc71', 10, 'bold', False),
        ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.075 if maths else 0.043
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def basculer(cle):
    if cle == 'pause':
        etat['pause'] = not etat['pause']
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')
    else:
        etat['secteurs'] = not etat['secteurs']
        boutons['secteurs'].label.set_text('Aires égales : ' + ('oui' if etat['secteurs'] else 'non'))

radio.on_clicked(choisir)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

choisir(etat['cas'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(CAS)

def regler(k, secteurs=True, t=None):
    if etat['cas'] != NOMS[k]:
        radio.set_active(k)
    if etat['secteurs'] != secteurs:
        basculer('secteurs')
    if t is not None:
        etat['t'] = t * CAS[NOMS[k]]['T']
    if etat['pause']:
        basculer('pause')

def astre_():
    C = CAS[etat['cas']]
    x, y, _, _ = position(C, etat['t'])
    return ax_o, float(x) / C['unite'], float(y) / C['unite']

def point(cote):
    C = CAS[etat['cas']]
    r = C['a'] * (1 - C['e']) if cote == 'p' else -C['a'] * (1 + C['e'])
    return ax_o, r / C['unite'], 0

ETAPES = [
    dict(titre="1. La loi des aires",
         texte="Le segment qui relie le Soleil à la planète balaie des aires égales pendant des durées égales. "
               "Pour la Terre, l'orbite est presque un cercle (e = 0,0167) : la vitesse varie peu.",
         eq=r"$\dfrac{\mathrm{aire\ balayée}}{\mathrm{durée}} = \mathrm{constante}$",
         action=lambda: regler(0, t=0.0), cible=astre_, duree=12),
    dict(titre="2. Plus vite au périhélie",
         texte="Près du Soleil, le segment est court : pour balayer la même aire dans le même temps, la planète "
               "doit aller plus vite. La Terre va à 30,3 km/s début janvier et à 29,3 km/s début juillet.",
         eq=r"$r_p\,v_p = r_a\,v_a \;\Rightarrow\; \dfrac{v_p}{v_a} = \dfrac{r_a}{r_p}$",
         cible=lambda: point('p'), duree=12),
    dict(titre="3. Des saisons de durées inégales",
         texte="Chaque saison correspond à un quart de tour autour du Soleil (90°). Comme la Terre va plus vite en "
               "hiver (boréal), l'hiver dure 89,0 jours seulement, et l'été 93,7 jours.",
         eq=r"$\mathrm{printemps + été} = 186{,}4\ \mathrm{j} \;>\; \mathrm{automne + hiver} = 178{,}8\ \mathrm{j}$",
         action=lambda: regler(0), cible=lambda: (ax_i, 0.5, 0.42, 'axes'), duree=14),
    dict(titre="4. La comète de Halley",
         texte="Son orbite est très allongée (e = 0,967) : de 0,59 UA à 35 UA du Soleil. Les secteurs colorés "
               "sont balayés pendant des durées égales (T/12 ≈ 6,3 ans) : ils ont la même aire.",
         eq=r"$T = 75{,}3\ \mathrm{ans} \qquad e = 0{,}967$",
         action=lambda: regler(1, t=0.03), cible=astre_, duree=13),
    dict(titre="5. Très rapide près du Soleil, très lente au loin",
         texte="La comète file à 54 km/s au périhélie et se traîne à moins de 1 km/s à l'aphélie. Elle passe "
               "l'essentiel de son temps loin du Soleil, et ne reste visible que quelques mois.",
         eq=r"$\dfrac{v_p}{v_a} = \dfrac{r_a}{r_p} = \dfrac{35{,}1}{0{,}59} \approx 60$",
         cible=lambda: point('a'), duree=13),
    dict(titre="6. Une application technique : Molniya",
         texte="Les satellites russes Molniya ont une orbite très allongée autour de la Terre, avec l'apogée au-"
               "dessus de la Russie. Lents à l'apogée, ils y restent environ 8,7 h sur 12 h : idéal pour les "
               "télécommunications à haute latitude.",
         eq=r"$\mathrm{fraction\ du\ temps\ côté\ apogée} \approx 73\ \%$",
         action=lambda: regler(2, t=0.3), cible=lambda: point('a'), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Terre : calculez v_p / v_a et comparez à r_a / r_p.
# 2. Pourquoi l'été (boréal) est-il la saison la plus longue alors que la
#    Terre est au plus loin du Soleil ?
# 3. Halley : comparez les vitesses au périhélie et à l'aphélie. Pourquoi
#    les points (positions à intervalles réguliers) sont-ils serrés à
#    l'aphélie ?
# 4. Molniya : pourquoi une orbite très allongée est-elle utile pour
#    couvrir la Russie ?

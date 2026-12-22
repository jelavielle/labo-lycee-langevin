# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Transmittance isochrone d'un filtre — RC, RL, RLC
# Niveau : BTS CIEL (C7 : fonction de transfert)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Un GBF applique e(t) = E cos(ωt) à l'entrée d'un filtre ; on observe la
# sortie s(t) = U_m cos(ωt + φ) en régime sinusoïdal forcé :
#       T(jω) = s / e        T = |T(jω)| = U_m / E        φ = arg T(jω)
# Filtres (pont diviseur de tension, sortie à vide) :
#   RC passe-bas     T = 1 / (1 + jRCω)                 ω_C = 1/(RC)
#   RL passe-haut    T = j(L/R)ω / (1 + j(L/R)ω)        ω_C = R/L
#   RLC passe-bas    T = 1 / (1 − LCω² + jRCω)          ω_0 = 1/√(LC) ; Q = (1/R)√(L/C)
#   RLC passe-bande  T = jRCω / (1 − LCω² + jRCω)       (sortie aux bornes de R)
# Résonance en amplitude du passe-bas d'ordre 2 si Q > 1/√2.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

E = 2.0                                  # amplitude du GBF (V)
FILTRES = ['RC passe-bas', 'RL passe-haut', 'RLC passe-bas', 'RLC passe-bande']
C_E, C_S, C_T = '#f1c40f', '#00d2ff', '#ff6b81'

def transmittance(nom, w, R, L, C):
    jw = 1j * w
    if nom == 'RC passe-bas':
        return 1 / (1 + jw * R * C)
    if nom == 'RL passe-haut':
        return jw * L / R / (1 + jw * L / R)
    if nom == 'RLC passe-bas':
        return 1 / (1 - L * C * w**2 + jw * R * C)
    return jw * R * C / (1 - L * C * w**2 + jw * R * C)

def sci(v, u):
    for k, p in ((1e9, 'G'), (1e6, 'M'), (1e3, 'k'), (1, ''), (1e-3, 'm'), (1e-6, 'µ'), (1e-9, 'n')):
        if abs(v) >= k * 0.999:
            return f"{v / k:.3g} {p}{u}".replace('.', ',')
    return f"{v:.3g} {u}".replace('.', ',')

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
titre = fig.suptitle("Transmittance isochrone d'un filtre : du GBF à la courbe d'amplification",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_c = fig.add_axes([0.02, 0.62, 0.30, 0.30])           # schéma
ax_o = fig.add_axes([0.37, 0.62, 0.30, 0.28])           # oscillogrammes
ax_t = fig.add_axes([0.06, 0.20, 0.61, 0.33])           # courbe T(f)
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.86])
ax_c.set_facecolor('#0d0d20'); ax_c.set_xticks([]); ax_c.set_yticks([])
ax_c.set_xlim(0, 10); ax_c.set_ylim(0, 6)
for sp in ax_c.spines.values(): sp.set_edgecolor('#333')
for ax in (ax_o, ax_t):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444', which='both')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_o.set_xlim(0, 2); ax_o.set_ylim(-2.6 * E, 2.6 * E)
ax_o.set_xlabel("t / T", fontsize=8.5, color='#aaa', labelpad=1)
ax_o.set_title("e(t) en jaune, s(t) en bleu", fontsize=9.5, color='white', pad=3)
ax_t.set_xscale('log')
ax_t.set_xlabel("f (Hz)  — échelle logarithmique", fontsize=9, color='#aaa', labelpad=1)
ax_t.set_ylabel("T = U_m / E", fontsize=9, color='#aaa')
ax_t.set_title("Courbe d'amplification T(f)", fontsize=10, color='white', pad=4)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

le, = ax_o.plot([], [], color=C_E, lw=2)
ls_, = ax_o.plot([], [], color=C_S, lw=2)
courbe, = ax_t.plot([], [], color=C_T, lw=2)
pt, = ax_t.plot([], [], 'o', color='white', ms=9, mec=C_T, mew=2, zorder=6)
anim.ajouter(le, ls_, pt)
c_c, c_o, c_t, c_i = (Calque(anim, a) for a in (ax_c, ax_o, ax_t, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.02, 0.12, 0.13])
ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, FILTRES, active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, pas, col):
    ax = fig.add_axes(rect); ax.set_facecolor('#0d0d20')
    s = Slider(ax, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_visible(False)
    anim.curseur(s)
    return s

sl_f = curseur([0.21, 0.12, 0.20, 0.022], 'log f (GBF)', 1, 6, 3.0, 0.01, C_E)
sl_R = curseur([0.21, 0.08, 0.20, 0.022], 'log R', 1, 5, np.log10(1000), 0.01, '#bbb')
sl_C = curseur([0.21, 0.04, 0.20, 0.022], 'log C', -9, -5, np.log10(100e-9), 0.01, '#bbb')
sl_L = curseur([0.50, 0.12, 0.15, 0.022], 'log L', -4, 0, np.log10(10e-3), 0.01, '#bbb')
etiq = {k: fig.text(x, y, '', color='white', fontsize=9, va='center')
        for k, x, y in (('f', 0.415, 0.131), ('R', 0.415, 0.091), ('C', 0.415, 0.051), ('L', 0.655, 0.131))}
for t_ in etiq.values():
    anim.ajouter(t_, lent=True)
boutons = {}
for k, (cle, txt) in enumerate([('balayage', 'Balayage en fréquence : non'), ('pause', 'Pause')]):
    axb = fig.add_axes([0.46 + 0.11 * k, 0.04, 0.10 if k == 0 else 0.07, 0.045])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'filtre': FILTRES[0], 'phase': 0.0, 'balayage': False, 'pause': False, 'sens': 1}

def composants():
    return 10**sl_R.val, 10**sl_L.val, 10**sl_C.val

def recalculer(v=None):
    R, L, C = composants()
    f = np.logspace(1, 6, 500)
    T = np.abs(transmittance(etat['filtre'], 2 * np.pi * f, R, L, C))
    courbe.set_data(f, T)
    ax_t.set_xlim(10, 1e6)
    ax_t.set_ylim(0, max(1.15, T.max() * 1.15))
    m = max(1.0, T.max()) * E * 1.3
    ax_o.set_ylim(-m, m)
    anim.tout_redessiner()

# ============================================================
# SCHÉMA
# ============================================================

def schema(c):
    nom = etat['filtre']
    c.ligne([0.8, 0.8], [1.0, 5.0], color='#ddd', lw=1.5)
    c.ligne([0.8], [3.0], 'o', color='#0d0d20', ms=26, mec=C_E, mew=2)
    c.texte(0.8, 3.0, '~', color=C_E, fontsize=16, ha='center', va='center')
    c.texte(0.8, 5.35, 'GBF e(t)', color=C_E, fontsize=8.5, ha='center')
    c.ligne([0.8, 9.0], [1.0, 1.0], color='#ddd', lw=1.5)                       # masse
    serie = {'RC passe-bas': 'R', 'RL passe-haut': 'R', 'RLC passe-bas': 'RL',
             'RLC passe-bande': 'LC'}[nom]
    sortie = {'RC passe-bas': 'C', 'RL passe-haut': 'L', 'RLC passe-bas': 'C', 'RLC passe-bande': 'R'}[nom]
    x = 0.8
    c.ligne([0.8, 1.6], [5.0, 5.0], color='#ddd', lw=1.5)
    x = 1.6
    for comp in serie:
        c.ligne([x, x + 0.4], [5.0, 5.0], color='#ddd', lw=1.5)
        boite(c, comp, x + 0.4, 5.0, horiz=True)
        x += 2.0
    c.ligne([x, 7.0], [5.0, 5.0], color='#ddd', lw=1.5)
    c.ligne([7.0, 7.0], [5.0, 3.6], color='#ddd', lw=1.5)
    boite(c, sortie, 7.0, 3.6, horiz=False)
    c.ligne([7.0, 7.0], [2.4, 1.0], color='#ddd', lw=1.5)
    c.ligne([7.0, 9.0], [5.0, 5.0], color='#ddd', lw=1.5)
    c.fleche(9.0, 1.1, 9.0, 4.9, color=C_S, lw=1.8, taille=12)
    c.texte(9.25, 3.0, 's(t)', color=C_S, fontsize=10, va='center')
    c.ligne([9.0], [5.0], 'o', color=C_S, ms=5)
    c.ligne([9.0], [1.0], 'o', color=C_S, ms=5)

def boite(c, comp, x, y, horiz):
    col = {'R': '#bdc3c7', 'L': '#e67e22', 'C': '#3498db'}[comp]
    if horiz:
        if comp == 'C':
            c.ligne([x, x + 0.55], [y, y], color='#ddd', lw=1.5)
            c.ligne([x + 0.55, x + 0.55], [y - 0.5, y + 0.5], color=col, lw=3)
            c.ligne([x + 0.65, x + 0.65], [y - 0.5, y + 0.5], color=col, lw=3)
            c.ligne([x + 0.65, x + 1.2], [y, y], color='#ddd', lw=1.5)
        elif comp == 'L':
            xs = np.linspace(x, x + 1.2, 80)
            c.ligne(xs, y + 0.25 * np.abs(np.sin(np.pi * 4 * (xs - x) / 1.2)), color=col, lw=2.5)
        else:
            c.rectangle(x, y - 0.25, 1.2, 0.5, facecolor='#0d0d20', edgecolor=col, lw=2)
        c.ligne([x + 1.2, x + 1.6], [y, y], color='#ddd', lw=1.5)
        c.texte(x + 0.6, y + 0.55, comp, color=col, fontsize=10, ha='center', fontweight='bold')
    else:
        if comp == 'C':
            c.ligne([x, x], [y, y - 0.55], color='#ddd', lw=1.5)
            c.ligne([x - 0.5, x + 0.5], [y - 0.55, y - 0.55], color=col, lw=3)
            c.ligne([x - 0.5, x + 0.5], [y - 0.65, y - 0.65], color=col, lw=3)
            c.ligne([x, x], [y - 0.65, y - 1.2], color='#ddd', lw=1.5)
        elif comp == 'L':
            ys = np.linspace(y, y - 1.2, 80)
            c.ligne(x + 0.25 * np.abs(np.sin(np.pi * 4 * (y - ys) / 1.2)), ys, color=col, lw=2.5)
        else:
            c.rectangle(x - 0.25, y - 1.2, 0.5, 1.2, facecolor='#0d0d20', edgecolor=col, lw=2)
        c.texte(x - 0.55, y - 0.6, comp, color=col, fontsize=10, ha='right', va='center', fontweight='bold')

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    if etat['balayage'] and not etat['pause']:
        v = sl_f.val + etat['sens'] * dt * 0.5
        if v > 6 or v < 1:
            etat['sens'] *= -1
            v = min(max(v, 1), 6)
        sl_f.set_val(round(v, 2))
    R, L, C = composants()
    f = 10**sl_f.val
    w = 2 * np.pi * f
    H = transmittance(etat['filtre'], w, R, L, C)
    T, phi = abs(H), np.angle(H)
    if not etat['pause']:
        etat['phase'] = (etat['phase'] + dt * 0.8) % 1.0
    x = np.linspace(0, 2, 300)
    le.set_data(x, E * np.cos(2 * np.pi * (x - etat['phase'])))
    ls_.set_data(x, T * E * np.cos(2 * np.pi * (x - etat['phase']) + phi))
    pt.set_data([f], [T])

    c = c_c
    c.debut()
    schema(c)
    c.fin()

    c = c_o
    c.debut()
    c.texte(0.03, ax_o.get_ylim()[1] * 0.93, f"E = {fmt(E, 1)} V    U_m = {fmt(T * E)} V    φ = {np.degrees(phi):+.0f}°",
            color='white', fontsize=8.5, va='top')
    c.fin()

    nom = etat['filtre']
    ordre2 = nom.startswith('RLC')
    c = c_t
    c.debut()
    if ordre2:
        w0 = 1 / np.sqrt(L * C)
        Q = np.sqrt(L / C) / R
        c.vligne(w0 / (2 * np.pi), color='#2ecc71', lw=1, ls=':')
        c.texte(w0 / (2 * np.pi) * 1.05, ax_t.get_ylim()[1] * 0.93, 'f_0', color='#2ecc71', fontsize=9)
    else:
        wc = 1 / (R * C) if nom.startswith('RC') else R / L
        c.vligne(wc / (2 * np.pi), color='#2ecc71', lw=1, ls=':')
        c.texte(wc / (2 * np.pi) * 1.05, ax_t.get_ylim()[1] * 0.93, 'f_C', color='#2ecc71', fontsize=9)
    Tmax = courbe.get_ydata().max()
    c.hligne(Tmax / np.sqrt(2), color='#2ecc71', lw=1, ls='--')
    c.texte(12, Tmax / np.sqrt(2) * 1.03, 'T_max / √2', color='#2ecc71', fontsize=8.5, va='bottom')
    c.fin()

    etiq['f'].set_text(sci(f, 'Hz'))
    etiq['R'].set_text(sci(R, 'Ω'))
    etiq['C'].set_text(sci(C, 'F'))
    etiq['L'].set_text(sci(L, 'H') if (ordre2 or nom.startswith('RL ')) else '—')

    # --- Panneau
    c = c_i
    c.debut()
    Tr = ax_i.transAxes
    eqs = {'RC passe-bas': r"$\underline{T}(j\omega) = \dfrac{1}{1 + jRC\omega} = \dfrac{T_0}{1 + j\dfrac{\omega}{\omega_C}}$",
           'RL passe-haut': r"$\underline{T}(j\omega) = \dfrac{j\dfrac{L}{R}\omega}{1 + j\dfrac{L}{R}\omega}$",
           'RLC passe-bas': r"$\underline{T}(j\omega) = \dfrac{1}{1 - LC\omega^2 + jRC\omega}$",
           'RLC passe-bande': r"$\underline{T}(j\omega) = \dfrac{jRC\omega}{1 - LC\omega^2 + jRC\omega}$"}
    lignes = [
        ("Transmittance isochrone", C_T, 11, 'bold', False),
        (r"$\underline{T}(j\omega) = \dfrac{\underline{s}}{\underline{e}} \qquad T = \dfrac{U_m}{E}"
         r"\qquad \varphi = \arg\,\underline{T}$", 'white', 12.5, 'normal', True),
        (eqs[nom], 'white', 12.5, 'normal', True),
        ("", None, 0, '', False),
        ("Identification à la forme canonique", C_T, 11, 'bold', False),
    ]
    if ordre2:
        lignes += [
            (f"ordre 2 : T_0 = 1   ω_0 = 1/√(LC) = {w0:,.0f} rad/s".replace(',', ' '), 'white', 10, 'normal', False),
            (f"f_0 = ω_0/2π = {sci(w0 / 2 / np.pi, 'Hz')}     Q = (1/R)√(L/C) = {fmt(Q)}", 'white', 10,
             'normal', False),
        ]
        if nom == 'RLC passe-bas':
            lignes.append(("Q > 1/√2 : RÉSONANCE en amplitude (pic de T)" if Q > 1 / np.sqrt(2) else
                           "Q < 1/√2 : pas de résonance", '#e67e22' if Q > 1 / np.sqrt(2) else '#aaa', 10,
                           'bold', False))
        else:
            lignes.append((f"bande passante Δf = f_0 / Q = {sci(w0 / 2 / np.pi / Q, 'Hz')}", '#ccc', 10,
                           'normal', False))
    else:
        lignes += [
            (f"ordre 1 : T_0 = 1   ω_C = {('1/(RC)' if nom.startswith('RC') else 'R/L')} = "
             f"{wc:,.0f} rad/s".replace(',', ' '), 'white', 10, 'normal', False),
            (f"fréquence de coupure f_C = ω_C/2π = {sci(wc / 2 / np.pi, 'Hz')}", 'white', 10, 'normal', False),
        ]
    lignes += [
        ("", None, 0, '', False),
        ("Au GBF : f = " + sci(f, 'Hz'), C_E, 11, 'bold', False),
        (f"T = {fmt(T, 3)}     φ = {np.degrees(phi):+.1f}°", 'white', 11, 'bold', False),
        ("filtre " + ("passant" if T >= Tmax / np.sqrt(2) else "atténuant") + " à cette fréquence",
         '#2ecc71' if T >= Tmax / np.sqrt(2) else '#e74c3c', 10, 'normal', False),
        ("", None, 0, '', False),
        ("Bande passante : fréquences où T ≥ T_max / √2.", '#aaa', 9.5, 'normal', False),
        ("Le point blanc suit la fréquence du GBF.", '#aaa', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.04, y, txt, transform=Tr, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.09 if maths else 0.045
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_filtre(label):
    etat['filtre'] = label
    recalculer()

def basculer(cle):
    etat[cle] = not etat[cle]
    if cle == 'pause':
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')
    else:
        boutons['balayage'].label.set_text('Balayage en fréquence : ' + ('oui' if etat['balayage'] else 'non'))

radio.on_clicked(on_filtre)
for s in (sl_R, sl_C, sl_L):
    s.on_changed(recalculer)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

recalculer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(filtre=0, f=3.0, R=1000, C=100e-9, L=10e-3, balayage=False):
    if etat['filtre'] != FILTRES[filtre]:
        radio.set_active(filtre)
    for s, v in ((sl_R, np.log10(R)), (sl_C, np.log10(C)), (sl_L, np.log10(L)), (sl_f, f)):
        if abs(s.val - v) > 1e-6:
            s.set_val(round(v, 2))
    if etat['balayage'] != balayage:
        basculer('balayage')

def point():
    R, L, C = composants()
    f = 10**sl_f.val
    return ax_t, f, abs(transmittance(etat['filtre'], 2 * np.pi * f, R, L, C))

ETAPES = [
    dict(titre="1. Un filtre RC alimenté par un GBF",
         texte="Le GBF impose une tension sinusoïdale e(t) d'amplitude E = 2 V. En régime sinusoïdal forcé, la "
               "sortie s(t) est sinusoïdale, de même fréquence, mais d'amplitude U_m et déphasée de φ.",
         eq=r"$e(t) = E\cos(\omega t) \qquad s(t) = U_m \cos(\omega t + \varphi)$",
         action=lambda: regler(f=2.5), cible=lambda: (ax_o, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="2. La transmittance isochrone",
         texte="On définit T(jω) = s/e en notation complexe. Son module est l'amplification T = U_m/E, son "
               "argument est le déphasage φ de la sortie par rapport à l'entrée.",
         eq=r"$\underline{T}(j\omega) = \dfrac{\underline{s}}{\underline{e}} \qquad T = \dfrac{U_m}{E} "
            r"\qquad \varphi = \arg\,\underline{T}$",
         cible=lambda: (ax_i, 0.4, 0.85, 'axes'), duree=12),
    dict(titre="3. Le pont diviseur de tension",
         texte="Le condensateur et la résistance forment un pont diviseur en notation complexe : on obtient la "
               "transmittance du filtre RC.",
         eq=r"$\underline{T} = \dfrac{\underline{Z_C}}{R + \underline{Z_C}} = \dfrac{1}{1 + jRC\omega}$",
         cible=lambda: (ax_c, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="4. Basses et hautes fréquences",
         texte="Le balayage du GBF montre qu'à basse fréquence T ≈ 1 (le signal passe), et qu'à haute fréquence "
               "T → 0 (le signal est bloqué) : c'est un passe-bas.",
         eq=r"$\omega \to 0 : T \to 1 \qquad \omega \to \infty : T \to 0$",
         action=lambda: regler(balayage=True), cible=point, duree=16),
    dict(titre="5. La pulsation de coupure",
         texte="Par identification avec la forme canonique d'ordre 1 : T_0 = 1 et ω_C = 1/(RC). À f_C, "
               "l'amplification vaut T_0/√2 ≈ 0,707 et le déphasage −45°.",
         eq=r"$\dfrac{T_0}{1 + j\dfrac{\omega}{\omega_C}} \qquad \omega_C = \dfrac{1}{RC} \qquad f_C = \dfrac{1}{2\pi RC}$",
         action=lambda: regler(f=np.log10(1 / (2 * np.pi * 1e-4))), cible=point, duree=14),
    dict(titre="6. Un passe-haut RL",
         texte="En prenant la sortie aux bornes d'une bobine, on obtient un passe-haut : la bobine se comporte "
               "comme un fil à basse fréquence et comme un interrupteur ouvert à haute fréquence.",
         eq=r"$\underline{T} = \dfrac{j\dfrac{L}{R}\omega}{1 + j\dfrac{L}{R}\omega} \qquad \omega_C = \dfrac{R}{L}$",
         action=lambda: regler(filtre=1, f=4.0), cible=point, duree=13),
    dict(titre="7. Un passe-bas d'ordre 2 : RLC",
         texte="Avec R, L et C, le terme de plus haut degré est en ω² : le filtre est d'ordre 2. On identifie "
               "la pulsation propre ω_0 et le facteur de qualité Q.",
         eq=r"$\underline{T} = \dfrac{T_0}{1 - \dfrac{\omega^2}{\omega_0^2} + j\dfrac{\omega}{Q\omega_0}} \qquad "
            r"\omega_0 = \dfrac{1}{\sqrt{LC}}$",
         action=lambda: regler(filtre=2, R=300, f=3.0), cible=lambda: (ax_i, 0.4, 0.55, 'axes'), duree=14),
    dict(titre="8. La résonance",
         texte="En diminuant R, Q augmente. Si Q > 1/√2, l'amplification passe par un maximum près de f_0 : c'est "
               "la résonance. La sortie peut alors être plus grande que l'entrée !",
         eq=r"$Q = \dfrac{1}{R}\sqrt{\dfrac{L}{C}} > \dfrac{1}{\sqrt{2}} \;\Rightarrow\; \mathrm{résonance}$",
         action=lambda: regler(filtre=2, R=40, f=np.log10(5033)), cible=point, duree=14),
    dict(titre="9. Le passe-bande RLC",
         texte="En prenant la sortie aux bornes de R, on obtient un passe-bande centré sur f_0. Sa bande passante "
               "est d'autant plus étroite que Q est grand.",
         eq=r"$Q = \dfrac{f_0}{\Delta f}$",
         action=lambda: regler(filtre=3, R=100, f=np.log10(5033)), cible=point, duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. RC : comparez les signaux à basse et à haute fréquence. Nature du filtre ?
# 2. Mesurez T et φ à f = f_C : on doit trouver T = 1/√2 ≈ 0,707 et φ = −45°.
# 3. RLC passe-bas : diminuez R. Que se passe-t-il pour Q et pour la courbe ?
# 4. RLC passe-bande : à f_0, que valent T et φ ? Mesurez la bande passante.
# 5. Activez le balayage : la courbe se lit comme une suite de mesures au GBF.

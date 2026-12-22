# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Solutions aqueuses — dissolution, dilution, échelle de teintes
# Niveau : Seconde (C2 : solutions aqueuses)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# 1. Dissolution : on dissout une masse m de soluté (sulfate de cuivre)
#    dans une fiole jaugée de volume V :   C_m = m / V   (g/L)
# 2. Dilution : on prélève V_mère de solution mère à la pipette jaugée, on
#    complète avec de l'eau jusqu'au trait de jauge d'une fiole V_fille.
#    La masse de soluté se conserve :
#       C_m,mère × V_mère = C_m,fille × V_fille
#    Facteur de dilution : F = C_m,mère / C_m,fille = V_fille / V_mère
# 3. Échelle de teintes : on compare la couleur d'une solution inconnue à
#    celles de solutions de concentrations connues.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

C_MAX = 50.0                     # g/L : couleur la plus foncée
PIPETTES = [5.0, 10.0, 20.0, 25.0]
FIOLES = [50.0, 100.0, 250.0]
ECHELLE = [2.0, 5.0, 10.0, 15.0, 20.0, 25.0]
C_INCONNUE = 12.5

def couleur(c):
    """Bleu du sulfate de cuivre, d'autant plus foncé que C_m est grande."""
    a = np.clip(c / C_MAX, 0, 1)**0.7
    return (1 - 0.85 * a, 1 - 0.55 * a, 1 - 0.12 * a)

def fmt(v, n=1):
    return f"{v:.{n}f}".replace('.', ',')

def fiole(c_, x, y, h, remplissage, col, jauge=True):
    """Fiole jaugée : panse (cercle) + col."""
    r = 0.55 * h / 2.4
    th = np.linspace(0, 2 * np.pi, 60)
    cx, cy = x, y + r
    niv = y + remplissage * (2 * r + 1.2 * h / 2.4)
    # liquide dans la panse
    yy = np.minimum(cy + r * np.sin(th), niv)
    c_.polygone(np.column_stack([cx + r * np.cos(th), yy]), facecolor=col, alpha=0.95)
    if niv > cy + r * 0.9:
        c_.rectangle(x - 0.12, cy + r * 0.9, 0.24, niv - (cy + r * 0.9), facecolor=col, alpha=0.95)
    c_.ligne(cx + r * np.cos(th), cy + r * np.sin(th), color='#d5dbdb', lw=1.5)
    c_.ligne([x - 0.13, x - 0.13], [cy + r * 0.95, cy + r + 1.3 * h / 2.4], color='#d5dbdb', lw=1.5)
    c_.ligne([x + 0.13, x + 0.13], [cy + r * 0.95, cy + r + 1.3 * h / 2.4], color='#d5dbdb', lw=1.5)
    if jauge:
        yj = y + 2 * r + 1.2 * h / 2.4
        c_.ligne([x - 0.2, x + 0.2], [yj, yj], color='#e74c3c', lw=1.5)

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
titre = fig.suptitle("Solutions aqueuses : concentration en masse, dilution, échelle de teintes", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_d = fig.add_axes([0.02, 0.36, 0.22, 0.56])
ax_l = fig.add_axes([0.26, 0.36, 0.36, 0.56])
ax_e = fig.add_axes([0.02, 0.04, 0.60, 0.19])
ax_i = fig.add_axes([0.65, 0.05, 0.34, 0.87])
for ax, x1, y1, t in ((ax_d, 4, 6, "1. Dissolution"), (ax_l, 8, 6, "2. Dilution"),
                      (ax_e, 14, 3, "3. Échelle de teintes")):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlim(0, x1); ax.set_ylim(0, y1)
    ax.set_title(t, fontsize=10.5, color='white', pad=4)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c_d, c_l, c_e, c_i = (Calque(anim, a) for a in (ax_d, ax_l, ax_e, ax_i))

# ============================================================
# WIDGETS
# ============================================================

a_m = fig.add_axes([0.06, 0.31, 0.15, 0.022]); a_m.set_facecolor('#0d0d20')
sl_m = Slider(a_m, 'm (g)', 0.5, 12.5, valinit=5.0, valstep=0.5, color='#3498db')
sl_m.label.set_color('white'); sl_m.valtext.set_color('white')
anim.curseur(sl_m)

def radio_(rect, noms, actif, titre_):
    a = fig.add_axes(rect); a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_title(titre_, fontsize=8.5, color='white', pad=2)
    r = sans_blit(RadioButtons, a, noms, active=actif, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(8.5)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio_p = radio_([0.30, 0.28, 0.08, 0.07], [f"{int(v)} mL" for v in PIPETTES], 1, 'pipette')
radio_f = radio_([0.39, 0.28, 0.08, 0.07], [f"{int(v)} mL" for v in FIOLES], 1, 'fiole fille')
boutons = {}
for k, (cle, txt) in enumerate([('diluer', 'Diluer'), ('reveler', 'Révéler l\'inconnue')]):
    axb = fig.add_axes([0.49 + 0.065 * k, 0.29, 0.06, 0.045])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8)
    boutons[cle] = b

etat = {'vp': 10.0, 'vf': 100.0, 't': 99.0, 'reveler': False}
V_MERE_FIOLE = 0.100                      # fiole de dissolution : 100 mL

def lisse(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    m = sl_m.val
    cm0 = m / V_MERE_FIOLE                 # g/L
    vp, vf = etat['vp'], etat['vf']
    cmf = cm0 * vp / vf
    t = etat['t']

    # --- Dissolution
    c = c_d
    c.debut()
    fiole(c, 2.0, 0.4, 3.6, 1.0, couleur(cm0))
    c.texte(2.0, 5.5, f"fiole jaugée 100 mL", color='#aaa', fontsize=8.5, ha='center')
    c.texte(2.0, 0.1, f"C_m = {fmt(cm0)} g/L", color='#5dade2', fontsize=10, ha='center', fontweight='bold')
    c.ligne([0.5], [1.0], 's', color='#2e86c1', ms=6 + m)
    c.texte(0.5, 1.6, f"{fmt(m)} g", color='#ddd', fontsize=8.5, ha='center')
    c.fin()

    # --- Dilution (4 phases)
    p1 = lisse(t / 2.0)                    # pipetage
    p2 = lisse((t - 2.2) / 1.5)            # transfert dans la fiole
    p3 = lisse((t - 4.0) / 2.5)            # ajout d'eau jusqu'au trait
    p4 = lisse((t - 6.8) / 1.5)            # agitation : homogénéisation
    c = c_l
    c.debut()
    # bécher de solution mère
    c.rectangle(0.6, 0.4, 1.8, 2.0 - 0.6 * p1 * vp / 25, facecolor=couleur(cm0), alpha=0.95)
    c.ligne([0.6, 0.6, 2.4, 2.4], [2.8, 0.4, 0.4, 2.8], color='#d5dbdb', lw=1.5)
    c.texte(1.5, 0.05, 'solution mère', color='#aaa', fontsize=8.5, ha='center')
    # pipette : descend dans le bécher, puis va vers la fiole
    xp = 1.5 + (5.5 - 1.5) * lisse((t - 2.2) / 0.8) - (5.5 - 3.6) * lisse((t - 3.8) / 0.6)
    yp = 1.0 + 2.6 * lisse((t - 2.0) / 0.3) - 2.6 * lisse((t - 3.0) / 0.3)
    hl = 2.8 * p1 * (1 - lisse((t - 3.2) / 0.5))
    c.rectangle(xp - 0.08, yp, 0.16, 3.6, facecolor='none', edgecolor='#d5dbdb', lw=1.2)
    c.rectangle(xp - 0.07, yp + 0.02, 0.14, hl, facecolor=couleur(cm0), alpha=0.95)
    c.ligne([xp - 0.15, xp + 0.15], [yp + 3.0, yp + 3.0], color='#e74c3c', lw=1.2)
    c.texte(xp, yp + 3.75, f"pipette {int(vp)} mL", color='#aaa', fontsize=8, ha='center')
    # fiole fille : solution mère + eau, couleur finale après agitation
    rem = 0.25 * p2 * vp / 10 + (1 - 0.25 * vp / 10) * p3 if p2 > 0 else 0
    rem = min(max(rem, 0.0), 1.0)
    col = couleur(cmf * p4 + (cm0 * 0.6) * (1 - p4)) if p3 > 0.99 else couleur(cm0 * 0.8)
    fiole(c, 5.5, 0.4, 4.0, rem, col)
    c.texte(5.5, 0.05, f"fiole {int(vf)} mL", color='#aaa', fontsize=8.5, ha='center')
    if 4.0 < t < 6.6:
        c.ligne([6.6, 6.6], [5.6, 4.6], color='#85c1e9', lw=2)
        c.texte(6.7, 5.7, 'eau distillée', color='#85c1e9', fontsize=8.5)
    if p4 > 0.99:
        c.texte(5.5, 5.15, f"C_m,fille = {fmt(cmf, 2)} g/L", color='#5dade2', fontsize=10, ha='center',
                fontweight='bold')
    etape = ("1. pipeter la solution mère" if t < 2.2 else "2. verser dans la fiole" if t < 4.0 else
             "3. compléter avec de l'eau jusqu'au trait" if t < 6.8 else "4. boucher et agiter" if t < 8.3 else
             "solution fille prête")
    c.texte(4.0, 5.75, etape, color='#f1c40f', fontsize=9.5, ha='center', va='top', fontweight='bold')
    c.fin()

    # --- Échelle de teintes
    c = c_e
    c.debut()
    for k, cm in enumerate(ECHELLE):
        x = 0.8 + k * 1.6
        c.rectangle(x - 0.35, 0.6, 0.7, 1.7, facecolor=couleur(cm), edgecolor='#d5dbdb', lw=1)
        c.texte(x, 0.3, f"{fmt(cm, 0)} g/L", color='#ddd', fontsize=8.5, ha='center')
    xi = 0.8 + 6 * 1.6 + 0.6
    c.rectangle(xi - 0.35, 0.6, 0.7, 1.7, facecolor=couleur(C_INCONNUE), edgecolor='#f1c40f', lw=2)
    c.texte(xi, 0.3, f"{fmt(C_INCONNUE, 1)} g/L" if etat['reveler'] else "inconnue", color='#f1c40f',
            fontsize=8.5, ha='center', fontweight='bold')
    xf = 0.8 + 7 * 1.6 + 0.6
    c.rectangle(xf - 0.35, 0.6, 0.7, 1.7, facecolor=couleur(cmf), edgecolor='#5dade2', lw=2)
    c.texte(xf, 0.3, "votre fille", color='#5dade2', fontsize=8.5, ha='center')
    c.texte(7.0, 2.75, "L'inconnue est plus foncée que 10 g/L et plus claire que 15 g/L : 10 < C_m < 15 g/L"
            if not etat['reveler'] else "C_m inconnue = 12,5 g/L (encadrée entre 10 et 15 g/L)", color='#ccc',
            fontsize=9, ha='center')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    F = vf / vp
    lignes = [
        ("Concentration en masse", '#5dade2', 11, 'bold', False),
        (r"$C_m = \dfrac{m_{soluté}}{V_{solution}} = \dfrac{%s\ \mathrm{g}}{0{,}100\ \mathrm{L}} = %s\ \mathrm{g/L}$"
         % (fmt(m), fmt(cm0)), 'white', 13, 'normal', True),
        ("", None, 0, '', False),
        ("Dilution : la masse de soluté se conserve", '#5dade2', 11, 'bold', False),
        (r"$C_{m,mère} \times V_{mère} = C_{m,fille} \times V_{fille}$", 'white', 13, 'normal', True),
        (r"$C_{m,fille} = \dfrac{%s \times %d}{%d} = %s\ \mathrm{g/L}$" % (fmt(cm0), int(vp), int(vf), fmt(cmf, 2)),
         'white', 13, 'normal', True),
        (r"$F = \dfrac{C_{m,mère}}{C_{m,fille}} = \dfrac{V_{fille}}{V_{mère}} = %s$" % fmt(F, 1), 'white', 13,
         'normal', True),
        ("La solution fille est F fois moins concentrée.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Verrerie de précision", '#5dade2', 11, 'bold', False),
        ("pipette jaugée pour prélever, fiole jaugée pour", '#ccc', 9.5, 'normal', False),
        ("préparer : on ajuste au trait de jauge (bas du ménisque).", '#ccc', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.1 if maths else 0.045
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_pipette(label):
    etat['vp'] = float(label.split()[0])
    etat['t'] = 99.0

def on_fiole(label):
    etat['vf'] = float(label.split()[0])
    etat['t'] = 99.0

def basculer(cle):
    if cle == 'diluer':
        etat['t'] = 0.0
    else:
        etat['reveler'] = True

radio_p.on_clicked(on_pipette)
radio_f.on_clicked(on_fiole)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

etat['t'] = 0.0
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(m=5.0, vp=1, vf=1, diluer=False):
    if sl_m.val != m:
        sl_m.set_val(m)
    radio_p.set_active(vp)
    radio_f.set_active(vf)
    if diluer:
        basculer('diluer')

ETAPES = [
    dict(titre="1. Une solution",
         texte="Une solution est obtenue en dissolvant un soluté (ici du sulfate de cuivre, bleu) dans un solvant "
               "(l'eau). On dissout 5,0 g de soluté dans une fiole jaugée de 100 mL.",
         eq=r"$\mathrm{soluté} + \mathrm{solvant} \;\rightarrow\; \mathrm{solution}$",
         action=lambda: regler(), cible=lambda: (ax_d, 2.0, 1.5), duree=11),
    dict(titre="2. La concentration en masse",
         texte="La concentration en masse est la masse de soluté dissoute par litre de solution.",
         eq=r"$C_m = \dfrac{m}{V} = \dfrac{5{,}0\ \mathrm{g}}{0{,}100\ \mathrm{L}} = 50\ \mathrm{g/L}$",
         cible=lambda: (ax_i, 0.4, 0.88, 'axes'), duree=11),
    dict(titre="3. Plus de soluté, plus concentré",
         texte="Avec 10 g dans la même fiole, la concentration double : la solution est plus foncée.",
         eq=r"$C_m = \dfrac{10\ \mathrm{g}}{0{,}100\ \mathrm{L}} = 100\ \mathrm{g/L}$",
         action=lambda: regler(m=10.0), cible=lambda: (ax_d, 2.0, 1.5), duree=10),
    dict(titre="4. Diluer une solution",
         texte="Pour diluer, on prélève 10 mL de solution mère à la pipette jaugée, on les verse dans une fiole de "
               "100 mL, on complète avec de l'eau distillée jusqu'au trait de jauge, puis on agite.",
         eq=r"$\mathrm{pipette\ jaugée} \rightarrow \mathrm{fiole\ jaugée} \rightarrow \mathrm{eau\ jusqu'au\ trait}$",
         action=lambda: regler(diluer=True), cible=lambda: (ax_l, 4.0, 5.5), duree=14),
    dict(titre="5. La conservation de la masse de soluté",
         texte="Pendant la dilution, on n'ajoute que de l'eau : la masse de soluté prélevée se retrouve dans la "
               "solution fille.",
         eq=r"$C_{m,mère} \times V_{mère} = C_{m,fille} \times V_{fille}$",
         cible=lambda: (ax_i, 0.4, 0.75, 'axes'), duree=12),
    dict(titre="6. Le facteur de dilution",
         texte="La solution fille est F fois moins concentrée que la solution mère. Ici F = 100 / 10 = 10.",
         eq=r"$F = \dfrac{C_{m,mère}}{C_{m,fille}} = \dfrac{V_{fille}}{V_{mère}} = 10$",
         cible=lambda: (ax_i, 0.4, 0.5, 'axes'), duree=11),
    dict(titre="7. Choisir sa verrerie",
         texte="Pour diluer 5 fois, on peut prélever 20 mL et les diluer dans une fiole de 100 mL.",
         eq=r"$F = \dfrac{100}{20} = 5$",
         action=lambda: regler(vp=2, diluer=True), cible=lambda: (ax_l, 5.5, 2.0), duree=13),
    dict(titre="8. L'échelle de teintes",
         texte="Pour estimer une concentration inconnue, on compare sa couleur à une gamme de solutions de "
               "concentrations connues. L'inconnue est entre 10 et 15 g/L.",
         eq=r"$10\ \mathrm{g/L} < C_{m,inconnue} < 15\ \mathrm{g/L}$",
         action=lambda: regler(), cible=lambda: (ax_e, 10.8, 1.5), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Combien de sulfate de cuivre faut-il dissoudre dans 100 mL pour
#    obtenir 50 g/L ?
# 2. Avec une pipette de 10 mL et une fiole de 100 mL, que vaut F ?
# 3. Quelle verrerie choisir pour diluer 5 fois ? 10 fois ?
# 4. Préparez une solution fille de même teinte que l'inconnue.

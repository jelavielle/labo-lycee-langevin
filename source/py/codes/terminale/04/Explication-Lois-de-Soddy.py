# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Désintégrations radioactives et lois de Soddy
# Niveau : Terminale spécialité (chapitre 4 : transformations nucléaires)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Un noyau instable se désintègre spontanément :
#   α  : émission d'un noyau d'hélium 4He (2 protons + 2 neutrons)
#   β⁻ : un neutron se transforme en proton, un électron est émis
#        (noyau qui a un excès de neutrons)
#   β⁺ : un proton se transforme en neutron, un positron est émis
#        (noyau qui a un excès de protons)
#   γ  : un noyau excité X* revient à son état fondamental en émettant
#        un photon γ (A et Z ne changent pas)
#
# LOIS DE SODDY : au cours d'une désintégration, il y a conservation
#   du nombre de masse A (nombre total de nucléons)
#   du nombre de charge Z
#
# (Pour le professeur : les neutrinos et antineutrinos émis lors des
#  désintégrations β ne sont pas représentés, comme dans le cours.)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# DONNÉES
# ============================================================

SYMB = {2: 'He', 6: 'C', 7: 'N', 8: 'O', 9: 'F', 27: 'Co', 28: 'Ni', 90: 'Th', 92: 'U',
        93: 'Np', 95: 'Am'}

# Chaque cas est une suite de désintégrations : (type, A, Z, excité avant ?)
CAS = {
    'α : uranium 238': [('alpha', 238, 92, False)],
    'β⁻ : carbone 14': [('beta-', 14, 6, False)],
    'β⁺ : fluor 18 (imagerie TEP)': [('beta+', 18, 9, False)],
    'γ : nickel 60 excité': [('gamma', 60, 28, True)],
    'Cobalt 60 : β⁻ puis γ': [('beta-', 60, 27, False), ('gamma', 60, 28, True)],
}
INFOS = {
    'alpha': ("Désintégration α", "noyau lourd : il éjecte un noyau d'hélium"),
    'beta-': ("Désintégration β⁻", "excès de neutrons : n → p + électron"),
    'beta+': ("Désintégration β⁺", "excès de protons : p → n + positron"),
    'gamma': ("Désexcitation γ", "noyau excité : il émet un photon très énergétique"),
}
C_P, C_N = '#e74c3c', '#95a5a6'
DUREE = 7.0                    # durée d'une désintégration à l'écran (s)
T_EMIS = 1.8                   # instant de l'émission

def fille(typ, A, Z):
    return {'alpha': (A - 4, Z - 2), 'beta-': (A, Z + 1), 'beta+': (A, Z - 1),
            'gamma': (A, Z)}[typ]

def particule(typ):
    return {'alpha': (4, 2, r'{}^{4}_{2}\mathrm{He}'), 'beta-': (0, -1, r'{}^{\ 0}_{-1}\mathrm{e}'),
            'beta+': (0, 1, r'{}^{0}_{1}\mathrm{e}'), 'gamma': (0, 0, r'\gamma')}[typ]

def noyau_tex(A, Z, excite=False):
    return r'{}^{%d}_{%d}\mathrm{%s}%s' % (A, Z, SYMB[Z], '^{*}' if excite else '')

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
titre = fig.suptitle("Désintégrations radioactives et lois de Soddy", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_n = fig.add_axes([0.02, 0.34, 0.56, 0.58])
ax_eq = fig.add_axes([0.02, 0.17, 0.56, 0.14])
ax_seg = fig.add_axes([0.63, 0.50, 0.35, 0.42])
ax_i = fig.add_axes([0.63, 0.17, 0.35, 0.29])

ax_n.set_facecolor('#05050f'); ax_n.set_xlim(-5, 11); ax_n.set_ylim(-4.2, 4.2)
ax_n.set_aspect('equal'); ax_n.set_xticks([]); ax_n.set_yticks([])
for sp in ax_n.spines.values(): sp.set_edgecolor('#333')
ax_n.set_title("Le noyau : protons en rouge, neutrons en gris", fontsize=10, color='white', pad=4)
for ax in (ax_eq, ax_i):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax_seg.set_facecolor('#080818')
ax_seg.set_title("Diagramme (Z, N) : où va le noyau ?", fontsize=10, color='white', pad=4)
ax_seg.set_xlabel("nombre de protons Z", fontsize=9, color='#aaa')
ax_seg.set_ylabel("nombre de neutrons N", fontsize=9, color='#aaa')
ax_seg.tick_params(colors='#aaa', labelsize=8)
ax_seg.grid(True, alpha=0.15, color='#444')
for sp in ax_seg.spines.values(): sp.set_edgecolor('#333')
vallee, = ax_seg.plot([], [], color='#2ecc71', lw=6, alpha=0.25, label='noyaux stables')
diag, = ax_seg.plot([], [], color='#555', lw=1, ls=':', label='N = Z')
ax_seg.legend(fontsize=8, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
              loc='upper left')

pts_p, = ax_n.plot([], [], 'o', color=C_P, mec='#ff9f9f', mew=0.6, ls='none', zorder=4)
pts_n, = ax_n.plot([], [], 'o', color=C_N, mec='#d5dbdb', mew=0.6, ls='none', zorder=4)
anim.ajouter(pts_p, pts_n)
c_n, c_eq, c_seg, c_i = (Calque(anim, a) for a in (ax_n, ax_eq, ax_seg, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.01, 0.26, 0.14])
ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(CAS), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
ax_b1 = fig.add_axes([0.31, 0.06, 0.10, 0.06])
ax_b2 = fig.add_axes([0.43, 0.06, 0.10, 0.06])
btn_rej = sans_blit(Button, ax_b1, 'Rejouer', color='#1f4e79', hovercolor='#1f4e79')
btn_pau = sans_blit(Button, ax_b2, 'Pause', color='#333344', hovercolor='#333344')
for b in (btn_rej, btn_pau):
    b.label.set_color('white')
anim.ajouter(btn_pau.label, lent=True)

# ============================================================
# CONSTRUCTION D'UN NOYAU
# ============================================================

rng = np.random.default_rng(7)
etat = {'cas': list(CAS)[0], 't': 0.0, 'pause': False}

def disposer(A):
    """Positions des A nucléons (spirale « tournesol » : noyau compact)."""
    k = np.arange(A) + 0.5
    r = np.sqrt(k / A)
    th = k * np.pi * (3 - np.sqrt(5))
    R = 0.22 * np.sqrt(A) if A > 30 else 0.42 * np.sqrt(A)
    return np.column_stack([R * r * np.cos(th), R * r * np.sin(th)]), R

def preparer():
    """Prépare toutes les désintégrations du cas choisi."""
    etapes = []
    for typ, A, Z, excite in CAS[etat['cas']]:
        if etapes and etapes[-1]['A'] == A and etapes[-1]['Zf'] == Z:
            pos, proton, R = etapes[-1]['pos_f'], etapes[-1]['proton_f'], etapes[-1]['R']
        else:
            pos, R = disposer(A)
            proton = np.zeros(A, bool)
            proton[rng.choice(A, Z, replace=False)] = True
        Af, Zf = fille(typ, A, Z)
        e = dict(typ=typ, A=A, Z=Z, Af=Af, Zf=Zf, excite=excite, pos=pos, proton=proton, R=R)
        droite = np.argsort(-pos[:, 0])                  # nucléons les plus à droite
        if typ == 'alpha':
            pp = [i for i in droite if proton[i]][:2]
            nn = [i for i in droite if not proton[i]][:2]
            e['partis'] = np.array(pp + nn)
            garde = np.ones(A, bool); garde[e['partis']] = False
            e['pos_f'], e['proton_f'] = pos[garde], proton[garde]
        else:
            e['partis'] = np.array([], int)
            pf = proton.copy()
            if typ == 'beta-':
                e['change'] = [i for i in droite if not proton[i]][0]
                pf[e['change']] = True
            elif typ == 'beta+':
                e['change'] = [i for i in droite if proton[i]][0]
                pf[e['change']] = False
            e['pos_f'], e['proton_f'] = pos, pf
        etapes.append(e)
    for e, suiv in zip(etapes, etapes[1:] + [None]):     # fils excité (puis γ) ?
        e['fille_excitee'] = suiv is not None and suiv['excite']
    etat['etapes'] = etapes
    etat['t'] = 0.0
    # Taille des disques (en points) et diagramme (Z, N)
    larg_pt = ax_n.bbox.width / fig.dpi * 72
    r_n = 0.22 / 2 * 0.95 if etapes[0]['A'] > 30 else 0.42 / 2 * 0.95
    ms = 2 * r_n * larg_pt / 16
    pts_p.set_markersize(ms); pts_n.set_markersize(ms)
    Z0, N0 = etapes[0]['Z'], etapes[0]['A'] - etapes[0]['Z']
    ax_seg.set_xlim(Z0 - 5, Z0 + 5); ax_seg.set_ylim(N0 - 5, N0 + 5)
    AA = np.linspace(max(etapes[0]['A'] - 30, 2), etapes[0]['A'] + 30, 200)
    Zs = AA / (1.98 + 0.0155 * AA**(2 / 3))            # vallée de stabilité (formule empirique)
    vallee.set_data(Zs, AA - Zs)
    zz = np.linspace(Z0 - 6, Z0 + 6, 50)
    diag.set_data(zz, zz)
    anim.tout_redessiner()

# ============================================================
# ANIMATION
# ============================================================

def lisse(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)

def update(dt):
    if not etat['pause']:
        etat['t'] += dt
    etapes = etat['etapes']
    total = DUREE * len(etapes)
    if etat['t'] > total + 1.0:
        etat['t'] = 0.0
    k = min(int(etat['t'] // DUREE), len(etapes) - 1)
    e = etapes[k]
    t = etat['t'] - k * DUREE
    typ = e['typ']
    emis = t >= T_EMIS
    u = lisse((t - T_EMIS) / 2.5)                     # trajet de la particule
    pos = e['pos'].copy()
    proton = e['proton'].copy()
    # Le noyau instable « vibre » avant l'émission
    if not emis:
        pos = pos * (1 + 0.025 * np.sin(2 * np.pi * 4 * t))
    recul = -0.35 * u if typ == 'alpha' else -0.08 * u if typ in ('beta-', 'beta+') else 0.0
    pos[:, 0] += recul
    if typ in ('beta-', 'beta+') and emis:
        proton[e['change']] = (typ == 'beta-')
    garde = np.ones(len(pos), bool)
    if typ == 'alpha':
        garde[e['partis']] = False
    pts_p.set_data(pos[garde & proton, 0], pos[garde & proton, 1])
    pts_n.set_data(pos[garde & ~proton, 0], pos[garde & ~proton, 1])

    c = c_n
    c.debut()
    x_dep = e['R'] + 0.3
    x_part = x_dep + u * (9.5 - x_dep)
    if typ == 'alpha':
        P = e['pos'][e['partis']]
        # En sortant, les 4 nucléons se regroupent en un petit amas (2 p + 2 n)
        d = 0.21 if e['A'] > 30 else 0.40
        amas = np.array([[-d, d], [d, -d], [-d, -d], [d, d]]) / 2 + [x_part, 0.0]
        s = lisse((t - T_EMIS) / 0.6) if emis else 0.0
        Q = (1 - s) * P + s * amas
        for (x, y), est_p in zip(Q, e['proton'][e['partis']]):
            c.ligne([x], [y], 'o', color=C_P if est_p else C_N, ms=pts_p.get_markersize(),
                    mec='#f1c40f', mew=1.5, zorder=6)
        if emis:
            c.texte(x_part, -0.9, 'particule α\n(noyau d\'hélium)', color='#f1c40f',
                    fontsize=9, ha='center', va='top')
    elif typ in ('beta-', 'beta+'):
        ic = e['change']
        xc, yc = pos[ic]
        flash = 0 < t - T_EMIS < 0.6
        c.ligne([xc], [yc], 'o', mfc='none', mec='#f1c40f', mew=2,
                ms=pts_p.get_markersize() * (2.2 if flash else 1.3), zorder=6)
        if not emis:
            c.texte(xc, yc + 0.5, 'neutron' if typ == 'beta-' else 'proton', color='#f1c40f',
                    fontsize=8.5, ha='center')
        else:
            col = '#3498db' if typ == 'beta-' else '#e67e22'
            nom = 'e⁻' if typ == 'beta-' else 'e⁺'
            c.ligne([x_part], [0.0], 'o', color=col, ms=9, mec='white', zorder=7)
            c.texte(x_part, 0.45, nom, color=col, fontsize=12, ha='center', fontweight='bold')
            c.texte(x_part, -0.6, 'électron' if typ == 'beta-' else 'positron', color=col,
                    fontsize=9, ha='center', va='top')
            c.texte(xc, yc + 0.5, ('n → p' if typ == 'beta-' else 'p → n'), color='#f1c40f',
                    fontsize=9, ha='center', fontweight='bold')
    else:                                             # γ
        if not emis:
            for rr, al in ((e['R'] + 0.6, 0.12), (e['R'] + 0.35, 0.2)):
                th = np.linspace(0, 2 * np.pi, 60)
                c.polygone(np.column_stack([rr * np.cos(th), rr * np.sin(th)]),
                           facecolor='#f1c40f', alpha=al * (0.7 + 0.3 * np.sin(8 * t)), zorder=2)
            c.texte(0, e['R'] + 0.9, 'noyau excité X*', color='#f1c40f', fontsize=9, ha='center')
        else:
            xs = np.linspace(x_part - 1.2, x_part + 1.2, 120)
            env = np.exp(-((xs - x_part) / 0.6)**2)
            c.ligne(xs, 0.5 * env * np.sin(2 * np.pi * (xs - x_part) / 0.3), color='#c39bd3',
                    lw=2.2, zorder=6)
            c.texte(x_part, -0.8, 'photon γ', color='#c39bd3', fontsize=10, ha='center',
                    fontweight='bold', va='top')
    c.texte(-4.8, 3.8, f"noyau père : {e['A']} nucléons, {e['Z']} protons, {e['A'] - e['Z']} neutrons"
            if not emis else f"noyau fils : {e['Af']} nucléons, {e['Zf']} protons, "
            f"{e['Af'] - e['Zf']} neutrons",
            color='white', fontsize=9.5)
    c.fin()

    # --- Équation
    c = c_eq
    c.debut()
    Ap, Zp, tex_p = particule(typ)
    gauche = noyau_tex(e['A'], e['Z'], e['excite'])
    droite = noyau_tex(e['Af'], e['Zf'], e['fille_excitee']) + ' + ' + tex_p
    c.texte(0.03, 0.5, INFOS[typ][0], color='#f1c40f', fontsize=11, fontweight='bold',
            va='center')
    c.texte(0.50, 0.5, '$' + gauche + r'\;\rightarrow' + '$', color='white', fontsize=20,
            ha='right', va='center')
    if emis:
        c.texte(0.51, 0.5, '$' + droite + '$', color='white', fontsize=20, ha='left',
                va='center')
    c.fin()

    # --- Diagramme (Z, N)
    c = c_seg
    c.debut()
    Z0, N0 = e['Z'], e['A'] - e['Z']
    Z1, N1 = e['Zf'], e['Af'] - e['Zf']
    c.ligne([Z0], [N0], 'o', color='#e67e22', ms=11, mec='white', zorder=5)
    c.texte(Z0 + 0.3, N0 + 0.3, '$' + noyau_tex(e['A'], e['Z'], e['excite']) + '$', color='#e67e22',
            fontsize=11)
    if emis:
        if (Z1, N1) != (Z0, N0):
            c.fleche(Z0, N0, Z1, N1, color='#f1c40f', lw=2.2, taille=16, zorder=4)
        c.ligne([Z1], [N1], 'o', color='#2ecc71', ms=11, mec='white', zorder=6)
        c.texte(Z1 + 0.3, N1 - 0.8, '$' + noyau_tex(e['Af'], e['Zf']) + '$', color='#2ecc71',
                fontsize=11)
    c.fin()

    # --- Lois de Soddy
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lignes = [(INFOS[typ][0] + " : " + INFOS[typ][1], '#f1c40f', 10, 'bold'),
              ("", None, 0, ''),
              ("Lois de Soddy", '#f1c40f', 10.5, 'bold')]
    if emis:
        lignes += [(f"Conservation de A :  {e['A']} = {e['Af']} + {Ap}   ✔", '#2ecc71', 10.5,
                    'bold'),
                   (f"Conservation de Z :  {e['Z']} = {e['Zf']} + ({Zp})   ✔" if Zp < 0 else
                    f"Conservation de Z :  {e['Z']} = {e['Zf']} + {Zp}   ✔", '#2ecc71', 10.5,
                    'bold'),
                   ("", None, 0, ''),
                   (f"avant : Z = {e['Z']}, N = {e['A'] - e['Z']}    après : Z = {e['Zf']}, "
                    f"N = {e['Af'] - e['Zf']}", '#ccc', 9.5, 'normal')]
        if typ == 'gamma':
            lignes.append(("γ : ni A ni Z ne changent, le noyau perd de l'énergie", '#c39bd3', 9.5,
                           'normal'))
    else:
        lignes += [("le nombre de masse A se conserve", '#ccc', 9.5, 'normal'),
                   ("le nombre de charge Z se conserve", '#ccc', 9.5, 'normal'),
                   ("(attendez la désintégration...)", '#777', 9, 'normal')]
    y = 0.92
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.06
            continue
        c.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.135
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_cas(label):
    etat['cas'] = label
    preparer()

def rejouer(event=None):
    etat['t'] = 0.0

def pause(event=None):
    etat['pause'] = not etat['pause']
    btn_pau.label.set_text('Reprendre' if etat['pause'] else 'Pause')

radio.on_clicked(on_cas)
btn_rej.on_clicked(rejouer)
btn_pau.on_clicked(pause)

# ============================================================
# LANCEMENT
# ============================================================

preparer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def choisir(k):
    radio.set_active(k)
    rejouer()
    if etat['pause']:
        pause()

def fils_seg():
    e = etat['etapes'][min(int(etat['t'] // DUREE), len(etat['etapes']) - 1)]
    return ax_seg, e['Zf'], e['Af'] - e['Zf']

ETAPES = [
    dict(titre="1. Un noyau instable",
         texte="Un noyau est noté avec son nombre de masse A (nombre de nucléons) et son nombre de charge Z "
               "(nombre de protons). L'uranium 238 contient 92 protons et 238 − 92 = 146 neutrons : il est "
               "instable, il va se désintégrer.",
         eq=r"${}^{A}_{Z}\mathrm{X}\quad:\quad{}^{238}_{\ 92}\mathrm{U}\quad N = A - Z = 146$",
         action=lambda: choisir(0), cible=lambda: (ax_n, 0, 0), duree=10),
    dict(titre="2. Les lois de Soddy",
         texte="Lors d'une désintégration, le noyau père donne un noyau fils et une particule. Le nombre de "
               "masse total et le nombre de charge total se conservent : ce sont les lois de Soddy.",
         eq=r"${}^{A}_{Z}\mathrm{X} \rightarrow {}^{A_1}_{Z_1}\mathrm{Y} + {}^{A_2}_{Z_2}\mathrm{P}"
            r"\qquad A = A_1 + A_2 \qquad Z = Z_1 + Z_2$",
         cible=lambda: (ax_i, 0.3, 0.55, 'axes'), duree=12),
    dict(titre="3. La désintégration α",
         texte="Le noyau lourd éjecte une particule α : un noyau d'hélium (2 protons et 2 neutrons). Le fils "
               "a 4 nucléons et 2 protons de moins : c'est du thorium (Z = 90). Le noyau fils recule.",
         eq=r"${}^{238}_{\ 92}\mathrm{U} \rightarrow {}^{234}_{\ 90}\mathrm{Th} + {}^{4}_{2}\mathrm{He}"
            r"\qquad 238 = 234 + 4 \qquad 92 = 90 + 2$",
         action=lambda: choisir(0), cible=lambda: (ax_eq, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="4. Dans le diagramme (Z, N)",
         texte="Le noyau α perd 2 protons et 2 neutrons : dans le diagramme (Z, N) il descend en diagonale "
               "de 2 cases vers la gauche et 2 cases vers le bas.",
         eq=r"$\alpha\ :\ Z \rightarrow Z - 2 \qquad N \rightarrow N - 2$",
         cible=fils_seg, duree=10),
    dict(titre="5. La désintégration β⁻",
         texte="Le carbone 14 a trop de neutrons : un neutron se transforme en proton en émettant un électron. "
               "A ne change pas, Z augmente de 1 : le fils est de l'azote 14.",
         eq=r"${}^{14}_{\ 6}\mathrm{C} \rightarrow {}^{14}_{\ 7}\mathrm{N} + {}^{\ 0}_{-1}\mathrm{e}"
            r"\qquad 6 = 7 + (-1)$",
         action=lambda: choisir(1), cible=lambda: (ax_eq, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="6. La désintégration β⁺",
         texte="Le fluor 18 (utilisé en imagerie médicale TEP) a trop de protons : un proton se transforme "
               "en neutron en émettant un positron, l'antiparticule de l'électron. Le fils est de l'oxygène 18.",
         eq=r"${}^{18}_{\ 9}\mathrm{F} \rightarrow {}^{18}_{\ 8}\mathrm{O} + {}^{0}_{1}\mathrm{e}"
            r"\qquad 9 = 8 + 1$",
         action=lambda: choisir(2), cible=fils_seg, duree=12),
    dict(titre="7. La désexcitation γ",
         texte="Un noyau fils est souvent produit dans un état excité (noté *). Il revient à son état "
               "fondamental en émettant un photon γ, très énergétique : ni A ni Z ne changent.",
         eq=r"${}^{60}_{28}\mathrm{Ni}^{*} \rightarrow {}^{60}_{28}\mathrm{Ni} + \gamma$",
         action=lambda: choisir(3), cible=lambda: (ax_n, 0, 0), duree=12),
    dict(titre="8. Une désintégration en deux temps : le cobalt 60",
         texte="Le cobalt 60 (radiothérapie) se désintègre par β⁻ en nickel 60 excité, qui se désexcite "
               "ensuite en émettant un rayonnement γ.",
         eq=r"${}^{60}_{27}\mathrm{Co} \rightarrow {}^{60}_{28}\mathrm{Ni}^{*} + {}^{\ 0}_{-1}\mathrm{e}"
            r"\qquad {}^{60}_{28}\mathrm{Ni}^{*} \rightarrow {}^{60}_{28}\mathrm{Ni} + \gamma$",
         action=lambda: choisir(4), cible=lambda: (ax_eq, 0.5, 0.5, 'axes'), duree=16),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pour chaque désintégration, vérifiez les lois de Soddy : la somme des
#    nombres de masse (en haut) et la somme des nombres de charge (en bas)
#    sont les mêmes avant et après.
# 2. β⁻ : pourquoi Z augmente-t-il de 1 alors que A ne change pas ?
#    (un neutron s'est transformé en proton)
# 3. Sur le diagramme (Z, N), dans quelle direction va le noyau pour chaque
#    type de désintégration ? Vers la zone des noyaux stables.
# 4. Cobalt 60 : le noyau fils obtenu par β⁻ est excité ; il se désexcite
#    ensuite en émettant un photon γ (utilisé en radiothérapie).

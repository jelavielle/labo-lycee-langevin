# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Composés organiques — familles, nomenclature, spectre IR
# Niveau : Première spécialité (Chap. 8 : composés organiques)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# On construit une molécule : longueur de la chaîne carbonée principale,
# groupe caractéristique, position, ramification méthyle éventuelle.
#   alcane          : préfixe + « ane »             (butane)
#   alcool (–OH)    : « an-p-ol »                    (butan-2-ol)
#   aldéhyde (–CHO) : « anal »   (carbone 1)         (butanal)
#   cétone (C=O)    : « an-p-one »                   (butan-2-one)
#   acide (–COOH)   : « acide …anoïque » (carbone 1) (acide butanoïque)
# Numérotation : le groupe caractéristique (sinon la ramification) doit
# avoir le plus petit numéro possible.
# Le spectre IR montre les bandes qui identifient le groupe.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

PREF = {1: 'méth', 2: 'éth', 3: 'prop', 4: 'but', 5: 'pent', 6: 'hex'}
FAMILLES = ['alcane', 'alcool', 'aldéhyde', 'cétone', 'acide carboxylique']
GROUPES = {'alcane': '—', 'alcool': 'hydroxyle –OH', 'aldéhyde': 'carbonyle (–CHO)', 'cétone': 'carbonyle (C=O)',
           'acide carboxylique': 'carboxyle –COOH'}
BANDES = {   # (centre, largeur, profondeur, nom)
    'alcane': [(2950, 40, 0.75, 'C–H')],
    'alcool': [(3330, 150, 0.75, 'O–H (lié)'), (2950, 40, 0.65, 'C–H'), (1050, 25, 0.7, 'C–O')],
    'aldéhyde': [(1730, 20, 0.9, 'C=O'), (2950, 35, 0.5, 'C–H'), (2720, 18, 0.35, 'C–H ald.')],
    'cétone': [(1715, 22, 0.9, 'C=O'), (2960, 35, 0.5, 'C–H')],
    'acide carboxylique': [(3000, 280, 0.6, 'O–H acide'), (1710, 22, 0.9, 'C=O'), (1280, 25, 0.6, 'C–O')],
}
SIG = np.linspace(500, 4000, 900)

def fmt(v, n=1):
    return f"{v:.{n}f}".replace('.', ',')

def nommer(n, fam, p, br):
    """Nom systématique (p : position du groupe, br : position de la ramification ou 0)."""
    # numérotation : groupe le plus petit indice, puis ramification
    if fam in ('aldéhyde', 'acide carboxylique'):
        p = 1
    sens_inverse = False
    if fam in ('alcool', 'cétone'):
        if n + 1 - p < p or (n + 1 - p == p and br and n + 1 - br < br):
            sens_inverse = True
    elif fam == 'alcane' and br and n + 1 - br < br:
        sens_inverse = True
    pg = n + 1 - p if sens_inverse else p
    pb = (n + 1 - br if sens_inverse else br) if br else 0
    radical = PREF[n]
    rami = f"{pb}-méthyl" if br else ''
    if fam == 'alcane':
        nom = rami + radical + 'ane'
    elif fam == 'alcool':
        nom = rami + radical + f"an-{pg}-ol" if n > 2 else rami + radical + 'anol'
    elif fam == 'aldéhyde':
        nom = rami + radical + 'anal'
    elif fam == 'cétone':
        nom = rami + radical + f"an-{pg}-one" if n > 4 or (n == 4 and br) else rami + radical + 'anone'
    else:
        nom = 'acide ' + rami + radical + 'anoïque'
    return nom, sens_inverse

def valide(n, fam, p, br):
    if br and not (2 <= br <= n - 1):
        return False, "la ramification doit être sur un carbone intérieur de la chaîne"
    if br and fam in ('aldéhyde', 'acide carboxylique') and br == 1:
        return False, "position impossible"
    if fam == 'cétone' and not (2 <= p <= n - 1):
        return False, "une cétone a son C=O sur un carbone intérieur (n ≥ 3)"
    if br and n <= 3 and fam == 'alcane':
        return (n == 3 and br == 2), "2-méthylpropane : c'est le seul possible"
    return True, ''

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
titre = fig.suptitle("Composés organiques : familles, nomenclature et spectroscopie IR", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_m = fig.add_axes([0.02, 0.42, 0.60, 0.50])
ax_ir = fig.add_axes([0.05, 0.08, 0.57, 0.26])
ax_i = fig.add_axes([0.66, 0.30, 0.33, 0.62])
ax_m.set_facecolor('#fbfaf5'); ax_m.set_xticks([]); ax_m.set_yticks([])
for sp in ax_m.spines.values(): sp.set_edgecolor('#333')
ax_m.set_xlim(-1, 8); ax_m.set_ylim(-2.2, 2.6); ax_m.set_aspect('equal')
ax_ir.set_facecolor('#fbfbf8')
ax_ir.set_xlim(4000, 500); ax_ir.set_ylim(0, 1.1)
ax_ir.tick_params(colors='#aaa', labelsize=8)
ax_ir.set_xlabel("nombre d'onde σ (cm⁻¹)", fontsize=9, color='#aaa', labelpad=1)
ax_ir.set_ylabel("transmittance", fontsize=9, color='#aaa')
ax_ir.set_title("Spectre infrarouge (modèle simplifié)", fontsize=9.5, color='white', pad=3)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
spectre, = ax_ir.plot([], [], color='#1a1a1a', lw=1.5)
anim.ajouter(spectre)
c_m, c_ir, c_i = Calque(anim, ax_m), Calque(anim, ax_ir), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.66, 0.05, 0.14, 0.20]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
ax_r.set_title('famille', fontsize=8.5, color='white', pad=2)
radio = sans_blit(RadioButtons, ax_r, FAMILLES, active=1, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=1, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_n = curseur([0.86, 0.20, 0.11, 0.022], 'chaîne n', 1, 6, 4, '#bbb')
sl_p = curseur([0.86, 0.15, 0.11, 0.022], 'position', 1, 6, 2, '#e74c3c')
sl_b = curseur([0.86, 0.10, 0.11, 0.022], 'méthyle sur C', 0, 5, 0, '#3498db')

etat = {'fam': 'alcool', 't': 0.0}

def recalculer(v=None):
    fam = etat['fam']
    T = np.ones_like(SIG) * 0.95
    for c0, w, d, _ in BANDES[fam]:
        T *= 1 - d * np.exp(-0.5 * ((SIG - c0) / w)**2)
    r = np.random.default_rng(len(fam) + int(sl_n.val))
    for c0 in r.uniform(600, 1450, 6):
        T *= 1 - r.uniform(0.1, 0.3) * np.exp(-0.5 * ((SIG - c0) / 10)**2)
    spectre.set_data(SIG, T)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    n, fam = int(sl_n.val), etat['fam']
    p = int(min(sl_p.val, n))
    br = int(sl_b.val)
    ok, msg = valide(n, fam, p, br)
    nom, inv = nommer(n, fam, p, br) if ok else ('—', False)
    if fam in ('aldéhyde', 'acide carboxylique'):
        p = 1
    # --- Formule topologique (zigzag)
    X = np.arange(n) * 1.1
    Y = np.array([0.0 if k % 2 == 0 else 0.6 for k in range(n)])
    c = c_m
    c.debut()
    if n == 1:
        c.texte(0, 0.3, 'C', color='#1a1a2e', fontsize=16, ha='center', va='center', fontweight='bold')
    for k in range(n - 1):
        c.ligne([X[k], X[k + 1]], [Y[k], Y[k + 1]], color='#1a1a2e', lw=2.5)
    for k in range(n):
        num = (n - k) if inv else (k + 1)
        c.texte(X[k], Y[k] - 0.42 if Y[k] == 0 else Y[k] + 0.32, str(num), color='#7f8c8d', fontsize=9, ha='center',
                va='center')
    if ok and br:
        k = br - 1
        dy = -1.0 if Y[k] == 0 else 1.0
        c.ligne([X[k], X[k]], [Y[k], Y[k] + dy], color='#2471a3', lw=2.5)
        c.texte(X[k] + 0.3, Y[k] + dy, 'CH₃', color='#2471a3', fontsize=10, va='center')
    if ok and fam != 'alcane':
        k = p - 1
        dy = 1.0 if Y[k] == 0 else -1.0
        if fam == 'alcool':
            c.ligne([X[k], X[k]], [Y[k], Y[k] + dy * 0.8], color='#c0392b', lw=2.5)
            c.texte(X[k], Y[k] + dy * 1.05, 'OH', color='#c0392b', fontsize=13, ha='center', va='center',
                    fontweight='bold')
        elif fam in ('aldéhyde', 'cétone'):
            for off in (-0.08, 0.08):
                c.ligne([X[k] + off, X[k] + off], [Y[k], Y[k] + dy * 0.8], color='#c0392b', lw=2.5)
            c.texte(X[k], Y[k] + dy * 1.05, 'O', color='#c0392b', fontsize=13, ha='center', va='center',
                    fontweight='bold')
            if fam == 'aldéhyde':
                c.ligne([X[k], X[k] - 0.7], [Y[k], Y[k] - 0.3 * np.sign(dy)], color='#1a1a2e', lw=2)
                c.texte(X[k] - 0.95, Y[k] - 0.35 * np.sign(dy), 'H', color='#1a1a2e', fontsize=12, ha='center',
                        va='center')
        else:
            for off in (-0.08, 0.08):
                c.ligne([X[k] + off, X[k] + off], [Y[k], Y[k] + dy * 0.8], color='#c0392b', lw=2.5)
            c.texte(X[k], Y[k] + dy * 1.05, 'O', color='#c0392b', fontsize=13, ha='center', va='center',
                    fontweight='bold')
            c.ligne([X[k], X[k] - 0.75], [Y[k], Y[k] - 0.35 * np.sign(dy)], color='#c0392b', lw=2.5)
            c.texte(X[k] - 1.05, Y[k] - 0.4 * np.sign(dy), 'OH', color='#c0392b', fontsize=13, ha='center',
                    va='center', fontweight='bold')
    c.texte(3.5, -1.95, nom if ok else msg, color='#1a1a2e' if ok else '#c0392b', fontsize=17 if ok else 11,
            ha='center', fontweight='bold')
    c.fin()

    # --- Bandes IR
    c = c_ir
    c.debut()
    for c0, w, d, nomb in BANDES[fam]:
        Tc = float(np.interp(c0, SIG, spectre.get_ydata())) if spectre.get_ydata() is not None and len(
            spectre.get_ydata()) else 0.5
        c.texte(c0, max(Tc - 0.06, 0.05), nomb, color='#c0392b', fontsize=9, ha='center', va='top', fontweight='bold')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    nH = 2 * n + 2 - (0 if fam in ('alcane', 'alcool') else 2) + (2 if br else 0)
    lignes = [
        (f"Famille : {fam}", '#f1c40f', 12, 'bold'),
        (f"groupe caractéristique : {GROUPES[fam]}", 'white', 10.5, 'normal'),
        ("", None, 0, ''),
        ("Nom de la molécule", '#f1c40f', 11, 'bold'),
        (nom if ok else '— (molécule impossible)', '#2ecc71' if ok else '#e74c3c', 14, 'bold'),
        ("", None, 0, ''),
        ("Règles de nomenclature", '#f1c40f', 11, 'bold'),
        ("1. chaîne carbonée la plus longue : préfixe " + PREF[n] + "-", '#ccc', 9.5, 'normal'),
        ("2. numéroter pour que le groupe ait le plus petit numéro", '#ccc', 9.5, 'normal'),
        ("3. suffixe : -ane, -ol, -al, -one, acide -oïque", '#ccc', 9.5, 'normal'),
        ("4. ramification en préfixe : 2-méthyl…", '#ccc', 9.5, 'normal'),
        ("", None, 0, ''),
        ("Spectroscopie IR", '#f1c40f', 11, 'bold'),
        ({'alcane': "seulement C–H vers 2900 cm⁻¹",
          'alcool': "bande O–H large vers 3300 cm⁻¹",
          'aldéhyde': "bande C=O forte vers 1730 cm⁻¹",
          'cétone': "bande C=O forte vers 1715 cm⁻¹",
          'acide carboxylique': "C=O vers 1710 + O–H très large 2500–3200"}[fam], 'white', 10, 'normal'),
    ]
    y = 0.96
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.025
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.065
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_fam(label):
    etat['fam'] = label
    recalculer()
    anim.tout_redessiner()

radio.on_clicked(on_fam)
sl_n.on_changed(lambda v: (recalculer(), anim.tout_redessiner()))

# ============================================================
# LANCEMENT
# ============================================================

recalculer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(fam='alcane', n=4, p=2, br=0):
    radio.set_active(FAMILLES.index(fam))
    for s, v in ((sl_n, n), (sl_p, p), (sl_b, br)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. Les alcanes",
         texte="Les alcanes ne contiennent que des atomes de carbone et d'hydrogène reliés par des liaisons simples. "
               "La formule topologique ne représente que la chaîne carbonée (en zigzag).",
         eq=r"$\mathrm{butane} : \mathrm{C_4H_{10}}$",
         action=lambda: regler('alcane', 4), cible=lambda: (ax_m, 1.7, 0.3), duree=12),
    dict(titre="2. Le nom d'un alcane",
         texte="Le préfixe indique le nombre d'atomes de carbone de la chaîne principale : méth (1), éth (2), "
               "prop (3), but (4), pent (5), hex (6). Une ramification se nomme comme préfixe.",
         eq=r"$\mathrm{2\!-\!méthylbutane}$",
         action=lambda: regler('alcane', 4, br=2), cible=lambda: (ax_m, 1.1, -0.4), duree=12),
    dict(titre="3. Les alcools",
         texte="Un alcool possède un groupe hydroxyle –OH porté par un carbone. On numérote la chaîne pour que ce "
               "carbone ait le plus petit numéro possible.",
         eq=r"$\mathrm{butan\!-\!2\!-\!ol} : \mathrm{CH_3{-}CH(OH){-}CH_2{-}CH_3}$",
         action=lambda: regler('alcool', 4, 2), cible=lambda: (ax_m, 1.1, 1.6), duree=12),
    dict(titre="4. Aldéhydes et cétones",
         texte="Le groupe carbonyle C=O : en bout de chaîne, c'est un aldéhyde (suffixe -al) ; à l'intérieur de la "
               "chaîne, c'est une cétone (suffixe -one).",
         eq=r"$\mathrm{butanal} \qquad \mathrm{butanone}$",
         action=lambda: regler('cétone', 4, 2), cible=lambda: (ax_m, 1.1, 1.6), duree=12),
    dict(titre="5. Les acides carboxyliques",
         texte="Le groupe carboxyle –COOH est toujours en bout de chaîne (carbone n° 1). Le nom commence par "
               "« acide » et finit par « -oïque ».",
         eq=r"$\mathrm{acide\ 3\!-\!méthylbutanoïque}$",
         action=lambda: regler('acide carboxylique', 4, 1, 3), cible=lambda: (ax_m, 3.5, -1.95), duree=12),
    dict(titre="6. Identifier un groupe par spectroscopie IR",
         texte="Chaque liaison absorbe dans un domaine de nombres d'onde. La bande C=O (vers 1700 cm⁻¹) signale un "
               "aldéhyde, une cétone ou un acide ; la bande O–H large signale un alcool ou un acide.",
         eq=r"$\mathrm{C{=}O} : 1650\!-\!1750\ \mathrm{cm^{-1}} \qquad \mathrm{O{-}H} : 3200\!-\!3400\ \mathrm{cm^{-1}}$",
         cible=lambda: (ax_ir, 1710, 0.2), duree=13),
    dict(titre="7. Alcool ou cétone ?",
         texte="Le propan-2-ol et la propanone ont le même squelette. Le spectre de l'alcool montre une large bande "
               "O–H et pas de bande C=O : c'est l'inverse pour la cétone.",
         eq=r"$\mathrm{propan\!-\!2\!-\!ol} \;\leftrightarrow\; \mathrm{propanone}$",
         action=lambda: regler('alcool', 3, 2), cible=lambda: (ax_ir, 3330, 0.3), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Construisez le propan-2-ol, puis la propanone. Quelle différence ?
# 2. Pourquoi « butan-3-ol » n'existe-t-il pas ?
# 3. Construisez le 2-méthylbutan-2-ol.
# 4. Comment distinguer un alcool d'une cétone sur un spectre IR ?

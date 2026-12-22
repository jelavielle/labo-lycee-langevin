# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# SIMULATION INTERACTIVE : Lunette astronomique afocale
# Niveau : Terminale, STL, Prépa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : réaction instantanée aux curseurs (schéma tracé
#   dans un cadre fixe, seuls les éléments qui changent sont redessinés)
# ============================================================
#
# DESCRIPTION :
#   Une lunette astronomique est un systeme optique compose de :
#     - L1 : objectif (grande focale f1')
#     - L2 : oculaire (petite focale f2')
#   Separees d'une distance = f1' + f2' (reglage afocal)
#
# CONVENTIONS (axe oriente gauche -> droite) :
#   Objet a l'infini -> rayons paralleles en entree
#   Image intermediaire F1' = F2 (foyer commun)
#   Image finale a l'infini (oeil au repos)
#
# GRANDEURS CLES :
#   Grossissement : G = -f1'/f2'      (signe - car image renversee)
#   Diametre apparent objet : alpha   (angle en entree, rad)
#   Diametre apparent image : alpha'  (angle en sortie)
#   G = alpha'/alpha = -f1'/f2'
#
#   Diametre utile objectif : D
#   Pouvoir separateur      : theta_min = 1.22 * lambda / D
#   Grossissement "utile"   : G_utile = D / 2 mm (pupille de sortie de 2 mm)
#
# FONCTIONNALITES :
#   - Réaction fluide aux curseurs
#   - Schema optique complet avec 3 rayons (schéma à l'échelle, cadre fixe)
#   - Slider f1' (focale objectif), f2' (focale oculaire)
#   - Slider alpha (angle objet), D (diametre objectif)
#   - Affichage : G, alpha', distance intercalaire, pouvoir separateur
#   - Graphique : G en fonction de f2' pour f1' fixe
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Slider
from matplotlib.transforms import Bbox

# ============================================================
# PARAMETRES INITIAUX
# ============================================================

F1_INIT   = 20.0    # focale objectif (cm)
F2_INIT   = 5.0     # focale oculaire (cm)
ALPHA_INIT = 0.05   # angle objet (deg)
D_INIT    = 6.0     # diametre objectif (cm)
LAMBDA    = 550e-9  # longueur d'onde (m) pour pouvoir separateur

# ============================================================
# CALCUL OPTIQUE
# ============================================================

def calculer(f1, f2, alpha_deg, D_cm):
    """
    Calcule toutes les grandeurs de la lunette astronomique.
    f1, f2 en cm ; alpha en degres ; D en cm.
    """
    alpha = np.radians(alpha_deg)
    L = f1 + f2                       # distance intercalaire (réglage afocal)
    G = f1 / f2                       # grossissement (valeur absolue)
    alpha_prime = G * alpha
    theta_min_rad = 1.22 * LAMBDA / (D_cm / 100)
    return {
        'f1': f1, 'f2': f2, 'alpha': alpha, 'alpha_deg': alpha_deg,
        'alpha_prime': alpha_prime, 'alpha_prime_deg': np.degrees(alpha_prime),
        'G': G, 'G_signe': -G, 'L': L, 'D_cm': D_cm, 'D_sortie': D_cm / G,
        'theta_min_rad': theta_min_rad,
        'theta_min_arcsec': np.degrees(theta_min_rad) * 3600,
        'G_utile_max': D_cm * 10 / 2.0,     # D (mm) / pupille de 2 mm
        'x_L1': 0.0, 'x_F1': f1, 'x_L2': f1 + f2, 'h_obj': D_cm / 2,
    }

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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(17, 10))
fig.patch.set_facecolor('#0e0e1a')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.04, right=0.99,
                       top=0.92, bottom=0.20,
                       wspace=0.30, hspace=0.40)

ax_opt  = fig.add_subplot(gs[0, :])     # schema optique (toute la largeur)
ax_gros = fig.add_subplot(gs[1, 0])     # graphique G = f(f2)
ax_info = fig.add_subplot(gs[1, 1])     # panneau numerique
ax_oeil = fig.add_subplot(gs[1, 2])     # schema angle apparent

# Sliders
ax_sl_f1    = fig.add_axes([0.10, 0.14, 0.78, 0.025])
ax_sl_f2    = fig.add_axes([0.10, 0.09, 0.78, 0.025])
ax_sl_alpha = fig.add_axes([0.10, 0.04, 0.36, 0.025])
ax_sl_D     = fig.add_axes([0.66, 0.04, 0.30, 0.025])

for ax_s in [ax_sl_f1, ax_sl_f2, ax_sl_alpha, ax_sl_D]:
    ax_s.set_facecolor('#0d0d20')

sl_f1    = Slider(ax_sl_f1,    "f1' objectif (cm)",  5.0,  50.0, valinit=F1_INIT,    valstep=0.5,  color='#3498db')
sl_f2    = Slider(ax_sl_f2,    "f2' oculaire (cm)",  1.0,  15.0, valinit=F2_INIT,    valstep=0.5,  color='#e74c3c')
sl_alpha = Slider(ax_sl_alpha, "alpha objet (deg)",  0.01,  5.0, valinit=ALPHA_INIT, valstep=0.01, color='#f1c40f')
sl_D     = Slider(ax_sl_D,     "D objectif (cm)",  2.0,  20.0, valinit=D_INIT,     valstep=0.5,  color='#2ecc71')

for sl in [sl_f1, sl_f2, sl_alpha, sl_D]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

# ============================================================
# DÉCOR FIXE
# ============================================================

C_jau, C_blu, C_vio = '#f39c12', '#3498db', '#9b59b6'

ax_opt.set_facecolor('#080818')
ax_opt.set_title("Lunette astronomique afocale — Construction geometrique "
                 "(schema a l'echelle, distances indiquees par les cotes)",
                 fontsize=10, color='white', pad=5)
ax_opt.set_xlim(0, 1); ax_opt.set_ylim(-1, 1)
ax_opt.set_xticks([]); ax_opt.set_yticks([])
for sp in ax_opt.spines.values():
    sp.set_edgecolor('#333')
ax_opt.axhline(y=0, color='#555', lw=1.2, zorder=1)
ax_opt.plot([], [], color=C_jau, lw=2.5, label="R1 (jaune) : bord haut de L1 -> B1")
ax_opt.plot([], [], color=C_blu, lw=2.5, label="R2 (bleu)  : par le centre O1")
ax_opt.plot([], [], color=C_vio, lw=2.5, label="R3 (violet): bord bas de L1 -> B1")
ax_opt.legend(loc='upper center', fontsize=8, facecolor='#0d0d20',
              labelcolor='white', edgecolor='#333', framealpha=0.9)

ax_gros.set_facecolor('#080818')
ax_gros.set_title("Grossissement G vs f2'", fontsize=9, color='white', pad=4)
ax_gros.set_xlabel("f2' oculaire (cm)", fontsize=8, color='#aaa')
ax_gros.set_ylabel("G = f1'/f2'", fontsize=8, color='#aaa')
ax_gros.tick_params(colors='#aaa', labelsize=7)
ax_gros.grid(True, alpha=0.15, color='#333')
for sp in ax_gros.spines.values():
    sp.set_edgecolor('#333')
ax_gros.set_xlim(1, 15)
ax_gros.set_ylim(0, 105)
courbe_G, = ax_gros.plot([], [], color='#f1c40f', lw=2.0, label="G = f1'/f2'")
ligne_Gu, = ax_gros.plot([1, 15], [0, 0], color='#e74c3c', lw=1.0, linestyle='--',
                         alpha=0.7, label="G utile = D / 2 mm")
ax_gros.legend(fontsize=7, facecolor='#0d0d20', labelcolor='white',
               edgecolor='#333', loc='upper right')
anim.ajouter(courbe_G, ligne_Gu)

ax_oeil.set_facecolor('#080818')
ax_oeil.set_title("Angle apparent", fontsize=9, color='white', pad=4)
ax_oeil.set_xlim(-0.1, 1.1)
ax_oeil.set_ylim(-1.1, 1.1)
ax_oeil.axis('off')
ax_oeil.add_patch(plt.Circle((0, 0), 0.08, facecolor='white', edgecolor='#aaa',
                             lw=1.5, zorder=5))
ax_oeil.add_patch(plt.Circle((0, 0), 0.03, facecolor='#333', zorder=6))

ax_info.axis('off')
ax_info.set_title("Grandeurs de la lunette", fontsize=10, color='#f1c40f', pad=6)
ax_info.text(0.97, 1.0, "G = f1'/f2' = alpha'/alpha", transform=ax_info.transAxes,
             fontsize=8, color='#777', va='center', ha='right', fontfamily='monospace')

c_opt, c_gros = Calque(anim, ax_opt), Calque(anim, ax_gros)
c_oeil, c_info = Calque(anim, ax_oeil), Calque(anim, ax_info)

# ============================================================
# SCHEMA OPTIQUE (dans un cadre fixe : x de 0 à 1, y de -1 à 1)
# ============================================================

def tracer_schema(d):
    c = c_opt
    f1, f2, L, h = d['f1'], d['f2'], d['L'], d['h_obj']
    alpha = d['alpha']
    x_L1, x_F, x_L2 = d['x_L1'], d['x_F1'], d['x_L2']

    # Cadre réel (cm) ramené au cadre fixe
    marge = L * 0.20
    x_min = -marge - f1 * 0.3
    x_max = x_L2 + marge + f2 * 0.5
    y_max = h * 2.2
    X = lambda x: (np.asarray(x) - x_min) / (x_max - x_min)
    Y = lambda y: np.asarray(y) / y_max

    def lentille(x, hauteur, couleur, label):
        c.fleche(X(x), -hauteur, X(x), hauteur, style='<->', color=couleur, lw=2.5, taille=18)
        c.texte(X(x), hauteur * 1.03, label, ha='center', color=couleur,
                fontsize=8, fontweight='bold')

    lentille(x_L1, 0.85, '#3498db', "L1 Objectif")
    lentille(x_L2, 0.65, '#e74c3c', "L2 Oculaire")

    # Foyers
    c.ligne(X(x_F), 0, 'x', color='#f39c12', ms=10, mew=2.5, zorder=6)
    c.texte(X(x_F), 0.2, "F1' = F2", ha='center', color='#f39c12', fontsize=8,
            fontweight='bold')
    c.ligne(X(x_L1 - f1), 0, 'o', color=C_blu, ms=6, zorder=7)
    c.texte(X(x_L1 - f1), 0.14, "F1", ha='center', color=C_blu, fontsize=9, fontweight='bold')
    c.ligne(X(x_L2 + f2), 0, 'o', color=C_vio, ms=6, zorder=7)
    c.texte(X(x_L2 + f2), 0.14, "F2'", ha='center', color=C_vio, fontsize=9, fontweight='bold')

    # Cotes
    c.fleche(X(x_L1), -0.55, X(x_L2), -0.55, style='<->', color='white', lw=1.2)
    c.texte(X(x_F), -0.66, f"L = f1' + f2' = {L:.1f} cm", ha='center', color='white', fontsize=8)
    c.fleche(X(x_L1), -0.42, X(x_F), -0.42, style='<->', color='#3498db', lw=1.0)
    c.texte(X(x_F / 2), -0.36, f"f1' = {f1:.1f} cm", ha='center', color='#3498db', fontsize=8)
    c.fleche(X(x_F), -0.42, X(x_L2), -0.42, style='<->', color='#e74c3c', lw=1.0)
    c.texte(X(x_F + f2 / 2), -0.36, f"f2' = {f2:.1f} cm", ha='center', color='#e74c3c',
            fontsize=8)

    # 3 rayons parallèles de pente p_in, convergeant en B1, ressortant parallèles
    p_in  = -np.tan(alpha)
    y_B1  =  f1 * p_in
    p_out = -y_B1 / f2

    def seg(x1, y1, x2, y2, col):
        c.ligne(X([x1, x2]), Y([y1, y2]), color=col, lw=2.2, alpha=0.92, zorder=3)
        xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
        c.fleche(X(xm), Y(ym), X(xm + (x2 - x1) * .01), Y(ym + (y2 - y1) * .01),
                 color=col, lw=2.2, taille=12)

    for (y_L1_val, col) in [(+h, C_jau), (0.0, C_blu), (-h, C_vio)]:
        y_dep = y_L1_val - p_in * (x_L1 - x_min)
        p_apL1 = p_in - y_L1_val / f1
        y_L2_val = y_B1 + p_apL1 * (x_L2 - x_F)
        y_fin = y_L2_val + p_out * (x_max - x_L2)
        seg(x_min, y_dep, x_L1, y_L1_val, col)
        seg(x_L1, y_L1_val, x_F, y_B1, col)
        seg(x_F, y_B1, x_L2, y_L2_val, col)
        seg(x_L2, y_L2_val, x_max, y_fin, col)

    # Image intermédiaire A1B1
    c.ligne(X(x_F), Y(y_B1), 'o', color='#e74c3c', ms=9, zorder=7)
    c.ligne([X(x_F)] * 2, [0, Y(y_B1)], color='#e74c3c', lw=1.5, ls='--', alpha=0.7)
    c.texte(X(x_F) + 0.005, Y(y_B1) - 0.08, "B1", color='#e74c3c', fontsize=9, fontweight='bold')
    c.texte(X(x_F) + 0.005, Y(y_B1) * 0.45, "A1", color='#e74c3c', fontsize=8)

    # Angles alpha et alpha'
    if alpha > 0.001:
        x_arc, r_arc = x_L1 - f1 * 0.18, f1 * 0.09
        t = np.linspace(0, alpha, 40)
        c.ligne(X(x_arc + r_arc * np.cos(t)), Y(-r_arc * np.sin(t)), color='#f1c40f', lw=1.8)
        c.texte(X(x_arc + r_arc * 1.2), Y(-r_arc * 0.7), f"a={d['alpha_deg']:.2f} deg",
                color='#f1c40f', fontsize=8, va='center')
    alpha_p = abs(np.arctan(p_out))
    if alpha_p > 0.001:
        x_arc2, r_arc2 = x_L2 + f2 * 0.15, f2 * 0.20
        t2 = np.linspace(0, alpha_p, 40)
        c.ligne(X(x_arc2 + r_arc2 * np.cos(t2)), Y(r_arc2 * np.sin(t2)), color='#2ecc71', lw=1.8)
        c.texte(X(x_arc2 + r_arc2 * 1.2), Y(r_arc2 * 0.7), f"a'={d['alpha_prime_deg']:.2f} deg",
                color='#2ecc71', fontsize=8, va='center')

    c.texte(0.01, 0.85, f"G = f1'/f2' = {d['G']:.1f}x", color='#f1c40f', fontsize=11,
            fontweight='bold', bbox=dict(boxstyle='round,pad=0.4', facecolor='#1a1800',
                                         edgecolor='#f1c40f', alpha=0.9))
    c.texte(min(X(x_L2) + 0.01, 0.88), -0.85,
            f"Pupille sortie\nD/G={d['D_sortie']:.1f}cm", color='#aaa', fontsize=8,
            ha='left', bbox=dict(boxstyle='round,pad=0.3', facecolor='#111',
                                 edgecolor='#555', alpha=0.8))

# ============================================================
# GRAPHIQUE G = f(f2') pour f1' fixe
# ============================================================

def tracer_graphe_G(d):
    c = c_gros
    f2_range = np.linspace(1.0, 15.0, 300)
    courbe_G.set_data(f2_range, d['f1'] / f2_range)
    ligne_Gu.set_ydata([d['G_utile_max']] * 2)
    c.texte(14.8, d['G_utile_max'] + 2, f"{d['G_utile_max']:.0f}x", ha='right',
            color='#e74c3c', fontsize=7)
    c.ligne(d['f2'], d['G'], 'o', color='#3498db', ms=9, zorder=5)
    c.texte(d['f2'] + 0.4, d['G'] + 3, f"G = {d['G']:.1f}x", color='#3498db', fontsize=8)

# ============================================================
# SCHEMA ANGLE APPARENT (comparaison oeil nu vs lunette)
# ============================================================

def tracer_angle(d):
    c = c_oeil
    alpha, alpha_p = d['alpha'], d['alpha_prime']
    for r, ang, col, nom in ((0.35, alpha, '#e74c3c', "Nu"),
                             (0.75, min(alpha_p, np.radians(60)), '#2ecc71', "Lunette")):
        th = np.linspace(-ang, ang, 50)
        c.ligne(r * np.cos(th), r * np.sin(th), color=col, lw=2.5)
        c.ligne([0, r * np.cos(ang)], [0, r * np.sin(ang)], color=col, lw=1.5)
        c.ligne([0, r * np.cos(-ang)], [0, r * np.sin(-ang)], color=col, lw=1.5)
        c.texte(r * 1.04, 0, nom, color=col, fontsize=8, va='center')
    c.texte(1.08, 1.0, f"alpha = {d['alpha_deg']:.2f} deg", ha='right', color='#e74c3c',
            fontsize=8)
    c.texte(1.08, 0.88, f"alpha' = {d['alpha_prime_deg']:.2f} deg", ha='right',
            color='#2ecc71', fontsize=8)
    c.texte(0.5, -0.85, f"G = {d['G']:.1f}x", ha='center', color='#f1c40f', fontsize=11,
            fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a1800',
                                         edgecolor='#f1c40f', alpha=0.9))

# ============================================================
# PANNEAU NUMERIQUE
# ============================================================

def tracer_info(d):
    c = c_info
    T = ax_info.transAxes

    def lig(y, label, valeur, col_val='white', unite=''):
        c.texte(0.03, y, label, transform=T, fontsize=9, color='#aaa', va='center')
        c.texte(0.62, y, valeur, transform=T, fontsize=9.5, color=col_val, va='center',
                fontweight='bold')
        if unite:
            c.texte(0.92, y, unite, transform=T, fontsize=8, color='#777', va='center')

    def sep(y, label, col):
        c.texte(0.03, y, label, transform=T, fontsize=8.5, color=col, va='center',
                fontweight='bold')

    y = 0.95; pas = 0.064
    sep(y, "-- Parametres --", '#3498db');     y -= pas
    lig(y, "f1' objectif", f"{d['f1']:.1f}", '#3498db', 'cm'); y -= pas
    lig(y, "f2' oculaire", f"{d['f2']:.1f}", '#e74c3c', 'cm'); y -= pas
    lig(y, "D objectif",   f"{d['D_cm']:.1f}", '#2ecc71', 'cm'); y -= pas
    sep(y, "-- Systeme --", '#f1c40f');        y -= pas
    lig(y, "L = f1'+f2'",  f"{d['L']:.1f}",  '#f1c40f', 'cm'); y -= pas
    lig(y, "G = f1'/f2'",  f"{d['G']:.1f}",  '#f1c40f', 'x'); y -= pas
    lig(y, "G (signe)",    f"{d['G_signe']:.1f}", '#f39c12'); y -= pas
    sep(y, "-- Angles --", '#2ecc71');         y -= pas
    lig(y, "alpha (entree)", f"{d['alpha_deg']:.3f}", '#e74c3c', 'deg'); y -= pas
    lig(y, "alpha' (sortie)", f"{d['alpha_prime_deg']:.3f}", '#2ecc71', 'deg'); y -= pas
    sep(y, "-- Optique --", '#9b59b6');        y -= pas
    lig(y, "D sortie = D/G", f"{d['D_sortie']:.2f}", '#9b59b6', 'cm'); y -= pas
    lig(y, "Pv. sep.", f"{d['theta_min_arcsec']:.2f}", '#aaa', '"arc'); y -= pas
    lig(y, "G utile",  f"{d['G_utile_max']:.0f}", '#aaa', 'x'); y -= pas

# ============================================================
# MISE A JOUR GLOBALE (à chaque mouvement d'un curseur)
# ============================================================

def tout_tracer(val=None):
    f1, f2, alpha, D = sl_f1.val, sl_f2.val, sl_alpha.val, sl_D.val
    # Contrainte : f2 < f1 (sinon G < 1, pas de grossissement)
    if f2 >= f1:
        sl_f2.set_val(round(f1 * 0.9 * 2) / 2)
        return
    d = calculer(f1, f2, alpha, D)
    for c in (c_opt, c_gros, c_oeil, c_info):
        c.debut()
    tracer_schema(d)
    tracer_graphe_G(d)
    tracer_angle(d)
    tracer_info(d)
    for c in (c_opt, c_gros, c_oeil, c_info):
        c.fin()
    titre.set_text(
        f"Lunette astronomique  |  f1' = {f1:.1f} cm  "
        f"f2' = {f2:.1f} cm  |  G = {d['G']:.1f}x  "
        f"|  L = {d['L']:.1f} cm"
    )

sl_f1.on_changed(tout_tracer)
sl_f2.on_changed(tout_tracer)
sl_alpha.on_changed(tout_tracer)
sl_D.on_changed(tout_tracer)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
tout_tracer()
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(f1=20.0, f2=5.0, alpha=0.5, D=6.0):
    sl_f1.set_val(f1); sl_f2.set_val(f2); sl_alpha.set_val(alpha); sl_D.set_val(D)

def X_schema(x):
    """Abscisse dans le cadre fixe du schéma (même calcul que tracer_schema)."""
    f1, f2 = sl_f1.val, sl_f2.val
    L = f1 + f2
    x_min = -L * 0.20 - f1 * 0.3
    x_max = L + L * 0.20 + f2 * 0.5
    return (x - x_min) / (x_max - x_min)

def sur_B1():
    f1, h = sl_f1.val, sl_D.val / 2
    y_B1 = -f1 * np.tan(np.radians(sl_alpha.val))
    return ax_opt, X_schema(f1), y_B1 / (h * 2.2)

ETAPES = [
    dict(titre="1. Deux lentilles convergentes",
         texte="La lunette est formée d'un objectif L1 (grande distance focale f1') qui reçoit la lumière de "
               "l'astre, et d'un oculaire L2 (petite focale f2') derrière lequel on place l'œil.",
         eq=r"$f_1' > f_2'$",
         action=lambda: regler(), cible=lambda: (ax_opt, X_schema(0.0), 0.0), duree=12),
    dict(titre="2. L'objet est à l'infini",
         texte="Un astre est très loin : les rayons issus d'un même point arrivent parallèles entre eux, "
               "inclinés de l'angle α (diamètre apparent) par rapport à l'axe optique.",
         eq=r"$\alpha$ : diamètre apparent de l'objet",
         cible=lambda: (ax_opt, 0.06, 0.4), duree=12),
    dict(titre="3. L'image intermédiaire",
         texte="L'objectif forme l'image intermédiaire A1B1 dans son plan focal image (en F1'). Elle est "
               "renversée.",
         eq=r"$A_1B_1 = f_1' \times \tan\alpha$",
         cible=sur_B1, duree=13),
    dict(titre="4. Une lunette afocale",
         texte="Le foyer image de l'objectif coïncide avec le foyer objet de l'oculaire : F1' = F2. L'image "
               "finale est alors à l'infini : l'œil l'observe sans accommoder (sans fatigue).",
         eq=r"$F_1' = F_2 \qquad L = f_1' + f_2'$",
         cible=lambda: (ax_opt, X_schema(sl_f1.val), 0.0), duree=13),
    dict(titre="5. Le grossissement",
         texte="Les rayons sortent de la lunette avec un angle α' plus grand que α : l'astre paraît plus "
               "gros. Le grossissement est le rapport des angles ; il vaut le rapport des distances focales.",
         eq=r"$G = \dfrac{\alpha'}{\alpha} = \dfrac{f_1'}{f_2'}$",
         cible=lambda: (ax_oeil, 0.5, -0.85), duree=14),
    dict(titre="6. Un oculaire de plus courte focale",
         texte="Avec un oculaire de focale 2,5 cm au lieu de 5 cm, le grossissement double (G = 8). La "
               "courbe montre G en fonction de f2' : plus f2' est petite, plus G est grand.",
         eq=r"$f_2' \div 2 \;\Rightarrow\; G \times 2$",
         action=lambda: regler(f2=2.5), cible=lambda: (ax_gros, 2.5, 8.0), duree=14),
    dict(titre="7. Un objectif de plus grande focale",
         texte="Avec un objectif de focale 40 cm, le grossissement double aussi, mais la lunette est deux "
               "fois plus longue. Le diamètre D de l'objectif, lui, fixe la quantité de lumière collectée "
               "et les détails qu'on peut distinguer.",
         eq=r"$G = \dfrac{40}{5} = 8$",
         action=lambda: regler(f1=40.0), cible=lambda: (ax_opt, X_schema(40.0), 0.0), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(lambda dt: None)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Augmentez f1' : le grossissement augmente.
#    La distance intercalaire L = f1' + f2' augmente aussi.
#    Observez comment les rayons en sortie s'ecartent davantage.
#
# 2. Diminuez f2' : G augmente.
#    Au-dela de G utile = D / 2 mm (pupille de sortie de 2 mm),
#    l'image est plus grande mais moins lumineuse et pas plus detaillee.
#
# 3. Augmentez D : le pouvoir separateur s'ameliore (theta_min diminue).
#    C'est pourquoi les grands telescopes ont de grands objectifs/miroirs.
#
# 4. Le reglage afocal impose F1' = F2 : verifiez que les rayons sortent
#    paralleles entre eux (image a l'infini, observation sans fatigue).
#
# 5. Verifiez : alpha' = G * alpha.
#    Pour alpha = 0.5 deg et G = 5x -> alpha' = 2.5 deg.
#    L'objet parait 5 fois plus grand angulairement.
#
# 6. Pouvoir separateur : la Lune est a 384 000 km.
#    Avec D = 10 cm, theta_min = 1,22 x 550e-9 / 0,10 = 6,7e-6 rad ~ 1.4" d'arc.
#    La resolution sur la Lune = 384000 * tan(theta_min) ~ 2.6 km.

# ============================================================
# SIMULATION INTERACTIVE : Lentille mince convergente
# Formation d'image — Objet réel, image réelle ou virtuelle
# Niveau : 2nde, Première, Terminale, STL
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : réaction instantanée aux curseurs (seuls les
#   éléments qui changent sont redessinés)
# ============================================================
#
# CONVENTIONS (algébriques, axe orienté gauche → droite) :
#   O   : centre optique de la lentille (origine)
#   F   : foyer objet  (x = -f')
#   F'  : foyer image  (x = +f')
#   OA  : distance algébrique objet  (OA < 0 pour objet réel)
#   OA' : distance algébrique image
#   f'  : distance focale image (f' > 0 pour convergente)
#   γ   : grandissement transversal = A'B'/AB = OA'/OA
#
# FORMULES :
#   Conjugaison : 1/OA' - 1/OA = 1/f'
#   Grandissement : γ = OA'/OA
#
# FONCTIONNALITÉS :
#   - Réaction fluide aux curseurs
#   - Slider OA (position objet) et f' (focale)
#   - Slider hauteur objet AB
#   - Tracé des 3 rayons remarquables
#   - Affichage de tous les éléments : F, F', A, B, A', B'
#   - Panneau numérique complet
#   - Mise en évidence image réelle (trait plein) / virtuelle (pointillés)
#   - Cas particuliers signalés : objet au foyer, entre F et O, etc.
#   - Construction de Descartes (graphique 1/OA' = f(1/OA))
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

# ============================================================
# PARAMÈTRES INITIAUX
# ============================================================

F_PRIME_INIT = 3.0      # distance focale image (cm)
OA_INIT      = -6.0     # position objet (cm), négatif = réel
AB_INIT      = 1.5      # hauteur objet (cm)

# Plage d'affichage
X_RANGE      = 15.0     # demi-longueur de l'axe optique (cm)
Y_RANGE      = 6.0      # demi-hauteur

# ============================================================
# CALCUL OPTIQUE
# ============================================================

def calculer(OA, f_prime, AB):
    """
    Calcule tous les éléments de la formation d'image.
    Retourne un dictionnaire avec toutes les grandeurs.
    """
    # Formule de conjugaison des lentilles minces
    # 1/OA' - 1/OA = 1/f'  =>  1/OA' = 1/f' + 1/OA
    if abs(OA) < 1e-9:
        return None   # objet au centre : cas dégénéré

    inv_OA_prime = 1/f_prime + 1/OA

    if abs(inv_OA_prime) < 1e-9:
        OA_prime = None   # image à l'infini (objet au foyer)
    else:
        OA_prime = 1 / inv_OA_prime

    # Grandissement
    if OA_prime is not None:
        gamma = OA_prime / OA
        AB_prime = gamma * AB
    else:
        gamma    = None
        AB_prime = None

    # Nature de l'image
    if OA_prime is None:
        nature_pos  = "À l'infini"
        nature_type = "—"
        nature_sens = "—"
    elif OA_prime > 0:
        nature_pos  = "Réelle (côté image)"
        nature_type = "réelle"
        nature_sens = "renversée" if gamma < 0 else "droite"
    else:
        nature_pos  = "Virtuelle (côté objet)"
        nature_type = "virtuelle"
        nature_sens = "droite" if gamma > 0 else "renversée"

    # Cas particulier : position de l'objet
    if   abs(OA + f_prime) < 0.05:         cas = "objet_foyer_F"
    elif abs(OA + 2*f_prime) < 0.05:       cas = "objet_2F"
    elif -f_prime < OA < 0:                cas = "objet_entre_F_O"
    elif OA < -2*f_prime:                  cas = "objet_avant_2F"
    elif -2*f_prime < OA < -f_prime:       cas = "objet_entre_2F_F"
    else:                                   cas = "autre"

    return {
        'OA'         : OA,
        'OA_prime'   : OA_prime,
        'f_prime'    : f_prime,
        'AB'         : AB,
        'AB_prime'   : AB_prime,
        'gamma'      : gamma,
        'xA'         : OA,
        'yB'         : AB,
        'xA_prime'   : OA_prime,
        'yB_prime'   : AB_prime,
        'nature_type': nature_type,
        'nature_sens': nature_sens,
        'nature_pos' : nature_pos,
        'cas'        : cas,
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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(17, 10))
fig.patch.set_facecolor('#0e0e1a')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 2, figure=fig,
                       left=0.04, right=0.99,
                       top=0.92, bottom=0.20,
                       wspace=0.25, hspace=0.35)

ax_opt   = fig.add_subplot(gs[0, :])    # schéma optique (toute la largeur)
ax_conj  = fig.add_subplot(gs[1, 0])   # graphique conjugaison
ax_info  = fig.add_subplot(gs[1, 1])   # panneau numérique

# Sliders
ax_sl_OA = fig.add_axes([0.10, 0.13, 0.78, 0.025])
ax_sl_f  = fig.add_axes([0.10, 0.08, 0.78, 0.025])
ax_sl_AB = fig.add_axes([0.10, 0.03, 0.78, 0.025])

for ax_s in [ax_sl_OA, ax_sl_f, ax_sl_AB]:
    ax_s.set_facecolor('#0d0d20')

sl_OA = Slider(ax_sl_OA, 'OA (cm)',     -14.0, -0.5,  valinit=OA_INIT,      valstep=0.1,  color='#3498db')
sl_f  = Slider(ax_sl_f,  "f ' (cm)",     0.5,   8.0,  valinit=F_PRIME_INIT, valstep=0.25, color='#e74c3c')
sl_AB = Slider(ax_sl_AB, 'AB (cm)',      0.2,   3.0,  valinit=AB_INIT,      valstep=0.1,  color='#2ecc71')

for sl in [sl_OA, sl_f, sl_AB]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

# ============================================================
# DÉCOR FIXE (dessiné une seule fois)
# ============================================================

ax_opt.set_facecolor('#080818')
ax_opt.set_xlim(-X_RANGE, X_RANGE)
ax_opt.set_ylim(-Y_RANGE, Y_RANGE)
ax_opt.set_xlabel("Position sur l'axe optique (cm)", fontsize=9, color='#aaa')
ax_opt.set_ylabel("Hauteur (cm)", fontsize=9, color='#aaa')
ax_opt.set_title("Construction géométrique — Lentille mince convergente",
                 fontsize=10, color='white', pad=5)
ax_opt.tick_params(colors='#aaa', labelsize=8)
ax_opt.grid(True, alpha=0.12, color='#333')
for sp in ax_opt.spines.values(): sp.set_edgecolor('#333')
ax_opt.axhline(y=0, color='#555', lw=1.2, zorder=1)
ax_opt.axvline(x=0, color='#666', lw=0.8, linestyle='--', alpha=0.5, zorder=1)
hauteur_lentille = Y_RANGE * 0.85
ax_opt.annotate("", xy=(0, hauteur_lentille), xytext=(0, -hauteur_lentille),
                arrowprops=dict(arrowstyle='<->', color='#f1c40f', lw=2.5,
                                mutation_scale=20))
ax_opt.text(0.15, hauteur_lentille * 0.85, '(L)', color='#f1c40f',
            fontsize=10, fontweight='bold')
ax_opt.plot(0, 0, 'o', color='#f1c40f', markersize=6, zorder=6)
ax_opt.text(0.15, -0.55, 'O', color='#f1c40f', fontsize=11, fontweight='bold')
ax_opt.plot([], [], color='#ff6b6b', lw=2, label='Rayon 1 : ∥ axe → F\'')
ax_opt.plot([], [], color='#74b9ff', lw=2, label='Rayon 2 : par O')
ax_opt.plot([], [], color='#a8e6cf', lw=2, label='Rayon 3 : par F → ∥ axe')
ax_opt.legend(loc='upper left', fontsize=8, facecolor='#0d0d20',
              labelcolor='white', edgecolor='#333', framealpha=0.9)

ax_conj.set_facecolor('#080818')
ax_conj.set_title("Relation de conjugaison\n1/OA' = 1/f ' + 1/OA",
                  fontsize=9, color='white', pad=4)
ax_conj.set_xlabel("1/OA  (cm⁻¹)", fontsize=8, color='#aaa')
ax_conj.set_ylabel("1/OA'  (cm⁻¹)", fontsize=8, color='#aaa')
ax_conj.tick_params(colors='#aaa', labelsize=7)
ax_conj.grid(True, alpha=0.15, color='#333')
for sp in ax_conj.spines.values(): sp.set_edgecolor('#333')
ax_conj.axhline(y=0, color='#555', lw=0.8)
ax_conj.axvline(x=0, color='#555', lw=0.8)
rng_b = np.linspace(-2.0, 0.8, 100)
ax_conj.plot(rng_b, -rng_b, color='#555', lw=0.8, linestyle=':', alpha=0.6,
             label='γ = -1 (à 2f)')
ax_conj.set_xlim(-2.0, 0.8)
ax_conj.set_ylim(-0.8, 1.5)
courbe_conj, = ax_conj.plot([], [], color='#f1c40f', lw=2.0, label="1/OA' = 1/f' + 1/OA")
ax_conj.legend(fontsize=7, facecolor='#0d0d20', labelcolor='white',
               edgecolor='#333', loc='upper left')
anim.ajouter(courbe_conj)

ax_info.axis('off')
ax_info.set_title("Grandeurs algébriques", fontsize=10, color='#f1c40f', pad=6)
ax_info.text(0.97, 1.0, "1/OA' − 1/OA = 1/f'", transform=ax_info.transAxes,
             fontsize=9, color='#777', va='center', ha='right', fontfamily='monospace')

c_opt  = Calque(anim, ax_opt)
c_conj = Calque(anim, ax_conj)
c_info = Calque(anim, ax_info)

# ============================================================
# TRACÉ DU SCHÉMA OPTIQUE (éléments variables)
# ============================================================

def tracer_schema(d):
    c = c_opt
    f  = d['f_prime']
    OA = d['OA']

    # --- Foyers F et F' ---
    c.ligne(-f, 0, 'x', color='#e74c3c', ms=12, mew=2.5, zorder=6)
    c.ligne( f, 0, 'x', color='#e74c3c', ms=12, mew=2.5, zorder=6)
    c.texte(-f, -0.55, 'F', ha='center', color='#e74c3c', fontsize=11, fontweight='bold')
    c.texte( f, -0.55, "F'", ha='center', color='#e74c3c', fontsize=11, fontweight='bold')
    c.texte( f,  0.35, f'{f:.1f} cm', ha='center', color='#e74c3c', fontsize=8)
    c.texte(-f,  0.35, f'{-f:.1f} cm', ha='center', color='#e74c3c', fontsize=8)

    # --- Objet AB ---
    xA = d['xA']
    yB = d['yB']
    c.fleche(xA, 0, xA, yB, color='#3498db', lw=2.5, taille=18)
    c.ligne(xA, 0, 'o', color='#3498db', ms=7, zorder=6)
    c.texte(xA - 0.3, yB/2, 'B', ha='right', color='#3498db', fontsize=11, fontweight='bold')
    c.texte(xA - 0.3, -0.45, 'A', ha='right', color='#3498db', fontsize=11, fontweight='bold')
    c.texte(xA, -0.9, f'OA={OA:.1f}', ha='center', color='#3498db', fontsize=8)

    # --- Rayons remarquables et image ---
    OA_p = d['OA_prime']
    yB_p = d['yB_prime']

    if OA_p is None:
        # Objet au foyer : rayons parallèles à droite
        for y_dep in [yB, yB*0.5, 0]:
            c.ligne([xA, 0], [y_dep, y_dep], color='#ff6b6b', lw=1.5, alpha=0.7)
            c.ligne([0, X_RANGE], [y_dep, y_dep], color='#ff6b6b', lw=1.5, alpha=0.7,
                    ls='--' if y_dep == 0 else '-')
        c.texte(X_RANGE * 0.5, Y_RANGE * 0.7, "Image à l'infini\n(objet au foyer F)",
                ha='center', color='#f39c12', fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='#1a1000', alpha=0.8))
        return

    xA_p = d['xA_prime']
    image_reelle = OA_p > 0
    tracer_3_rayons(c, xA, yB, xA_p, yB_p, f, image_reelle)

    # --- Image A'B' ---
    couleur_image = '#2ecc71' if image_reelle else '#f39c12'
    c.fleche(xA_p, 0, xA_p, yB_p, color=couleur_image, lw=2.5, taille=18,
             ls='--' if not image_reelle else '-', zorder=5)
    c.ligne(xA_p, 0, 'o', color=couleur_image, ms=7, zorder=6)
    c.texte(xA_p + 0.3, yB_p, "B'", ha='left', color=couleur_image,
            fontsize=11, fontweight='bold')
    c.texte(xA_p + 0.3, -0.45, "A'", ha='left', color=couleur_image,
            fontsize=11, fontweight='bold')
    c.texte(xA_p, -0.9, f"OA'={OA_p:.1f}", ha='center', color=couleur_image, fontsize=8)

    label_nat = ("Image RÉELLE\n(renversée)" if image_reelle and d['gamma'] < 0
                 else "Image RÉELLE\n(droite)" if image_reelle
                 else "Image VIRTUELLE\n(droite)" if d['gamma'] > 0
                 else "Image VIRTUELLE\n(renversée)")
    pos_x = max(xA_p + 1.0, 2.0) if xA_p > 0 else min(xA_p - 1.0, -2.0)
    pos_x = float(np.clip(pos_x, -X_RANGE + 2, X_RANGE - 2))
    c.texte(pos_x, Y_RANGE * 0.75, label_nat, ha='center', color=couleur_image,
            fontsize=9, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.4',
                      facecolor='#0a1a0a' if image_reelle else '#1a0f00',
                      edgecolor=couleur_image, alpha=0.9))
    c.vligne(xA_p, color=couleur_image, lw=0.8, ls=':', alpha=0.4)
    c.texte(-X_RANGE + 0.3, -Y_RANGE * 0.88, f"γ = {d['gamma']:.2f}",
            color='white', fontsize=10, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a1a2e',
                      edgecolor='#555', alpha=0.9))

def tracer_3_rayons(c, xA, yB, xA_p, yB_p, f, image_reelle):
    """
    Trace les 3 rayons remarquables.
    Rayon 1 : parallèle à l'axe → passe par F'
    Rayon 2 : passe par O → non dévié
    Rayon 3 : passe par F → ressort parallèle
    """
    a = 0.85
    lw = 1.6

    # --- Rayon 1 : B → lentille (y=yB, x=0) → F' → A' ---
    c.fleche(xA, yB, 0, yB, color='#ff6b6b', lw=lw, alpha=a)
    if image_reelle:
        c.fleche(0, yB, xA_p, yB_p, color='#ff6b6b', lw=lw, alpha=a)
        dx = 2.0; dy = (yB_p - yB) / max(abs(xA_p), 0.01) * dx
        c.ligne([xA_p, xA_p + dx], [yB_p, yB_p + dy], color='#ff6b6b', lw=0.8, alpha=0.3)
    else:
        c.ligne([0, X_RANGE], [yB, yB + (yB_p - yB) * X_RANGE / abs(xA_p)],
                color='#ff6b6b', lw=lw, alpha=a)
        c.ligne([xA_p, 0], [yB_p, yB], color='#ff6b6b', lw=0.9, ls='--', alpha=0.4)

    # --- Rayon 2 : B → O → A' (non dévié) ---
    c.fleche(xA, yB, 0, 0, color='#74b9ff', lw=lw, alpha=a)
    if image_reelle:
        c.fleche(0, 0, xA_p, yB_p, color='#74b9ff', lw=lw, alpha=a)
        dx = 2.0
        pente = yB_p / max(abs(xA_p), 0.01)
        c.ligne([xA_p, xA_p + dx], [yB_p, yB_p + pente*dx], color='#74b9ff', lw=0.8, alpha=0.3)
    else:
        c.ligne([0, X_RANGE], [0, yB_p/abs(xA_p)*X_RANGE], color='#74b9ff', lw=lw, alpha=a)
        c.ligne([xA_p, 0], [yB_p, 0], color='#74b9ff', lw=0.9, ls='--', alpha=0.4)

    # --- Rayon 3 : B → lentille via F → ressort horizontal ---
    denom_r3 = -f - xA
    if abs(denom_r3) > 0.01:
        t_r3 = (0 - xA) / denom_r3
        y_lentille_r3 = yB + t_r3 * (0 - yB)
        c.fleche(xA, yB, 0, y_lentille_r3, color='#a8e6cf', lw=lw, alpha=a)
        if image_reelle:
            c.ligne([0, xA_p + 2], [y_lentille_r3, y_lentille_r3],
                    color='#a8e6cf', lw=lw, alpha=a)
        else:
            c.ligne([0, X_RANGE], [y_lentille_r3, y_lentille_r3],
                    color='#a8e6cf', lw=lw, alpha=a)
            c.ligne([xA_p, 0], [yB_p, y_lentille_r3], color='#a8e6cf',
                    lw=0.9, ls='--', alpha=0.4)

# ============================================================
# GRAPHIQUE DE CONJUGAISON (1/OA' vs 1/OA)
# ============================================================

def tracer_conjugaison(d):
    c = c_conj
    f = d['f_prime']
    inv_OA_range = np.linspace(-2.0, 0.8, 500)
    courbe_conj.set_data(inv_OA_range, 1/f + inv_OA_range)
    c.hligne(1/f, color='#e74c3c', lw=0.8, ls='--', alpha=0.5)
    c.vligne(-1/f, color='#e74c3c', lw=0.8, ls='--', alpha=0.5)
    c.texte(0.05, 1/f + 0.05, f"1/f' = {1/f:.2f}", color='#e74c3c', fontsize=7)
    c.texte(-1/f + 0.03, -0.75, "-1/f'", color='#e74c3c', fontsize=7)
    if d['OA_prime'] is not None:
        x, y = 1 / d['OA'], 1 / d['OA_prime']
        c.ligne(x, y, 'o', color='#3498db', ms=9, zorder=6)
        c.texte(x + 0.1, y + 0.08, f"({x:.2f}, {y:.2f})", color='#3498db', fontsize=7)

# ============================================================
# PANNEAU NUMÉRIQUE
# ============================================================

def tracer_info(d):
    c = c_info
    T = ax_info.transAxes
    f    = d['f_prime']
    OA   = d['OA']
    OA_p = d['OA_prime']
    AB   = d['AB']
    AB_p = d['AB_prime']
    gamma = d['gamma']
    col_img = '#2ecc71' if (OA_p is not None and OA_p > 0) else '#f39c12'

    def ligne(y, label, valeur, couleur='white', unite=''):
        c.texte(0.03, y, label, transform=T, fontsize=10, color='#aaa', va='center')
        c.texte(0.60, y, valeur, transform=T, fontsize=10.5, color=couleur,
                va='center', fontweight='bold')
        if unite:
            c.texte(0.90, y, unite, transform=T, fontsize=9, color='#777', va='center')

    def titre_bloc(y, s, col):
        c.texte(0.03, y, s, transform=T, fontsize=9, color=col, va='center',
                fontweight='bold')

    y = 0.93
    pas = 0.072
    titre_bloc(y, "── Objet ──", '#3498db'); y -= pas
    ligne(y, "OA", f"{OA:.2f}", '#3498db', 'cm'); y -= pas
    ligne(y, "AB", f"{AB:.2f}", '#3498db', 'cm'); y -= pas
    titre_bloc(y, "── Lentille ──", '#f1c40f'); y -= pas
    ligne(y, "f '",      f"{f:.2f}",  '#f1c40f', 'cm'); y -= pas
    ligne(y, "OF = −f'", f"{-f:.2f}", '#e74c3c', 'cm'); y -= pas
    ligne(y, "OF' = f'", f"{f:.2f}",  '#e74c3c', 'cm'); y -= pas
    titre_bloc(y, "── Image ──", col_img); y -= pas
    if OA_p is None:
        ligne(y, "OA'",  "∞", col_img); y -= pas
        ligne(y, "A'B'", "∞", col_img); y -= pas
        ligne(y, "γ",    "∞", col_img); y -= pas
    else:
        ligne(y, "OA'",  f"{OA_p:.2f}", col_img, 'cm'); y -= pas
        ligne(y, "A'B'", f"{AB_p:.2f}", col_img, 'cm'); y -= pas
        ligne(y, "γ",    f"{gamma:.3f}", col_img); y -= pas
    titre_bloc(y, "── Nature ──", 'white'); y -= pas
    c.texte(0.03, y, d['nature_type'].upper(), transform=T, fontsize=10, color=col_img,
            va='center', fontweight='bold')
    y -= pas
    c.texte(0.03, y, d['nature_sens'], transform=T, fontsize=9, color='#aaa', va='center')

    cas_messages = {
        'objet_foyer_F'   : "! Objet au foyer F\n-> Image a l'infini",
        'objet_2F'        : "* Objet a 2F -> Image a 2F'\n  |gamma| = 1, image renversee",
        'objet_entre_F_O' : "* Objet entre F et O\n-> Image virtuelle, droite, agrandie",
        'objet_avant_2F'  : "-> Objet au-dela de 2F\n   Image reelle, reduite",
        'objet_entre_2F_F': "-> Objet entre F et 2F\n   Image reelle, agrandie",
        'autre'           : "",
    }
    msg = cas_messages.get(d['cas'], '')
    if msg:
        c.texte(0.40, 0.14, msg, transform=T, fontsize=8, color='#f39c12', va='center',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a0f00',
                          edgecolor='#f39c12', alpha=0.7))

# ============================================================
# MISE À JOUR GLOBALE (à chaque mouvement d'un curseur)
# ============================================================

def tout_tracer(val=None):
    OA   = sl_OA.val
    f    = sl_f.val
    AB   = sl_AB.val

    d = calculer(OA, f, AB)
    if d is None:
        return
    for c in (c_opt, c_conj, c_info):
        c.debut()
    tracer_schema(d)
    tracer_conjugaison(d)
    tracer_info(d)
    for c in (c_opt, c_conj, c_info):
        c.fin()

    OA_p_str = f"{d['OA_prime']:.2f} cm" if d['OA_prime'] is not None else "∞"
    g_str    = f"{d['gamma']:.3f}"        if d['gamma']    is not None else "∞"
    titre.set_text(
        f"Lentille convergente  |  f' = {f:.2f} cm  |  "
        f"OA = {OA:.2f} cm  →  OA' = {OA_p_str}  |  γ = {g_str}"
    )

sl_OA.on_changed(tout_tracer)
sl_f.on_changed(tout_tracer)
sl_AB.on_changed(tout_tracer)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
tout_tracer()
anim.lancer(lambda dt: None)      # rien ne bouge seul : seuls les curseurs agissent

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Déplacez OA de −14 à −0.5 : observez la transition
#    objet avant 2F → à 2F → entre 2F et F → au foyer → entre F et O.
#    Notez comment l'image réelle/virtuelle et γ évoluent.
#
# 2. À OA = −2f : vérifiez que OA' = +2f' et γ = −1.
#    C'est le cas "objet à 2F → image à 2F'" : image réelle renversée
#    de même taille.
#
# 3. Entre F et O (image virtuelle) :
#    OA' < 0, γ > 1 : c'est le principe de la loupe !
#    L'image est virtuelle, droite et agrandie.
#
# 4. Changez f' : les positions des foyers F et F' bougent.
#    Pour f' petit (lentille très convergente), l'image reste proche.
#
# 5. Vérifiez la relation : γ = OA'/OA pour quelques positions.
#    À la main : f' = 3,0 cm, OA = −6,0 cm
#    1/OA' = 1/3,0 + 1/(−6,0) = 1/6,0  ->  OA' = 6,0 cm  ;  γ = 6,0/(−6,0) = −1
#
# 6. Sur le graphique de conjugaison, suivez le point bleu
#    quand vous déplacez OA. Il décrit la droite 1/OA' = 1/f' + 1/OA.

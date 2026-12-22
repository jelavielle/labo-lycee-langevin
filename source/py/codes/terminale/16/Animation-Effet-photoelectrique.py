# ============================================================
# SIMULATION INTERACTIVE : Effet photoelectrique
# Niveau : Terminale, STL, Prepa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide (blitting, temps réel) ;
#   les électrons sont réellement freinés par une tension négative
# ============================================================
#
# PHYSIQUE :
#   Un photon de frequence f transporte une energie :
#     E_photon = h * f = h * c / lambda
#
#   Si E_photon >= W (travail d'extraction), un electron est ejecte.
#   L'energie cinetique maximale de l'electron ejecte :
#     Ec_max = E_photon - W = h*f - W
#
#   Seuil photoelectrique :
#     f_seuil = W / h
#     lambda_seuil = h*c / W
#
#   Tension d'arret (stoppe les electrons les plus rapides) :
#     e * U_arr = Ec_max  ->  U_arr = Ec_max / e
#
# CONSTANTES :
#   h = 6.626e-34 J.s  (constante de Planck)
#   c = 3.00e8 m/s     (vitesse de la lumiere)
#   e = 1.602e-19 C    (charge elementaire)
#   1 eV = 1.602e-19 J
#
# FONCTIONNALITES :
#   - Schema de la cellule photoelectrique animee
#   - Photons colores selon lambda qui arrivent sur la cathode
#   - Electrons ejectes si E_photon >= W (animes)
#   - Sliders : lambda, intensite lumineuse, tension appliquee
#   - Boutons : choix du metal (W different)
#   - Graphique Ec_max = f(f) -> droite de Planck
#   - Graphique I = f(U) -> courbe courant/tension
#   - Panneau numerique complet
#   - Signalement visuel : effet / pas d'effet
# ============================================================

import time
import matplotlib as mpl
from matplotlib.transforms import Bbox
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Slider, RadioButtons, Button

# ============================================================
# CONSTANTES PHYSIQUES
# ============================================================

H    = 6.626e-34    # J.s
C    = 3.00e8       # m/s
E    = 1.602e-19    # C (valeur absolue)
eV   = 1.602e-19    # 1 eV en joules

# ============================================================
# METAUX ET LEURS TRAVAUX D'EXTRACTION
# ============================================================

METAUX = {
    'Cesium  (Cs)' : 2.1,   # eV
    'Potassium (K)': 2.3,
    'Sodium  (Na)' : 2.75,
    'Aluminium(Al)': 4.1,
    'Cuivre  (Cu)' : 4.7,
    'Or      (Au)' : 5.1,
    'Platine (Pt)' : 5.65,
}

# ============================================================
# PARAMETRES INITIAUX
# ============================================================

LAMBDA_INIT  = 300.0    # nm
INTENSITE_INIT = 5.0    # unite arbitraire (1-10)
TENSION_INIT   = 0.0    # V (tension appliquee entre anodes)
METAL_INIT   = 'Sodium  (Na)'

# ============================================================
# CONVERSION lambda -> couleur RGB
# ============================================================

def lam2rgb(lam_nm):
    l = lam_nm
    if   380 <= l < 440: r,g,b = (440-l)/60,  0.0, 1.0
    elif 440 <= l < 490: r,g,b = 0.0, (l-440)/50, 1.0
    elif 490 <= l < 510: r,g,b = 0.0, 1.0, (510-l)/20
    elif 510 <= l < 580: r,g,b = (l-510)/70,  1.0, 0.0
    elif 580 <= l < 645: r,g,b = 1.0, (645-l)/65, 0.0
    elif 645 <= l <= 780: r,g,b = 1.0, 0.0, 0.0
    elif lam_nm < 380:   r,g,b = 0.6, 0.0, 0.8   # UV -> violet
    else:                r,g,b = 0.4, 0.0, 0.0   # IR -> rouge sombre
    f = (0.3+0.7*(l-380)/40 if 380<=l<420 else
         0.3+0.7*(780-l)/80 if 700<l<=780 else 1.0)
    return (min(r*f,1), min(g*f,1), min(b*f,1))

# ============================================================
# CALCULS PHYSIQUES
# ============================================================

def lam2hex(lam_nm):
    """Convertit lambda en couleur hexadecimale pour matplotlib 3.2."""
    r, g, b = lam2rgb(lam_nm)
    return '#{:02x}{:02x}{:02x}'.format(int(r*255), int(g*255), int(b*255))

# ============================================================
# CALCULS PHYSIQUES
# ============================================================

def calculer(lam_nm, intensite, tension_V, metal):
    lam   = lam_nm * 1e-9
    W_eV  = METAUX[metal]
    W_J   = W_eV * eV

    E_ph_J  = H * C / lam
    E_ph_eV = E_ph_J / eV

    f_Hz       = C / lam
    f_seuil_Hz = W_J / H
    lam_seuil  = H * C / W_J * 1e9   # nm

    effet = E_ph_J >= W_J

    if effet:
        Ec_max_J  = E_ph_J - W_J
        Ec_max_eV = Ec_max_J / eV
        v_max     = np.sqrt(2 * Ec_max_J / 9.109e-31)
        U_arr     = Ec_max_J / E
    else:
        Ec_max_J  = 0.0
        Ec_max_eV = 0.0
        v_max     = 0.0
        U_arr     = 0.0

    if effet:
        if tension_V >= 0:
            I = intensite
        elif tension_V > -U_arr:
            I = intensite * (1 + tension_V / U_arr)
        else:
            I = 0.0
    else:
        I = 0.0

    return {
        'lam_nm'      : lam_nm,
        'lam_seuil'   : lam_seuil,
        'W_eV'        : W_eV,
        'W_J'         : W_J,
        'E_ph_eV'     : E_ph_eV,
        'E_ph_J'      : E_ph_J,
        'f_Hz'        : f_Hz,
        'f_seuil_Hz'  : f_seuil_Hz,
        'effet'       : effet,
        'Ec_max_eV'   : Ec_max_eV,
        'Ec_max_J'    : Ec_max_J,
        'v_max'       : v_max,
        'U_arr'       : U_arr,
        'intensite'   : intensite,
        'tension_V'   : tension_V,
        'I'           : I,
        'couleur'     : lam2hex(lam_nm),
        'metal'       : metal,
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
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.03, right=0.99,
                       top=0.92, bottom=0.22,
                       wspace=0.35, hspace=0.40)

ax_cell  = fig.add_subplot(gs[:, 0])     # cellule photoelectrique
ax_planck= fig.add_subplot(gs[0, 1])    # graphe Ec = f(f)
ax_iv    = fig.add_subplot(gs[0, 2])    # graphe I = f(U)
ax_info  = fig.add_subplot(gs[1, 1])    # panneau numerique
ax_barre = fig.add_subplot(gs[1, 2])    # barre energie

# Widgets
ax_radio   = fig.add_axes([0.03, 0.01, 0.16, 0.18])
ax_sl_lam  = fig.add_axes([0.24, 0.15, 0.72, 0.025])
ax_sl_int  = fig.add_axes([0.24, 0.10, 0.72, 0.025])
ax_sl_ten  = fig.add_axes([0.24, 0.05, 0.72, 0.025])

for ax_s in [ax_sl_lam, ax_sl_int, ax_sl_ten, ax_radio]:
    ax_s.set_facecolor('#0d0d20')

sl_lam = Slider(ax_sl_lam, 'lambda (nm)', 100, 800,
                valinit=LAMBDA_INIT, valstep=5, color='#888')
sl_int = Slider(ax_sl_int, 'Intensite    ', 1, 10,
                valinit=INTENSITE_INIT, valstep=1, color='#f39c12')
sl_ten = Slider(ax_sl_ten, 'Tension (V)  ', -5.0, 5.0,
                valinit=TENSION_INIT, valstep=0.1, color='#3498db')

for sl in [sl_lam, sl_int, sl_ten]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

radio = sans_blit(RadioButtons, ax_radio, list(METAUX.keys()),
                     active=list(METAUX.keys()).index(METAL_INIT),
                     activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_fontsize(8)
    lbl.set_color('white')
ax_radio.set_facecolor('#0d0d20')
ax_radio.set_title("Metal", fontsize=9, color='white')

etat = {
    'metal'    : METAL_INIT,
    'photons'  : [],    # liste de photons animes [(x,y,vx,vy)]
    'electrons': [],    # liste d'electrons animes [(x,y,vx,vy,age)]
    't_emis'   : 0.0,   # temps écoulé depuis la dernière émission de photons
    'dyn'      : {},    # éléments animés de la cellule
    'd'        : None,  # grandeurs physiques courantes
}

# Vitesse (largeur de cellule par image de 80 ms) d'un électron de 1 eV
C_VIT = 0.02

# ============================================================
# CELLULE PHOTOELECTRIQUE
# ============================================================

# Dimensions de la cellule (coordonnees axes)
CATH_X  = 0.25    # x de la cathode
ANOD_X  = 0.75    # x de l'anode
CATH_Y1 = 0.15    # bas cathode
CATH_Y2 = 0.85    # haut cathode
ANOD_Y1 = 0.25
ANOD_Y2 = 0.75

def dessiner_cellule(d):
    ax_cell.cla()
    ax_cell.set_facecolor('#050510')
    ax_cell.set_xlim(0, 1)
    ax_cell.set_ylim(0, 1)
    ax_cell.axis('off')
    ax_cell.set_title("Cellule photoelectrique", fontsize=10,
                       color='white', pad=5)

    col = d['couleur']
    effet = d['effet']

    # --- Ampoule (cercle) ---
    cercle = patches.Circle((0.5, 0.5), 0.42,
                             fill=False, edgecolor='#444', lw=2)
    ax_cell.add_patch(cercle)

    # --- Cathode (rectangle a gauche) ---
    cath_col = '#8B7355'   # couleur metal
    rect_c = patches.FancyBboxPatch(
        (CATH_X-0.03, CATH_Y1), 0.06, CATH_Y2-CATH_Y1,
        boxstyle='round,pad=0.01',
        facecolor=cath_col, edgecolor='#aaa', lw=1.5)
    ax_cell.add_patch(rect_c)
    ax_cell.text(CATH_X, CATH_Y1-0.06, "Cathode (K)",
                 ha='center', color='#aaa', fontsize=8)
    ax_cell.text(CATH_X, CATH_Y1-0.11, d['metal'].strip(),
                 ha='center', color='#f1c40f', fontsize=7.5)

    # --- Anode (fil a droite) ---
    ax_cell.plot([ANOD_X, ANOD_X], [ANOD_Y1, ANOD_Y2],
                 color='#aaa', lw=3)
    ax_cell.text(ANOD_X, ANOD_Y1-0.06, "Anode (A)",
                 ha='center', color='#aaa', fontsize=8)

    # --- Circuit exterieur ---
    # Fil bas
    ax_cell.plot([CATH_X, CATH_X, 0.5, ANOD_X, ANOD_X],
                 [CATH_Y1, 0.06, 0.06, 0.06, ANOD_Y1],
                 color='#555', lw=1.5)
    # Voltmetre (galvanometre)
    circ_g = patches.Circle((0.5, 0.06), 0.04,
                             facecolor='#0d0d20', edgecolor='#aaa', lw=1.5)
    ax_cell.add_patch(circ_g)
    ax_cell.text(0.5, 0.06, 'G', ha='center', va='center',
                 color='white', fontsize=8, fontweight='bold')

    # Fil haut (avec generateur de tension)
    ax_cell.plot([CATH_X, CATH_X, 0.5, ANOD_X, ANOD_X],
                 [CATH_Y2, 0.94, 0.94, 0.94, ANOD_Y2],
                 color='#555', lw=1.5)

    # Generateur
    rect_g = patches.FancyBboxPatch((0.42, 0.90), 0.16, 0.08,
                                     boxstyle='round,pad=0.01',
                                     facecolor='#1a1a2e', edgecolor='#3498db', lw=1.5)
    ax_cell.add_patch(rect_g)
    t_val = d['tension_V']
    signe = '+' if t_val >= 0 else ''
    ax_cell.text(0.5, 0.94, f"U={signe}{t_val:.1f}V",
                 ha='center', va='center', color='#3498db', fontsize=8)

    # --- Source lumineuse (a gauche) ---
    src_x, src_y = 0.03, 0.50
    circ_src = patches.Circle((src_x, src_y), 0.05,
                               facecolor=col, edgecolor='white',
                               lw=1.5, alpha=0.9)
    ax_cell.add_patch(circ_src)
    ax_cell.text(src_x, src_y-0.09, f"λ={d['lam_nm']:.0f}nm",
                 ha='center', color=col, fontsize=7.5)

    # --- Indicateur effet / pas d'effet ---
    if effet:
        msg = "EFFET\nPHOTO-\nELECTRIQUE"
        col_msg = '#2ecc71'
        bg_msg  = '#0a1a0a'
    else:
        msg = "PAS\nD'EFFET"
        col_msg = '#e74c3c'
        bg_msg  = '#1a0a0a'

    ax_cell.text(0.50, 0.50, msg, ha='center', va='center',
                 color=col_msg, fontsize=9, fontweight='bold',
                 alpha=0.25,
                 bbox=dict(boxstyle='round,pad=0.4',
                           facecolor=bg_msg, edgecolor=col_msg,
                           alpha=0.15))

    # --- Courant affiche ---
    if d['I'] > 0:
        ax_cell.text(0.5, 0.0, f"I = {d['I']:.1f} uA",
                     ha='center', color='#2ecc71', fontsize=9,
                     fontweight='bold')

    # Éléments animés (photons, électrons, aiguille du galvanomètre)
    dyn = {}
    dyn['photons'], = ax_cell.plot([], [], 'o', color=col, markeredgecolor='white',
                                   markeredgewidth=0.5, ms=8, alpha=0.85, zorder=5,
                                   linestyle='none')
    dyn['electrons'] = ax_cell.scatter([], [], s=40, color='#f1c40f',
                                       edgecolors='white', linewidths=0.5, zorder=5)
    if d['I'] > 0:
        ang = np.radians(-60 + 120 * d['I'] / 10)
        gx, gy, r = 0.5, 0.06, 0.03
        ax_cell.plot([gx, gx + r*np.cos(ang)], [gy, gy + r*np.sin(ang)],
                     color='#2ecc71', lw=2, zorder=6)
    etat['dyn'] = dyn
    return col, effet


def animer_cellule(d, dt):
    """Ajoute et deplace photons et electrons (temps réel)."""
    k     = dt / 0.08                     # vitesses prévues pour 80 ms par image
    effet = d['effet']
    intens = int(d['intensite'])

    # Nouveaux photons depuis la source
    etat['t_emis'] += dt
    periode = max(1, 6 - intens//2) * 0.08
    while etat['t_emis'] >= periode:
        etat['t_emis'] -= periode
        for _ in range(max(1, intens//3)):
            y0 = np.random.uniform(CATH_Y1 + 0.1, CATH_Y2 - 0.1)
            etat['photons'].append([0.08, y0, 0.03, 0.0])

    # Photons : arrivés sur la cathode, ils éjectent un électron (si effet)
    survivants_ph = []
    for ph in etat['photons']:
        ph[0] += ph[2] * k
        if ph[0] < CATH_X:
            survivants_ph.append(ph)
        elif effet:
            # Énergie cinétique de l'électron : entre 0 et Ec_max
            Ec_i = d['Ec_max_eV'] * np.random.uniform(0.02, 1.0)
            v0   = C_VIT * np.sqrt(Ec_i)
            ang  = np.random.uniform(-0.3, 0.3)
            etat['electrons'].append([CATH_X + 0.03, ph[1],
                                      v0*np.cos(ang), v0*np.sin(ang), 0])
    etat['photons'] = survivants_ph

    # Électrons : la tension U les accélère (U > 0) ou les freine (U < 0).
    # Accélération choisie pour qu'un électron d'énergie Ec (eV) atteigne
    # l'anode si et seulement si Ec > e|U|  (d'où U_arret = Ec_max / e)
    acc = C_VIT**2 * d['tension_V'] / (2 * (ANOD_X - CATH_X - 0.03))
    survivants_el = []
    for el in etat['electrons']:
        el[2] += acc * k
        el[0] += el[2] * k
        el[1] += el[3] * k
        el[4] += k
        if (el[4] < 150 and CATH_X < el[0] < ANOD_X
                and CATH_Y1 < el[1] < CATH_Y2):
            survivants_el.append(el)
    etat['electrons'] = survivants_el

    # Mise à jour des dessins
    dyn = etat['dyn']
    if etat['photons']:
        ph = np.array(etat['photons'])
        dyn['photons'].set_data(ph[:, 0], ph[:, 1])
    else:
        dyn['photons'].set_data([], [])
    if etat['electrons']:
        el = np.array(etat['electrons'])
        dyn['electrons'].set_offsets(el[:, :2])
        couleurs = np.tile(mpl.colors.to_rgba('#f1c40f'), (len(el), 1))
        couleurs[:, 3] = np.clip(1 - el[:, 4] / 150, 0.2, 1)
        dyn['electrons'].set_facecolor(couleurs)
    else:
        dyn['electrons'].set_offsets(np.empty((0, 2)))

# ============================================================
# GRAPHIQUE Ec_max = f(frequence) — droite de Planck
# ============================================================

def tracer_planck(d):
    ax_planck.cla()
    ax_planck.set_facecolor('#080818')
    ax_planck.set_title("Ec_max = h*f - W  (droite de Planck)",
                         fontsize=9, color='white', pad=4)
    ax_planck.set_xlabel("Frequence f (x10^14 Hz)", fontsize=8, color='#aaa')
    ax_planck.set_ylabel("Ec_max (eV)", fontsize=8, color='#aaa')
    ax_planck.tick_params(colors='#aaa', labelsize=7)
    ax_planck.grid(True, alpha=0.15, color='#333')
    for sp in ax_planck.spines.values():
        sp.set_edgecolor('#333')
    ax_planck.axhline(y=0, color='#555', lw=1)

    W_eV = d['W_eV']
    f_s  = d['f_seuil_Hz'] / 1e14

    # Droite Ec = h*f - W
    f_range = np.linspace(0, 20, 300)   # x10^14 Hz
    Ec = H * f_range * 1e14 / eV - W_eV

    # Partie positive (effet) en couleur, negative en gris
    ax_planck.plot(f_range[Ec < 0], np.zeros_like(Ec[Ec < 0]),
                   color='#e74c3c', lw=2, linestyle='--', alpha=0.5)
    ax_planck.plot(f_range[Ec >= 0], Ec[Ec >= 0],
                   color='#2ecc71', lw=2.5, label='Ec_max = hf - W')

    # Seuil
    ax_planck.axvline(x=f_s, color='#f1c40f', lw=1.5,
                      linestyle='--', alpha=0.8)
    ax_planck.text(f_s + 0.2, 0.1, f"f_s={f_s:.1f}",
                   color='#f1c40f', fontsize=7.5)

    # Point courant
    f_cur = d['f_Hz'] / 1e14
    Ec_cur = d['Ec_max_eV']
    col_pt = '#2ecc71' if d['effet'] else '#e74c3c'
    ax_planck.plot(f_cur, max(Ec_cur, 0), 'o',
                   color=col_pt, markersize=10, zorder=6)
    ax_planck.annotate(f"f={f_cur:.1f}\nEc={Ec_cur:.2f}eV",
                       xy=(f_cur, max(Ec_cur, 0)),
                       xytext=(f_cur+1.0, max(Ec_cur, 0)+0.3),
                       color=col_pt, fontsize=7.5,
                       arrowprops=dict(arrowstyle='->', color=col_pt, lw=0.8))

    ax_planck.set_xlim(0, 20)
    ax_planck.set_ylim(-W_eV - 0.5, max(5, d['Ec_max_eV'] + 1))
    ax_planck.legend(fontsize=7, facecolor='#0d0d20',
                     labelcolor='white', edgecolor='#333')

# ============================================================
# GRAPHIQUE I = f(U) — caracteristique courant/tension
# ============================================================

def tracer_IV(d):
    ax_iv.cla()
    ax_iv.set_facecolor('#080818')
    ax_iv.set_title("Caracteristique I = f(U)", fontsize=9,
                     color='white', pad=4)
    ax_iv.set_xlabel("Tension U (V)", fontsize=8, color='#aaa')
    ax_iv.set_ylabel("Courant I (u.a.)", fontsize=8, color='#aaa')
    ax_iv.tick_params(colors='#aaa', labelsize=7)
    ax_iv.grid(True, alpha=0.15, color='#333')
    for sp in ax_iv.spines.values():
        sp.set_edgecolor('#333')
    ax_iv.axhline(y=0, color='#555', lw=1)
    ax_iv.axvline(x=0, color='#555', lw=1)

    intensite = d['intensite']
    U_arr     = d['U_arr']
    effet     = d['effet']

    U_range = np.linspace(-5, 5, 300)

    if effet and U_arr > 0:
        I_range = np.where(
            U_range >= 0,
            intensite,
            np.where(U_range > -U_arr,
                     intensite * (1 + U_range / U_arr),
                     0.0)
        )
        ax_iv.plot(U_range, I_range, color='#3498db', lw=2.5)
        # Tension d'arret
        ax_iv.axvline(x=-U_arr, color='#e74c3c', lw=1.5,
                      linestyle='--', alpha=0.8)
        ax_iv.text(-U_arr - 0.1, intensite*0.3,
                   f"-U_arr\n={-U_arr:.2f}V",
                   ha='right', color='#e74c3c', fontsize=7.5)
        # Courant de saturation
        ax_iv.axhline(y=intensite, color='#2ecc71', lw=1,
                      linestyle=':', alpha=0.7)
        ax_iv.text(3, intensite + 0.2, f"I_sat = {intensite:.0f}",
                   color='#2ecc71', fontsize=7.5)
    else:
        ax_iv.plot(U_range, np.zeros_like(U_range),
                   color='#e74c3c', lw=2.5, linestyle='--')
        ax_iv.text(0, 0.3, "Pas d'effet -> I = 0",
                   ha='center', color='#e74c3c', fontsize=9)

    # Point courant
    ax_iv.plot(d['tension_V'], d['I'], 'o',
               color='#f1c40f', markersize=10, zorder=6)

    ax_iv.set_xlim(-5, 5)
    ax_iv.set_ylim(-1, max(12, intensite + 2))

# ============================================================
# BARRE D'ENERGIE
# ============================================================

def tracer_barre(d):
    ax_barre.cla()
    ax_barre.set_facecolor('#080818')
    ax_barre.set_title("Bilan energetique du photon", fontsize=9,
                        color='white', pad=4)
    ax_barre.set_xlim(0, 1)
    ax_barre.set_ylim(0, max(d['E_ph_eV'] * 1.3, d['W_eV'] * 1.5))
    ax_barre.axis('off')

    E_ph = d['E_ph_eV']
    W    = d['W_eV']
    Ec   = d['Ec_max_eV']
    col  = d['couleur']

    y_max_plot = ax_barre.get_ylim()[1]

    # Barre energie photon
    rect_ph = patches.Rectangle((0.05, 0), 0.35, E_ph,
                                  facecolor=col, edgecolor='white',
                                  lw=1.5, alpha=0.85)
    ax_barre.add_patch(rect_ph)
    ax_barre.text(0.225, E_ph/2, f"E_ph\n{E_ph:.2f} eV",
                  ha='center', va='center', color='white',
                  fontsize=8, fontweight='bold')

    # Barre travail d'extraction W
    rect_W = patches.Rectangle((0.45, 0), 0.35, W,
                                 facecolor='#e74c3c', edgecolor='white',
                                 lw=1.5, alpha=0.75)
    ax_barre.add_patch(rect_W)
    ax_barre.text(0.625, W/2, f"W\n{W:.2f} eV",
                  ha='center', va='center', color='white',
                  fontsize=8, fontweight='bold')

    if d['effet'] and Ec > 0:
        # Barre Ec_max au-dessus de W
        rect_Ec = patches.Rectangle((0.45, W), 0.35, Ec,
                                      facecolor='#2ecc71', edgecolor='white',
                                      lw=1.5, alpha=0.85)
        ax_barre.add_patch(rect_Ec)
        ax_barre.text(0.625, W + Ec/2, f"Ec\n{Ec:.2f} eV",
                      ha='center', va='center', color='white',
                      fontsize=8, fontweight='bold')

    # Labels
    ax_barre.text(0.225, -y_max_plot*0.07, "Photon",
                  ha='center', color=col, fontsize=8)
    ax_barre.text(0.625, -y_max_plot*0.07, "Electron",
                  ha='center', color='#aaa', fontsize=8)

    # Ligne de seuil (W)
    ax_barre.plot([0, 1], [W, W], color='#f1c40f',
                  lw=1.2, linestyle='--', alpha=0.7)
    ax_barre.text(0.92, W + y_max_plot*0.02, "W",
                  color='#f1c40f', fontsize=8, va='bottom')

    # Fleche comparaison
    if d['effet']:
        ax_barre.text(0.5, y_max_plot*0.88,
                      "E_ph > W -> Effet !",
                      ha='center', color='#2ecc71',
                      fontsize=9, fontweight='bold')
    else:
        ax_barre.text(0.5, y_max_plot*0.88,
                      "E_ph < W -> Pas d'effet",
                      ha='center', color='#e74c3c',
                      fontsize=9, fontweight='bold')

# ============================================================
# PANNEAU NUMERIQUE
# ============================================================

def tracer_info(d):
    ax_info.cla()
    ax_info.axis('off')
    ax_info.set_facecolor('#0d0d20')
    ax_info.set_title("Grandeurs physiques", fontsize=10,
                       color='#f1c40f', pad=5)

    def lig(y, label, valeur, col='white', unite=''):
        ax_info.text(0.03, y, label, transform=ax_info.transAxes,
                     fontsize=8.5, color='#aaa', va='center')
        ax_info.text(0.62, y, valeur, transform=ax_info.transAxes,
                     fontsize=9, color=col, va='center', fontweight='bold')
        if unite:
            ax_info.text(0.93, y, unite, transform=ax_info.transAxes,
                         fontsize=8, color='#666', va='center')

    def sep(y, label, col):
        ax_info.text(0.03, y, label, transform=ax_info.transAxes,
                     fontsize=8.5, color=col, va='center', fontweight='bold')

    y = 0.95; pas = 0.082

    sep(y, "-- Rayonnement --", '#9b59b6'); y -= pas
    lig(y, "lambda",    f"{d['lam_nm']:.0f}",
        d['couleur'], 'nm'); y -= pas
    lig(y, "frequence", f"{d['f_Hz']/1e14:.3f}",
        'white', "x10^14 Hz"); y -= pas
    lig(y, "E photon",  f"{d['E_ph_eV']:.3f}",
        d['couleur'], 'eV'); y -= pas

    sep(y, "-- Metal --", '#e74c3c'); y -= pas
    lig(y, "W (extrac.)", f"{d['W_eV']:.2f}", '#e74c3c', 'eV'); y -= pas
    lig(y, "lambda_s",   f"{d['lam_seuil']:.0f}", '#f1c40f', 'nm'); y -= pas
    lig(y, "f_seuil",
        f"{d['f_seuil_Hz']/1e14:.2f}", '#f1c40f', "x10^14 Hz"); y -= pas

    sep(y, "-- Electron --",
        '#2ecc71' if d['effet'] else '#e74c3c'); y -= pas
    if d['effet']:
        lig(y, "Ec_max", f"{d['Ec_max_eV']:.3f}", '#2ecc71', 'eV'); y -= pas
        lig(y, "v_max",
            f"{d['v_max']/1e6:.2f}", '#2ecc71', "x10^6 m/s"); y -= pas
        lig(y, "U_arret",  f"{d['U_arr']:.3f}", '#3498db', 'V'); y -= pas
    else:
        ax_info.text(0.03, y, "Pas d'ejection",
                     transform=ax_info.transAxes,
                     fontsize=9, color='#e74c3c',
                     fontweight='bold', va='center')
        y -= pas * 3

    sep(y, "-- Circuit --", '#3498db'); y -= pas
    lig(y, "Tension U", f"{d['tension_V']:.1f}", '#3498db', 'V'); y -= pas
    lig(y, "Courant I", f"{d['I']:.1f}",
        '#2ecc71' if d['I'] > 0 else '#e74c3c', 'u.a.'); y -= pas

    # Formule rappel
    ax_info.text(0.03, 0.03,
                 "Ec = hf - W  |  U_arr = Ec/e",
                 transform=ax_info.transAxes,
                 fontsize=7.5, color='#444', va='center',
                 fontfamily='monospace')

# ============================================================
# MISE A JOUR GLOBALE
# ============================================================

def tout_tracer(val=None):
    lam_nm   = sl_lam.val
    intensite = sl_int.val
    tension  = sl_ten.val
    metal    = etat['metal']

    d = calculer(lam_nm, intensite, tension, metal)
    etat['d'] = d
    anciens = list(etat['dyn'].values())

    dessiner_cellule(d)
    tracer_planck(d)
    tracer_IV(d)
    tracer_barre(d)
    tracer_info(d)

    # Couleur slider lambda
    sl_lam.poly.set_facecolor(d['couleur'])

    effet_str = "OUI" if d['effet'] else "NON"
    titre.set_text(
        f"Effet photoelectrique  |  "
        f"lambda={lam_nm:.0f}nm  "
        f"E_ph={d['E_ph_eV']:.2f}eV  "
        f"W({metal.strip()})={d['W_eV']:.2f}eV  |  "
        f"Effet : {effet_str}"
    )
    anim.remplacer(anciens, etat['dyn'].values())

def on_radio(label):
    etat['metal'] = label
    etat['photons'] = []
    etat['electrons'] = []
    tout_tracer()

radio.on_clicked(on_radio)
sl_lam.on_changed(tout_tracer)
sl_int.on_changed(tout_tracer)
sl_ten.on_changed(tout_tracer)

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    animer_cellule(etat['d'], dt)

# ============================================================
# LANCEMENT
# ============================================================

tout_tracer()
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. SEUIL PHOTOELECTRIQUE :
#    Commencez avec le Cesium (W=2.1eV, seuil ~590nm = visible).
#    Augmentez lambda progressivement : a partir de quelle valeur
#    les electrons s'arretent ? Comparez avec lambda_seuil affiche.
#
# 2. FREQUENCE, PAS INTENSITE :
#    Fixez lambda en dessous du seuil. Augmentez l'intensite a fond.
#    -> Toujours pas d'effet ! L'intensite ne change rien si E_ph < W.
#    Puis diminuez lambda jusqu'au seuil : l'effet apparait.
#
# 3. ENERGIE CINETIQUE :
#    Au-dela du seuil, augmentez l'intensite : Ec_max ne change pas !
#    (seul le nombre d'electrons change, pas leur vitesse)
#    Diminuez lambda : Ec_max augmente. Verifiez avec la droite de Planck.
#
# 4. TENSION D'ARRET :
#    Appliquez une tension negative (slider Tension vers la gauche).
#    Le courant diminue puis s'annule a U = -U_arret.
#    Observez les electrons : les moins energetiques font demi-tour !
#    Verifiez que U_arret = Ec_max / e.
#    A la main (Sodium, W = 2,75 eV, lambda = 300 nm) :
#    E_ph = hc/lambda = 6,626e-34 x 3,00e8 / 300e-9 = 6,63e-19 J = 4,14 eV
#    Ec_max = 4,14 - 2,75 = 1,39 eV  ->  U_arret = 1,39 V
#
# 5. CHANGEZ DE METAL :
#    Avec lambda=300nm, essayez tous les metaux.
#    Pour les metaux a grand W (Platine, Or), meme l'UV ne suffit pas.
#
# 6. DROITE DE PLANCK :
#    La pente de la droite Ec=f(f) est toujours h = 6.626e-34 J.s,
#    quel que soit le metal. Seule l'ordonnee a l'origine change (=-W).
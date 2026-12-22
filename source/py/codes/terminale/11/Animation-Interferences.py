# Créé par lavie, le 19/04/2026 en Python 3.7
# ============================================================
# SIMULATION INTERACTIVE : Interférences — Fentes et trous d'Young
# Niveau : Terminale spécialité (chapitre 11), STL, Prépa
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Amélioré le 04/10/2026 : réaction instantanée aux curseurs, notations
#   du cours (a, b, D, i), curseur D, zoom, schéma des sources à l'échelle,
#   plus besoin de scipy
# ============================================================
# NOTATIONS (celles du cours) :
#   N : nombre de fentes (ou de trous)
#   b : distance entre les centres de deux fentes voisines (µm)
#   a : largeur d'une fente / diamètre d'un trou (µm)
#   λ : longueur d'onde (nm)
#   D : distance fentes → écran (m)
#   x : position d'un point de l'écran (mm), mesurée depuis le centre
#
# PHYSIQUE (petits angles) :
#   Différence de marche :   δ = b·x / D
#   Franges brillantes :     δ = k·λ        → x_k = k·λ·D / b
#   Franges sombres :        δ = (k + ½)·λ
#   Interfrange :            i = λ·D / b
#   Diffraction par une fente : θ = λ / a   (trou : θ = 1,22·λ / a)
#
#   I = I_diffraction × I_interférences
#     I_interférences = [sin(Nφ) / (N·sin φ)]²   avec φ = π·b·x / (λ·D)
#     I_diffraction   = [sin α / α]²   avec α = π·a·x / (λ·D)     (fente)
#                     = [2·J₁(β)/β]²   avec β = π·a·r / (λ·D)     (trou)
#
# FONCTIONNALITÉS :
#   - Fentes rectangulaires ou trous circulaires
#   - Curseurs λ, N, b, a, D (réaction instantanée)
#   - Figure sur l'écran en couleur réelle, ou en contraste renforcé
#     (rend visibles les maxima secondaires et les anneaux faibles)
#   - Profil d'intensité aligné sous la figure : enveloppe de diffraction,
#     terme d'interférences, intensité totale, interfrange i
#   - Schéma des sources vues de face, à l'échelle
#   - Zoom sur le centre de l'écran
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.widgets import Slider, RadioButtons
from matplotlib.transforms import Bbox
from matplotlib.lines import Line2D

# ============================================================
# PARAMÈTRES INITIAUX
# ============================================================

LAMBDA_INIT = 550.0    # nm
N_INIT      = 2        # nombre de fentes
B_INIT      = 200.0    # distance entre centres (µm)
A_INIT      = 50.0     # largeur fente / diamètre trou (µm)
D_INIT      = 1.5      # distance écran (m)

NX = 3200              # points du profil selon x (horizontal)
SOUS = 4               # l'image 2D moyenne 4 points du profil par colonne
NXI = NX // SOUS       # colonnes de l'image 2D (≈ pixels à l'écran : rapide)
NZ = 150               # lignes de l'image 2D (hauteur de l'écran)
CHAMPS = {'Écran entier (±30 mm)': 30.0, 'Zoom au centre (±6 mm)': 6.0}

FENTES, TROUS = 'Fentes rectangulaires', 'Trous circulaires'
REALISTE, CONTRASTE = 'Réaliste (comme à l\'œil)', 'Contraste renforcé'

# ============================================================
# COULEUR λ → RGB
# ============================================================

def lam2rgb(lam_nm):
    l = lam_nm
    if   380 <= l < 440: r,g,b = (440-l)/60, 0.0, 1.0
    elif 440 <= l < 490: r,g,b = 0.0, (l-440)/50, 1.0
    elif 490 <= l < 510: r,g,b = 0.0, 1.0, (510-l)/20
    elif 510 <= l < 580: r,g,b = (l-510)/70, 1.0, 0.0
    elif 580 <= l < 645: r,g,b = 1.0, (645-l)/65, 0.0
    elif 645 <= l <= 780: r,g,b = 1.0, 0.0, 0.0
    else:                  r,g,b = 0.5, 0.5, 0.5
    f = (0.3+0.7*(l-380)/40 if 380<=l<420 else
         0.3+0.7*(780-l)/80 if 700<l<=780 else 1.0)
    return (r*f, g*f, b*f)

# ============================================================
# FONCTIONS MATHÉMATIQUES
# ============================================================

def bessel_j1(x):
    """Fonction de Bessel J₁ (approximation polynomiale, précision ~1e-8) :
    évite d'avoir besoin du module scipy."""
    x = np.asarray(x, dtype=float)
    ax = np.abs(x)
    y = x * x
    petit = x * (72362614232.0 + y*(-7895059235.0 + y*(242396853.1 + y*(-2972611.439
             + y*(15704.48260 + y*(-30.16036606)))))) / \
            (144725228442.0 + y*(2300535178.0 + y*(18583304.74 + y*(99447.43394
             + y*(376.9991397 + y)))))
    with np.errstate(divide='ignore', invalid='ignore'):
        z = 8.0 / ax
        y2 = z * z
        xx = ax - 2.356194491
        p1 = 1.0 + y2*(0.183105e-2 + y2*(-0.3516396496e-4 + y2*(0.2457520174e-5
             + y2*(-0.240337019e-6))))
        p2 = 0.04687499995 + y2*(-0.2002690873e-3 + y2*(0.8449199096e-5
             + y2*(-0.88228987e-6 + y2*0.105787412e-6)))
        grand = np.sqrt(0.636619772 / ax) * (np.cos(xx)*p1 - z*np.sin(xx)*p2) * np.sign(x)
    return np.where(ax < 8.0, petit, grand)

def jinc2(beta):
    """[2·J₁(β)/β]² avec la limite 1 en β = 0."""
    beta = np.asarray(beta, dtype=float)
    with np.errstate(divide='ignore', invalid='ignore'):
        j = np.where(np.abs(beta) < 1e-9, 1.0, 2 * bessel_j1(beta) / beta)
    return j * j

# ============================================================
# CALCUL DES INTENSITÉS
# ============================================================

def intensites(lam_nm, N, b_um, a_um, D_m, geo):
    """Profil le long de x (z = 0) et figure 2D sur l'écran (petits angles)."""
    lam, b, a = lam_nm * 1e-9, b_um * 1e-6, a_um * 1e-6
    x_m = etat['x'] * 1e-3
    # --- Interférences : dépend seulement de x (sources alignées selon x)
    if N == 1:
        inter = np.ones_like(x_m)
    else:
        phi = np.pi * b * x_m / (lam * D_m)
        s = np.sin(phi)
        with np.errstate(divide='ignore', invalid='ignore'):
            inter = np.where(np.abs(s) < 1e-9, 1.0, (np.sin(N * phi) / (N * s))**2)
    # --- Diffraction
    k = np.pi * a / (lam * D_m)                   # α (ou β) = k × distance (m)
    moy = lambda v: v.reshape(NXI, SOUS).mean(axis=1)   # moyenne par colonne d'image
    if geo == FENTES:                             # fente très haute : seulement selon x
        diff = np.sinc(a * x_m / (lam * D_m))**2  # np.sinc(u) = sin(πu)/(πu)
        I2 = np.broadcast_to(moy(diff * inter), (2, NXI))    # toutes les lignes identiques
    else:                                         # trou : symétrie de révolution
        diff = jinc2(k * x_m)
        R = etat['R'] * 1e-3
        bt = np.linspace(0, k * R.max(), 6000)    # table de J₁ puis interpolation
        I2 = np.interp(k * R, bt, jinc2(bt)) * moy(inter)
    return inter, diff, inter * diff, I2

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
# IMAGE RAPIDE
# imshow est lent (~20 ms à chaque changement) : ici on fabrique directement
# les pixels à la taille de l'axe, avec une table de 256 couleurs.
# ============================================================

class ImageEcran(mpl.artist.Artist):
    def __init__(self, ax):
        super().__init__()
        self.ax, self.v, self.table, self._cache = ax, None, None, None
        ax.add_artist(self)

    def regler(self, v, cmap):
        """v : tableau 2D de valeurs entre 0 et 1 (ligne 0 = bas de l'écran)."""
        self.v = np.clip(v * 255 + 0.5, 0, 255).astype(np.uint8)
        self.table = (cmap(np.linspace(0, 1, 256)) * 255).astype(np.uint8)
        self._cache = None
        self.stale = True

    def get_window_extent(self, renderer=None):
        return self.ax.bbox

    def draw(self, renderer):
        if self.v is None or not self.get_visible():
            return
        b = self.ax.bbox
        x0, y0 = int(round(b.x0)), int(round(b.y0))
        w, h = int(round(b.x1)) - x0, int(round(b.y1)) - y0
        if self._cache is None or self._cache[0] != (w, h):
            nz, nx = self.v.shape
            ix = ((np.arange(w) + 0.5) * nx / w).astype(int)
            iz = ((np.arange(h) + 0.5) * nz / h).astype(int)
            self._cache = ((w, h), self.table[self.v[np.ix_(iz, ix)]])
        gc = renderer.new_gc()
        renderer.draw_image(gc, x0, y0, self._cache[1])
        gc.restore()
        self.stale = False

# ============================================================
# FIGURE ET AXES
# ============================================================

fig = plt.figure(figsize=(17, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

POS_2D = [0.21, 0.60, 0.46, 0.32]
ax_schema = fig.add_axes([0.01, 0.52, 0.16, 0.40])
ax_2d     = fig.add_axes(POS_2D)
ax_profil = fig.add_axes([0.21, 0.31, 0.46, 0.25])
ax_info   = fig.add_axes([0.70, 0.31, 0.29, 0.61])
ax_geo    = fig.add_axes([0.01, 0.37, 0.16, 0.09])
ax_rendu  = fig.add_axes([0.01, 0.21, 0.16, 0.09])
ax_champ  = fig.add_axes([0.01, 0.05, 0.16, 0.09])
ax_sl = {nom: fig.add_axes([0.32, y, 0.60, 0.025])
         for nom, y in [('lam', 0.215), ('N', 0.17), ('b', 0.125), ('a', 0.08), ('D', 0.035)]}

# Hauteur / largeur de la fenêtre 2D (pour garder des cercles ronds)
RAPPORT = (POS_2D[3] * 9) / (POS_2D[2] * 17)

# ============================================================
# DÉCOR FIXE
# ============================================================

# --- Schéma des sources (vue de face) : axes à la même échelle en x et y
H_SCH = (0.40 * 9) / (0.16 * 17)
ax_schema.set_facecolor('#080818')
ax_schema.set_xlim(-1, 1)
ax_schema.set_ylim(-H_SCH, H_SCH)
ax_schema.set_xticks([]); ax_schema.set_yticks([])
for sp in ax_schema.spines.values(): sp.set_edgecolor('#333')
ax_schema.set_title("Sources vues de face\n(à l'échelle)", fontsize=9, color='white', pad=4)
ax_schema.add_patch(plt.Rectangle((-0.95, -0.85), 1.9, 1.7, color='#2a2a35', zorder=1))

# --- Figure 2D sur l'écran
ax_2d.set_facecolor('black')
ax_2d.set_title("Ce que l'on voit sur l'écran", fontsize=10, color='white', pad=4)
ax_2d.set_ylabel("z (mm)", fontsize=8, color='#aaa')
ax_2d.tick_params(colors='#aaa', labelsize=7, labelbottom=False)
for sp in ax_2d.spines.values(): sp.set_edgecolor('#333')
im = ImageEcran(ax_2d)
anim.ajouter(im)

# --- Profil
ax_profil.set_facecolor('#080818')
ax_profil.set_xlabel("Position x sur l'écran (mm)", fontsize=9, color='#aaa')
ax_profil.set_ylabel("I / I₀", fontsize=9, color='#aaa')
ax_profil.tick_params(colors='#aaa', labelsize=8)
ax_profil.grid(True, alpha=0.15, color='#444')
for sp in ax_profil.spines.values(): sp.set_edgecolor('#333')
ax_profil.set_ylim(-0.05, 1.25)
ax_profil.axhline(0, color='#444', lw=0.8)
ax_profil.legend(handles=[
    Line2D([], [], color='#ddd', lw=2, label='Intensité totale'),
    Line2D([], [], color='#999', lw=1.2, ls='--', label='Enveloppe de diffraction'),
    Line2D([], [], color='white', lw=0.8, ls=':', alpha=0.6, label='Interférences seules')],
    fontsize=7.5, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
    loc='upper left', framealpha=0.85)

# --- Panneau d'informations
ax_info.set_facecolor('#0d0d20')
ax_info.set_xticks([]); ax_info.set_yticks([])
for sp in ax_info.spines.values(): sp.set_edgecolor('#333')

c_sch, c_prof, c_info = Calque(anim, ax_schema), Calque(anim, ax_profil), Calque(anim, ax_info)

# ============================================================
# WIDGETS
# ============================================================

etat = {'geo': FENTES, 'rendu': REALISTE, 'xmax': 30.0}

for ax_s in list(ax_sl.values()):
    ax_s.set_facecolor('#0d0d20')
sl_lam = Slider(ax_sl['lam'], 'λ — longueur d\'onde (nm)', 380, 780, valinit=LAMBDA_INIT,
                valstep=5, color='#888')
sl_N = Slider(ax_sl['N'], 'N — nombre de fentes', 1, 10, valinit=N_INIT, valstep=1,
              valfmt='%d', color='#e67e22')
sl_b = Slider(ax_sl['b'], 'b — écart entre fentes (µm)', 50, 800, valinit=B_INIT, valstep=10,
              color='#3498db')
sl_a = Slider(ax_sl['a'], 'a — largeur d\'une fente (µm)', 10, 300, valinit=A_INIT,
              valstep=5, color='#9b59b6')
sl_D = Slider(ax_sl['D'], 'D — distance à l\'écran (m)', 0.5, 3.0, valinit=D_INIT,
              valstep=0.1, color='#1abc9c')
for sl in [sl_lam, sl_N, sl_b, sl_a, sl_D]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

ax_spectre = fig.add_axes([0.32, 0.243, 0.60, 0.010])
ax_spectre.axis('off')
lam_r = np.linspace(380, 780, 400)
ax_spectre.imshow(np.array([[lam2rgb(l) for l in lam_r]]), aspect='auto',
                  extent=[380, 780, 0, 1])
ax_spectre.set_xlim(380, 780)

def creer_radio(ax, titre_r, options):
    ax.set_facecolor('#0d0d20')
    ax.set_title(titre_r, fontsize=9, color='white', pad=3, loc='left')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    r = sans_blit(RadioButtons, ax, options, active=0, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_fontsize(8.5); lbl.set_color('white')
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio_geo = creer_radio(ax_geo, "Ouvertures", [FENTES, TROUS])
radio_rendu = creer_radio(ax_rendu, "Affichage", [REALISTE, CONTRASTE])
radio_champ = creer_radio(ax_champ, "Partie de l'écran montrée", list(CHAMPS))

# ============================================================
# GRILLE DE CALCUL (dépend de la partie de l'écran montrée)
# ============================================================

def preparer_grille():
    xm = etat['xmax']
    zm = xm * RAPPORT
    x = np.linspace(-xm, xm, NX)
    z = np.linspace(-zm, zm, NZ)
    etat['x'] = x
    xi = x.reshape(NXI, SOUS).mean(axis=1)        # centres des colonnes de l'image
    etat['R'] = np.hypot(xi[None, :], z[:, None])
    ax_2d.set_xlim(-xm, xm); ax_2d.set_ylim(-zm, zm)
    ax_profil.set_xlim(-xm, xm)

# ============================================================
# TRACÉS
# ============================================================

def valeur_ronde(v):
    """Longueur « ronde » (1, 2, 5 × 10ⁿ) proche de v."""
    p = 10 ** np.floor(np.log10(v))
    return min((1, 2, 5, 10), key=lambda m: abs(m * p - v)) * p

def tracer_schema(N, b_um, a_um, geo, coul):
    c = c_sch
    span = (N - 1) * b_um + a_um
    s = min(1.6 / span, 0.6 / a_um)               # unités du dessin par µm
    centres = [(k - (N - 1) / 2) * b_um * s for k in range(N)]
    la = max(a_um * s, 0.012)                     # au moins un trait visible
    for xc in centres:
        if geo == FENTES:
            c.rectangle(xc - la / 2, -0.75, la, 1.5, facecolor=coul, zorder=3)
        else:
            t = np.linspace(0, 2 * np.pi, 48)
            c.polygone(np.column_stack([xc + la / 2 * np.cos(t), la / 2 * np.sin(t)]),
                       facecolor=coul, zorder=3)
    haut = 0.75 if geo == FENTES else max(la / 2, 0.05)
    if N > 1:
        x0, x1 = centres[0], centres[1]
        c.fleche(x0, haut + 0.18, x1, haut + 0.18, style='<->', color='#3498db', lw=1.3,
                 taille=8)
        c.vligne(x0, color='#3498db', lw=0.6, ls=':')     # repères des centres
        c.vligne(x1, color='#3498db', lw=0.6, ls=':')
        c.texte(max((x0 + x1) / 2, -0.9), haut + 0.27, f'b = {b_um:.0f} µm',
                color='#3498db', fontsize=8, ha='center' if (x0 + x1) / 2 > -0.6 else 'left')
    xa = centres[0]
    bas = -0.75 if geo == FENTES else -max(la / 2, 0.05)
    c.fleche(xa - la / 2, bas - 0.12, xa + la / 2, bas - 0.12, style='|-|', color='#9b59b6',
             lw=1.0, taille=3)
    c.texte(max(xa - 0.1, -0.92), bas - 0.30, f'a = {a_um:.0f} µm', color='#9b59b6',
            fontsize=8)
    # Échelle
    L_ech = valeur_ronde(span / 3)
    y_e = -H_SCH + 0.12
    c.ligne([-0.8, -0.8 + L_ech * s], [y_e, y_e], color='white', lw=2.5)
    c.texte(-0.8 + L_ech * s + 0.05, y_e, f'{L_ech:g} µm (échelle)', color='white',
            fontsize=7.5, va='center')
    c.texte(0, H_SCH - 0.12, f'{N} {"fente" if geo == FENTES else "trou"}'
            f'{"s" if N > 1 else ""}', color='white', fontsize=8.5, ha='center',
            fontweight='bold')

def tracer_profil(inter, diff, I, N, i_mm, x1_mm, m_vis, manquant, coul):
    c = c_prof
    x, xm = etat['x'], etat['xmax']
    c.polygone(np.column_stack([np.r_[x, x[::-1]], np.r_[diff, np.zeros(NX)]]),
               facecolor='#555', alpha=0.3, zorder=1)
    c.ligne(x, diff, color='#999', lw=1.2, ls='--', zorder=2)
    if N > 1:
        c.ligne(x, inter, color='white', lw=0.8, ls=':', alpha=0.4, zorder=3)
    c.polygone(np.column_stack([np.r_[x, x[::-1]], np.r_[I, np.zeros(NX)]]),
               facecolor=coul, alpha=0.3, zorder=4)
    c.ligne(x, I, color=coul, lw=1.6, zorder=5)
    # Premiers minima de diffraction (bords de la tache centrale)
    if x1_mm < xm:
        for sg in (1, -1):
            c.vligne(sg * x1_mm, color='#f39c12', lw=1.0, ls='--', alpha=0.8, zorder=6)
        c.texte(x1_mm + xm * 0.01, 0.55, '1er minimum\nde diffraction', color='#f39c12',
                fontsize=7, zorder=7)
    # Interfrange
    if N > 1 and i_mm < xm * 0.9:
        c.fleche(0, 1.07, i_mm, 1.07, style='<->', color='#2ecc71', lw=1.3, taille=8,
                 zorder=7)
        c.texte(i_mm / 2, 1.11, f'i = {i_mm:.2f} mm', color='#2ecc71', fontsize=8,
                fontweight='bold', ha='left' if i_mm < xm * 0.15 else 'center', zorder=7)
    elif N > 1:
        c.texte(xm * 0.97, 1.11, f'i = {i_mm:.1f} mm : plus grand que la zone montrée',
                color='#2ecc71', fontsize=8, ha='right', zorder=7)
    if manquant and manquant * i_mm < xm:
        for sg in (1, -1):
            c.texte(sg * manquant * i_mm, 0.22, f'ordre {sg * manquant:+d}\néteint',
                    color='#e74c3c', fontsize=7, ha='center', zorder=7)

def tracer_info(lam_nm, N, b_um, a_um, D_m, geo, i_mm, x1_mm, m_vis, manquant, coul):
    c = c_info
    T = ax_info.transAxes
    y = [0.965]
    def ligne(gauche, droite='', couleur='#ccc', gras=False, titre_l=False, pas=0.052):
        c.texte(0.04, y[0], gauche, transform=T, color='#f1c40f' if titre_l else couleur,
                fontsize=9 if titre_l else 8.5, va='top',
                fontweight='bold' if (titre_l or gras) else 'normal')
        if droite:
            c.texte(0.96, y[0], droite, transform=T, color=couleur, fontsize=9, va='top',
                    ha='right', fontweight='bold')
        y[0] -= pas
    lam, b, a = lam_nm * 1e-9, b_um * 1e-6, a_um * 1e-6
    k = 1.0 if geo == FENTES else 1.22
    ligne('Résultats', titre_l=True)
    if N > 1:
        ligne('Interfrange  i = λ·D / b', f'{i_mm:.2f} mm', '#2ecc71')
        ligne('Ordre 1 : sin θ = λ / b', f'θ = {np.degrees(np.arcsin(lam / b)):.3f}°', '#ccc')
    else:
        ligne('N = 1 : une seule fente,' if geo == FENTES else 'N = 1 : un seul trou,', '',
              '#e67e22')
        ligne('pas d\'interférences : diffraction seule', '', '#e67e22')
    ligne(('Diffraction  θ = λ / a' if geo == FENTES else 'Diffraction  θ = 1,22·λ / a'),
          f'θ = {np.degrees(np.arcsin(min(k * lam / a, 1))):.3f}°', '#f39c12')
    ligne('Largeur tache centrale  L = 2·D·tan θ', f'{2 * x1_mm:.1f} mm', '#f39c12')
    if N > 1:
        ligne('Franges brillantes dans la tache', f'{2 * m_vis + 1}', '#e74c3c')
        ligne(f'   (ordres −{m_vis} à +{m_vis} ; b / a = {b_um / a_um:.2f})', '', '#aaa')
        if manquant:
            ligne(f'b / a entier → l\'ordre ±{manquant} tombe', '', '#e74c3c')
            ligne('   sur un minimum de diffraction : éteint', '', '#e74c3c')
        if N > 2:
            ligne(f'N = {N} : {N - 2} petits maxima entre deux', '', '#e67e22')
            ligne('   franges brillantes, qui s\'affinent', '', '#e67e22')
    if N > 1 and i_mm < 0.04 * etat['xmax']:
        ligne('⚠ Franges très serrées : ' + ('choisir le zoom' if etat['xmax'] > 10
              else 'augmenter D ou λ, diminuer b'), '', '#e74c3c', gras=True)
    y[0] -= 0.02
    ligne('Formules (petits angles)', titre_l=True)
    for f in ['Différence de marche :  δ = b·x / D',
              'Brillant :  δ = k·λ   →   x = k·λ·D / b',
              'Sombre :  δ = (k + ½)·λ',
              'I = I_diffraction × I_interférences']:
        ligne(f, '', '#999', pas=0.048)

def tout_tracer(val=None):
    lam_nm, N, b_um, a_um, D_m = sl_lam.val, int(sl_N.val), sl_b.val, sl_a.val, sl_D.val
    if a_um >= b_um:          # deux fentes ne peuvent pas se chevaucher : a < b
        sl_a.set_val(min(max(10, b_um - 10), sl_a.valmax))
        return
    geo = etat['geo']
    coul = lam2rgb(lam_nm)
    inter, diff, I, I2 = intensites(lam_nm, N, b_um, a_um, D_m, geo)

    # Grandeurs caractéristiques
    lam, b, a = lam_nm * 1e-9, b_um * 1e-6, a_um * 1e-6
    k = 1.0 if geo == FENTES else 1.22
    i_mm = lam * D_m / b * 1e3
    x1_mm = D_m * np.tan(np.arcsin(min(k * lam / a, 1))) * 1e3
    m_vis = int(np.ceil(k * b_um / a_um - 1e-9)) - 1     # ordres dans la tache centrale
    r = b_um / a_um
    manquant = int(round(r)) if (geo == FENTES and N > 1 and abs(r - round(r)) < 1e-6) else 0

    # Figure 2D
    if etat['rendu'] == REALISTE:          # l'œil est plus sensible aux faibles intensités
        im.regler(np.sqrt(I2) / 0.75,
                  mcolors.LinearSegmentedColormap.from_list('ecran', [(0, 0, 0), coul]))
    else:                                  # échelle logarithmique : tout devient visible
        im.regler(np.log1p(300 * I2) / np.log1p(300),
                  mcolors.LinearSegmentedColormap.from_list(
                      'log', [(0, 0, 0), tuple(0.4 * v for v in coul), coul, (1, 1, 1)]))

    for c in (c_sch, c_prof, c_info):
        c.debut()
    tracer_schema(N, b_um, a_um, geo, coul)
    tracer_profil(inter, diff, I, N, i_mm, x1_mm, m_vis, manquant, coul)
    tracer_info(lam_nm, N, b_um, a_um, D_m, geo, i_mm, x1_mm, m_vis, manquant, coul)
    for c in (c_sch, c_prof, c_info):
        c.fin()

    sl_lam.poly.set_facecolor(coul)
    titre.set_text(f"Interférences d'Young — {N} {'fente' if geo == FENTES else 'trou'}"
                   f"{'s' if N > 1 else ''}   b = {b_um:.0f} µm   a = {a_um:.0f} µm   "
                   f"λ = {lam_nm:.0f} nm   D = {D_m:.1f} m"
                   + (f"   →   i = {i_mm:.2f} mm" if N > 1 else ""))

def on_geo(label):
    etat['geo'] = label
    sl_a.label.set_text('a — largeur d\'une fente (µm)' if label == FENTES
                        else 'a — diamètre d\'un trou (µm)')
    tout_tracer()
    anim.tout_redessiner()

def on_rendu(label):
    etat['rendu'] = label
    tout_tracer()

def on_champ(label):
    etat['xmax'] = CHAMPS[label]
    preparer_grille()
    tout_tracer()
    anim.tout_redessiner()       # les graduations des axes ont changé

radio_geo.on_clicked(on_geo)
radio_rendu.on_clicked(on_rendu)
radio_champ.on_clicked(on_champ)
for sl in [sl_lam, sl_N, sl_b, sl_a, sl_D]:
    sl.on_changed(tout_tracer)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
preparer_grille()
tout_tracer()
anim.lancer(lambda dt: None)      # rien ne bouge seul : seuls les curseurs agissent

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. N = 2, FENTES : c'est l'expérience des fentes d'Young.
#    Mesurez i sur la figure, puis :
#    - doublez D → i double (i proportionnel à D) ;
#    - doublez b → i est divisé par 2 ;
#    - passez du rouge au violet → i diminue (i proportionnel à λ).
#    Vérifiez que i = λ·D / b.
#
# 2. Changez seulement a (largeur des fentes) : l'interfrange ne change pas,
#    mais la tache centrale de diffraction (pointillés orange) rétrécit
#    quand a augmente → moins de franges brillantes dans la tache.
#
# 3. Ordre manquant : b = 200 µm et a = 50 µm → b / a = 4.
#    La frange d'ordre 4 tombe sur le 1er minimum de diffraction :
#    elle est éteinte ; il reste 7 franges brillantes dans la tache centrale.
#
# 4. N = 2 → 5 → 10 : les franges brillantes restent aux mêmes places
#    (même i), mais elles deviennent très fines ; entre deux, il apparaît
#    N − 2 petits maxima (choisir « Contraste renforcé » pour bien les voir).
#    C'est le principe du réseau (CD, DVD).
#
# 5. FENTES → TROUS : les franges deviennent des taches alignées,
#    à l'intérieur de la tache d'Airy (anneau sombre à θ = 1,22·λ / a).
#
# 6. À la main : λ = 550 nm, D = 1,5 m, b = 200 µm
#    i = λ·D / b = 550e-9 × 1,5 / 200e-6 = 4,1e-3 m = 4,1 mm

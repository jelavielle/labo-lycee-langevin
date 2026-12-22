# Créé par lavie, le 27/04/2026 en Python 3.7
# Amélioré le 04/10/2026 : animation fluide (décor construit une seule fois)
# ============================================================
# DOSAGE COLORIMETRIQUE
# Titrage acide/base avec indicateurs colores
#
# Indicateurs disponibles (zone de virage, couleurs acide/base) :
#   Helianthine     : 3.1 - 4.4   rouge / jaune
#   Bleu de bromothymol (BBT) : 6.0 - 7.6   jaune / bleu
#   Phenolphtaleine : 8.2 - 10.0  incolore / rose
#   Rouge de methyle: 4.2 - 6.3   rouge / jaune
#   Alizarine       : 10.0 - 12.0 jaune / rouge
#   Tournesol       : 5.0 - 8.0   rouge / bleu
#
# Systemes : HCl/NaOH, AcOH/NaOH, NH3/HCl
# pH calcule rigoureusement (bilan de charge, bissection)
#
# Niveau : Terminale, CPGE
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel)
#   - Courbe pH = f(V) avec zone de virage de l'indicateur, dérivée
#   - Burette + erlenmeyer : couleur de la solution selon le pH
#   - 6 indicateurs, 3 systèmes ; sliders concentrations / volume / vitesse
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

Ke = 1e-14

# ============================================================
# INDICATEURS COLORES
# ============================================================

INDICATEURS = {
    'Helianthine'       : {'pKa_min': 3.1, 'pKa_max': 4.4,
                            'col_acide': '#e74c3c', 'col_base': '#f1c40f',
                            'col_virage': '#e67e22'},
    'Rouge de methyle'  : {'pKa_min': 4.2, 'pKa_max': 6.3,
                            'col_acide': '#c0392b', 'col_base': '#f39c12',
                            'col_virage': '#e67e22'},
    'BBT'               : {'pKa_min': 6.0, 'pKa_max': 7.6,
                            'col_acide': '#f1c40f', 'col_base': '#2980b9',
                            'col_virage': '#27ae60'},
    'Tournesol'         : {'pKa_min': 5.0, 'pKa_max': 8.0,
                            'col_acide': '#c0392b', 'col_base': '#8e44ad',
                            'col_virage': '#9b59b6'},
    'Phenolphtaleine'   : {'pKa_min': 8.2, 'pKa_max': 10.0,
                            'col_acide': '#f5f5f5', 'col_base': '#e91e8c',
                            'col_virage': '#f06292'},
    'Alizarine'         : {'pKa_min': 10.0, 'pKa_max': 12.0,
                            'col_acide': '#f1c40f', 'col_base': '#c0392b',
                            'col_virage': '#e67e22'},
}

# ============================================================
# SYSTEMES ACIDE/BASE
# ============================================================

SYSTEMES = {
    'HCl / NaOH'  : {'acid': 'fort',   'base': 'fort',
                      'pKa_acid': [],   'pKa_base': [],
                      'acid_label': 'HCl',  'base_label': 'NaOH'},
    'AcOH / NaOH' : {'acid': 'faible', 'base': 'fort',
                      'pKa_acid': [4.75], 'pKa_base': [],
                      'acid_label': 'AcOH', 'base_label': 'NaOH'},
    'NH3 / HCl'   : {'acid': 'fort',   'base': 'faible',
                      'pKa_acid': [],   'pKa_base': [9.25],
                      'acid_label': 'HCl',  'base_label': 'NH3'},
}

INIT_SYS = 'HCl / NaOH'
INIT_IND = 'Phenolphtaleine'
DUREE_DOSAGE = 18.0      # durée (s) d'un dosage complet à vitesse 1

# ============================================================
# CALCUL pH
# ============================================================

def calc_pH(C_acid, C_base, pKa_acid, pKa_base, type_acid, type_base):
    def f(h):
        val = h - Ke / h
        if type_base == 'fort': val += C_base
        if type_acid == 'fort': val -= C_acid
        if type_acid == 'faible' and pKa_acid:
            Ka = [10**(-p) for p in sorted(pKa_acid)]
            n  = len(Ka)
            def ai(i):
                r = 1.0
                for j in range(i): r *= Ka[j]
                return r * h**(n - i)
            D = sum(ai(i) for i in range(n + 1))
            for i in range(1, n + 1):
                val -= i * ai(i) / D * C_acid
        if type_base == 'faible' and pKa_base:
            pKa_b = sorted(pKa_base, reverse=True)
            Ka_b  = [10**(-p) for p in pKa_b]
            if len(Ka_b) == 1:
                fBH = h / (h + Ka_b[0])
                val += fBH * C_base
        return val
    lo, hi = 1e-16, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) < 0: hi = mid
        else: lo = mid
    return -np.log10(max((lo + hi) / 2, 1e-16))


def pH_melange(V_verse_mL, sys, C_titre, V_titre_mL, C_titrante):
    V_tot_L = (V_titre_mL + V_verse_mL) / 1000.0
    n_titre  = C_titre    * V_titre_mL  / 1000.0
    n_titr   = C_titrante * V_verse_mL  / 1000.0
    pKa_acid = sys['pKa_acid']
    pKa_base = sys['pKa_base']
    if sys['base'] == 'fort':
        C_A_tot = n_titre / V_tot_L
        C_NaOH  = n_titr  / V_tot_L
        return calc_pH(C_A_tot, C_NaOH, pKa_acid, [], 'faible' if sys['acid']=='faible' else 'fort', 'fort')
    else:
        C_B_tot = n_titre / V_tot_L
        C_HCl   = n_titr  / V_tot_L
        return calc_pH(C_HCl, C_B_tot, [], pKa_base, 'fort', 'faible')


def courbe_pH(sys, C_titre, V_titre_mL, C_titrante, n_pts=400):
    pKa_all = sys['pKa_acid'] or sys['pKa_base']
    n_prot  = max(len(pKa_all), 1)
    Ve1     = C_titre * V_titre_mL / C_titrante
    V_max   = Ve1 * (n_prot + 0.6)
    V_reg   = np.linspace(0.001, V_max, n_pts)
    V_extra = np.linspace(max(Ve1 - 1.0, 0.001), min(Ve1 + 1.0, V_max), 80)
    V_arr   = np.unique(np.concatenate([V_reg, V_extra]))
    pH_arr  = np.clip([pH_melange(v, sys, C_titre, V_titre_mL, C_titrante)
                       for v in V_arr], 0, 14)
    return V_arr, np.array(pH_arr)


def trouver_Ve(V_arr, pH_arr):
    deriv = np.abs(np.diff(pH_arr)) / np.maximum(np.diff(V_arr), 1e-10)
    idx   = int(np.argmax(deriv))
    return float((V_arr[idx] + V_arr[idx+1]) / 2)


# ============================================================
# COULEUR INDICATEUR selon pH
# ============================================================

def couleur_indicateur(pH, ind):
    pmin = ind['pKa_min']; pmax = ind['pKa_max']
    ca   = ind['col_acide']; cb = ind['col_base']; cv = ind['col_virage']
    if pH <= pmin:
        return ca
    elif pH >= pmax:
        return cb
    else:
        # Interpolation dans la zone de virage
        t = (pH - pmin) / (pmax - pmin)
        # t=0 -> acide, t=0.5 -> virage, t=1 -> base
        def hx(c): return [int(c[1:3],16), int(c[3:5],16), int(c[5:7],16)]
        def rgb2h(r): return '#{:02x}{:02x}{:02x}'.format(*[min(255,max(0,int(v))) for v in r])
        ra, ga, ba = hx(ca)
        rv, gv, bv = hx(cv)
        rb, gb, bb = hx(cb)
        if t < 0.5:
            t2 = t * 2
            r = ra*(1-t2)+rv*t2; g = ga*(1-t2)+gv*t2; b = ba*(1-t2)+bv*t2
        else:
            t2 = (t-0.5)*2
            r = rv*(1-t2)+rb*t2; g = gv*(1-t2)+gb*t2; b = bv*(1-t2)+bb*t2
        return rgb2h([r, g, b])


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

fig = plt.figure(figsize=(17, 9))
fig.patch.set_facecolor('#0a0a18')
titre_fig = fig.suptitle("", fontsize=11, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.04, right=0.99,
                       top=0.92, bottom=0.28,
                       wspace=0.32, hspace=0.42)

ax_ph     = fig.add_subplot(gs[0, 0:2])
ax_deriv  = fig.add_subplot(gs[1, 0])
ax_legende= fig.add_subplot(gs[1, 1])
ax_schema = fig.add_subplot(gs[0:2, 2])

for ax in [ax_ph, ax_deriv, ax_legende, ax_schema]:
    ax.set_facecolor('#080818')

# Sliders
ax_sCt = fig.add_axes([0.28, 0.21, 0.14, 0.022])
ax_sVt = fig.add_axes([0.28, 0.16, 0.14, 0.022])
ax_sCb = fig.add_axes([0.28, 0.11, 0.14, 0.022])
ax_sv  = fig.add_axes([0.28, 0.06, 0.14, 0.022])
for a in [ax_sCt, ax_sVt, ax_sCb, ax_sv]:
    a.set_facecolor('#0d0d20')

sl_Ct = Slider(ax_sCt, 'C titre (mol/L)',   0.01, 1.0, valinit=0.1,  valstep=0.01, color='#3498db')
sl_Vt = Slider(ax_sVt, 'V titre (mL)',      5,   50,   valinit=20,   valstep=1,    color='#2ecc71')
sl_Cb = Slider(ax_sCb, 'C titrant (mol/L)', 0.01, 1.0, valinit=0.1,  valstep=0.01, color='#e74c3c')
sl_v  = Slider(ax_sv,  'Vitesse anim.',     0.2,  5.0, valinit=1.0,  valstep=0.1,  color='white')
for sl in [sl_Ct, sl_Vt, sl_Cb, sl_v]:
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

# Radio systeme
ax_rsys = fig.add_axes([0.47, 0.14, 0.15, 0.14])
ax_rsys.set_facecolor('#0d0d20')
ax_rsys.set_title("Systeme", fontsize=8, color='white')
radio_sys = sans_blit(RadioButtons, ax_rsys, list(SYSTEMES.keys()), active=0,
                      activecolor='#f1c40f')
for lbl in radio_sys.labels:
    lbl.set_fontsize(8); lbl.set_color('white')

# Radio indicateur
ax_rind = fig.add_axes([0.47, 0.01, 0.22, 0.12])
ax_rind.set_facecolor('#0d0d20')
ax_rind.set_title("Indicateur colore", fontsize=8, color='white')
radio_ind = sans_blit(RadioButtons, ax_rind, list(INDICATEURS.keys()),
                      active=list(INDICATEURS.keys()).index(INIT_IND),
                      activecolor='#f1c40f')
for lbl in radio_ind.labels:
    lbl.set_fontsize(7.5); lbl.set_color('white')

# Boutons
ax_btn = fig.add_axes([0.73, 0.15, 0.08, 0.06])
ax_rst = fig.add_axes([0.73, 0.07, 0.08, 0.06])
btn     = sans_blit(Button, ax_btn, 'Pause', color='#1a1a2e', hovercolor='#2a2a4e')
btn_rst = sans_blit(Button, ax_rst, 'Reset', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white'); btn_rst.label.set_color('white')

etat = {
    'sys_nom': INIT_SYS, 'ind_nom': INIT_IND,
    'V_verse': 0.0, 'pause': False, 'cache': None,
    'el': {}, 'mobiles': [],
}


def recalc():
    sys = SYSTEMES[etat['sys_nom']]
    Ct = sl_Ct.val; Vt = sl_Vt.val; Cb = sl_Cb.val
    V_arr, pH_arr = courbe_pH(sys, Ct, Vt, Cb)
    Ve = trouver_Ve(V_arr, pH_arr)
    dV    = np.diff(V_arr)
    deriv = np.abs(np.diff(pH_arr)) / np.maximum(dV, 1e-10)
    etat['cache'] = {'sys': sys, 'Ct': Ct, 'Vt': Vt, 'Cb': Cb,
                     'V_arr': V_arr, 'pH_arr': pH_arr, 'Ve': Ve,
                     'V_mid': (V_arr[:-1] + V_arr[1:]) / 2, 'deriv': deriv}


# ============================================================
# CONSTRUCTION DU DECOR (une fois par réglage)
# ============================================================

def style(ax, titre, xlabel, ylabel, taille=8):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=taille - 1)
    ax.grid(True, alpha=0.15, color='#333')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlabel(xlabel, fontsize=taille, color='#aaa')
    ax.set_ylabel(ylabel, fontsize=taille, color='#aaa')
    ax.set_title(titre, fontsize=taille, color='white', pad=4)


def construire_pH(cache, ind, el):
    ax_ph.cla()
    style(ax_ph, "Courbe pH = f(V)  avec zone de virage de l indicateur",
          "Volume titrant verse (mL)", "pH", 9)
    V_arr = cache['V_arr']; pH_arr = cache['pH_arr']
    Ve    = cache['Ve'];    V_max  = V_arr[-1]
    ax_ph.set_xlim(0, V_max * 1.05)
    ax_ph.set_ylim(-0.5, 14.5)
    ax_ph.axhspan(ind['pKa_min'], ind['pKa_max'], alpha=0.18, color=ind['col_virage'],
                  label="Zone de virage : " + f"{ind['pKa_min']}" + " - " + f"{ind['pKa_max']}")
    ax_ph.axhline(y=ind['pKa_min'], color=ind['col_acide'], lw=1.5, linestyle='--', alpha=0.75)
    ax_ph.axhline(y=ind['pKa_max'], color=ind['col_base'], lw=1.5, linestyle='--', alpha=0.75)
    ax_ph.text(V_max*1.02, ind['pKa_min'], f"{ind['pKa_min']}", color=ind['col_acide'],
               fontsize=8, va='center', fontweight='bold')
    ax_ph.text(V_max*1.02, ind['pKa_max'], f"{ind['pKa_max']}", color=ind['col_base'],
               fontsize=8, va='center', fontweight='bold')
    ax_ph.axhline(y=7, color='#444', lw=1.0, linestyle=':', alpha=0.7)
    ax_ph.plot(V_arr, pH_arr, color='#74b9ff', lw=1.5, alpha=0.25)
    el['ph_prog'], = ax_ph.plot([], [], color='#74b9ff', lw=2.8)

    pH_Ve = float(np.interp(Ve, V_arr, pH_arr))
    ax_ph.plot([Ve, Ve], [0, pH_Ve], color='#f1c40f', lw=1.8, linestyle=':', alpha=0.90)
    ax_ph.plot(Ve, pH_Ve, '*', color='#f1c40f', markersize=14, zorder=6)
    ax_ph.text(Ve + V_max*0.01, 0.4, "Ve=" + f"{Ve:.1f}" + " mL  pH=" + f"{pH_Ve:.1f}",
               color='#f1c40f', fontsize=8.5, fontweight='bold')

    # Volumes de début et de fin de virage
    for pH_bord, col in [(ind['pKa_min'], ind['col_acide']), (ind['pKa_max'], ind['col_base'])]:
        ecart = pH_arr - pH_bord
        sc = np.where(np.diff(np.sign(ecart)))[0]
        if len(sc) > 0:
            idx_Ve = int(np.argmin(np.abs(V_arr - Ve)))
            best   = sc[np.argmin(np.abs(sc - idx_Ve))]
            x0 = V_arr[best]; e0 = ecart[best]
            x1 = V_arr[best+1]; e1 = ecart[best+1]
            if abs(e1-e0) > 1e-10:
                Vb = float(x0 - e0*(x1-x0)/(e1-e0))
                ax_ph.plot([Vb, Vb], [0, pH_bord], color=col, lw=1.3, linestyle=':', alpha=0.75)
                ax_ph.text(Vb, -0.35, f"{Vb:.1f}", color=col, fontsize=7.5, ha='center',
                           va='top', fontweight='bold')

    el['ph_pt'], = ax_ph.plot([], [], 'o', color='white', markersize=10, zorder=7)
    el['ph_txt'] = ax_ph.text(0, 0, "", color='white', fontsize=9, fontweight='bold',
                              bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a18',
                                        edgecolor='white', alpha=0.9))
    ax_ph.legend(fontsize=8, facecolor='#0d0d20', labelcolor='white',
                 edgecolor='#333', loc='upper left')

    pKa_moy = (ind['pKa_min'] + ind['pKa_max']) / 2
    if abs(pKa_moy - pH_Ve) < 1.5:
        msg, col_msg = "Indicateur ADAPTE", '#2ecc71'
    else:
        msg, col_msg = "Indicateur peu adapte (saut de pH ne traverse pas la zone)", '#e74c3c'
    ax_ph.text(V_max*0.98, 13.8, msg, color=col_msg, fontsize=8.5, ha='right', va='top',
               fontweight='bold', bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a0a18',
                                            edgecolor=col_msg, alpha=0.9))


def construire_derivee(cache, el):
    ax_deriv.cla()
    style(ax_deriv, "Derivee — pic = Veq", "V (mL)", "|dpH/dV|")
    V_mid, deriv, Ve = cache['V_mid'], cache['deriv'], cache['Ve']
    ax_deriv.set_xlim(0, cache['V_arr'][-1]*1.05)
    ax_deriv.set_ylim(0, deriv.max()*1.15 if deriv.max() > 0 else 1)
    ax_deriv.plot(V_mid, deriv, color='#e74c3c', lw=1.8, alpha=0.28)
    el['d_prog'], = ax_deriv.plot([], [], color='#e74c3c', lw=2.5)
    d_max = float(deriv.max())
    ax_deriv.plot([Ve, Ve], [0, d_max], color='#f1c40f', lw=1.8, linestyle=':', alpha=0.90)
    ax_deriv.text(Ve, -d_max*0.10, "Ve=" + f"{Ve:.1f}" + " mL", color='#f1c40f',
                  fontsize=8, fontweight='bold', ha='center', va='top')


def construire_legende(ind_nom, el):
    ax_legende.cla()
    ax_legende.axis('off')
    ax_legende.set_xlim(0, 10); ax_legende.set_ylim(0, 10)
    ax_legende.set_title("Indicateurs colores — zones de virage",
                         fontsize=8, color='#f1c40f', pad=4)
    y = 9.5; pas = 1.42
    el['ys_legende'] = []
    for nom, ind in INDICATEURS.items():
        xa = ind['pKa_min'] / 14 * 9.5
        xb = ind['pKa_max'] / 14 * 9.5
        ax_legende.add_patch(patches.Rectangle((0, y-0.35), xa, 0.55,
                             facecolor=ind['col_acide'], alpha=0.80, zorder=3))
        ax_legende.add_patch(patches.Rectangle((xa, y-0.35), xb-xa, 0.55,
                             facecolor=ind['col_virage'], alpha=0.90, zorder=3))
        ax_legende.add_patch(patches.Rectangle((xb, y-0.35), 9.5-xb, 0.55,
                             facecolor=ind['col_base'], alpha=0.80, zorder=3))
        est_actif = (nom == ind_nom)
        if est_actif:
            ax_legende.add_patch(patches.FancyBboxPatch(
                (-0.1, y-0.5), 9.8, 0.85, boxstyle='round,pad=0.05',
                facecolor='none', edgecolor='#f1c40f', lw=2.0, zorder=5))
        ax_legende.text(-0.05, y+0.15, nom, color='white' if est_actif else '#aaa',
                        fontsize=7.5, fontweight='bold' if est_actif else 'normal',
                        ha='left', va='center')
        ax_legende.text(9.6, y+0.10, f"{ind['pKa_min']}-{ind['pKa_max']}",
                        color='#aaa', fontsize=6.5, ha='left', va='center')
        el['ys_legende'].append(y + 0.15)
        y -= pas
    # Marqueurs du pH courant (un par indicateur)
    el['marques'], = ax_legende.plot([], [], '|', color='white', markersize=10,
                                     markeredgewidth=2, zorder=6, linestyle='none')
    ax_legende.plot([0, 9.5], [0.15, 0.15], color='#555', lw=1.0)
    for ph in [0, 2, 4, 6, 7, 8, 10, 12, 14]:
        xp = ph/14*9.5
        ax_legende.plot(xp, 0.15, '|', color='#555', markersize=5)
        ax_legende.text(xp, -0.1, str(ph), color='#777', fontsize=6, ha='center', va='top')
    ax_legende.text(4.75, -0.55, "pH", color='#aaa', fontsize=7, ha='center')
    el['leg_txt'] = ax_legende.text(4.75, -0.9, "", color='white', fontsize=8.5,
                                    fontweight='bold', ha='center',
                                    bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a18',
                                              edgecolor='white', alpha=0.85))


def construire_schema(cache, ind_nom, el):
    ax_schema.cla()
    ax_schema.set_facecolor('#060612')
    ax_schema.axis('off')
    ax_schema.set_xlim(0, 10)
    ax_schema.set_ylim(0, 14)
    sys   = cache['sys']
    V_max = cache['V_arr'][-1]
    ind   = INDICATEURS[ind_nom]
    if sys['base'] == 'fort':
        titrante_l = sys['base_label']; titre_l = sys['acid_label']
    else:
        titrante_l = sys['acid_label']; titre_l = sys['base_label']

    # --- Burette
    ax_schema.add_patch(patches.Rectangle((3.7, 6.8), 1.3, 6.2, facecolor='#1a2a3a',
                                          edgecolor='#7fb3d3', lw=1.5, alpha=0.85))
    el['burette'] = patches.Rectangle((3.8, 6.9), 1.1, 6.0, facecolor='#aed6f1', alpha=0.55)
    ax_schema.add_patch(el['burette'])
    for i in range(11):
        yg = 6.9 + i*0.60
        ax_schema.plot([3.7, 3.9], [yg, yg], color='#555', lw=0.8)
        ax_schema.text(3.6, yg, f"{V_max*i/10:.0f}", ha='right', va='center',
                       color='#777', fontsize=6)
    ax_schema.add_patch(patches.Polygon([[3.7,6.8],[5.0,6.8],[4.7,6.1],[4.0,6.1]],
                        closed=True, facecolor='#1a2a3a', edgecolor='#7fb3d3', lw=1.2))
    ax_schema.add_patch(patches.Circle((4.35, 6.15), 0.18, facecolor='#f39c12', alpha=0.9))
    el['goutte'] = patches.Ellipse((4.35, 5.9), 0.13, 0.22, facecolor='#aed6f1', alpha=0.85)
    ax_schema.add_patch(el['goutte'])
    ax_schema.text(4.35, 13.2, titrante_l, ha='center', va='top', color='#74b9ff',
                   fontsize=9, fontweight='bold')
    el['vol_txt'] = ax_schema.text(4.35, 12.7, "", ha='center', va='top', color='#aaa',
                                   fontsize=7.5)

    # --- Erlenmeyer
    ax_schema.add_patch(patches.Polygon([
        [1.8,5.5],[2.3,5.5],[1.3,2.0],[1.0,1.3],
        [7.0,1.3],[6.7,2.0],[5.7,5.5],[6.2,5.5],[6.2,5.9],[1.8,5.9],
    ], closed=True, facecolor='#0d2840', edgecolor='#5d9ec7', lw=1.8, alpha=0.65))
    el['sol1'] = patches.Polygon([[1.3,2.0],[6.7,2.0],[6.2,3.2],[1.8,3.2]],
                                 closed=True, facecolor='white', alpha=0.70, zorder=3)
    el['sol2'] = patches.Rectangle([1.0,1.3], 6.0, 0.7, facecolor='white', alpha=0.70, zorder=3)
    ax_schema.add_patch(el['sol1']); ax_schema.add_patch(el['sol2'])
    el['agitateur'] = patches.Ellipse((4.0,1.55), 1.6, 0.32, angle=0,
                                      facecolor='#bdc3c7', alpha=0.8, zorder=4)
    ax_schema.add_patch(el['agitateur'])
    el['sch_pH'] = ax_schema.text(4.0, 0.65, "", ha='center', va='center', color='white',
                                  fontsize=11, fontweight='bold',
                                  bbox=dict(boxstyle='round,pad=0.3', facecolor='#0a0a18',
                                            edgecolor='white', lw=2.5, alpha=0.95))
    el['sch_titre'] = ax_schema.text(4.0, 3.7, titre_l, ha='center', va='center',
                                     color='white', fontsize=9, fontweight='bold')
    el['ind_boite'] = patches.FancyBboxPatch((1.0, 4.2), 6.0, 0.80, boxstyle='round,pad=0.1',
                                             facecolor='white', edgecolor='white', lw=1.5,
                                             alpha=0.90)
    ax_schema.add_patch(el['ind_boite'])
    el['ind_txt'] = ax_schema.text(4.0, 4.60, "", ha='center', va='center', color='white',
                                   fontsize=8.5, fontweight='bold')
    # Zone de virage sur le côté
    ax_schema.text(6.5, 3.0, "Virage :", ha='left', va='center', color='#aaa', fontsize=7.5)
    ax_schema.add_patch(patches.Rectangle((6.5, 2.4), 2.8, 0.45, facecolor=ind['col_acide'], alpha=0.85))
    ax_schema.add_patch(patches.Rectangle((6.5, 2.9), 2.8, 0.45, facecolor=ind['col_virage'], alpha=0.85))
    ax_schema.add_patch(patches.Rectangle((6.5, 3.35), 2.8, 0.45, facecolor=ind['col_base'], alpha=0.85))
    ax_schema.text(9.4, 2.60, f"pH<{ind['pKa_min']}", ha='left', va='center',
                   color=ind['col_acide'], fontsize=6.5, fontweight='bold')
    ax_schema.text(9.4, 3.10, "virage", ha='left', va='center',
                   color=ind['col_virage'], fontsize=6.5, fontweight='bold')
    ax_schema.text(9.4, 3.57, f"pH>{ind['pKa_max']}", ha='left', va='center',
                   color=ind['col_base'], fontsize=6.5, fontweight='bold')


def construire():
    """(Re)dessine tout le décor et crée les éléments animés."""
    if etat['cache'] is None:
        recalc()
    cache, ind_nom = etat['cache'], etat['ind_nom']
    el = {}
    construire_pH(cache, INDICATEURS[ind_nom], el)
    construire_derivee(cache, el)
    construire_legende(ind_nom, el)
    construire_schema(cache, ind_nom, el)
    mobiles = [el[k] for k in ('ph_prog', 'ph_pt', 'ph_txt', 'd_prog', 'marques', 'leg_txt',
                               'burette', 'goutte', 'vol_txt', 'sol1', 'sol2', 'agitateur',
                               'sch_pH', 'sch_titre', 'ind_boite', 'ind_txt')]
    anim.remplacer(etat['mobiles'], mobiles)
    etat['el'], etat['mobiles'] = el, mobiles
    etat['dessine'] = None


# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    cache   = etat['cache']
    ind_nom = etat['ind_nom']
    ind     = INDICATEURS[ind_nom]
    el      = etat['el']
    V_arr, pH_arr = cache['V_arr'], cache['pH_arr']
    V_max   = V_arr[-1]
    if not etat['pause']:
        etat['V_verse'] = min(etat['V_verse'] + dt * V_max * sl_v.val / DUREE_DOSAGE, V_max)
    V_cur   = etat['V_verse']
    if etat.get('dessine') == V_cur:
        return                       # rien n'a bougé
    etat['dessine'] = V_cur
    pH_cur  = float(np.interp(V_cur, V_arr, pH_arr))
    col_sol = couleur_indicateur(pH_cur, ind)

    # Courbes
    i = np.searchsorted(V_arr, V_cur, side='right')
    el['ph_prog'].set_data(V_arr[:i], pH_arr[:i])
    j = np.searchsorted(cache['V_mid'], V_cur, side='right')
    el['d_prog'].set_data(cache['V_mid'][:j], cache['deriv'][:j])
    el['ph_pt'].set_data([V_cur], [pH_cur])
    el['ph_txt'].set_position((min(V_cur + V_max*0.01, V_max*0.82), min(pH_cur + 0.5, 13.5)))
    el['ph_txt'].set_text("pH=" + f"{pH_cur:.2f}")

    # Légende des indicateurs
    x_pH = min(pH_cur / 14 * 9.5, 9.5)
    el['marques'].set_data([x_pH] * len(el['ys_legende']), el['ys_legende'])
    el['leg_txt'].set_text("pH courant = " + f"{pH_cur:.2f}")

    # Schéma
    frac = max(1.0 - V_cur / max(V_max, 0.01), 0.0)
    el['burette'].set_height(6.0 * frac)
    goutte_visible = V_cur > 0.01 and frac > 0.01
    el['goutte'].set_visible(goutte_visible)
    if goutte_visible:
        el['goutte'].set_center((4.35, 5.9 - ((V_cur*3.5) % 1.0)*1.8))
    el['vol_txt'].set_text(f"{V_cur:.1f} / {V_max:.0f} mL")
    for p in (el['sol1'], el['sol2']):
        p.set_facecolor(col_sol)
    el['agitateur'].set_angle(V_cur*18 % 360)
    el['sch_pH'].set_text("pH = " + f"{pH_cur:.2f}")
    el['sch_pH'].get_bbox_patch().set_edgecolor(col_sol)
    el['sch_titre'].set_color(col_sol)
    el['ind_boite'].set_facecolor(col_sol)
    el['ind_txt'].set_text(ind_nom + "  (pH=" + f"{pH_cur:.1f}" + ")")

    sys = cache['sys']
    titre_fig.set_text(
        "Dosage colorimetrique  |  " +
        sys['acid_label'] + " / " + sys['base_label'] +
        "  |  " + ind_nom +
        "  |  V=" + f"{V_cur:.1f}" + " mL" +
        "  |  pH=" + f"{pH_cur:.2f}" +
        "  |  Ve=" + f"{cache['Ve']:.1f}" + " mL"
    )


def on_sys(label):
    etat['sys_nom'] = label; etat['V_verse'] = 0.0; etat['cache'] = None; construire()

def on_ind(label):
    etat['ind_nom'] = label; construire()

def on_btn(event):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

def on_reset(event):
    etat['V_verse'] = 0.0

def on_slider(val):
    etat['V_verse'] = 0.0; etat['cache'] = None; construire()

radio_sys.on_clicked(on_sys)
radio_ind.on_clicked(on_ind)
btn.on_clicked(on_btn)
btn_rst.on_clicked(on_reset)
for sl in [sl_Ct, sl_Vt, sl_Cb]: sl.on_changed(on_slider)

construire()
anim.ajouter(titre_fig)
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. HCl / NaOH avec la phénolphtaléine puis le BBT : les deux indicateurs
#    sont-ils adaptés ? Pourquoi (pH à l'équivalence = 7, saut très grand) ?
# 2. AcOH / NaOH : le pH à l'équivalence est > 7. Quel indicateur choisir ?
#    L'hélianthine est-elle adaptée ? Observez où elle vire.
# 3. NH3 / HCl : le pH à l'équivalence est < 7. Même question.
# 4. Diminuez les concentrations (C titre = C titrant = 0,01 mol/L) :
#    le saut de pH rétrécit-il ? Un indicateur peut-il devenir inadapté ?
# 5. Vérification à la main : C titre = 0,10 mol/L, V titre = 20 mL,
#    C titrant = 0,10 mol/L.  Ve = C titre × V titre / C titrant = 20 mL.

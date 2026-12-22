# ============================================================
# SIMULATION INTERACTIVE : Lentille mince convergente
# Formation d'image — Objet réel, image réelle ou virtuelle
# Niveau : 2nde, Première, Terminale, STL
# Environnement : EduPython / Python 3 + matplotlib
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
#   - Slider OA (position objet) et f' (focale)
#   - Slider hauteur objet AB
#   - Tracé des 3 rayons remarquables
#   - Affichage de tous les éléments : F, F', A, B, A', B'
#   - Panneau numérique complet
#   - Mise en évidence image réelle (trait plein) / virtuelle (pointillés)
#   - Cas particuliers signalés : objet au foyer, entre F et O, etc.
#   - Construction de Descartes (graphique 1/OA' = f(1/OA))
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.widgets import Slider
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

    # Position A, B, A', B' sur le schéma
    xA  = OA                          # position de A sur l'axe
    yB  = AB                          # hauteur de B
    xA_p = OA_prime if OA_prime is not None else None
    yB_p  = AB_prime if AB_prime is not None else None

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
        'xA'         : xA,
        'yB'         : yB,
        'xA_prime'   : xA_p,
        'yB_prime'   : yB_p,
        'nature_type': nature_type,
        'nature_sens': nature_sens,
        'nature_pos' : nature_pos,
        'cas'        : cas,
    }

# ============================================================
# FIGURE
# ============================================================

fig = plt.figure(figsize=(17, 10))
fig.patch.set_facecolor('#0e0e1a')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')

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

# ============================================================
# TRACÉ DU SCHÉMA OPTIQUE
# ============================================================

def tracer_schema(d):
    ax_opt.cla()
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

    f  = d['f_prime']
    OA = d['OA']
    AB = d['AB']

    # --- Axe optique ---
    ax_opt.axhline(y=0, color='#555', lw=1.2, zorder=1)
    ax_opt.axvline(x=0, color='#666', lw=0.8, linestyle='--', alpha=0.5, zorder=1)

    # --- Lentille convergente (double flèche verticale) ---
    hauteur_lentille = Y_RANGE * 0.85
    ax_opt.annotate("", xy=(0, hauteur_lentille), xytext=(0, -hauteur_lentille),
                    arrowprops=dict(arrowstyle='<->', color='#f1c40f', lw=2.5,
                                    mutation_scale=20))
    ax_opt.text(0.15, hauteur_lentille * 0.85, '(L)', color='#f1c40f',
                fontsize=10, fontweight='bold')

    # --- Foyers F et F' ---
    ax_opt.plot(-f, 0, 'x', color='#e74c3c', markersize=12, markeredgewidth=2.5, zorder=6)
    ax_opt.plot( f, 0, 'x', color='#e74c3c', markersize=12, markeredgewidth=2.5, zorder=6)
    ax_opt.text(-f, -0.55, 'F', ha='center', color='#e74c3c', fontsize=11, fontweight='bold')
    ax_opt.text( f, -0.55, "F'", ha='center', color='#e74c3c', fontsize=11, fontweight='bold')
    ax_opt.text( f,  0.35, f'{f:.1f} cm', ha='center', color='#e74c3c', fontsize=8)
    ax_opt.text(-f,  0.35, f'{-f:.1f} cm', ha='center', color='#e74c3c', fontsize=8)

    # --- Centre O ---
    ax_opt.plot(0, 0, 'o', color='#f1c40f', markersize=6, zorder=6)
    ax_opt.text(0.15, -0.55, 'O', color='#f1c40f', fontsize=11, fontweight='bold')

    # --- Objet AB ---
    xA = d['xA']
    yB = d['yB']
    # Flèche objet (bleue, vers le haut)
    ax_opt.annotate("", xy=(xA, yB), xytext=(xA, 0),
                    arrowprops=dict(arrowstyle='->', color='#3498db', lw=2.5,
                                    mutation_scale=18))
    ax_opt.plot(xA, 0, 'o', color='#3498db', markersize=7, zorder=6)
    ax_opt.text(xA - 0.3, yB/2, 'B', ha='right', color='#3498db',
                fontsize=11, fontweight='bold')
    ax_opt.text(xA - 0.3, -0.45, 'A', ha='right', color='#3498db',
                fontsize=11, fontweight='bold')
    ax_opt.text(xA, -0.9, f'OA={OA:.1f}', ha='center', color='#3498db', fontsize=8)

    # --- Rayons remarquables et image ---
    OA_p = d['OA_prime']
    yB_p = d['yB_prime']

    if OA_p is None:
        # Objet au foyer : rayons parallèles à droite
        _tracer_rayons_infini(ax_opt, xA, yB, f)
        ax_opt.text(X_RANGE * 0.5, Y_RANGE * 0.7,
                    "Image à l'infini\n(objet au foyer F)",
                    ha='center', color='#f39c12', fontsize=10,
                    fontweight='bold',
                    bbox=dict(boxstyle='round', facecolor='#1a1000', alpha=0.8))
        return

    xA_p = d['xA_prime']
    image_reelle = OA_p > 0

    # Tracé des 3 rayons remarquables
    _tracer_3_rayons(ax_opt, xA, yB, xA_p, yB_p, f, image_reelle)

    # --- Image A'B' ---
    style_image = '->'   # --> n'existe pas dans matplotlib 3.2 (EduPython)
    couleur_image = '#2ecc71' if image_reelle else '#f39c12'

    # Flèche image — dessinée avec plot (ligne) + annotation séparée
    # pour compatibilité matplotlib 3.2 (EduPython)
    lw_img = 2.5
    ls_img = '--' if not image_reelle else '-'
    # Corps de la flèche (ligne)
    ax_opt.plot([xA_p, xA_p], [0, yB_p * 0.88],
                color=couleur_image, lw=lw_img, linestyle=ls_img, zorder=5)
    # Pointe de la flèche (annotate simple -> toujours supporté)
    ax_opt.annotate("", xy=(xA_p, yB_p), xytext=(xA_p, yB_p * 0.88),
                    arrowprops=dict(arrowstyle='->', color=couleur_image,
                                    lw=lw_img, mutation_scale=18))
    ax_opt.plot(xA_p, 0, 'o', color=couleur_image, markersize=7, zorder=6)

    # Labels A', B'
    offset = 0.3 if yB_p >= 0 else -0.3
    ax_opt.text(xA_p + 0.3, yB_p, "B'", ha='left', color=couleur_image,
                fontsize=11, fontweight='bold')
    ax_opt.text(xA_p + 0.3, -0.45, "A'", ha='left', color=couleur_image,
                fontsize=11, fontweight='bold')
    ax_opt.text(xA_p, -0.9, f"OA'={OA_p:.1f}", ha='center',
                color=couleur_image, fontsize=8)

    # Étiquette nature image
    label_nat = ("Image RÉELLE\n(renversée)" if image_reelle and d['gamma'] < 0
                 else "Image RÉELLE\n(droite)" if image_reelle
                 else "Image VIRTUELLE\n(droite)" if d['gamma'] > 0
                 else "Image VIRTUELLE\n(renversée)")
    couleur_nat = '#2ecc71' if image_reelle else '#f39c12'
    pos_x = max(xA_p + 1.0, 2.0) if xA_p > 0 else min(xA_p - 1.0, -2.0)
    pos_y = Y_RANGE * 0.75
    ax_opt.text(pos_x, pos_y, label_nat, ha='center', color=couleur_nat,
                fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.4',
                          facecolor='#0a1a0a' if image_reelle else '#1a0f00',
                          edgecolor=couleur_nat, alpha=0.9))

    # Plan de l'image (ligne verticale pointillée)
    ax_opt.axvline(x=xA_p, color=couleur_image, lw=0.8,
                   linestyle=':', alpha=0.4)

    # Grandissement γ
    ax_opt.text(-X_RANGE + 0.3, Y_RANGE * 0.88,
                f"γ = {d['gamma']:.2f}",
                color='white', fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a1a2e',
                          edgecolor='#555', alpha=0.9))

def _tracer_3_rayons(ax, xA, yB, xA_p, yB_p, f, image_reelle):
    """
    Trace les 3 rayons remarquables.
    Rayon 1 : parallèle à l'axe → passe par F'
    Rayon 2 : passe par O → non dévié
    Rayon 3 : passe par F → ressort parallèle
    """
    alpha_plein = 0.85
    lw = 1.6

    # --- Rayon 1 : B → lentille (y=yB, x=0) → F' → A' ---
    # Avant lentille : horizontal à hauteur yB
    ax.annotate("", xy=(0, yB), xytext=(xA, yB),
                arrowprops=dict(arrowstyle='->', color='#ff6b6b',
                                lw=lw, alpha=alpha_plein, mutation_scale=12))
    # Après lentille : de (0, yB) vers A'B' puis extension
    if image_reelle:
        ax.annotate("", xy=(xA_p, yB_p), xytext=(0, yB),
                    arrowprops=dict(arrowstyle='->', color='#ff6b6b',
                                    lw=lw, alpha=alpha_plein, mutation_scale=12))
        # Prolongement au-delà
        dx = 2.0; dy = (yB_p - yB) / max(abs(xA_p), 0.01) * dx
        ax.plot([xA_p, xA_p + dx], [yB_p, yB_p + dy],
                color='#ff6b6b', lw=0.8, alpha=0.3)
    else:
        # Image virtuelle : rayon émergent diverge mais semble venir de A'B'
        ax.plot([0, X_RANGE], [yB, yB + (yB_p - yB) * X_RANGE / abs(xA_p)],
                color='#ff6b6b', lw=lw, alpha=alpha_plein)
        # Prolongement pointillé vers image virtuelle
        ax.plot([xA_p, 0], [yB_p, yB], color='#ff6b6b',
                lw=0.9, linestyle='--', alpha=0.4)

    # --- Rayon 2 : B → O → A' (non dévié) ---
    ax.annotate("", xy=(0, 0), xytext=(xA, yB),
                arrowprops=dict(arrowstyle='->', color='#74b9ff',
                                lw=lw, alpha=alpha_plein, mutation_scale=12))
    if image_reelle:
        ax.annotate("", xy=(xA_p, yB_p), xytext=(0, 0),
                    arrowprops=dict(arrowstyle='->', color='#74b9ff',
                                    lw=lw, alpha=alpha_plein, mutation_scale=12))
        dx = 2.0
        pente = yB_p / max(abs(xA_p), 0.01)
        ax.plot([xA_p, xA_p + dx], [yB_p, yB_p + pente*dx],
                color='#74b9ff', lw=0.8, alpha=0.3)
    else:
        ax.plot([0, X_RANGE], [0, yB_p/abs(xA_p)*X_RANGE],
                color='#74b9ff', lw=lw, alpha=alpha_plein)
        ax.plot([xA_p, 0], [yB_p, 0], color='#74b9ff',
                lw=0.9, linestyle='--', alpha=0.4)

    # --- Rayon 3 : B → lentille via F → ressort horizontal ---
    # Direction : de B vers F (foyer objet), intersection avec lentille
    # Intersection avec lentille (x=0) :
    # Point sur (xA, yB) → (-f, 0), paramètre t tel que x=0
    # x(t) = xA + t*(−f − xA) = 0 → t = −xA / (−f − xA) = xA / (f + xA)
    denom_r3 = -f - xA
    if abs(denom_r3) > 0.01:
        t_r3 = (0 - xA) / denom_r3
        y_lentille_r3 = yB + t_r3 * (0 - yB)
        ax.annotate("", xy=(0, y_lentille_r3), xytext=(xA, yB),
                    arrowprops=dict(arrowstyle='->', color='#a8e6cf',
                                    lw=lw, alpha=alpha_plein, mutation_scale=12))
        if image_reelle:
            ax.plot([0, xA_p + 2], [y_lentille_r3, y_lentille_r3],
                    color='#a8e6cf', lw=lw, alpha=alpha_plein)
        else:
            ax.plot([0, X_RANGE], [y_lentille_r3, y_lentille_r3],
                    color='#a8e6cf', lw=lw, alpha=alpha_plein)
            # Prolongement pointillé
            ax.plot([xA_p, 0], [yB_p, y_lentille_r3], color='#a8e6cf',
                    lw=0.9, linestyle='--', alpha=0.4)

    # Légende rayons
    ax.plot([], [], color='#ff6b6b', lw=2, label='Rayon 1 : ∥ axe → F\'')
    ax.plot([], [], color='#74b9ff', lw=2, label='Rayon 2 : par O')
    ax.plot([], [], color='#a8e6cf', lw=2, label='Rayon 3 : par F → ∥ axe')
    ax.legend(loc='upper left', fontsize=8, facecolor='#0d0d20',
              labelcolor='white', edgecolor='#333', framealpha=0.9)

def _tracer_rayons_infini(ax, xA, yB, f):
    """Cas objet au foyer : 3 rayons parallèles émergents."""
    for y_dep in [yB, yB*0.5, 0]:
        ax.plot([xA, 0], [y_dep, y_dep],
                color='#ff6b6b', lw=1.5, alpha=0.7)
        ax.plot([0, X_RANGE], [y_dep, y_dep],
                color='#ff6b6b', lw=1.5, alpha=0.7,
                linestyle='--' if y_dep == 0 else '-')

# ============================================================
# GRAPHIQUE DE CONJUGAISON (1/OA' vs 1/OA)
# ============================================================

def tracer_conjugaison(d):
    ax_conj.cla()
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

    f = d['f_prime']

    # Courbe théorique : 1/OA' = 1/f' + 1/OA
    inv_OA_range = np.linspace(-2.0, 0.8, 500)
    inv_OA_prime = 1/f + inv_OA_range

    ax_conj.plot(inv_OA_range, inv_OA_prime, color='#f1c40f', lw=2.0,
                 label=f"1/f' = {1/f:.2f} cm⁻¹")

    # Bissectrice (γ = -1, objet à 2f)
    rng = np.linspace(-2.0, 0.8, 100)
    ax_conj.plot(rng, -rng, color='#555', lw=0.8, linestyle=':', alpha=0.6,
                 label='γ = -1 (à 2f)')

    # Axes
    ax_conj.axhline(y=1/f, color='#e74c3c', lw=0.8, linestyle='--', alpha=0.5)
    ax_conj.axvline(x=-1/f, color='#e74c3c', lw=0.8, linestyle='--', alpha=0.5)
    ax_conj.text(0.05, 1/f + 0.05, "1/f'", color='#e74c3c', fontsize=7)
    ax_conj.text(-1/f + 0.03, ax_conj.get_ylim()[0] + 0.05 if ax_conj.get_ylim()[0] else -0.1,
                 "-1/f'", color='#e74c3c', fontsize=7)

    # Point courant
    if d['OA_prime'] is not None:
        inv_OA_cur   = 1 / d['OA']
        inv_OA_p_cur = 1 / d['OA_prime']
        ax_conj.plot(inv_OA_cur, inv_OA_p_cur, 'o',
                     color='#3498db', markersize=9, zorder=6)
        ax_conj.annotate(f"({inv_OA_cur:.2f}, {inv_OA_p_cur:.2f})",
                         xy=(inv_OA_cur, inv_OA_p_cur),
                         xytext=(inv_OA_cur + 0.1, inv_OA_p_cur + 0.08),
                         color='#3498db', fontsize=7)

    ax_conj.set_xlim(-2.0, 0.8)
    ax_conj.set_ylim(-0.8, 1.5)
    ax_conj.legend(fontsize=7, facecolor='#0d0d20', labelcolor='white',
                   edgecolor='#333', loc='upper left')

# ============================================================
# PANNEAU NUMÉRIQUE
# ============================================================

def tracer_info(d):
    ax_info.cla()
    ax_info.axis('off')
    ax_info.set_facecolor('#0d0d20')
    ax_info.set_title("Grandeurs algébriques", fontsize=10,
                       color='#f1c40f', pad=6)

    f    = d['f_prime']
    OA   = d['OA']
    OA_p = d['OA_prime']
    AB   = d['AB']
    AB_p = d['AB_prime']
    gamma = d['gamma']

    # Couleur image
    if OA_p is None:
        col_img = '#f39c12'
    elif OA_p > 0:
        col_img = '#2ecc71'
    else:
        col_img = '#f39c12'

    def ligne(ax, y, label, valeur, couleur='white', unité=''):
        ax.text(0.03, y, label, transform=ax.transAxes,
                fontsize=10, color='#aaa', va='center')
        ax.text(0.60, y, valeur, transform=ax.transAxes,
                fontsize=10.5, color=couleur, va='center', fontweight='bold')
        if unité:
            ax.text(0.90, y, unité, transform=ax.transAxes,
                    fontsize=9, color='#777', va='center')

    def separateur(ax, y):
        ax.axhline(y=y, xmin=0.02, xmax=0.98, color='#333',
                   lw=0.8, transform=ax.transAxes)

    y = 0.93
    pas = 0.085

    # Données objet
    ax_info.text(0.03, y, "── Objet ──", transform=ax_info.transAxes,
                 fontsize=9, color='#3498db', va='center', fontweight='bold')
    y -= pas
    ligne(ax_info, y, "OA",      f"{OA:.2f}",  '#3498db', 'cm'); y -= pas
    ligne(ax_info, y, "AB",      f"{AB:.2f}",  '#3498db', 'cm'); y -= pas

    ax_info.text(0.03, y, "── Lentille ──", transform=ax_info.transAxes,
                 fontsize=9, color='#f1c40f', va='center', fontweight='bold')
    y -= pas
    ligne(ax_info, y, "f '",     f"{f:.2f}",   '#f1c40f', 'cm'); y -= pas
    ligne(ax_info, y, "OF = −f'", f"{-f:.2f}", '#e74c3c', 'cm'); y -= pas
    ligne(ax_info, y, "OF' = f'", f"{f:.2f}",  '#e74c3c', 'cm'); y -= pas

    ax_info.text(0.03, y, "── Image ──", transform=ax_info.transAxes,
                 fontsize=9, color=col_img, va='center', fontweight='bold')
    y -= pas

    if OA_p is None:
        ligne(ax_info, y, "OA'",  "∞",        col_img, ''); y -= pas
        ligne(ax_info, y, "A'B'", "∞",        col_img, ''); y -= pas
        ligne(ax_info, y, "γ",    "∞",        col_img, ''); y -= pas
    else:
        ligne(ax_info, y, "OA'",  f"{OA_p:.2f}", col_img, 'cm'); y -= pas
        ligne(ax_info, y, "A'B'", f"{AB_p:.2f}", col_img, 'cm'); y -= pas
        ligne(ax_info, y, "γ",    f"{gamma:.3f}", col_img, ''); y -= pas

    # Nature
    ax_info.text(0.03, y, "── Nature ──", transform=ax_info.transAxes,
                 fontsize=9, color='white', va='center', fontweight='bold')
    y -= pas
    ax_info.text(0.03, y, d['nature_type'].upper(), transform=ax_info.transAxes,
                 fontsize=10, color=col_img, va='center', fontweight='bold')
    y -= pas
    ax_info.text(0.03, y, d['nature_sens'], transform=ax_info.transAxes,
                 fontsize=9, color='#aaa', va='center')

    # Cas particulier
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
        y -= 0.02
        ax_info.text(0.03, y - 0.04, msg, transform=ax_info.transAxes,
                     fontsize=8, color='#f39c12', va='center',
                     bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a0f00',
                               edgecolor='#f39c12', alpha=0.7))

    # Formule rappel
    ax_info.text(0.03, 0.04,
                 "1/OA' − 1/OA = 1/f'",
                 transform=ax_info.transAxes,
                 fontsize=9, color='#555', va='center',
                 fontfamily='monospace')

# ============================================================
# MISE À JOUR GLOBALE
# ============================================================

def tout_tracer(val=None):
    OA   = sl_OA.val
    f    = sl_f.val
    AB   = sl_AB.val

    d = calculer(OA, f, AB)
    if d is None:
        return

    tracer_schema(d)
    tracer_conjugaison(d)
    tracer_info(d)

    OA_p_str = f"{d['OA_prime']:.2f} cm" if d['OA_prime'] is not None else "∞"
    g_str    = f"{d['gamma']:.3f}"        if d['gamma']    is not None else "∞"

    titre.set_text(
        f"Lentille convergente  |  f' = {f:.2f} cm  |  "
        f"OA = {OA:.2f} cm  →  OA' = {OA_p_str}  |  γ = {g_str}"
    )
    fig.canvas.draw_idle()

sl_OA.on_changed(tout_tracer)
sl_f.on_changed(tout_tracer)
sl_AB.on_changed(tout_tracer)

# ============================================================
# LANCEMENT
# ============================================================

tout_tracer()
plt.show()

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
#
# 6. Sur le graphique de conjugaison, suivez le point bleu
#    quand vous déplacez OA. Il décrit la droite 1/OA' = 1/f' + 1/OA.
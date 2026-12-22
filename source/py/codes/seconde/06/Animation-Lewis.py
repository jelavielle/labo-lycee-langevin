# ============================================================
# SCHEMA DE LEWIS DES ATOMES — Periodes 1, 2, 3
#
# Pour chaque atome (Z de 1 a 18) :
#   - Configuration electronique (cases quantiques s et p)
#   - Notation AXZ (atome central, doublets liants, non-liants)
#   - Schema de Lewis (doublets et celibataires autour du symbole)
#   - Animation de remplissage des cases
#
# Regles :
#   - Regle de Klechkowski pour l ordre de remplissage
#   - Regle de Hund pour les sous-couches p
#   - Doublets = paires d electrons
#   - Electrons celibataires = electrons non apparies
#
# Niveau : Seconde, Premiere, Terminale
# Environnement : EduPython / Python 3 + matplotlib
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Slider, Button
from matplotlib.animation import FuncAnimation
import matplotlib.gridspec as gridspec

# ============================================================
# DONNEES DES ATOMES (Z=1 a 18)
# ============================================================

ATOMES = {
    1:  {'sym': 'H',  'nom': 'Hydrogene',  'periode': 1, 'col': '#74b9ff'},
    2:  {'sym': 'He', 'nom': 'Helium',     'periode': 1, 'col': '#fd79a8'},
    3:  {'sym': 'Li', 'nom': 'Lithium',    'periode': 2, 'col': '#a29bfe'},
    4:  {'sym': 'Be', 'nom': 'Beryllium',  'periode': 2, 'col': '#a29bfe'},
    5:  {'sym': 'B',  'nom': 'Bore',       'periode': 2, 'col': '#a29bfe'},
    6:  {'sym': 'C',  'nom': 'Carbone',    'periode': 2, 'col': '#a29bfe'},
    7:  {'sym': 'N',  'nom': 'Azote',      'periode': 2, 'col': '#a29bfe'},
    8:  {'sym': 'O',  'nom': 'Oxygene',    'periode': 2, 'col': '#a29bfe'},
    9:  {'sym': 'F',  'nom': 'Fluor',      'periode': 2, 'col': '#a29bfe'},
    10: {'sym': 'Ne', 'nom': 'Neon',       'periode': 2, 'col': '#fd79a8'},
    11: {'sym': 'Na', 'nom': 'Sodium',     'periode': 3, 'col': '#55efc4'},
    12: {'sym': 'Mg', 'nom': 'Magnesium',  'periode': 3, 'col': '#55efc4'},
    13: {'sym': 'Al', 'nom': 'Aluminium',  'periode': 3, 'col': '#55efc4'},
    14: {'sym': 'Si', 'nom': 'Silicium',   'periode': 3, 'col': '#55efc4'},
    15: {'sym': 'P',  'nom': 'Phosphore',  'periode': 3, 'col': '#55efc4'},
    16: {'sym': 'S',  'nom': 'Soufre',     'periode': 3, 'col': '#55efc4'},
    17: {'sym': 'Cl', 'nom': 'Chlore',     'periode': 3, 'col': '#55efc4'},
    18: {'sym': 'Ar', 'nom': 'Argon',      'periode': 3, 'col': '#fd79a8'},
}

# ============================================================
# CONFIGURATION ELECTRONIQUE
# ============================================================

def config_electronique(Z):
    """
    Retourne la configuration electronique de l atome Z.
    Sous-couches dans l ordre : 1s, 2s, 2p, 3s, 3p
    Retourne une liste de (n, l_sym, n_elec) et les electrons de valence.
    """
    # Remplissage dans l ordre
    sous_couches = [
        (1, 's', 2),   # 1s max 2
        (2, 's', 2),   # 2s max 2
        (2, 'p', 6),   # 2p max 6
        (3, 's', 2),   # 3s max 2
        (3, 'p', 6),   # 3p max 6
    ]
    reste = Z
    config = []
    for (n, l, max_e) in sous_couches:
        if reste <= 0: break
        n_e = min(reste, max_e)
        config.append((n, l, n_e))
        reste -= n_e
    return config


def electrons_valence(Z):
    """Retourne le nombre d electrons de valence."""
    config = config_electronique(Z)
    # Electrons de la derniere periode (n_max)
    n_max = max(n for (n, l, ne) in config)
    return sum(ne for (n, l, ne) in config if n == n_max)


def cases_quantiques(Z):
    """
    Retourne les cases quantiques remplies selon Hund.
    Format : liste de dicts {n, l, ml, spin}
    Pour chaque sous-couche p : remplir d abord un par un puis apparier.
    """
    config = config_electronique(Z)
    cases = []
    for (n, l, ne) in config:
        if l == 's':
            # Une seule case ml=0
            if ne >= 1: cases.append({'n': n, 'l': l, 'ml': 0, 'spin': '+', 'filled': True})
            if ne >= 2: cases.append({'n': n, 'l': l, 'ml': 0, 'spin': '-', 'filled': True})
        elif l == 'p':
            # 3 cases : ml = -1, 0, +1
            # Hund : remplir d abord un electron par case
            if ne <= 3:
                # Un electron par case
                for ml in range(ne):
                    cases.append({'n': n, 'l': l, 'ml': ml-1, 'spin': '+', 'filled': True})
            else:
                # D abord tous les spins +, puis appariement
                for ml in range(3):
                    cases.append({'n': n, 'l': l, 'ml': ml-1, 'spin': '+', 'filled': True})
                for ml in range(ne - 3):
                    cases.append({'n': n, 'l': l, 'ml': ml-1, 'spin': '-', 'filled': True})
    return cases


def schema_lewis_atome(Z):
    """
    Calcule la disposition des doublets et celibataires pour le schema de Lewis.
    Retourne : n_doublets, n_celibataires
    Positions : haut, droite, bas, gauche (dans l ordre)
    """
    nv = electrons_valence(Z)
    # Remplissage des 4 positions (Hund sur les electrons de valence)
    # D abord 1 electron dans chaque position, puis apparier
    positions = [0, 0, 0, 0]  # haut, droite, bas, gauche
    # 1er passage : 1 electron par position
    for i in range(min(nv, 4)):
        positions[i] += 1
    # 2eme passage : appariement
    for i in range(max(0, nv - 4)):
        positions[i] += 1

    doublets    = [p for p in positions if p == 2]
    celibataires= [p for p in positions if p == 1]
    return positions  # [haut, droite, bas, gauche]


def notation_AXnZm(Z):
    """
    Notation AXnZm pour l atome SEUL (pas dans une molecule).
    Pour un atome seul :
      - Z (doublets non liants) = nombre de paires d electrons de valence
      - X = 0 (pas de liaisons)
      - Les electrons celibataires ne sont pas notes en AXnZm standard
    On retourne plutot les infos utiles : doublets, celibataires, couche de valence.
    """
    nv = electrons_valence(Z)
    n_doublets    = nv // 2
    n_celibataires= nv %  2  # reste apres appariement max... non
    # Hund : d abord 1 par case
    positions = schema_lewis_atome(Z)
    n_doub = sum(1 for p in positions if p == 2)
    n_cel  = sum(1 for p in positions if p == 1)
    return n_doub, n_cel, nv


# ============================================================
# FIGURE
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a18')
titre_fig = fig.suptitle("", fontsize=13, fontweight='bold', color='white')

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.03, right=0.99,
                       top=0.91, bottom=0.16,
                       wspace=0.30, hspace=0.38)

ax_config = fig.add_subplot(gs[0, 0:2])  # cases quantiques
ax_lewis  = fig.add_subplot(gs[1, 0])    # schema de Lewis
ax_info   = fig.add_subplot(gs[1, 1])    # infos AXZ + tableau
ax_tableau= fig.add_subplot(gs[0:2, 2])  # tableau periodique (periodes 1-3)

for ax in [ax_config, ax_lewis, ax_info, ax_tableau]:
    ax.set_facecolor('#080818')
    ax.axis('off')

# Slider Z
ax_label_Z = fig.add_axes([0.08, 0.04, 0.12, 0.05])
ax_label_Z.axis('off')
ax_label_Z.text(0.5, 0.5, 'Numero atomique Z',
                ha='center', va='center', color='white',
                fontsize=9, fontweight='bold',
                transform=ax_label_Z.transAxes)
ax_sZ = fig.add_axes([0.32, 0.06, 0.38, 0.030])
ax_sZ.set_facecolor('#0d0d20')
sl_Z = Slider(ax_sZ, 'Z', 1, 18,
              valinit=6, valstep=1, color='#f1c40f')
sl_Z.label.set_color('white')
sl_Z.valtext.set_color('white')
sl_Z.valtext.set_fontsize(12)

# Boutons -/+
ax_bm = fig.add_axes([0.20, 0.055, 0.06, 0.04])
ax_bp = fig.add_axes([0.72, 0.055, 0.06, 0.04])
btn_m = Button(ax_bm, '< Z-1', color='#1a1a2e', hovercolor='#2a2a4e')
btn_p = Button(ax_bp, 'Z+1 >', color='#1a1a2e', hovercolor='#2a2a4e')
btn_m.label.set_color('white'); btn_p.label.set_color('white')

etat = {'Z': 6, 'frame': 0, 'animating': False}

# ============================================================
# DESSIN DES CASES QUANTIQUES
# ============================================================

def dessiner_cases(Z, frame_frac):
    """
    frame_frac : 0->1, fraction de l animation de remplissage.
    """
    ax = ax_config
    ax.cla(); ax.set_facecolor('#080818'); ax.axis('off')
    ax.set_xlim(0, 14); ax.set_ylim(0, 5)
    ax.set_title("Configuration electronique — cases quantiques",
                  fontsize=9, color='white', pad=4)

    config = config_electronique(Z)
    cases  = cases_quantiques(Z)

    # Organiser par sous-couche
    sous_couches_affich = []
    for (n, l, ne) in config:
        if l == 's':
            sous_couches_affich.append({
                'label': str(n) + 's',
                'n_cases': 1, 'ne': ne, 'n': n, 'l': l
            })
        elif l == 'p':
            sous_couches_affich.append({
                'label': str(n) + 'p',
                'n_cases': 3, 'ne': ne, 'n': n, 'l': l
            })

    # Positions x de chaque sous-couche
    # 1s: x=1  |  2s: x=3  2p: x=5,7,9  |  3s: x=3(y bas)  3p: x=5,7,9(y bas)
    layout = {
        (1,'s'): {'y': 3.0, 'xs': [2.0]},
        (2,'s'): {'y': 3.0, 'xs': [4.5]},
        (2,'p'): {'y': 3.0, 'xs': [6.5, 8.0, 9.5]},
        (3,'s'): {'y': 1.2, 'xs': [4.5]},
        (3,'p'): {'y': 1.2, 'xs': [6.5, 8.0, 9.5]},
    }

    # Couleurs
    COL_CASE  = '#1a2a3a'
    COL_BORD  = '#5d9ec7'
    COL_ES    = '#e74c3c'   # spin +
    COL_EI    = '#3498db'   # spin -
    COL_LABEL = '#f1c40f'

    W = 0.90; H = 0.65  # dimensions case

    # Compter les electrons a afficher selon frame_frac
    n_elec_total = sum(ne for (n,l,ne) in config)
    n_affich = int(round(frame_frac * n_elec_total))

    # Reconstituer la liste ordonnee des electrons a placer
    # (ordre Hund : d abord spin + dans chaque sous-couche)
    electrons_ordonnes = []
    for (n, l, ne) in config:
        if l == 's':
            if ne >= 1: electrons_ordonnes.append((n, l, 0, '+'))
            if ne >= 2: electrons_ordonnes.append((n, l, 0, '-'))
        elif l == 'p':
            n_pl = min(ne, 3)
            # Spins + d abord
            for ml in range(n_pl):
                electrons_ordonnes.append((n, l, ml, '+'))
            # Puis spins -
            for ml in range(ne - 3 if ne > 3 else 0):
                electrons_ordonnes.append((n, l, ml, '-'))

    electrons_affich = set(range(min(n_affich, len(electrons_ordonnes))))

    # Afficher TOUTES les sous-couches de la periode courante
    # (y compris les cases vides, pour montrer les lacunes)
    n_max = max(n for (n,l,ne) in config)
    sous_couches_periode = []
    for (n, l, ne) in config:
        sous_couches_periode.append((n, l, ne))
    # Ajouter les sous-couches vides si necessaire (ex: 2p vide pour Be)
    deja = set((n,l) for (n,l,ne) in config)
    for (n, l, max_e) in [(1,'s',2),(2,'s',2),(2,'p',6),(3,'s',2),(3,'p',6)]:
        if n <= n_max and (n,l) not in deja:
            sous_couches_periode.append((n, l, 0))

    # Dessiner les cases
    for (n, l, ne) in sorted(sous_couches_periode):
        info = layout.get((n, l))
        if not info: continue
        y0 = info['y']; xs = info['xs']

        # Label sous-couche
        # Cases vides en gris pour montrer qu elles existent
        col_bord = COL_BORD if ne > 0 else '#2a3a4a'
        col_case = COL_CASE if ne > 0 else '#0d1520'

        ax.text(xs[0] - 1.0, y0 + H/2,
                str(n) + l,
                color=COL_LABEL if ne > 0 else '#3a5a6a',
                fontsize=11, fontweight='bold',
                ha='center', va='center')

        if l == 's':
            x0 = xs[0] - W/2
            ax.add_patch(patches.Rectangle(
                (x0, y0), W, H, facecolor=col_case,
                edgecolor=col_bord, lw=1.8 if ne>0 else 1.0))
        elif l == 'p':
            for xc in xs:
                x0 = xc - W/2
                ax.add_patch(patches.Rectangle(
                    (x0, y0), W, H, facecolor=col_case,
                    edgecolor=col_bord, lw=1.8 if ne>0 else 1.0))
            # Label "cases vacantes" si sous-couche vide ou incomplete
            if ne == 0:
                ax.text(xs[1], y0 + H/2, "cases vacantes",
                        ha='center', va='center', color='#3a5a6a',
                        fontsize=7, style='italic')
            elif ne < 3:
                n_vides = 3 - ne
                for k in range(ne, 3):
                    ax.text(xs[k], y0 + H*0.5, "vide",
                            ha='center', va='center', color='#3a5a6a',
                            fontsize=6.5, style='italic')

    # Dessiner les electrons (fleches)
    idx_global = 0
    for (n, l, ne) in config:
        info = layout.get((n, l))
        if not info: continue
        y0 = info['y']; xs = info['xs']

        if l == 's':
            # Spin +
            if idx_global in electrons_affich:
                _fleche_spin(ax, xs[0], y0, '+', COL_ES)
            idx_global += 1
            if ne >= 2:
                if idx_global in electrons_affich:
                    _fleche_spin(ax, xs[0], y0, '-', COL_EI)
                idx_global += 1
        elif l == 'p':
            n_pl = min(ne, 3)
            for i in range(n_pl):
                if idx_global in electrons_affich:
                    _fleche_spin(ax, xs[i], y0, '+', COL_ES)
                idx_global += 1
            for i in range(ne - 3 if ne > 3 else 0):
                if idx_global in electrons_affich:
                    _fleche_spin(ax, xs[i], y0, '-', COL_EI)
                idx_global += 1

    # Legende
    ax.text(11.5, 4.3, "Spin up (+1/2)",   color=COL_ES, fontsize=8, fontweight='bold')
    ax.text(11.5, 3.8, "Spin down (-1/2)", color=COL_EI, fontsize=8, fontweight='bold')

    # Notation complete
    cfg_str = '  '.join([f"{n}{l}{ne}" for (n,l,ne) in config])
    ax.text(7.0, 0.35,
            "Configuration : " + cfg_str,
            color='white', fontsize=10, ha='center', va='center',
            fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#0d0d20',
                      edgecolor='#f1c40f', alpha=0.9))


def _fleche_spin(ax, xc, y0, spin, col):
    """Dessine une fleche de spin dans la case centree en xc."""
    H = 0.65
    if spin == '+':
        # Fleche vers le haut
        ax.annotate("", xy=(xc, y0 + H*0.80), xytext=(xc, y0 + H*0.15),
                    arrowprops=dict(arrowstyle='->', color=col, lw=2.2))
    else:
        # Fleche vers le bas (decalee a droite pour ne pas superposer)
        ax.annotate("", xy=(xc + 0.18, y0 + H*0.20),
                    xytext=(xc + 0.18, y0 + H*0.85),
                    arrowprops=dict(arrowstyle='->', color=col, lw=2.2))


# ============================================================
# SCHEMA DE LEWIS
# ============================================================

def dessiner_lewis(Z, frame_frac):
    ax = ax_lewis
    ax.cla(); ax.set_facecolor('#080818'); ax.axis('off')
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)

    info  = ATOMES[Z]
    col   = info['col']
    sym   = info['sym']
    positions = schema_lewis_atome(Z)  # [haut, droite, bas, gauche]
    nv    = electrons_valence(Z)
    n_elec_affich = int(round(frame_frac * nv))

    ax.set_title("Schema de Lewis", fontsize=9, color='white', pad=4)

    # Symbole de l atome
    ax.add_patch(patches.FancyBboxPatch(
        (3.8, 4.0), 2.4, 2.0, boxstyle='round,pad=0.15',
        facecolor='#0d2840', edgecolor=col, lw=2.5))
    ax.text(5.0, 5.0, sym, ha='center', va='center',
            color=col, fontsize=22, fontweight='bold')

    # Positions des doublets/electrons autour du symbole
    # Haut: y=7.2  Droite: x=7.8  Bas: y=2.8  Gauche: x=2.2
    pos_coords = {
        0: (5.0, 7.4),   # haut
        1: (7.8, 5.0),   # droite
        2: (5.0, 2.6),   # bas
        3: (2.2, 5.0),   # gauche
    }
    pos_orient = {
        0: 'h',   # haut -> electrons cote a cote horizontalement
        1: 'v',   # droite -> verticalement
        2: 'h',   # bas
        3: 'v',   # gauche
    }

    # Compter combien d electrons ont ete places (animation)
    compteur = 0
    for i, n_elec in enumerate(positions):
        if n_elec == 0: continue
        xc, yc = pos_coords[i]
        orient = pos_orient[i]

        if n_elec == 2:
            # Doublet : 2 points cote a cote
            if compteur < n_elec_affich:
                _point_lewis(ax, xc, yc, orient, 2,
                             min(n_elec_affich - compteur, 2), col)
            compteur += 2
        elif n_elec == 1:
            # Electron celibataire : 1 point
            if compteur < n_elec_affich:
                _point_lewis(ax, xc, yc, orient, 1, 1, col)
            compteur += 1

    # Nombre d electrons de valence
    ax.text(5.0, 0.8,
            str(nv) + " electrons de valence",
            ha='center', va='center', color='#aaa', fontsize=8.5)


def _point_lewis(ax, xc, yc, orient, n_total, n_affich, col):
    """Dessine 1 ou 2 points (doublet = trait + 2 points, ou celibataire)."""
    r  = 0.18   # rayon du point
    ec = 0.40   # ecartement entre les deux points d un doublet
    if n_total == 1:
        # Electron celibataire : un seul point
        ax.add_patch(patches.Circle((xc, yc), r, facecolor=col, alpha=0.95, zorder=5))
    elif n_total == 2:
        if orient == 'h':
            pts = [(xc - ec, yc), (xc + ec, yc)]
        else:
            pts = [(xc, yc + ec), (xc, yc - ec)]
        # Trait entre les deux points (doublet non liant)
        if n_affich == 2:
            ax.plot([pts[0][0], pts[1][0]], [pts[0][1], pts[1][1]],
                    color=col, lw=2.5, alpha=0.85, zorder=4)
        for k, (px, py) in enumerate(pts):
            if k < n_affich:
                ax.add_patch(patches.Circle((px, py), r,
                             facecolor=col, alpha=0.95, zorder=5))


# ============================================================
# PANNEAU INFOS
# ============================================================

def dessiner_info(Z):
    ax = ax_info
    ax.cla(); ax.set_facecolor('#080818'); ax.axis('off')
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_title("Informations — Atome " + ATOMES[Z]['sym'],
                  fontsize=9, color='white', pad=4)

    info   = ATOMES[Z]
    config = config_electronique(Z)
    nv     = electrons_valence(Z)
    n_doub, n_cel, _ = notation_AXnZm(Z)
    col    = info['col']

    # Identite
    ax.text(5, 9.5, info['nom'] + "  (" + info['sym'] + ")",
            ha='center', color=col, fontsize=13, fontweight='bold')
    ax.text(5, 8.8, "Z = " + str(Z) + "   Periode " + str(info['periode']),
            ha='center', color='#aaa', fontsize=9)

    # Config electronique
    cfg_str = '  '.join([f"{n}{l}{ne}" for (n,l,ne) in config])
    ax.text(0.3, 7.9, "Config. elec. :", color='#aaa', fontsize=8.5)
    ax.text(9.7, 7.9, cfg_str, ha='right', color='white',
            fontsize=9, fontweight='bold')

    # Electrons de valence
    ax.text(0.3, 7.1, "Electrons de valence :", color='#aaa', fontsize=8.5)
    ax.text(9.7, 7.1, str(nv), ha='right', color=col,
            fontsize=10, fontweight='bold')

    # Doublets et celibataires
    ax.text(0.3, 6.3, "Doublets non liants :", color='#aaa', fontsize=8.5)
    ax.text(9.7, 6.3, str(n_doub), ha='right', color='#2ecc71',
            fontsize=10, fontweight='bold')
    ax.text(0.3, 5.5, "Electrons celibataires :", color='#aaa', fontsize=8.5)
    ax.text(9.7, 5.5, str(n_cel), ha='right', color='#e74c3c',
            fontsize=10, fontweight='bold')

    # Notation AXnZm (pour l atome seul, pas de liaisons)
    # A = atome central, X0 = pas de liaisons, Zn_doub = doublets non liants
    # On montre la notation utile pour les molecules futures
    notation = "A"
    if n_doub > 0:
        notation += "Z" + str(n_doub)
    if n_cel > 0:
        notation += "  (" + str(n_cel) + " electron(s) celibataire(s))"

    ax.text(0.3, 4.5, "Notation AXZ :", color='#aaa', fontsize=8.5)
    ax.text(9.7, 4.5, notation, ha='right', color='#f1c40f',
            fontsize=9, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#1a1800',
                      edgecolor='#f1c40f', alpha=0.85))

    # Couche de valence
    n_max = max(n for (n, l, ne) in config)
    couche = "K" if n_max==1 else "L" if n_max==2 else "M"
    ax.text(0.3, 3.6, "Couche de valence :", color='#aaa', fontsize=8.5)
    ax.text(9.7, 3.6, "Couche " + couche + "  (n=" + str(n_max) + ")",
            ha='right', color=col, fontsize=9, fontweight='bold')

    # Regle d octet / duet
    if Z in [1, 2]:
        regle = "Regle du DUET (2 electrons)"
    else:
        regle = "Regle de l OCTET (8 electrons)"
    e_manquants = (8 if Z > 2 else 2) - nv
    if e_manquants > 0:
        e_msg = str(e_manquants) + " electron(s) pour completer"
    elif e_manquants == 0:
        e_msg = "Couche saturee !"
    else:
        e_msg = ""

    ax.text(5, 2.6, regle,
            ha='center', color='white', fontsize=8.5,
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#0d2840',
                      edgecolor='#5d9ec7', alpha=0.85))
    if e_msg:
        ax.text(5, 1.6, e_msg,
                ha='center', color='#74b9ff', fontsize=8.5, fontweight='bold')

    # Gaz noble
    if Z in [2, 10, 18]:
        ax.text(5, 0.6, "GAZ NOBLE — configuration stable",
                ha='center', color='#fd79a8', fontsize=8.5, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#2d0020',
                          edgecolor='#fd79a8', alpha=0.9))


# ============================================================
# TABLEAU PERIODIQUE (periodes 1-3)
# ============================================================

def dessiner_tableau(Z_actif):
    ax = ax_tableau
    ax.cla(); ax.set_facecolor('#080818'); ax.axis('off')
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_title("Tableau periodique — periodes 1 a 3",
                  fontsize=9, color='white', pad=4)

    # Disposition du tableau
    # Periode 1 : H(1), He(2)
    # Periode 2 : Li(3)..Ne(10)
    # Periode 3 : Na(11)..Ar(18)
    layout = {
        # Z : (col_tableau, ligne_tableau)
        1:  (0, 2),  2:  (7, 2),
        3:  (0, 1),  4:  (1, 1),  5:  (2, 1),  6:  (3, 1),
        7:  (4, 1),  8:  (5, 1),  9:  (6, 1),  10: (7, 1),
        11: (0, 0),  12: (1, 0),  13: (2, 0),  14: (3, 0),
        15: (4, 0),  16: (5, 0),  17: (6, 0),  18: (7, 0),
    }

    cw = 1.15; ch = 2.5; margin_x = 0.20; margin_y = 0.50

    # Labels periode
    for i, p in enumerate(['3', '2', '1']):
        ax.text(-0.05, margin_y + i*ch + ch/2, "P" + p,
                ha='right', va='center', color='#555', fontsize=8)

    # Labels groupe
    groupes = ['IA', 'IIA', 'IIIA', 'IVA', 'VA', 'VIA', 'VIIA', '0']
    for j, g in enumerate(groupes):
        ax.text(margin_x + j*cw + cw/2, margin_y + 3*ch + 0.2, g,
                ha='center', va='bottom', color='#555', fontsize=7)

    for z, (col, lig) in layout.items():
        info = ATOMES[z]
        x0 = margin_x + col * cw
        y0 = margin_y + lig * ch
        est_actif = (z == Z_actif)

        # Couleur fond
        if z in [2, 10, 18]:
            fc = '#2d0020'  # gaz noble
            ec = '#fd79a8'
        elif info['periode'] == 1:
            fc = '#1a1a35'; ec = '#74b9ff'
        elif info['periode'] == 2:
            fc = '#1a1a35'; ec = '#a29bfe'
        else:
            fc = '#1a1a35'; ec = '#55efc4'

        if est_actif:
            fc = '#2d2d00'; ec = '#f1c40f'
            lw = 3.0
        else:
            lw = 1.2

        ax.add_patch(patches.FancyBboxPatch(
            (x0+0.05, y0+0.08), cw-0.10, ch-0.16,
            boxstyle='round,pad=0.05',
            facecolor=fc, edgecolor=ec, lw=lw, alpha=0.9))

        # Symbole
        ax.text(x0 + cw/2, y0 + ch*0.62, info['sym'],
                ha='center', va='center',
                color='#f1c40f' if est_actif else info['col'],
                fontsize=11 if est_actif else 9,
                fontweight='bold')
        # Z
        ax.text(x0 + cw/2, y0 + ch*0.28, str(z),
                ha='center', va='center',
                color='#f1c40f' if est_actif else '#777',
                fontsize=7.5)

    # Legende
    for col, label in [('#fd79a8','Gaz noble'),
                        ('#a29bfe','Periode 2'),
                        ('#55efc4','Periode 3'),
                        ('#f1c40f','Atome actif')]:
        pass  # inline ci-dessous
    y_leg = 9.5
    for (c, l) in [('#74b9ff','Periode 1'), ('#a29bfe','Periode 2'),
                    ('#55efc4','Periode 3'), ('#fd79a8','Gaz nobles')]:
        ax.add_patch(patches.Rectangle((0.2, y_leg-0.25), 0.4, 0.30,
                                        facecolor=c, alpha=0.7))
        ax.text(0.7, y_leg-0.1, l, color='#aaa', fontsize=7, va='center')
        y_leg -= 0.55


# ============================================================
# ANIMATION
# ============================================================

FRAMES_TOTAL = 40

def update(frame):
    Z = int(sl_Z.val)
    if Z != etat['Z']:
        etat['Z'] = Z
        etat['frame'] = 0

    etat['frame'] = min(etat['frame'] + 1, FRAMES_TOTAL)
    frame_frac    = etat['frame'] / FRAMES_TOTAL

    dessiner_cases(Z, frame_frac)
    dessiner_lewis(Z, frame_frac)
    dessiner_info(Z)
    dessiner_tableau(Z)

    info = ATOMES[Z]
    titre_fig.set_text(
        "Schema de Lewis  |  " + info['nom'] + "  (" + info['sym'] + ")" +
        "  |  Z = " + str(Z) +
        "  |  Periode " + str(info['periode'])
    )
    return []


def on_slider(val):
    etat['frame'] = 0


def on_moins(event):
    new_Z = max(1, int(sl_Z.val) - 1)
    sl_Z.set_val(new_Z)

def on_plus(event):
    new_Z = min(18, int(sl_Z.val) + 1)
    sl_Z.set_val(new_Z)


sl_Z.on_changed(on_slider)
btn_m.on_clicked(on_moins)
btn_p.on_clicked(on_plus)

ani = FuncAnimation(fig, update, interval=60,
                    blit=False, cache_frame_data=False)
plt.show()
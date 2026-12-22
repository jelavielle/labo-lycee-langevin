# Créé par Jeremy, le 18/12/2025 en Python 3.7

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# Paramètres du couple
pKa = 3.9          # valeur de pKa
C = 1.0            # concentration totale arbitraire (ne joue que sur les % relatifs)

# Maillage de pH
pH_min, pH_max, n_points = 0, 14, 1000
pH = np.linspace(pH_min, pH_max, n_points)

# Expressions analytiques des fractions de AH et A- (diagramme de distribution)
# Pour un acide monoprotique :
#   alpha_AH = [AH]/C = 1 / (1 + 10^(pH - pKa))
#   alpha_A  = [A-]/C = 10^(pH - pKa) / (1 + 10^(pH - pKa))
ratio = 10**(pH - pKa)
alpha_AH = 1 / (1 + ratio)
alpha_A  = ratio / (1 + ratio)

# Conversion en pourcentage
pct_AH = 100 * alpha_AH
pct_A  = 100 * alpha_A

# Figure et courbes « fixes »
fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(pH_min, pH_max)
ax.set_ylim(0, 100)
ax.set_xlabel("pH")
ax.set_ylabel("Pourcentage (%)")
ax.set_title(f"Diagramme de distribution pour un couple acide-base (pKa = {pKa})")

(line_AH,) = ax.plot(pH, pct_AH, label="AH (forme acide)", color="red")
(line_A,)  = ax.plot(pH, pct_A,  label="A⁻ (forme basique)", color="blue")

# Point animé qui se déplace sur les deux courbes
(point_AH,) = ax.plot([], [], "o", color="red")
(point_A,)  = ax.plot([], [], "o", color="blue")

# Annotation dynamique du pH courant
text = ax.text(0.02, 0.95, "", transform=ax.transAxes, va="top")

ax.legend(loc="center right")
ax.grid(True, which="both", linestyle="--", alpha=0.4)


def init():
    point_AH.set_data([], [])
    point_A.set_data([], [])
    text.set_text("")
    return point_AH, point_A, text


def update(frame):
    # frame est un indice dans le tableau pH
    x = pH[frame]
    y_AH = pct_AH[frame]
    y_A = pct_A[frame]

    point_AH.set_data([x], [y_AH])
    point_A.set_data([x], [y_A])

    text.set_text(f"pH = {x:4.2f}\n%AH = {y_AH:5.1f}\n%A⁻ = {y_A:5.1f}")
    return point_AH, point_A, text


# Animation : un tour complet sur le pH de 0 à 14
anim = FuncAnimation(
    fig,
    update,
    frames=n_points,
    init_func=init,
    blit=True,
    interval=20,      # durée entre images en ms (20 ms ≈ 50 fps)
    repeat=True
)

plt.show()

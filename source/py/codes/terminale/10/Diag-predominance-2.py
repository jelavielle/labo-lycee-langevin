# Créé par Jeremy, le 18/12/2025 en Python 3.7

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ----- Paramètres du diacide -----
pKa1 = 2.0
pKa2 = 7.0

pH_min, pH_max, n_points = 0, 14, 1000
pH = np.linspace(pH_min, pH_max, n_points)

# h = [H3O+] / c° = 10^(-pH)
h = 10**(-pH)
Ka1 = 10**(-pKa1)
Ka2 = 10**(-pKa2)

# Dénominateur commun
D = h**2 + h*Ka1 + Ka1*Ka2

alpha_H2A  = h**2 / D
alpha_HA   = h*Ka1 / D
alpha_A2   = Ka1*Ka2 / D

pct_H2A = 100 * alpha_H2A
pct_HA  = 100 * alpha_HA
pct_A2  = 100 * alpha_A2

fig, ax = plt.subplots(figsize=(8, 5))
ax.set_xlim(pH_min, pH_max)
ax.set_ylim(0, 100)
ax.set_xlabel("pH")
ax.set_ylabel("Pourcentage (%)")
ax.set_title(f"Diagramme de distribution d'un diacide (pKa1={pKa1}, pKa2={pKa2})")

(line_H2A,) = ax.plot(pH, pct_H2A, label="H₂A", color="red")
(line_HA,)  = ax.plot(pH, pct_HA,  label="HA⁻", color="orange")
(line_A2,)  = ax.plot(pH, pct_A2,  label="A²⁻", color="blue")

(point_H2A,) = ax.plot([], [], "o", color="red")
(point_HA,)  = ax.plot([], [], "o", color="orange")
(point_A2,)  = ax.plot([], [], "o", color="blue")

text = ax.text(0.02, 0.95, "", transform=ax.transAxes, va="top")
ax.legend(loc="center right")
ax.grid(True, linestyle="--", alpha=0.4)

def init():
    point_H2A.set_data([], [])
    point_HA.set_data([], [])
    point_A2.set_data([], [])
    text.set_text("")
    return point_H2A, point_HA, point_A2, text

def update(frame):
    x = pH[frame]
    y_H2A = pct_H2A[frame]
    y_HA  = pct_HA[frame]
    y_A2  = pct_A2[frame]

    point_H2A.set_data([x], [y_H2A])
    point_HA.set_data([x], [y_HA])
    point_A2.set_data([x], [y_A2])

    text.set_text(
        f"pH = {x:4.2f}\n"
        f"%H₂A = {y_H2A:5.1f}\n"
        f"%HA⁻ = {y_HA:5.1f}\n"
        f"%A²⁻ = {y_A2:5.1f}"
    )
    return point_H2A, point_HA, point_A2, text

anim_diacide = FuncAnimation(
    fig,
    update,
    frames=n_points,
    init_func=init,
    blit=True,
    interval=20,
    repeat=True
)

plt.show()

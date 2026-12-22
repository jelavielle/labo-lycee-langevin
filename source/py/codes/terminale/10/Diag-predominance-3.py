# Créé par Jeremy, le 18/12/2025 en Python 3.7

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ----- Paramètres du triacide -----
pKa1 = 2.0
pKa2 = 7.0
pKa3 = 12.0

pH_min, pH_max, n_points = 0, 14, 1000
pH = np.linspace(pH_min, pH_max, n_points)

h = 10**(-pH)
Ka1 = 10**(-pKa1)
Ka2 = 10**(-pKa2)
Ka3 = 10**(-pKa3)

D = h**3 + h**2*Ka1 + h*Ka1*Ka2 + Ka1*Ka2*Ka3

alpha_H3A  = h**3 / D
alpha_H2A  = h**2*Ka1 / D
alpha_HA2  = h*Ka1*Ka2 / D
alpha_A3   = Ka1*Ka2*Ka3 / D

pct_H3A = 100 * alpha_H3A
pct_H2A = 100 * alpha_H2A
pct_HA2 = 100 * alpha_HA2
pct_A3  = 100 * alpha_A3

fig2, ax2 = plt.subplots(figsize=(8, 5))
ax2.set_xlim(pH_min, pH_max)
ax2.set_ylim(0, 100)
ax2.set_xlabel("pH")
ax2.set_ylabel("Pourcentage (%)")
ax2.set_title(
    f"Diagramme de distribution d'un triacide "
    f"(pKa1={pKa1}, pKa2={pKa2}, pKa3={pKa3})"
)

(line_H3A,) = ax2.plot(pH, pct_H3A, label="H₃A",  color="red")
(line_H2A,) = ax2.plot(pH, pct_H2A, label="H₂A⁻", color="orange")
(line_HA2,) = ax2.plot(pH, pct_HA2, label="HA²⁻", color="green")
(line_A3,)  = ax2.plot(pH, pct_A3,  label="A³⁻",  color="blue")

(point_H3A,) = ax2.plot([], [], "o", color="red")
(point_H2A,) = ax2.plot([], [], "o", color="orange")
(point_HA2,) = ax2.plot([], [], "o", color="green")
(point_A3,)  = ax2.plot([], [], "o", color="blue")

text2 = ax2.text(0.02, 0.95, "", transform=ax2.transAxes, va="top")
ax2.legend(loc="center right")
ax2.grid(True, linestyle="--", alpha=0.4)

def init2():
    point_H3A.set_data([], [])
    point_H2A.set_data([], [])
    point_HA2.set_data([], [])
    point_A3.set_data([], [])
    text2.set_text("")
    return point_H3A, point_H2A, point_HA2, point_A3, text2

def update2(frame):
    x = pH[frame]
    y_H3A = pct_H3A[frame]
    y_H2A = pct_H2A[frame]
    y_HA2 = pct_HA2[frame]
    y_A3  = pct_A3[frame]

    point_H3A.set_data([x], [y_H3A])
    point_H2A.set_data([x], [y_H2A])
    point_HA2.set_data([x], [y_HA2])
    point_A3.set_data([x], [y_A3])

    text2.set_text(
        f"pH = {x:4.2f}\n"
        f"%H₃A = {y_H3A:5.1f}\n"
        f"%H₂A⁻ = {y_H2A:5.1f}\n"
        f"%HA²⁻ = {y_HA2:5.1f}\n"
        f"%A³⁻ = {y_A3:5.1f}"
    )
    return point_H3A, point_H2A, point_HA2, point_A3, text2

anim_triacide = FuncAnimation(
    fig2,
    update2,
    frames=n_points,
    init_func=init2,
    blit=True,
    interval=20,
    repeat=True
)

plt.show()

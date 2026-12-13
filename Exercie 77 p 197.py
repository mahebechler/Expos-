# Créé par Eleve, le 03/11/2026 en Python 3.7
import numpy as np
import matplotlib.pyplot as plt

# --- Paramètres : modifiables ---
k = 1.0   # coefficient de la parabole (non nul)
a = -1.0  # abscisse de A
b = 3.0   # abscisse de B (différente de a)

# --- Points A et B sur P ---
A = (a, k * a**2)
B = (b, k * b**2)

# --- Milieu I de [AB] ---
I = ((a + b) / 2, (A[1] + B[1]) / 2)

# --- Tangentes en A et B : y = 2kx0*x - k*x0^2 ---
def tangente(x0, x):
    return 2 * k * x0 * x - k * x0**2

# Point J = intersection des tangentes (x_J = x_I, y_J = k*a*b)
J = ((a + b) / 2, k * a * b)

# --- Milieu M de [IJ] ---
M = ((I[0] + J[0]) / 2, (I[1] + J[1]) / 2)
# Vérification : M doit être sur P : y_M == k * x_M^2
assert abs(M[1] - k * M[0]**2) < 1e-12, "M n'est pas sur P ?!"

# --- Tangente en M (doit être parallèle à (AB)) ---
def tangente_M(x):
    return 2 * k * M[0] * x - k * M[0]**2

# --- Tracé ---
x = np.linspace(min(a, b) - 2, max(a, b) + 2, 1000)

fig, ax = plt.subplots(figsize=(8, 8))

# Parabole
ax.plot(x, k * x**2, "b-", linewidth=2, label=r"$P:\ y = kx^2$")

# Droite (AB)
ax.plot([a, b], [A[1], B[1]], "g--", linewidth=1.5, label="$(AB)$")

# Tangentes en A et B
ax.plot(x, tangente(a, x), "r:", linewidth=1.5, label="Tangente en A")
ax.plot(x, tangente(b, x), "orange", linestyle=":", linewidth=1.5, label="Tangente en B")

# Tangente en M (parallèle à (AB))
xM = M[0]
ax.plot([xM - 2, xM + 2], [tangente_M(xM - 2), tangente_M(xM + 2)],
        "purple", linestyle="-.", linewidth=1.5, label="Tangente en M")

# Points et annotations
for (px, py), name, color in [(A, "A", "red"), (B, "B", "red"),
                              (I, "I", "green"), (J, "J", "orange"),
                              (M, "M", "purple")]:
    ax.plot(px, py, "o", color=color, markersize=6)
    ax.annotate(f"{name}({px:.2f}, {py:.2f})", (px, py),
                textcoords="offset points", xytext=(8, 8), fontsize=10)

# Segment [IJ] pour visualiser M comme milieu
ax.plot([I[0], J[0]], [I[1], J[1]], "k-", linewidth=0.8, alpha=0.5)

ax.axhline(0, color="gray", linewidth=0.5)
ax.axvline(0, color="gray", linewidth=0.5)
ax.set_aspect("equal")
ax.legend()
ax.grid(True, alpha=0.3)
ax.set_title(f"Parabole $y = {k}x^2$ — milieux et tangentes (a={a}, b={b})")

plt.tight_layout()
plt.savefig("parabole_tangentes.png", dpi=150)
plt.show()

# --- Vérifications numériques dans la console ---
print(f"Milieu I de [AB] : {I}")
print(f"Intersection J des tangentes : {J}")
print(f"  -> x_I = {I[0]:.6f} et x_J = {J[0]:.6f} (question 1 : mêmes abscisses)")
print(f"Milieu M de [IJ] : {M}")
print(f"  -> y_M = {M[1]:.6f} et k*x_M^2 = {k * M[0]**2:.6f} (question 2 : M appartient à P)")
coef_AB = (B[1] - A[1]) / (b - a)
print(f"  -> coeff. directeur de (AB) = {coef_AB:.6f} et f'(x_M) = {2*k*M[0]:.6f} (tangentes parallèles)")

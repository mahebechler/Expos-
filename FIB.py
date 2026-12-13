# Créé par Eleve, le 04/12/2026 en Python 3.7
import turtle as t

def fib(n):
    n0=1
    n1=1
    un=[n0,n1]
    no=0
    for k in range(n):
        un.append(un[-1]+un[-2])
    no= un[-1]/un[-2]
    return no

print(fib(50))

def approximer_pi_leibniz(n_terms):
    pi_approx = 0
    for k in range(n_terms):
        pi_approx += ((-1)**k) / (2*k + 1)
    return 4 * pi_approx

# Exemple avec 1 000 000 de termes
print(approximer_pi_leibniz(1000000))
# Sortie approximative : 3.1415916535897743

import random

def approximer_pi_monte_carlo(n_points):
    points_interieur = 0
    for _ in range(n_points):
        x = random.uniform(0, 1)
        y = random.uniform(0, 1)
        if x**2 + y**2 <= 1:
            points_interieur += 1
    return 4 * (points_interieur / n_points)

# Exemple avec 100 000 points
print(approximer_pi_monte_carlo(10**5))

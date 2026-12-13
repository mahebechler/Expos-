# Créé par Eleve, le 16/10/2026 en Python 3.7

def nfactorielle(n):
    m=1
    for i in range(n):
        m= n*m
        n=n-1
    return m

print(nfactorielle(5)) # La réponse est 120


def factorielle_recursive(n):
    if n == 0 or n == 1:
        return 1
    else:
        return n * factorielle_recursive(n - 1)

print(factorielle_recursive(5))  # Affiche 120

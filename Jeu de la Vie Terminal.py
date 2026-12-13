# Créé par Eleve, le 11/10/2026 en Python 3.7

import os
import time
import random
import shutil

# ---------- Configuration ----------
LARGEUR = 60       # largeur de la grille
HAUTEUR = 30       # hauteur de la grille
PROBA_VIE = 0.25   # densité initiale de cellules vivantes
INTERVALLE = 0.15  # secondes entre deux générations
GENERATIONS = 200  # nombre de générations (None = infini)

def nouvelle_grille():
    """Crée une grille aléatoire : True = vivante, False = morte."""
    return [
        [random.random() < PROBA_VIE for _ in range(LARGEUR)]
        for _ in range(HAUTEUR)
    ]


def voisins(grille, x, y):
    """Compte les voisins vivants de la cellule (x, y), avec bords toriques."""
    total = 0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            # Modulo => la grille "boucle" sur ses bords
            nx, ny = (x + dx) % LARGEUR, (y + dy) % HAUTEUR
            total += grille[ny][nx]
    return total


def generation_suivante(grille):
    """Applique les règles de Conway et retourne la nouvelle grille."""
    nouvelle = []
    for y in range(HAUTEUR):
        ligne = []
        for x in range(LARGEUR):
            n = voisins(grille, x, y)
            vivante = grille[y][x]
            # Règles :
            # - Une cellule vivante avec 2 ou 3 voisins survit.
            # - Une cellule morte avec exactement 3 voisins naît.
            # - Tout le reste meurt / reste morte.
            ligne.append(n == 3 or (vivante and n == 2))
        nouvelle.append(ligne)
    return nouvelle


def afficher(grille, num):
    """Affiche la grille dans le terminal."""
    os.system("cls" if os.name == "nt" else "clear")
    symbole_vie = "\u2588"   # bloc plein
    symbole_mort = " "
    lignes = [
        "".join(symbole_vie if cell else symbole_mort for cell in ligne)
        for ligne in grille
    ]
    print(f"--- Jeu de la vie | Génération {num} ---")
    print("\n".join(lignes))


def main():
    grille = nouvelle_grille()
    terminal_larg = shutil.get_terminal_size().columns
    for gen in range(1, GENERATIONS + 1 if GENERATIONS else 10**9):
        afficher(grille, gen)
        grille = generation_suivante(grille)
        time.sleep(INTERVALLE)
        # Astuce : Ctrl+C pour arrêter


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nArrêt du jeu. À bientôt !")

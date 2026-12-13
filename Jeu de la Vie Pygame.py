# Créé par Eleve, le 11/10/2026 en Python 3.7

import random
import pygame

# ---------- Configuration ----------
LARGEUR = 60
HAUTEUR = 60
PROBA_VIE = 0.25
INTERVALLE = 0.05       # secondes entre deux générations
GENERATIONS = 1000       # None = simulation infinie
WINDOW_SIZE = 600
CASE_SIZE = WINDOW_SIZE // LARGEUR

# Couleurs
NOIR = (0, 0, 0)
BLANC = (255, 255, 255)
GRIS = (40, 40, 40)


def init_fenetre():
    """Initialise Pygame et crée la fenêtre."""
    pygame.init()
    fenetre = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    pygame.display.set_caption("Jeu de la Vie")
    return fenetre


def dessiner_grille(fenetre, grille):
    """Dessine toutes les cellules vivantes et les lignes de la grille."""
    fenetre.fill(NOIR)

    for y in range(HAUTEUR):
        for x in range(LARGEUR):
            if grille[y][x]:
                rect = pygame.Rect(
                    x * CASE_SIZE,
                    y * CASE_SIZE,
                    CASE_SIZE,
                    CASE_SIZE
                )
                pygame.draw.rect(fenetre, BLANC, rect)

    # Lignes de séparation entre les cellules
    for x in range(LARGEUR + 1):
        position = x * CASE_SIZE
        pygame.draw.line(
            fenetre, GRIS,
            (position, 0),
            (position, WINDOW_SIZE)
        )

    for y in range(HAUTEUR + 1):
        position = y * CASE_SIZE
        pygame.draw.line(
            fenetre, GRIS,
            (0, position),
            (WINDOW_SIZE, position)
        )


def nouvelle_grille():
    """Crée une grille aléatoire : True = vivante, False = morte."""
    return [
        [random.random() < PROBA_VIE for _ in range(LARGEUR)]
        for _ in range(HAUTEUR)
    ]


def voisins(grille, x, y):
    """Compte les voisins vivants, avec des bords toriques."""
    total = 0

    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue

            nx = (x + dx) % LARGEUR
            ny = (y + dy) % HAUTEUR

            if grille[ny][nx]:
                total += 1

    return total


def generation_suivante(grille):
    """Calcule la génération suivante selon les règles de Conway."""
    nouvelle = []

    for y in range(HAUTEUR):
        ligne = []

        for x in range(LARGEUR):
            n = voisins(grille, x, y)
            vivante = grille[y][x]

            # Une cellule survit avec 2 ou 3 voisins.
            # Une cellule morte naît avec exactement 3 voisins.
            ligne.append(n == 3 or (vivante and n == 2))

        nouvelle.append(ligne)

    return nouvelle



def main():
    fenetre = init_fenetre()
    horloge = pygame.time.Clock()

    # On commence avec une grille entièrement vide
    grille = [
        [False for _ in range(LARGEUR)]
        for _ in range(HAUTEUR)
    ]

    generation = 0
    temps_ecoule = 0
    en_pause = True
    en_cours = True

    while en_cours:
        for evenement in pygame.event.get():

            if evenement.type == pygame.QUIT:
                en_cours = False

            elif evenement.type == pygame.KEYDOWN:

                # Quitter
                if evenement.key == pygame.K_ESCAPE:
                    en_cours = False

                # Pause / reprise
                elif evenement.key == pygame.K_SPACE:
                    en_pause = not en_pause

                # Effacer la grille
                elif evenement.key == pygame.K_r:
                    grille = [
                        [False for _ in range(LARGEUR)]
                        for _ in range(HAUTEUR)
                    ]
                    generation = 0
                    temps_ecoule = 0
                    en_pause = True

                # Démarrer ou arrêter la simulation
                elif evenement.key == pygame.K_RETURN:
                    en_pause = not en_pause

        # Détection des boutons de la souris maintenus
        boutons = pygame.mouse.get_pressed()

        if boutons[0] or boutons[2]:
            x, y = pygame.mouse.get_pos()

            colonne = x // CASE_SIZE
            ligne = y // CASE_SIZE

            if 0 <= colonne < LARGEUR and 0 <= ligne < HAUTEUR:
                if boutons[0]:
                    grille[ligne][colonne] = True

                elif boutons[2]:
                    grille[ligne][colonne] = False

        # Gestion du temps
        delta = horloge.tick(60) / 1000

        # Évolution automatique
        if not en_pause:
            temps_ecoule += delta

            if temps_ecoule >= INTERVALLE:
                grille = generation_suivante(grille)
                generation += 1
                temps_ecoule = 0

        # Affichage
        dessiner_grille(fenetre, grille)

        etat = "Pause" if en_pause else "En cours"
        pygame.display.set_caption(
            f"Jeu de la Vie - Generation {generation} - {etat}"
        )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()

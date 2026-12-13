# Créé par Eleve, le 13/12/2026 en Python 3.7
# Créé par Eleve, le 11/10/2026 en Python 3.7

import random
import pygame

# ---------- Configuration ----------
# Le monde est bien plus grand que ce que l'on voit au départ.
# Il contient MONDE_LARGEUR x MONDE_HAUTEUR cellules possibles.
MONDE_LARGEUR = 2000
MONDE_HAUTEUR = 2000

# Cellules visibles au départ : 150 x 150
CELLULES_VISIBLES = 150

# Règles HighLife B36/S23 :
# une cellule morte naît avec 3 ou 6 voisins,
# une cellule vivante survit avec 2 ou 3 voisins.
NAISSANCE = (3, 6)
SURVIE = (2, 3)

PROBA_VIE = 0.25
INTERVALLE = 0.05       # secondes entre deux générations
WINDOW_SIZE = 900

# Zoom : nombre de pixels pour une cellule
ZOOM_INITIAL = WINDOW_SIZE / CELLULES_VISIBLES   # 150 cellules en largeur
ZOOM_MIN = WINDOW_SIZE / max(MONDE_LARGEUR, MONDE_HAUTEUR)  # tout le monde
ZOOM_MAX = 60.0
FACTEUR_ZOOM = 1.2                     # pas de zoom à la molette
VITESSE_DEPLACEMENT = 600              # pixels par seconde avec les flèches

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


def vue_initiale():
    """Vue centrée sur le monde qui montre 150 x 150 cellules."""
    vue_x = (MONDE_LARGEUR - WINDOW_SIZE / ZOOM_INITIAL) / 2
    vue_y = (MONDE_HAUTEUR - WINDOW_SIZE / ZOOM_INITIAL) / 2
    return vue_x, vue_y, ZOOM_INITIAL


def borner_vue(vue_x, vue_y, zoom):
    """Empêche la vue de sortir du monde."""
    colonnes_vues = WINDOW_SIZE / zoom

    if colonnes_vues >= MONDE_LARGEUR:
        vue_x = (MONDE_LARGEUR - colonnes_vues) / 2
    else:
        vue_x = min(max(vue_x, 0), MONDE_LARGEUR - colonnes_vues)

    if colonnes_vues >= MONDE_HAUTEUR:
        vue_y = (MONDE_HAUTEUR - colonnes_vues) / 2
    else:
        vue_y = min(max(vue_y, 0), MONDE_HAUTEUR - colonnes_vues)

    return vue_x, vue_y


def zoom_autour(vue_x, vue_y, zoom, facteur, souris_x, souris_y):
    """Zoome en gardant le point sous la souris à la même place."""
    nouveau_zoom = min(max(zoom * facteur, ZOOM_MIN), ZOOM_MAX)

    # Point du monde qui se trouve sous la souris
    monde_x = vue_x + souris_x / zoom
    monde_y = vue_y + souris_y / zoom

    vue_x = monde_x - souris_x / nouveau_zoom
    vue_y = monde_y - souris_y / nouveau_zoom

    return vue_x, vue_y, nouveau_zoom


def cellules_visibles(zoom):
    """Nombre de cellules en largeur et en hauteur que l'on voit."""
    return WINDOW_SIZE / zoom


def dessiner_grille(fenetre, vivantes, vue_x, vue_y, zoom):
    """Dessine les cellules vivantes visibles et les lignes de la grille."""
    fenetre.fill(NOIR)

    nombre = cellules_visibles(zoom)

    # Partie du monde visible dans la fenêtre
    colonne_min = max(0, int(vue_x))
    ligne_min = max(0, int(vue_y))
    colonne_max = min(MONDE_LARGEUR, int(vue_x + nombre) + 1)
    ligne_max = min(MONDE_HAUTEUR, int(vue_y + nombre) + 1)

    # Cellules vivantes visibles
    for (x, y) in vivantes:
        if not (colonne_min <= x < colonne_max and ligne_min <= y < ligne_max):
            continue

        gauche = round((x - vue_x) * zoom)
        haut = round((y - vue_y) * zoom)
        largeur = max(1, round((x + 1 - vue_x) * zoom) - gauche)
        hauteur = max(1, round((y + 1 - vue_y) * zoom) - haut)

        pygame.draw.rect(fenetre, BLANC, (gauche, haut, largeur, hauteur))

    # Lignes de séparation : inutiles quand les cellules sont trop petites
    if zoom >= 4:
        for x in range(colonne_min, colonne_max + 1):
            position = round((x - vue_x) * zoom)
            pygame.draw.line(
                fenetre, GRIS,
                (position, 0),
                (position, WINDOW_SIZE)
            )

        for y in range(ligne_min, ligne_max + 1):
            position = round((y - vue_y) * zoom)
            pygame.draw.line(
                fenetre, GRIS,
                (0, position),
                (WINDOW_SIZE, position)
            )


def nouvelle_grille():
    """Crée des cellules vivantes au hasard dans la zone du départ (150 x 150)."""
    vivantes = set()

    x0 = int((MONDE_LARGEUR - CELLULES_VISIBLES) / 2)
    y0 = int((MONDE_HAUTEUR - CELLULES_VISIBLES) / 2)

    for y in range(y0, y0 + CELLULES_VISIBLES):
        for x in range(x0, x0 + CELLULES_VISIBLES):
            if random.random() < PROBA_VIE:
                vivantes.add((x, y))

    return vivantes


def voisins(vivantes, x, y):
    """Compte les voisins vivants, avec des bords toriques."""
    total = 0

    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue

            nx = (x + dx) % MONDE_LARGEUR
            ny = (y + dy) % MONDE_HAUTEUR

            if (nx, ny) in vivantes:
                total += 1

    return total


def generation_suivante(vivantes):
    """Calcule la génération suivante selon les règles HighLife (B36/S23)."""
    if not vivantes:
        return set()

    # Seules les cellules vivantes et leurs voisines peuvent changer
    candidates = set()

    for (x, y) in vivantes:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                candidates.add(
                    ((x + dx) % MONDE_LARGEUR, (y + dy) % MONDE_HAUTEUR)
                )

    nouvelle = set()

    for (x, y) in candidates:
        n = voisins(vivantes, x, y)

        if (x, y) in vivantes:
            # Une cellule vivante survit avec 2 ou 3 voisins.
            if n in SURVIE:
                nouvelle.add((x, y))
        else:
            # Une cellule morte naît avec 3 ou 6 voisins.
            if n in NAISSANCE:
                nouvelle.add((x, y))

    return nouvelle


def main():
    fenetre = init_fenetre()
    horloge = pygame.time.Clock()

    # Ensemble des cellules vivantes : (colonne, ligne)
    vivantes = set()
    vue_x, vue_y, zoom = vue_initiale()

    generation = 0
    temps_ecoule = 0
    en_pause = True
    en_cours = True

    while en_cours:
        for evenement in pygame.event.get():

            if evenement.type == pygame.QUIT:
                en_cours = False

            elif evenement.type == pygame.MOUSEWHEEL:
                # Molette : zoom avant / arrière autour de la souris
                souris_x, souris_y = pygame.mouse.get_pos()
                facteur = FACTEUR_ZOOM ** evenement.y
                vue_x, vue_y, zoom = zoom_autour(
                    vue_x, vue_y, zoom, facteur, souris_x, souris_y
                )

            elif evenement.type == pygame.KEYDOWN:

                # Quitter
                if evenement.key == pygame.K_ESCAPE:
                    en_cours = False

                # Pause / reprise
                elif evenement.key == pygame.K_SPACE:
                    en_pause = not en_pause

                # Zoom au clavier autour du centre de la fenêtre
                elif evenement.key in (pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
                    centre = WINDOW_SIZE / 2
                    vue_x, vue_y, zoom = zoom_autour(
                        vue_x, vue_y, zoom, FACTEUR_ZOOM, centre, centre
                    )

                elif evenement.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    centre = WINDOW_SIZE / 2
                    vue_x, vue_y, zoom = zoom_autour(
                        vue_x, vue_y, zoom, 1 / FACTEUR_ZOOM, centre, centre
                    )

                # Revenir à la vue de départ : 150 x 150 cellules
                elif evenement.key == pygame.K_0:
                    vue_x, vue_y, zoom = vue_initiale()

                # Effacer le monde
                elif evenement.key == pygame.K_r:
                    vivantes = set()
                    generation = 0
                    temps_ecoule = 0
                    en_pause = True

                # Remplir au hasard la zone visible
                elif evenement.key == pygame.K_n:
                    colonne_min = max(0, int(vue_x))
                    ligne_min = max(0, int(vue_y))
                    colonne_max = min(MONDE_LARGEUR, int(vue_x + cellules_visibles(zoom)))
                    ligne_max = min(MONDE_HAUTEUR, int(vue_y + cellules_visibles(zoom)))

                    for y in range(ligne_min, ligne_max):
                        for x in range(colonne_min, colonne_max):
                            if random.random() < PROBA_VIE:
                                vivantes.add((x, y))

                # Démarrer ou arrêter la simulation
                elif evenement.key == pygame.K_RETURN:
                    en_pause = not en_pause

        # Déplacement de la vue avec les flèches
        touches = pygame.key.get_pressed()
        delta = horloge.tick(60) / 1000

        if touches[pygame.K_LEFT]:
            vue_x -= VITESSE_DEPLACEMENT * delta / zoom
        if touches[pygame.K_RIGHT]:
            vue_x += VITESSE_DEPLACEMENT * delta / zoom
        if touches[pygame.K_UP]:
            vue_y -= VITESSE_DEPLACEMENT * delta / zoom
        if touches[pygame.K_DOWN]:
            vue_y += VITESSE_DEPLACEMENT * delta / zoom

        # Détection des boutons de la souris maintenus
        boutons = pygame.mouse.get_pressed()

        if boutons[0] or boutons[2]:
            x, y = pygame.mouse.get_pos()

            # Passage des pixels de la fenêtre aux cellules du monde
            colonne = int(vue_x + x / zoom)
            ligne = int(vue_y + y / zoom)

            if 0 <= colonne < MONDE_LARGEUR and 0 <= ligne < MONDE_HAUTEUR:
                if boutons[0]:
                    vivantes.add((colonne, ligne))

                elif boutons[2]:
                    vivantes.discard((colonne, ligne))

        # On garde la vue dans le monde
        vue_x, vue_y = borner_vue(vue_x, vue_y, zoom)

        # Évolution automatique
        if not en_pause:
            temps_ecoule += delta

            if temps_ecoule >= INTERVALLE:
                vivantes = generation_suivante(vivantes)
                generation += 1
                temps_ecoule = 0

        # Affichage
        dessiner_grille(fenetre, vivantes, vue_x, vue_y, zoom)

        etat = "Pause" if en_pause else "En cours"
        nombre = int(cellules_visibles(zoom))
        pygame.display.set_caption(
            f"HighLife B36/S23 - Gen {generation} - {etat} - "
            f"{nombre} x {nombre} cellules visibles - Zoom x{zoom:.2f}"
        )

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()


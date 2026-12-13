# Créé par Eleve, le 11/10/2026 en Python 3.7

import os
import random
import pygame

# ---------- Configuration ----------
# Le monde est bien plus grand que ce que l'on voit au départ.
MONDE_LARGEUR = 2000
MONDE_HAUTEUR = 2000

# Cellules visibles au départ : 150 x 150
CELLULES_VISIBLES = 150

# Règles de Conway B3/S23 :
# une cellule morte naît avec 3 voisins,
# une cellule vivante survit avec 2 ou 3 voisins.
NAISSANCE = (3,)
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
BLEU = (90, 150, 255)
JAUNE = (255, 220, 80)

# ---------- Plateau binaire ----------
# Le monde est stocké en lignes d'entiers binaires : 8 bits par cellule.
# Avec 8 bits, on peut additionner les voisins (0 à 9) sans retenue, et
# chaque cellule occupe exactement un octet : le dessin est immédiat.
# Le calcul d'une génération ne dépend donc plus du nombre de cellules,
# ce qui rend les très gros motifs utilisables.
BITS_CELLULE = 8
BITS_LIGNE = BITS_CELLULE * MONDE_LARGEUR
MASQUE_LIGNE = (1 << BITS_LIGNE) - 1
MASQUE_CELLULE = (1 << BITS_CELLULE) - 1
DECALAGE_BORD = BITS_CELLULE * (MONDE_LARGEUR - 1)
MASQUE_CELLULES = sum(1 << (BITS_CELLULE * x) for x in range(MONDE_LARGEUR))

VOISINAGES = tuple(sorted(set(NAISSANCE) | set(SURVIE)))
NAISSANCE_SET = set(NAISSANCE)
SURVIE_SET = set(SURVIE)

TAILLE_LIGNE_OCTETS = BITS_LIGNE // 8

# À partir de ce zoom, on dessine chaque cellule à sa taille (pour la grille)
ZOOM_DESSIN_CELLULES = 4.0


# ---------- Motifs de base, au format RLE ----------

RLE_INTEGRES = {
    "Bloc": "x = 2, y = 2, rule = B3/S23\n2o$2o!",
    "Clignotant": "x = 3, y = 1, rule = B3/S23\n3o!",
    "Crapaud": "x = 4, y = 2, rule = B3/S23\nb3o$3o!",
    "Planeur": "x = 3, y = 3, rule = B3/S23\nbo$2bo$3o!",
    "Vaisseau LWSS": "x = 5, y = 4, rule = B3/S23\nbo2bo$o$o3bo$4o!",
    "Pulsar": (
        "x = 13, y = 13, rule = B3/S23\n"
        "2b3o3b3o2b$11b$o4bobo4bo$o4bobo4bo$o4bobo4bo$2b3o3b3o2b$11b$"
        "2b3o3b3o2b$o4bobo4bo$o4bobo4bo$o4bobo4bo$11b$2b3o3b3o2b!"
    ),
    "R-pentomino": "x = 3, y = 3, rule = B3/S23\nb2o$2o$bo!",
    "Canon de Gosper": (
        "x = 36, y = 9, rule = B3/S23\n"
        "24bo$22bobo$12b2o6b2o12b2o$11bo3bo4b2o12b2o$2o8bo5bo3b2o$"
        "2o8bo3bob2o4bobo$10bo5bo7bo$11bo3bo$12b2o!"
    ),
    "Gland": "x = 7, y = 3, rule = B3/S23\nbo5b$3bo3b$2o2b3o!",
}


def lire_rle(texte):
    """Transforme un texte RLE en ensemble de cellules (x, y).

    Retourne aussi False si le texte ne contient aucune cellule vivante.
    """
    lignes = []

    for ligne in texte.splitlines():
        ligne = ligne.strip()

        if not ligne or ligne.startswith("#"):
            continue

        # En-tête du type "x = 3, y = 3, rule = B3/S23"
        if "=" in ligne and ligne.lower().startswith("x"):
            continue

        lignes.append(ligne)

    corps = "".join(lignes)
    cellules = set()
    x = 0
    y = 0
    nombre = ""

    for caractere in corps:
        if caractere.isdigit():
            nombre += caractere
            continue

        n = int(nombre) if nombre else 1
        nombre = ""

        if caractere == "o" or caractere == "O":
            for i in range(n):
                cellules.add((x + i, y))
            x += n

        elif caractere == "b" or caractere == "B":
            x += n

        elif caractere == "$":
            y += n
            x = 0

        elif caractere == "!":
            break

    return cellules


def charger_motifs_integres():
    """Lit les motifs de base écrits en RLE."""
    motifs = {}

    for nom, rle in RLE_INTEGRES.items():
        cellules = lire_rle(rle)
        if cellules:
            motifs[nom] = cellules

    return motifs


MOTIFS = charger_motifs_integres()


def choisir_fichier_rle():
    """Ouvre la fenêtre de choix de fichier du système. Retourne un chemin ou None."""
    try:
        import tkinter
        from tkinter import filedialog

        racine = tkinter.Tk()
        racine.withdraw()
        chemin = filedialog.askopenfilename(
            title="Choisir un fichier de motif (.rle)",
            filetypes=[("Fichiers RLE", "*.rle"), ("Tous les fichiers", "*.*")]
        )
        racine.destroy()
        return chemin

    except Exception:
        return None


def importer_fichier_rle():
    """Demande un fichier RLE et retourne (nom, cellules) ou None."""
    chemin = choisir_fichier_rle()

    if not chemin:
        return None

    try:
        with open(chemin, "r", encoding="utf-8", errors="replace") as fichier:
            texte = fichier.read()
    except OSError:
        return None

    cellules = lire_rle(texte)

    if not cellules:
        return None

    return os.path.basename(chemin), cellules


# ---------- Fenêtre et vue ----------

def init_fenetre():
    """Initialise Pygame et crée la fenêtre."""
    pygame.init()
    pygame.font.init()
    fenetre = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
    pygame.display.set_caption("Jeu de la Vie")
    return fenetre


def creer_police():
    """Police pour la liste des motifs."""
    try:
        return pygame.font.SysFont("Arial", 16)
    except Exception:
        return pygame.font.Font(None, 18)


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


def position_souris(vue_x, vue_y, zoom):
    """Cellule du monde sous la souris, ou None si la souris est hors de la fenêtre."""
    x, y = pygame.mouse.get_pos()

    if not (0 <= x < WINDOW_SIZE and 0 <= y < WINDOW_SIZE):
        return None

    colonne = int(vue_x + x / zoom)
    ligne = int(vue_y + y / zoom)

    if 0 <= colonne < MONDE_LARGEUR and 0 <= ligne < MONDE_HAUTEUR:
        return colonne, ligne

    return None


def cellules_du_motif(motif, colonne, ligne):
    """Cellules du monde où poser le motif, centré sur le clic."""
    xs = [x for (x, _) in motif]
    ys = [y for (_, y) in motif]

    largeur = max(xs) - min(xs) + 1
    hauteur = max(ys) - min(ys) + 1

    decalage_x = colonne - (min(xs) + largeur // 2)
    decalage_y = ligne - (min(ys) + hauteur // 2)

    # On garde le motif entier dans le monde, même près d'un bord
    decalage_x = min(max(decalage_x, -min(xs)), MONDE_LARGEUR - 1 - max(xs))
    decalage_y = min(max(decalage_y, -min(ys)), MONDE_HAUTEUR - 1 - max(ys))

    return {(x + decalage_x, y + decalage_y) for (x, y) in motif}


def dessiner_cellules(fenetre, cellules, vue_x, vue_y, zoom, couleur,
                      colonne_min, ligne_min, colonne_max, ligne_max):
    """Dessine des cellules visibles avec la couleur donnée."""
    for (x, y) in cellules:
        if not (colonne_min <= x < colonne_max and ligne_min <= y < ligne_max):
            continue

        gauche = round((x - vue_x) * zoom)
        haut = round((y - vue_y) * zoom)
        largeur = max(1, round((x + 1 - vue_x) * zoom) - gauche)
        hauteur = max(1, round((y + 1 - vue_y) * zoom) - haut)

        pygame.draw.rect(fenetre, couleur, (gauche, haut, largeur, hauteur))


def dessiner_plateau(fenetre, plateau, vue_x, vue_y, zoom, couleur,
                     colonne_min, ligne_min, colonne_max, ligne_max):
    """Dessine les cellules vivantes du plateau, seulement dans la zone visible."""
    largeur_bits = BITS_CELLULE * (colonne_max - colonne_min)

    if largeur_bits <= 0:
        return

    masque_zone = (1 << largeur_bits) - 1
    decalage = BITS_CELLULE * colonne_min

    for y in range(ligne_min, ligne_max):
        ligne = (plateau[y] >> decalage) & masque_zone

        if not ligne:
            continue

        haut = round((y - vue_y) * zoom)
        hauteur = max(1, round((y + 1 - vue_y) * zoom) - haut)

        # On saute directement d'une cellule vivante à la suivante
        while ligne:
            bit = ligne & -ligne
            x = colonne_min + (bit.bit_length() - 1) // BITS_CELLULE
            gauche = round((x - vue_x) * zoom)
            largeur = max(1, round((x + 1 - vue_x) * zoom) - gauche)
            pygame.draw.rect(fenetre, couleur, (gauche, haut, largeur, hauteur))
            ligne ^= bit


def image_du_monde(plateau, colonne_min, colonne_max, ligne_min, ligne_max):
    """Image d'un pixel par cellule pour la partie visible du monde."""
    largeur = colonne_max - colonne_min
    hauteur = ligne_max - ligne_min

    morceaux = []

    for y in range(ligne_min, ligne_max):
        # 1 octet par cellule, puis on garde les colonnes visibles
        octets = plateau[y].to_bytes(TAILLE_LIGNE_OCTETS, "little")
        morceaux.append(octets[colonne_min:colonne_min + largeur])

    # 1 octet par cellule : 0 = noir, 1 = blanc
    image = pygame.image.frombuffer(b"".join(morceaux), (largeur, hauteur), "P")
    image.set_palette([NOIR, BLANC])
    return image.convert()


def dessiner_grille(fenetre, plateau, vue_x, vue_y, zoom, apercu=None):
    """Dessine les cellules vivantes, l'aperçu du motif et les lignes de la grille."""
    fenetre.fill(NOIR)

    nombre = cellules_visibles(zoom)

    # Partie du monde visible dans la fenêtre
    colonne_min = max(0, int(vue_x))
    ligne_min = max(0, int(vue_y))
    colonne_max = min(MONDE_LARGEUR, int(vue_x + nombre) + 1)
    ligne_max = min(MONDE_HAUTEUR, int(vue_y + nombre) + 1)

    if zoom >= ZOOM_DESSIN_CELLULES:
        # Vue rapprochée : une cellule = un rectangle, avec la grille
        dessiner_plateau(
            fenetre, plateau, vue_x, vue_y, zoom, BLANC,
            colonne_min, ligne_min, colonne_max, ligne_max
        )

        if apercu:
            dessiner_cellules(
                fenetre, apercu, vue_x, vue_y, zoom, BLEU,
                colonne_min, ligne_min, colonne_max, ligne_max
            )

        for x in range(colonne_min, colonne_max + 1):
            position = round((x - vue_x) * zoom)
            pygame.draw.line(fenetre, GRIS, (position, 0), (position, WINDOW_SIZE))

        for y in range(ligne_min, ligne_max + 1):
            position = round((y - vue_y) * zoom)
            pygame.draw.line(fenetre, GRIS, (0, position), (WINDOW_SIZE, position))

        return

    # Vue éloignée : on construit une image d'un pixel par cellule, puis on
    # l'agrandit ou la réduit. Le coût ne dépend plus du nombre de cellules.
    image = image_du_monde(plateau, colonne_min, colonne_max, ligne_min, ligne_max)

    gauche = round((colonne_min - vue_x) * zoom)
    haut = round((ligne_min - vue_y) * zoom)
    largeur = max(1, round((colonne_max - vue_x) * zoom) - gauche)
    hauteur = max(1, round((ligne_max - vue_y) * zoom) - haut)

    if zoom >= 1:
        grande = pygame.transform.scale(image, (largeur, hauteur))
    else:
        # Plusieurs cellules par pixel : on moyenne pour ne rien perdre,
        # puis on double la luminosité pour que les cellules isolées se voient
        grande = pygame.transform.smoothscale(image, (largeur, hauteur))
        grande.blit(grande, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    fenetre.blit(grande, (gauche, haut))

    # Aperçu du motif sous la souris
    if apercu:
        dessiner_cellules(
            fenetre, apercu, vue_x, vue_y, zoom, BLEU,
            colonne_min, ligne_min, colonne_max, ligne_max
        )


def dessiner_legende(fenetre, police, motif_actif):
    """Affiche la liste des motifs et les commandes."""
    lignes = []

    for numero, nom in enumerate(MOTIFS, start=1):
        lignes.append((f"{numero}  {nom}", nom == motif_actif[0] if motif_actif else False))

    lignes.append(("", False))
    lignes.append(("F  Importer un fichier .rle", False))
    lignes.append(("Clic gauche  Poser le motif", False))
    lignes.append(("Echap ou clic droit  Annuler", False))
    lignes.append(("H  Masquer l'aide", False))

    largeur = max(police.size(texte)[0] for texte, _ in lignes) + 16
    hauteur = len(lignes) * 20 + 12

    fond = pygame.Surface((largeur, hauteur), pygame.SRCALPHA)
    fond.fill((0, 0, 0, 160))
    fenetre.blit(fond, (8, 8))

    for i, (texte, actif) in enumerate(lignes):
        if not texte:
            continue

        couleur = JAUNE if actif else BLANC
        image = police.render(texte, True, couleur)
        fenetre.blit(image, (16, 14 + i * 20))


# ---------- Jeu de la vie ----------

def plateau_vide():
    """Plateau vide : une ligne de bits par ligne du monde."""
    return [0] * MONDE_HAUTEUR


def poser_cellules(plateau, cellules):
    """Ajoute des cellules (x, y) au plateau."""
    for (x, y) in cellules:
        plateau[y] |= 1 << (BITS_CELLULE * x)


def poser_cellule(plateau, x, y):
    """Ajoute une cellule (x, y) au plateau."""
    plateau[y] |= 1 << (BITS_CELLULE * x)


def effacer_cellule(plateau, x, y):
    """Enlève une cellule (x, y) du plateau."""
    plateau[y] &= ~(1 << (BITS_CELLULE * x))


def generation_suivante(plateau):
    """Calcule la génération suivante, ligne par ligne, avec des entiers binaires.

    Le coût ne dépend pas du nombre de cellules vivantes : un gros motif
    comme une machine de Turing reste fluide.
    """
    nouvelle = [0] * MONDE_HAUTEUR
    masque = MASQUE_CELLULES
    bord = DECALAGE_BORD

    for y in range(MONDE_HAUTEUR):
        haut = plateau[(y - 1) % MONDE_HAUTEUR]
        centre = plateau[y]
        bas = plateau[(y + 1) % MONDE_HAUTEUR]

        # Ligne inutile : ni elle ni ses voisines ne peuvent rien produire
        if haut == 0 and centre == 0 and bas == 0:
            continue

        # Somme verticale : 0 à 3 voisins par cellule, sans retenue
        somme = haut + centre + bas

        # Ajout des voisins de gauche et de droite, avec retour aux bords
        voisins = (
            somme
            + (((somme << BITS_CELLULE) & MASQUE_LIGNE) | (somme >> bord))
            + ((somme >> BITS_CELLULE) | ((somme & MASQUE_CELLULE) << bord))
        )

        # La somme comptait la cellule elle-même : on la retire
        voisins -= centre

        # Les 4 bits du nombre de voisins, cellule par cellule
        b0 = voisins & masque
        b1 = (voisins >> 1) & masque
        b2 = (voisins >> 2) & masque
        b3 = (voisins >> 3) & masque

        bits = (b0, b1, b2, b3)
        inverses = (masque ^ b0, masque ^ b1, masque ^ b2, masque ^ b3)

        naissances = 0
        survies = 0

        # Une cellule naît ou survit selon les règles choisies
        for valeur in VOISINAGES:
            m = bits[0] if valeur & 1 else inverses[0]
            m &= bits[1] if valeur & 2 else inverses[1]
            m &= bits[2] if valeur & 4 else inverses[2]
            m &= bits[3] if valeur & 8 else inverses[3]

            if valeur in NAISSANCE_SET:
                naissances |= m

            if valeur in SURVIE_SET:
                survies |= m

        # Naissances sur les cellules mortes, plus les cellules vivantes qui survivent
        nouvelle[y] = (naissances & (masque ^ centre)) | (survies & centre)

    return nouvelle


def main():
    fenetre = init_fenetre()
    police = creer_police()
    horloge = pygame.time.Clock()

    # Plateau du monde : une ligne de bits par ligne
    plateau = plateau_vide()
    vue_x, vue_y, zoom = vue_initiale()

    # Motif choisi : (nom, cellules) ou None
    motif_actif = None

    generation = 0
    temps_ecoule = 0
    en_pause = True
    en_cours = True
    afficher_aide = False

    # Numéro de version du monde : sert à savoir s'il faut redessiner
    version = 0
    signature_precedente = None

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

                # Quitter, ou annuler le motif en cours
                if evenement.key == pygame.K_ESCAPE:
                    if motif_actif:
                        motif_actif = None
                    else:
                        en_cours = False

                # Pause / reprise
                elif evenement.key == pygame.K_SPACE:
                    en_pause = not en_pause

                # Choix d'un motif de base (touches 1 à 9)
                elif pygame.K_1 <= evenement.key <= pygame.K_9:
                    numero = evenement.key - pygame.K_1

                    if numero < len(MOTIFS):
                        nom = list(MOTIFS)[numero]
                        motif_actif = (nom, MOTIFS[nom])

                # Afficher ou masquer l'aide
                elif evenement.key == pygame.K_h:
                    afficher_aide = not afficher_aide

                # Importer un fichier .rle
                elif evenement.key == pygame.K_f:
                    motif = importer_fichier_rle()

                    if motif:
                        motif_actif = motif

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
                    plateau = plateau_vide()
                    generation = 0
                    temps_ecoule = 0
                    en_pause = True
                    version += 1

                # Remplir au hasard la zone visible
                elif evenement.key == pygame.K_n:
                    colonne_min = max(0, int(vue_x))
                    ligne_min = max(0, int(vue_y))
                    colonne_max = min(MONDE_LARGEUR, int(vue_x + cellules_visibles(zoom)))
                    ligne_max = min(MONDE_HAUTEUR, int(vue_y + cellules_visibles(zoom)))

                    depart = {
                        (x, y)
                        for y in range(ligne_min, ligne_max)
                        for x in range(colonne_min, colonne_max)
                        if random.random() < PROBA_VIE
                    }
                    poser_cellules(plateau, depart)
                    version += 1

                # Démarrer ou arrêter la simulation
                elif evenement.key == pygame.K_RETURN:
                    en_pause = not en_pause

            elif evenement.type == pygame.MOUSEBUTTONDOWN:

                if evenement.button == 3 and motif_actif:
                    # Clic droit : on annule le motif
                    motif_actif = None

                elif evenement.button == 1 and motif_actif:
                    # Clic gauche : on pose le motif sous la souris
                    position = position_souris(vue_x, vue_y, zoom)

                    if position:
                        poser_cellules(plateau, cellules_du_motif(motif_actif[1], *position))
                        version += 1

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

        # Détection des boutons de la souris maintenus, pour dessiner à main levée
        boutons = pygame.mouse.get_pressed()

        if not motif_actif and (boutons[0] or boutons[2]):
            position = position_souris(vue_x, vue_y, zoom)

            if position:
                if boutons[0]:
                    poser_cellule(plateau, *position)
                    version += 1

                elif boutons[2]:
                    effacer_cellule(plateau, *position)
                    version += 1

        # On garde la vue dans le monde
        vue_x, vue_y = borner_vue(vue_x, vue_y, zoom)

        # Évolution automatique
        if not en_pause:
            temps_ecoule += delta

            if temps_ecoule >= INTERVALLE:
                plateau = generation_suivante(plateau)
                generation += 1
                temps_ecoule = 0
                version += 1

        # Aperçu du motif sous la souris
        apercu = None

        if motif_actif:
            position = position_souris(vue_x, vue_y, zoom)

            if position:
                apercu = cellules_du_motif(motif_actif[1], *position)

        # Affichage : on redessine seulement quand l'image change
        signature = (
            version, vue_x, vue_y, zoom, apercu, afficher_aide,
            motif_actif[0] if motif_actif else None, pygame.mouse.get_pos()
        )

        if signature != signature_precedente:
            dessiner_grille(fenetre, plateau, vue_x, vue_y, zoom, apercu)

            if afficher_aide:
                dessiner_legende(fenetre, police, motif_actif)

            pygame.display.flip()
            signature_precedente = signature

        etat = "Pause" if en_pause else "En cours"
        nombre = int(cellules_visibles(zoom))
        titre = (
            f"Jeu de la Vie - Conway B3/S23 - Gen {generation} - {etat} - "
            f"{nombre} x {nombre} cellules visibles - Zoom x{zoom:.2f} - H = aide"
        )

        if motif_actif:
            titre += f" - Motif : {motif_actif[0]}"

        pygame.display.set_caption(titre)

    pygame.quit()


if __name__ == "__main__":
    main()

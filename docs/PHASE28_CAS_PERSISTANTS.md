# Phase 28 · Faux positifs persistants sur Frag6

**Sur Frag6-1 et Frag6-2, 92 697 des 163 329 faux positifs initiaux (56,75 %) résistent à tous les contrôles testés.** Ces pixels dépassent le seuil de 0,221 sur les quatre grilles de calcul et restent hors du tracé pour chacune des 4 225 translations de ±32 pixels natifs par axe. Ils se regroupent en trois amas. Tous touchent le bord du cœur analysé. Le cadrage peut donc tronquer leur étendue.

## Sensibilité à la marge

Chaque colonne compte des pixels du modèle. La première condition exclut tout pixel pouvant rencontrer le tracé pour au moins un déplacement autorisé. La seconde impose aussi l’accord des quatre grilles. Le pourcentage prend pour dénominateur les 163 329 faux positifs initiaux des deux zones.

| Marge par axe | Toujours hors tracé | Dont positifs sur quatre grilles | Part initiale |
|---|---:|---:|---:|
| 0 px | 163 329 | 137 432 | 84,14 % |
| 4 px | 155 657 | 131 310 | 80,40 % |
| 8 px | 148 677 | 125 812 | 77,03 % |
| 16 px | 136 157 | 115 074 | 70,46 % |
| 32 px | 112 501 | 92 697 | 56,75 % |

La [phase 27](PHASE27_RECALAGE_IR.md) mesurait un bilan net pour un déplacement commun. Ici chaque pixel peut rencontrer le tracé à un déplacement différent. Les deux mesures répondent à des questions distinctes. Sur les 18 autres zones, 4 256 des 32 131 faux positifs (13,25 %) satisfont les deux conditions à ±32 pixels. Tous proviennent de Frag6-3. Sur les 20 zones réunies, la proportion atteint 96 953 sur 195 460 (49,60 %).

## Index pour la revue visuelle

Les coordonnées natives du fragment commencent à zéro. Le point indiqué maximise le plus faible des quatre scores dans la composante. Les boîtes du [fichier de résultats](validation/phase28-eval.json) utilisent les coordonnées locales du cœur de 640 × 640, dans l’ordre ligne et colonne de début puis ligne et colonne de fin exclues.

| Zone | Pixels | Part du masque persistant de la zone | Ligne | Colonne | Score minimal au point |
|---|---:|---:|---:|---:|---:|
| Frag6-1 | 57 650 | 88,39 % | 5 893 | 3 870 | 0,887 |
| Frag6-1 | 7 575 | 11,61 % | 6 330 | 3 947 | 0,538 |
| Frag6-2 | 27 472 | 100 % | 6 173 | 5 760 | 0,907 |
| Frag6-3 | 4 256 | 100 % | 1 218 | 4 450 | 0,268 |

Ces quatre composantes à huit voisins dépassent toutes le minimum de 256 pixels. Les pixels voisins sont corrélés et certains partagent une même coordonnée native. Les annotations peuvent omettre de l’encre. Les déformations locales et les translations plus grandes restent possibles. L’échantillon est rétrospectif et concentré sur un seul fragment. Aucun apprentissage n’a été réalisé.

**Suite proposée.** Recentrer des fenêtres élargies sur les trois amas principaux et vérifier leur continuité hors du cadrage initial. Faire examiner les correspondances scanner et infrarouge avant toute attribution d’étiquette négative.

## Reproduction

[Protocole](validation/phase28-protocol.md) dans 054ff9b, [calcul](validation/phase28.py) et [tests](../tests/test_phase28.py) dans a2f45c3. Depuis la racine du dépôt, avec les cartes locales des phases 24 et 26, lancer `python docs/validation/phase28.py <data>` en remplaçant `<data>` par le dossier historique des annotations. Les empreintes des cartes et du tracé sont contrôlées. Les votes à marge nulle concordent avec la phase 26. La distance de Chebyshev et les sommes rectangulaires donnent les mêmes masques aux cinq marges dans les vingt zones. La suite standard compte 388 réussites, 13 tests ignorés et 8 désélectionnés.

Ouvrir le [tableau interactif](Diagnostic-Phase28.html) localement après téléchargement. Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084).

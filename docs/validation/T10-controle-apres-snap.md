# T10 : contrôler un segment après `tifxyz_snap`

Protocole figé le 22 décembre 2026, avant toute mesure sur données réelles. Script :
[`T10_check_after_snap.py`](T10_check_after_snap.py). Suite de la
[comparaison des deux outils](T10-comparaison-tifxyz-snap-protocole.md), où `tifxyz_snap` corrige mieux.

## Question

Quand `tifxyz_snap` laisse une partie du segment mal placée, la carte T10 la signale-t-elle, mieux que
ce que `tifxyz_snap` indique déjà lui-même ?

## Échantillon

Même volume que la comparaison (`20250804134230`, PHerc0814). Les 9 segments au pas de 20 voxels
qu'elle avait écartés pour leur taille (plus de 60 000 points valides). Ils ont servi à la campagne
T10 du 22 novembre, mais jamais avec `tifxyz_snap`. Sur chacun, une fenêtre de 64 × 96 points (96 tuiles) :
celle qui compte le plus de points valides, la première en cas d'égalité.

## Erreurs imposées

La fenêtre est découpée en 6 blocs de 4 × 4 tuiles. Chaque bloc est déplacé le long des normales,
avec une transition progressive sur ses bords. Les amplitudes −90, −60, −30, 30, 60 et 90 µm sont
réparties au hasard entre les 6 blocs. Deux tirages par segment, graines 0 et 1.

`tifxyz_snap` (mode par défaut) corrige la fenêtre publiée, qui sert de **référence**, puis chaque
version déplacée. L'erreur d'une tuile est la médiane de l'écart à la référence le long des normales.
Une tuile est **mal placée** au-delà de 25 µm.

Ne comptent que les tuiles où la référence est crédible : fiabilité T10 d'au moins 3 et dérive d'au
plus 30 µm. La référence reste le résultat d'un outil, pas une vérité terrain.

## Signaux comparés

- **T10** : le plus grand de |dérive| / 30 µm et 3 / fiabilité, sur la surface corrigée. Au-dessus de 1, la
  tuile est dans une zone à relire avec les réglages par défaut. Une tuile sans feuille passe en tête.
- **Référence S1** : part des nœuds de la tuile où `tifxyz_snap` ne trouve pas sa cible après correction.
- **Référence S2** : déplacement médian appliqué par `tifxyz_snap` dans la tuile, en valeur absolue.

## Contrôle synthétique préalable

Essai du script sur un seul CT synthétique, avec des feuilles espacées de 112 µm : AUC de 0,74 pour
T10, 0,61 pour S1 et 0,55 pour S2. T10 signale 6 erreurs sur 12 entre 25 et 50 µm, mais 1 sur 25
au-delà de 75 µm : une surface posée sur la feuille voisine lui paraît bien placée. Cette limite est
attendue sur les données réelles.

## Règle de décision

Un segment est évaluable s'il a au moins 5 tuiles mal placées et 5 bien placées, deux tirages réunis.
Il faut au moins 7 segments évaluables, sinon l'essai n'est pas concluant. T10 est déclaré utile après
`tifxyz_snap` si les deux conditions sont remplies :

1. relire les 20 % de tuiles les plus suspectes selon T10 retrouve au moins 40 % des tuiles mal
   placées, en médiane des segments (le hasard en retrouve 20 %) ;
2. l'AUC de T10 dépasse celles de S1 **et** de S2 sur au moins 7 segments.

Rapportés sans seuil : précision et rappel des zones à relire, rappel selon la taille de l'erreur (25 à
50, 50 à 75, plus de 75 µm), part de tuiles signalées sur la référence. Après les mesures, ni
l'échantillon, ni les réglages, ni la règle ne changent. Un échec d'exécution est rapporté.

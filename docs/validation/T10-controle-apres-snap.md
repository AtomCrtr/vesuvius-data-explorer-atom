# T10 : contrôler un segment après `tifxyz_snap`

Protocole figé le 22 décembre 2026, avant toute mesure sur données réelles.
**Conclusion : T10 n'est pas déclaré utile après `tifxyz_snap`** ([résultats](#résultats-22-décembre-2026)). Script :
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

## Résultats (22 décembre 2026)

**L'essai est concluant et négatif.** Les 9 segments sont évaluables et ont tourné sans erreur.

1. Critère 1, rempli : relire 20 % des tuiles selon T10 retrouve 43 % des tuiles mal placées (seuil : 40 %).
2. Critère 2, **non rempli** : T10 dépasse S1 et S2 sur 3 segments (seuil : 7).

L'indice S1, tiré de `tifxyz_snap` lui-même, fait au moins aussi bien : AUC médiane de
0,82 contre 0,79 pour T10, et 46 % des erreurs retrouvées avec le même budget.

| Segment | Tuiles | Mal placées | AUC T10 | AUC S1 | AUC S2 | Retrouvées à 20 %, T10 / S1 (%) | Signalements justes |
|---|---:|---:|---:|---:|---:|---|---:|
| 20250925161630 | 186 | 54 | 0,80 | 0,83 | 0,36 | 43 / 50 | 17 sur 18 |
| 20250925182632 | 190 | 61 | 0,83 | 0,80 | 0,28 | 48 / 44 | 28 sur 37 |
| 20250925204843 | 180 | 50 | 0,79 | 0,83 | 0,29 | 42 / 46 | 17 sur 28 |
| 20250926051122 | 188 | 48 | 0,74 | 0,81 | 0,41 | 45 / 47 | 9 sur 18 |
| 20250926165636 | 166 | 46 | 0,79 | 0,81 | 0,35 | 46 / 43 | 18 sur 28 |
| 20250926203608 | 170 | 54 | 0,75 | 0,73 | 0,38 | 43 / 28 | 23 sur 34 |
| 20250928235953 | 192 | 57 | 0,87 | 0,82 | 0,35 | 55 / 48 | 25 sur 28 |
| 20250930083742 | 172 | 44 | 0,78 | 0,83 | 0,30 | 40 / 53 | 12 sur 17 |
| 20251001060526 | 176 | 50 | 0,82 | 0,84 | 0,31 | 42 / 42 | 19 sur 28 |

**Zones à relire, réglages par défaut.** 168 sur 236 (71 %) des tuiles signalées sont mal placées, contre
29 % de l'ensemble. Mais seules 168 sur 464 (36 %) des tuiles mal placées sont signalées. Selon l'erreur :
49 sur 183 (27 %) entre 25 et 50 µm, 49 sur 128 (38 %) entre 50 et 75 µm, 70 sur 153 (46 %) au-delà. Sur la
référence, T10 signale 3,2 % des tuiles en médiane.

**Piste, analyse décidée après coup.** En additionnant les rangs de T10 et de S1, l'AUC médiane est de
0,84 et dépasse celle de chaque signal seul sur 7 segments sur 9 ; 48 % des erreurs sont
retrouvées à 20 %. Cela n'est pas une validation : il faudrait un nouveau protocole et d'autres données.

**Limites.** Erreurs imposées, donc peut-être différentes des erreurs réelles ; un seul volume ; une
référence issue de `tifxyz_snap` et filtrée par T10 ; le suréchantillonnage de la comparaison
précédente. S2 classe à l'envers : `tifxyz_snap` déplace moins les tuiles qu'il ne sait pas corriger.

Données : [t10-controle-apres-snap.json](t10-controle-apres-snap.json).

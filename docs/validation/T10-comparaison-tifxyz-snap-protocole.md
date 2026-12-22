# T10 : protocole de comparaison avec `tifxyz_snap`

Figé le 22 décembre 2026, avant toute mesure. Script : [`T10_compare_snap.py`](T10_compare_snap.py).

## Question

Sur les mêmes segments publiés et le même CT, laquelle des deux corrections place le segment à une
profondeur plus régulière dans sa feuille ?

## Outils

- **T10** : `vesuvius-qc carte --recaler`, réglages par défaut.
- **ScrollFiesta** : [`tifxyz_snap`](https://github.com/Hob3rMallow/scrollfiesta_public), commit
  `2eff02240fb131f8248ebc43079235ca980cd57f`, compilé depuis `src/`, en deux modes : par défaut
  (bord recto) et `--midline` (milieu de la feuille). Paramètres déduits par l'outil lui-même.

## Échantillon

Volume `20250804134230` de PHerc0814 (9,362 µm), qui est la résolution de réglage de `tifxyz_snap`.
Tous les segments publiés non remplacés, au pas de 20 voxels, qui comptent **au plus 60 000 points
valides** (limite de mémoire et de temps) : 9 segments sur 19. Plusieurs petits segments peuvent
couvrir la même surface : ils ne forment pas 9 mesures indépendantes.

## Adaptation nécessaire

`tifxyz_snap` attend un nœud par voxel. Chaque segment est donc suréchantillonné 20 fois par
interpolation bilinéaire, corrigé, puis relu aux nœuds d'origine. Les colonnes sont inversées
si la normale « vers l'intérieur » de l'outil s'éloigne en majorité du centre du volume. Ce n'est pas
son usage natif : un mauvais résultat pourrait venir de cette adaptation.

## Mesures

Les deux outils visent des profondeurs différentes. Un décalage constant ne compte donc pas comme
une erreur : on mesure la **dispersion** de la profondeur autour de sa médiane, par segment, avec
deux instruments. Chacun est lié à l'un des outils et peut l'avantager.

- **A, carte T10** : médiane de |décalage − médiane|, en µm, sur les tuiles fiables du segment
  publié qui sont mesurées dans toutes les variantes.
- **B, `tifxyz_snap`** : écart interquartile du décalage au bord recto, en µm, mesuré avant
  déplacement par l'outil sur chaque variante suréchantillonnée, avec les paramètres du segment
  publié.

Également rapportés, sans seuil : A sur les tuiles dont la dérive publiée dépasse 25 µm,
déplacement médian et maximal, part des points déplacés, marche entre points voisins, durée.

**Contrôle de fonctionnement.** Le script rapporte la part de nœuds pour lesquels `tifxyz_snap` trouve
sa cible (`first.supported`), pour chaque mode. Sous 20 % sur un segment, l'exécution est dite inopérante : le segment
ne compte ni pour ni contre, et la comparaison n'est concluante que s'il reste au moins 7 segments.

## Contrôle synthétique préalable

Le script a été essayé sur un CT synthétique avant toute donnée réelle. Avec des feuilles toutes
identiques, `tifxyz_snap` déduit un seuil de contour que rien n'atteint et ne déplace aucun point.
C'est ce qui a motivé le contrôle ci-dessus.
Avec des feuilles d'épaisseur et de contraste variables, il fonctionne et réduit la dispersion plus
que T10 avec les deux instruments (A : 2,3 et 1,9 µm contre 10,8 µm).

## Règle de décision

Un outil est déclaré meilleur qu'un autre seulement si sa dispersion est plus faible **avec les deux
instruments**, chacun sur au moins 7 segments. Sinon, la comparaison ne les départage pas.
La même règle dit si chaque outil améliore le segment publié.

Interdit après les mesures : changer de segments, de réglages, d'instrument ou de règle. Un échec
d'exécution est rapporté et compte contre la variante concernée.

## Précision d'exécution, ajoutée avant tout résultat

La mesure B ne lit que la première mesure de `tifxyz_snap`, faite avant tout déplacement. Elle
utilise une compilation limitée à une itération (`TXR_OUTER_ITERS` et `TXR_PCG_MAX_ITERS` à 1).
Sur le segment `20260226110425`, elle donne exactement les mêmes valeurs que le binaire complet. Les
corrections comparées viennent toujours du binaire complet. Les quatre variantes, segment publié
compris, sont mesurées avec le même fichier de paramètres.

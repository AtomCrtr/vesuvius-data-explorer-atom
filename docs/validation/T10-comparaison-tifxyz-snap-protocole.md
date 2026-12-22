# T10 : comparaison avec `tifxyz_snap`

Protocole figé le 22 décembre 2026, avant toute mesure sur données réelles. [Résultats](#résultats-22-décembre-2026) en fin de page. Script : [`T10_compare_snap.py`](T10_compare_snap.py).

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

## Résultats (22 décembre 2026)

**`tifxyz_snap`, dans son mode par défaut, fait mieux que T10 : 9 segments sur 9 avec les deux
instruments.** T10 améliore le segment publié 9 fois sur 9 avec les deux instruments, mais très peu
selon l'instrument B. Les 9 segments ont tourné sans erreur.

| Médiane des 9 segments | Publié | T10 | `tifxyz_snap` | `--midline` |
|---|---:|---:|---:|---:|
| A, dispersion (µm) | 12,6 | 4,7 | **1,7** | 5,5 |
| A, tuiles dérivées de plus de 25 µm (µm) | 32,2 | 10,7 | **2,2** | 17,3 |
| B, écart interquartile (µm) | 32,6 | 31,1 | **16,7** | 28,5 |
| Fiabilité de la carte T10 | 4,3 | 4,3 | **8,6** | 4,4 |
| Points déplacés | 0 % | 41 % | 97 % | 65 % |
| Déplacement maximal (µm) | 0 | 44,7 | 37,4 | 37,0 |
| Écart de déplacement entre voisins, 95e centile (µm) | 0 | **4,6** | 40,8 | 18,5 |

Par segment, dans l'ordre publié / T10 / `tifxyz_snap` / `--midline` :

| Segment | Tuiles | A (µm) | B (µm) | Cible trouvée, défaut / `--midline` (%) |
|---|---:|---|---|---|
| 20250925212701 | 263 | 12,6 / 5,1 / 1,6 / 5,5 | 32,3 / 31,3 / 16,1 / 28,5 | 62,1 / 21,2 |
| 20250925222237 | 423 | 10,6 / 4,7 / 1,6 / 6,5 | 31,6 / 30,9 / 16,7 / 29,0 | 62,8 / 20,6 |
| 20250928235954 | 121 | 11,3 / 4,1 / 1,5 / 3,4 | 32,6 / 30,2 / 14,9 / 26,0 | 60,0 / 23,9 |
| 20250929040153 | 319 | 11,8 / 4,6 / 1,7 / 5,4 | 31,6 / 30,3 / 15,8 / 28,2 | 60,5 / 20,0 |
| 20260225160055 | 54 | 12,3 / 4,7 / 1,7 / 3,6 | 31,6 / 30,2 / 17,6 / 27,1 | 43,2 / 15,6 |
| 20260226110425 | 108 | 13,1 / 5,6 / 1,6 / 4,6 | 33,2 / 31,1 / 16,1 / 27,4 | 55,9 / 21,3 |
| 20260226113324 | 74 | 13,0 / 3,2 / 1,7 / 6,5 | 35,3 / 33,6 / 18,6 / 30,7 | 58,2 / 21,4 |
| 20260226121302 | 89 | 14,9 / 5,8 / 1,9 / 8,1 | 34,4 / 33,4 / 18,8 / 31,0 | 56,8 / 19,0 |
| 20260226123353 | 66 | 14,6 / 3,2 / 2,3 / 7,2 | 33,3 / 32,5 / 19,4 / 30,8 | 47,0 / 14,0 |

**Mode `--midline` : pas de conclusion.** Il trouve sa cible sur moins de 20 % des nœuds dans
4 segments, exclus par le protocole (19,99 % arrondis à 20,0 pour `20250929040153`). Il en reste 5, sous
le minimum de 7.

**Durée.** T10 corrige un segment en 2 à 10 s, `tifxyz_snap` en 4 à 20 min. L'écart est gonflé par le
suréchantillonnage, qui donne 400 fois plus de nœuds à traiter. Les durées sont indicatives : deux
segments tournaient en parallèle, sauf le dernier.

**Déroulement.** Le calcul a été arrêté par la limite de temps de la machine après 8 segments. Le
neuvième a été relancé depuis le début, avec le même script et les mêmes réglages.

**Limites.** Un seul rouleau et un seul volume ; des segments qui peuvent couvrir la même surface ;
aucune mesure de l'effet sur l'encre. L'écart de 40,8 µm entre voisins, distants d'environ 187 µm,
montre que `tifxyz_snap` suit des variations bien plus locales que T10. Cette comparaison ne dit pas
si c'est un relief réel ou du bruit.

Données : [t10-comparaison-tifxyz-snap.json](t10-comparaison-tifxyz-snap.json).

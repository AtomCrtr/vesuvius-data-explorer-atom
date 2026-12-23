# Combiner `argus-v3` et `reader-v4` pour réduire les fausses traces d'encre

Protocole écrit le 23 décembre 2026, avant tout calcul de combinaison. Il est figé dans un commit avec le résultat du
réglage, avant toute lecture des segments jugés. Script :
[`ink_models_combined.py`](ink_models_combined.py). Suite de la
[comparaison des quatre modèles](ENCRE-comparaison-modeles-9um.md).

## Question

À 80 % de l'encre retrouvée, `argus-v3` marque encore environ 30 % du papyrus vierge. `reader-v4` dessine l'encre
autrement, en traits fins. Leur combinaison marque-t-elle moins de papyrus vierge qu'`argus-v3` seul ?

## Méthode

Mêmes cartes publiées, même grille, même référence et même contrôle d'alignement que la comparaison. Dans chaque
segment, chaque carte est convertie en rangs entre 0 et 1, pour que les deux échelles soient comparables. La
référence n'intervient pas dans cette conversion.

**Candidates** : moyenne des rangs avec un poids de 0,3, 0,5, 0,7 ou 0,9 pour `argus-v3` ; minimum des deux rangs ;
moyenne géométrique.

**Réglage.** La candidate retenue est celle qui a la plus basse médiane de papyrus vierge marqué sur les segments
**vus à l'entraînement** de PHerc0009B, PHerc0343P et PHerc0814. Elle est inscrite dans ce document, dans un commit,
avant le passage sur les segments jugés.

**Verdict.** Un seul passage de la candidate retenue sur les segments jugés de la comparaison, absents de
l'entraînement des modèles. Leurs scores par modèle sont déjà connus ; aucun score de combinaison ne l'est.

## Règle de décision

Score principal : part du papyrus vierge marquée quand 80 % de l'encre est retrouvée. La combinaison est comparée à
`argus-v3` seul.

- **Utile** : part plus basse sur au moins 10 segments sur 12 (10 sur 11, 9 sur 10, 8 sur 9) et baisse médiane d'au
  moins 3 points.
- **Régulière mais faible** : même nombre de segments, baisse plus petite.
- **Non démontrée** : tous les autres cas. Il faut au moins 9 segments.

Témoins, rapportés sans seuil :

- la même combinaison avec `reader-v3` à la place de `reader-v4`, pour voir si `reader-v4` apporte quelque chose de propre ;
- `argus-v3` seul, lissé (gaussienne d'une case), pour voir si un simple lissage suffit.

Aussi rapportés : AUC et précision moyenne. Rien ne change après le passage sur les segments jugés.

## Limites connues d'avance

- Celles de la comparaison : la référence est la sortie d'un modèle, à traits épais.
- Le réglage se fait sur des segments où les deux modèles ont vu le corrigé : il peut être mal adapté aux autres.
- `argus-v3`, `reader-v3` et `reader-v4` partagent leurs segments d'entraînement : leurs erreurs peuvent se ressembler.

## Réglage (23 décembre 2026)

Sur les 28 segments vus à l'entraînement :

| Carte | Papyrus vierge marqué, médiane | AUC médiane |
|---|---:|---:|
| `argus-v3` seul | 32,5 % | 0,826 |
| `reader-v4` seul | 40,4 % | 0,791 |
| minimum | 34,5 % | 0,820 |
| moyenne géométrique | 32,4 % | 0,825 |
| moyenne, poids 0,3 pour `argus-v3` | 34,8 % | 0,817 |
| moyenne, poids 0,5 pour `argus-v3` | 32,1 % | 0,826 |
| moyenne, poids 0,7 pour `argus-v3` | 31,1 % | 0,829 |
| moyenne, poids 0,9 pour `argus-v3` | 31,3 % | 0,828 |

**Candidate retenue par la règle : moyenne des rangs, poids 0,7 pour `argus-v3`.**

Un premier réglage comptait plusieurs fois des segments que le catalogue liste en double, et désignait le poids 0,9. Il a été
corrigé puis refait en entier avant toute lecture des segments jugés.

## Résultats (23 décembre 2026)

**L'effet est régulier mais trop faible pour être utile.** La combinaison marque moins de papyrus vierge qu'`argus-v3` seul
sur 11 segments sur 12, mais la baisse médiane n'est que de 0,7 point (3 points étaient requis).

| Carte | Papyrus vierge marqué, médiane | Segments où elle fait mieux qu'`argus-v3` | Baisse médiane | AUC | Précision moyenne |
|---|---:|---:|---:|---:|---:|
| `argus-v3` seul | 30,2 % | – | – | 0,838 | 0,586 |
| **`argus-v3` + `reader-v4`** | 29,9 % | 11 sur 12 | 0,7 point | 0,837 | 0,591 |
| Témoin : `argus-v3` + `reader-v3` | 29,5 % | 9 sur 12 | 0,5 point | 0,839 | 0,590 |
| Témoin : `argus-v3` lissé | 30,1 % | 11 sur 12 | 0,4 point | 0,839 | 0,590 |

Papyrus vierge marqué (%), par segment :

| Rouleau | Segment | `argus-v3` | Combinaison | Avec `reader-v3` | `argus-v3` lissé |
|---|---|---:|---:|---:|---:|
| PHerc0009B | 20250510172639 | 47,3 | 40,4 | 43,1 | 40,4 |
| PHerc0009B | 20250919125754 | 12,2 | 11,6 | 12,2 | 12,1 |
| PHerc0009B | 20250919133208 | 26,3 | 25,9 | 26,0 | 26,1 |
| PHerc0009B | 20250919140325 | 34,7 | 33,9 | 33,7 | 34,2 |
| PHerc0343P | 20250905172054 | 53,1 | 46,1 | 47,7 | 47,5 |
| PHerc0814 | 20250928235953 | 38,0 | 37,9 | 37,6 | 37,8 |
| PHerc0814 | 20250929040153 | 30,1 | 29,0 | 29,1 | 29,8 |
| PHerc0814 | 20250930083742 | 30,3 | 30,8 | 29,8 | 30,4 |
| PHerc0814 | 20251001060526 | 38,7 | 38,2 | 38,2 | 38,3 |
| PHerc0841 | 20260220213127 | 19,5 | 18,3 | 19,6 | 19,1 |
| PHerc0841 | 20260220214732 | 19,4 | 18,7 | 19,7 | 19,1 |
| PHerc0841 | 20260221022814 | 29,2 | 28,1 | 29,2 | 28,5 |

- **`reader-v4` n'apporte presque rien de propre.** Un simple lissage d'`argus-v3` gagne aussi sur 11 segments sur 12, avec
  une baisse médiane de 0,4 point.
- **Les deux plus fortes baisses** (6,9 et 7,1 points) sont sur les deux segments où `argus-v3` va le plus mal. Le lissage
  y obtient presque autant. Deux segments ne suffisent pas pour en tirer une règle.
- **Les fausses traces sont donc largement communes aux deux modèles.** C'est cohérent avec leurs segments d'entraînement communs.

## Conclusion

Garder `argus-v3` seul : plus simple, et presque aussi bon. D'autres moyennes de ces cartes ont peu de chances de changer
le résultat, car les six candidates du réglage étaient au mieux à 1,3 point d'`argus-v3`.

Une part des « fausses traces » peut aussi être de l'encre réelle que la référence manque, puisqu'elle vient d'un modèle.
Cet essai ne permet pas de le dire.

Données : [encre-combinaison-argus-reader.json](encre-combinaison-argus-reader.json).

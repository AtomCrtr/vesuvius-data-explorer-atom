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

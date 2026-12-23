# Comparaison de quatre modèles d'encre à 9 µm

Protocole figé le 23 décembre 2026, avant tout calcul de score sur les segments jugés. Script :
[`ink_models_9um.py`](ink_models_9um.py).

## Question

Lequel des quatre modèles publiés retrouve le mieux, sur un scan à 8–9 µm, l'encre détectée sur un scan plus fin ?

| Modèle | Auteur | Entraînement, d'après les fiches |
|---|---|---|
| `ink_9um` (hybrid3d2d, graine 43, étape 20 000) | équipe du Challenge | PHerc0139, 1667, Paris 4 et un segment de PHerc0814 (46527) |
| [`reader-v3`](https://github.com/DomRusso2/reader-v3) | D. Russo | les précédents et 70 segments de PHerc0139, 0814, 0500P2, 0009B, 0343P, 0172 |
| [`reader-v4`](https://github.com/DomRusso2/reader-v4) | D. Russo | mêmes segments que `reader-v3`, encre réduite à des traits fins |
| [`argus-v3`](https://huggingface.co/ruiconte/argus-v3) | ruiconte | `reader-v3` réentraîné sur les mêmes 70 segments, et sur des rendus de scans fins |

Les cartes comparées sont celles que le Challenge publie, sur les mêmes volumes de surface. Rien n'est recalculé.

## Le piège : des modèles entraînés sur le corrigé

Les étiquettes de `reader-v3`, de `reader-v4` et d'`argus-v3` viennent des cartes du modèle à 2,2–2,4 µm
([jeu d'étiquettes](https://huggingface.co/datasets/domenicor046/reader-v2-labels)), soit la référence utilisée ici.
Sur ces segments, la comparaison serait faussée. Le verdict porte donc **seulement** sur les segments absents
du manifeste et de la configuration publiés :

| Rouleau | Segments jugés |
|---|---|
| PHerc0841, jamais vu par aucun modèle | 20260220213127, 20260220214732, 20260221022814 |
| PHerc0009B | 20250510172639, 20250919125754, 20250919133208, 20250919140325 |
| PHerc0343P | 20250904233748, 20250905172054 |
| PHerc0814 | 20250928235953, 20250929040153, 20250930083742, 20251001060526 |

## Mesure

Les cartes sont ramenées à une grille commune, une case valant 5 pixels de la carte à 9 µm (environ 45 µm).
Case d'**encre** : référence au-dessus de 127 sur 255. Case **sans encre** : entre 6 et 79. Les autres sont ignorées,
comme celles où l'un des quatre modèles n'a pas de valeur.

Score principal : AUC, par segment. Aussi rapportés, sans seuil : précision moyenne, et part de papyrus sans encre
marquée comme encre quand 80 % de l'encre est retrouvée.

Contrôle d'alignement : la moyenne des quatre cartes doit être la mieux corrélée à la référence pour un décalage
d'au plus 2 cases. Sinon le segment est exclu et signalé. Ce contrôle ne favorise aucun modèle.

## Règle de décision

Pour chaque paire, A **bat** B si son AUC est plus haute sur au moins 11 segments sur 13 (10 sur 12, 10 sur 11,
9 sur 10, 8 sur 9) et si l'écart médian atteint 0,02. Avec le bon compte de segments mais un écart plus petit,
l'avantage est **régulier mais faible**. Sinon, les deux ne sont **pas départagés**. Il faut au moins 9 segments.

Rapportés sans seuil : la médiane par rouleau, et l'écart des trois modèles communautaires avec `ink_9um` sur les
segments vus à l'entraînement, comparé aux segments jugés. Sur PHerc0814, les scores sont aussi donnés contre la
carte à 1,1 µm, qui n'a pas servi d'étiquette. Rien ne change après les mesures.

## Limites connues d'avance

- La référence est la sortie d'un modèle, pas une lecture humaine. Les trois modèles communautaires ont appris à
  l'imiter, même si ce n'est pas sur ces segments : cela peut les avantager face à `ink_9um`.
- `reader-v4` vise des traits fins, alors que la référence a des traits épais : l'AUC peut le pénaliser.
- Des segments d'un même rouleau peuvent se recouvrir, y compris avec un segment d'entraînement. Seul PHerc0841
  est entièrement neuf, avec 3 segments.
- Les provenances sont déclarées par les auteurs, non vérifiées. Six paires sont testées sans correction.
- Des scores voisins ne disent rien de la lisibilité des lettres.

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

## Résultats (23 décembre 2026)

**Les trois modèles communautaires battent nettement `ink_9um`, et `argus-v3` arrive en tête, de peu.** 12 segments
sont mesurés. PHerc0343P 20250904233748 est exclu par le contrôle d'alignement (3 cases de décalage).

| Paire | Segments gagnés | Écart médian d'AUC | Verdict |
|---|---:|---:|---|
| `reader-v3` contre `ink_9um` | 12 sur 12 | +0,172 | bat |
| `reader-v4` contre `ink_9um` | 12 sur 12 | +0,159 | bat |
| `argus-v3` contre `ink_9um` | 12 sur 12 | +0,184 | bat |
| `reader-v3` contre `reader-v4` | 10 sur 12 | +0,016 | régulier mais faible |
| `argus-v3` contre `reader-v3` | 12 sur 12 | +0,009 | régulier mais faible |
| `argus-v3` contre `reader-v4` | 11 sur 12 | +0,025 | bat |

| Modèle | AUC médiane | Précision moyenne | Papyrus vierge marqué, à 80 % d'encre retrouvée | AUC sur PHerc0841 | AUC contre la carte à 1,1 µm (PHerc0814) |
|---|---:|---:|---:|---:|---:|
| `ink_9um` | 0,641 | 0,301 | 68 % | 0,695 | 0,614 |
| `reader-v3` | 0,832 | 0,572 | 31 % | 0,863 | 0,749 |
| `reader-v4` | 0,799 | 0,517 | 39 % | 0,856 | 0,734 |
| `argus-v3` | 0,838 | 0,586 | 30 % | 0,878 | 0,761 |

| Rouleau | Segment | `ink_9um` | `reader-v3` | `reader-v4` | `argus-v3` |
|---|---|---:|---:|---:|---:|
| PHerc0009B | 20250510172639 | 0,605 | 0,756 | 0,772 | 0,779 |
| PHerc0009B | 20250919125754 | 0,704 | 0,916 | 0,907 | 0,919 |
| PHerc0009B | 20250919133208 | 0,594 | 0,840 | 0,822 | 0,846 |
| PHerc0009B | 20250919140325 | 0,600 | 0,806 | 0,781 | 0,810 |
| PHerc0343P | 20250904233748 | exclu | exclu | exclu | exclu |
| PHerc0343P | 20250905172054 | 0,538 | 0,715 | 0,725 | 0,725 |
| PHerc0814 | 20250928235953 | 0,620 | 0,792 | 0,761 | 0,802 |
| PHerc0814 | 20250929040153 | 0,669 | 0,831 | 0,809 | 0,839 |
| PHerc0814 | 20250930083742 | 0,646 | 0,832 | 0,788 | 0,837 |
| PHerc0814 | 20251001060526 | 0,635 | 0,797 | 0,760 | 0,804 |
| PHerc0841 | 20260220213127 | 0,706 | 0,867 | 0,858 | 0,884 |
| PHerc0841 | 20260220214732 | 0,690 | 0,863 | 0,856 | 0,878 |
| PHerc0841 | 20260221022814 | 0,695 | 0,838 | 0,825 | 0,848 |

L'ordre est le même sur PHerc0841, qu'aucun modèle n'a vu, et contre la carte à 1,1 µm, qui n'a servi d'étiquette à
aucun d'après les fiches. L'avantage sur `ink_9um` ne vient donc pas seulement de segments déjà vus. Une part
peut encore venir de ce que ces modèles ont appris à imiter la référence.

**Effet de l'entraînement.** Écart d'AUC avec `ink_9um`, segments vus / segments jugés :

| Rouleau | Nombre de segments | `reader-v3` | `reader-v4` | `argus-v3` |
|---|---|---:|---:|---:|
| PHerc0009B | 14 / 4 | +0,232 / +0,209 | +0,205 / +0,192 | +0,225 / +0,213 |
| PHerc0343P | 6 / 1 | +0,269 / +0,177 | +0,211 / +0,187 | +0,251 / +0,187 |
| PHerc0814 | 8 / 4 | +0,203 / +0,167 | +0,151 / +0,140 | +0,202 / +0,176 |

L'avantage est plus grand sur les segments vus, le plus souvent de 0,01 à 0,04, et jusqu'à 0,09 sur PHerc0343P
où un seul segment est jugé. Les segments diffèrent aussi par leur qualité : ce n'est pas une mesure pure du biais.

## Vérifications faites après coup

Sans script versionné ; les valeurs sont dans le fichier de données.

- **Décalage.** Les cartes sont décalées de 1 à 2 cases par rapport à la référence. En donnant à chaque modèle son meilleur
  décalage, l'AUC d'`ink_9um` gagne 0,03 au plus : l'écart reste.
- **Sens des couches.** Sur trois fenêtres, `ink_9um` lu à l'envers fait moins bien. Le sens publié est le bon sur ces fenêtres.
- **Étendue.** Sur ces trois fenêtres, riches en encre, `ink_9um` atteint 0,75 à 0,83 sur la carte publiée, contre 0,89 à
  0,92 pour `reader-v3`. Une partie de son retard vient donc du reste du segment.

## Portée

- Pour la suite, `argus-v3` ou `reader-v3` sont de meilleurs points de départ qu'`ink_9um`. Entre eux, l'écart
  médian (moins de 0,01) est trop petit pour compter en pratique.
- `reader-v4` n'est pas forcément moins lisible : la référence à traits épais le pénalise, comme annoncé.
- À 80 % de l'encre retrouvée, le meilleur modèle marque encore environ 30 % du papyrus vierge.
- Les essais de recalage ([sortie brute](T10-encre-apres-snap.md), [lissée](T10-encre-snap-lisse.md)) utilisaient
  `ink_9um`, le plus faible des quatre. Leur conclusion ne vaut que pour ce modèle.

Données : [encre-comparaison-modeles-9um.json](encre-comparaison-modeles-9um.json).

# Quatre modèles d'encre à 9 µm face à des lettres tracées à la main

Protocole figé dans un commit le 23 décembre 2026, avant tout calcul de score des quatre modèles sur ces annotations.
Script : [`ink_models_human.py`](ink_models_human.py). Suite de la
[comparaison des quatre modèles](ENCRE-comparaison-modeles-9um.md).

## Questions

1. Le classement (`argus-v3` et `reader-v3` devant `reader-v4`, loin devant `ink_9um`) tient-il quand la référence est
   tracée par des personnes et non produite par un modèle ?
2. Le papyrus vierge marqué à tort (environ 30 % pour `argus-v3`) l'est-il aussi d'après ces annotations ?

## Annotations

| Rouleau | Segments | Source | Licence |
|---|---|---|---|
| PHerc0841 | 20260220213127, 20260220214732, 20260221022814 | étiquettes de l'équipe, 18 septembre 2026, dépôt public du Vesuvius Challenge | celle des données du dépôt |
| PHerc1447 | 20260928183143 (w058), 20260928183144 (w060) | [YoussefMoNader/ink-8um-pherc1447-surfaces](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces) | CC BY-NC 4.0 |

Les annotations ne sont pas copiées dans ce dépôt. D'après leurs fiches, aucun des quatre modèles n'a été entraîné sur ces
deux rouleaux.

**Ce qui a été regardé avant de figer.** Les annotations, la géométrie de PHerc1447 et la carte fine de PHerc0841, mais aucun
score des quatre modèles. Sur PHerc0841, la carte fine et les annotations se ressemblent (Dice 0,84, 0,78 et 0,66).

**Résultats déjà publiés par d'autres.** La fiche d'`argus-v3` donne ses scores et ceux de `reader-v3` sur ces cinq mêmes segments,
avec un léger avantage à `argus-v3` (AUC 0,79 à 0,92). Pour cette paire, notre essai est une vérification, pas une
découverte. `ink_9um` et `reader-v4` n'y figurent pas.

## Mesure

- Cartes publiées et grille de la comparaison : une case = 5 pixels, environ 45 µm.
- Une case compte si elle est entièrement dans la zone annotée et si les quatre cartes ont une valeur. Encre : au moins la
  moitié de la case est tracée. Vierge : moins de 10 %. Le reste est ignoré.
- PHerc1447 : les cartes publiées et les annotations n'ont pas la même mise à plat. Chaque pixel est relié à l'annotation par
  sa position 3D. Une case est ignorée si les deux surfaces y sont à plus de 2 voxels.
- **Contrôle d'alignement** : le décalage entre l'annotation et la moyenne des quatre cartes doit être d'au plus 2 cases.
- Score principal : AUC. Aussi : précision moyenne et part du vierge marquée à 80 % d'encre retrouvée.

## Règle de décision

Pour chaque paire, A bat B s'il gagne sur **tous** les segments mesurés et si l'écart médian d'AUC est d'au moins 0,02. S'il gagne
partout avec un écart plus petit : régulier mais faible. Sinon : non départagés. Il faut au moins 5 segments ; avec moins,
l'essai n'est pas concluant. Même 5 sur 5 reste une preuve modeste (une chance sur 16 au hasard).

Question 2, sans seuil, pour chaque modèle :

- part du vierge marquée, puis la même en écartant les cases à moins de 2 cases d'un trait, pour voir si les fausses traces
  sont de simples débordements ;
- sur PHerc0841, part marquée dans les mêmes cases avec la carte fine comme référence, et part des fausses traces que la
  carte fine voit aussi comme de l'encre.

Vérification secondaire : AUC avec le meilleur décalage propre à chaque modèle. Rien ne change après la mesure.

## Limites connues d'avance

- Les zones annotées sont petites (4 à 11 % de chaque image) et choisies parce qu'on y lit des lettres. Elles ne disent
  rien du reste du segment.
- Les traits ont sans doute été dessinés en regardant des cartes de modèles. Ils ne sont donc pas indépendants des modèles.
- Une personne complète une lettre là où le signal manque : une part de l'encre tracée peut être invisible au scan.
- Les traits ont une largeur de pinceau, pas celle de l'encre réelle.

## Résultats (23 décembre 2026)

**Le classement tient face à des lettres tracées à la main.** `argus-v3`, `reader-v3` et `reader-v4` battent `ink_9um` sur les cinq
segments. Aucun segment n'est exclu.

| Paire | Segments gagnés | Écart médian d'AUC | Verdict |
|---|---:|---:|---|
| `reader-v3` contre `ink_9um` | 5 sur 5 | +0,138 | bat |
| `reader-v4` contre `ink_9um` | 5 sur 5 | +0,123 | bat |
| `argus-v3` contre `ink_9um` | 5 sur 5 | +0,143 | bat |
| `reader-v3` contre `reader-v4` | 5 sur 5 | +0,014 | régulier mais faible |
| `argus-v3` contre `reader-v3` | 3 sur 5 | +0,005 | non départagés |
| `argus-v3` contre `reader-v4` | 5 sur 5 | +0,021 | bat |

`argus-v3` contre `reader-v4` passe le seuil de justesse (0,0206 pour 0,02 requis).

| Modèle | AUC médiane | Précision moyenne | Vierge marqué, à 80 % d'encre retrouvée | Même mesure, loin des traits |
|---|---:|---:|---:|---:|
| `ink_9um` | 0,721 | 0,531 | 61 % | 60 % |
| `reader-v3` | 0,857 | 0,734 | 28 % | 24 % |
| `reader-v4` | 0,837 | 0,700 | 30 % | 25 % |
| `argus-v3` | 0,856 | 0,750 | 25 % | 19 % |

| Rouleau | Segment | `ink_9um` | `reader-v3` | `reader-v4` | `argus-v3` | Carte fine (2,4 µm) | Vierge marqué par `argus-v3` |
|---|---|---:|---:|---:|---:|---:|---:|
| PHerc0841 | 20260220213127 | 0,783 | 0,920 | 0,906 | 0,926 | 0,974 | 11 % |
| PHerc0841 | 20260220214732 | 0,725 | 0,840 | 0,837 | 0,857 | 0,927 | 25 % |
| PHerc0841 | 20260221022814 | 0,721 | 0,857 | 0,823 | 0,851 | 0,873 | 20 % |
| PHerc1447 | 20260928183143 | 0,706 | 0,858 | 0,849 | 0,856 | – | 26 % |
| PHerc1447 | 20260928183144 | 0,567 | 0,766 | 0,749 | 0,790 | – | 43 % |

Nos AUC pour `argus-v3` sont proches de celles publiées par son auteur (au plus 0,02 d'écart). Avec le meilleur décalage propre à
chaque modèle, l'AUC change de 0,016 au plus.

## Les fausses traces sont-elles réelles ?

**Oui, pour l'essentiel, dans les zones annotées.** `argus-v3` y marque 25 % du papyrus vierge en médiane, de 11 à 43 % selon le
segment. Loin des traits, il en marque encore 19 % : ce ne sont donc pas surtout des débordements.

La référence issue d'un modèle ne gonflait pas ce taux. Sur PHerc0841, dans les mêmes zones, elle donnait même un taux plus bas
pour `argus-v3` :

| Segment | Avec les annotations | Avec la carte fine | Fausses traces que la carte fine voit aussi comme de l'encre |
|---|---:|---:|---:|
| 20260220213127 | 11 % | 8 % | 29 % |
| 20260220214732 | 25 % | 13 % | 45 % |
| 20260221022814 | 20 % | 14 % | 28 % |

Cette dernière colonne reste ambiguë : encre réelle que les annotateurs n'ont pas tracée, ou erreur commune aux modèles.

## Portée

- `argus-v3` et `reader-v3` ne sont pas départagés ici (3 segments contre 2). Le léger avantage d'`argus-v3`, régulier face à la
  carte fine, n'est pas confirmé.
- `ink_9um` ne devrait plus servir de référence pour nos essais d'encre.
- Sur PHerc0841, la carte tirée du scan fin fait mieux que les quatre modèles à 9 µm sur les trois segments (0,87 à 0,97). Les
  annotations ont toutefois pu être tracées à partir d'elle, ce qui l'avantage.
- Cinq segments, deux rouleaux, zones choisies parce qu'elles sont lisibles : ces taux ne valent pas pour un segment entier.

Données : [encre-annotations-humaines.json](encre-annotations-humaines.json).

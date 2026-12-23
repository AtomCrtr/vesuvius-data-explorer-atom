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

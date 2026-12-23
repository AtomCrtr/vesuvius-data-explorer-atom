# Encre visible avec la correction lissée de `tifxyz_snap`

Protocole figé le 23 décembre 2026, avant toute mesure sur ces zones. Script :
[`T10_ink_smoothed.py`](T10_ink_smoothed.py). Suite de l'[essai sur la sortie brute](T10-encre-apres-snap.md),
qui a dégradé l'encre. Un diagnostic fait après coup sur 4 zones suggérait qu'une correction lissée l'améliore
un peu (gain médian de 0,02). Cet essai vérifie cette piste sur des zones neuves.

## Question

La correction de `tifxyz_snap`, une fois lissée, donne-t-elle une détection d'encre plus juste que le segment publié ?

## Ce qui est comparé

- **Publié** : le segment tel quel.
- **Lissé** : le déplacement de `tifxyz_snap` le long des normales, lissé par une gaussienne d'écart type 40 voxels
  (réglage du diagnostic, inchangé), moins sa médiane sur la zone. Là où aucun déplacement n'est mesuré à
  proximité, la correction est nulle.

Modèle, rendu, références, pixels notés, marge et AUC sont ceux de l'essai précédent. Une seule profondeur, 0 :
il n'y a donc aucun réglage à choisir.

## Échantillon

Mêmes segments de PHerc0814. Pour chacun, les fenêtres de 64 × 96 points sont classées par corrélation des deux
cartes fines, en écartant celles qui recouvrent la fenêtre de l'essai précédent ou une fenêtre mieux classée.
La première fenêtre qui passe le contrôle est retenue : carte du segment publié corrélée à au moins 0,85 à la
carte `ink_9um` officielle. Ce contrôle est fait avant `tifxyz_snap` et n'utilise pas les références.

Le seuil de corrélation des cartes fines passe de 0,5 à 0,45, pour garder 11 segments au lieu de 9. Un segment
sans fenêtre admissible est exclu et signalé.

## Règle de décision

Le gain est l'AUC du lissé moins celle du publié.

- **Confirmé** : gain positif sur au moins 9 segments sur 11 (9 sur 10, 8 sur 9) et gain médian d'au moins 0,02.
- **Réel mais trop faible pour être utile** : même nombre de segments, gain médian inférieur à 0,02.
- **Non confirmé** : tous les autres cas. Il faut au moins 9 segments mesurés, sinon l'essai ne conclut pas.

Rapportés sans seuil : la sortie brute, et la correction lissée **inversée** (signe opposé). Si l'inversée fait
aussi bien que la lissée, le gain ne vient pas d'un meilleur placement. Rien ne change après les mesures.

## Limites connues d'avance

Celles de l'essai précédent : un volume, un modèle, une référence issue de modèles appliqués aux segments publiés.
Les zones sont neuves, mais pas les segments, et deux segments peuvent se recouvrir dans le rouleau.

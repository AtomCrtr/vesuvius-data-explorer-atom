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

## Résultats (23 décembre 2026)

**La piste n'est pas confirmée.** La correction lissée fait mieux que le segment publié sur 5 segments sur 9
(il en fallait 8), avec un gain médian de 0,002 (il en fallait 0,02). Deux segments sont exclus : aucune de
leurs fenêtres ne passe le contrôle. L'essai atteint tout juste le minimum de 9 segments mesurés.

| Segment | Contrôle | AUC publié | AUC lissé | Écart du lissé | Écart de l'inversé | Écart de la sortie brute |
|---|---:|---:|---:|---:|---:|---:|
| 20250925161630 | 0,922 | 0,728 | 0,733 | +0,004 | −0,004 | −0,070 |
| 20250925182632 | 0,926 | 0,674 | 0,653 | −0,022 | −0,018 | −0,085 |
| 20250925212701 | exclu | – | – | – | – | – |
| 20250925222237 | exclu | – | – | – | – | – |
| 20250926051122 | 0,882 | 0,735 | 0,769 | +0,034 | −0,020 | −0,089 |
| 20250926165636 | 0,879 | 0,587 | 0,577 | −0,010 | +0,011 | −0,061 |
| 20250926203608 | 0,904 | 0,749 | 0,757 | +0,008 | +0,002 | −0,061 |
| 20250928235953 | 0,860 | 0,645 | 0,643 | −0,002 | +0,001 | −0,064 |
| 20250929040153 | 0,871 | 0,782 | 0,768 | −0,014 | −0,011 | −0,118 |
| 20250930083742 | 0,908 | 0,715 | 0,722 | +0,006 | −0,015 | −0,066 |
| 20251001060526 | 0,881 | 0,739 | 0,741 | +0,002 | −0,001 | −0,037 |

- **Lissée ou inversée, la correction ne change presque rien.** La lissée ne dépasse l'inversée que sur 5
  segments sur 9 : le sens de la correction n'a pas d'effet démontré.
- **La sortie brute dégrade encore l'encre**, sur les 9 segments (écart médian de −0,066). Ce résultat de
  l'essai précédent se retrouve donc sur des zones neuves.
- **Le gain de 0,02 vu au diagnostic** venait de 4 petites zones choisies après coup. Il ne se reproduit pas.

## Conclusion

Sur ce volume et avec ce modèle, aucun des recalages testés à partir de `tifxyz_snap` n'améliore la détection
d'encre. La correction lissée reste sous 2,5 voxels (environ 20 µm) pour l'essentiel des points, et le modèle
a été entraîné avec des décalages de profondeur allant jusqu'à 2 voxels : il est peut-être déjà
insensible à des écarts de cet ordre. Cela reste une hypothèse. L'essai ne dit rien des segments très mal
placés, des sauts de feuille, ni du recalage T10 lui-même, non testé ici.

Données : [t10-encre-snap-lisse.json](t10-encre-snap-lisse.json).

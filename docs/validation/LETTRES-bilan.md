# Chercher des lettres : les vingt surfaces suivantes, et bilan

24 décembre 2026. Suite de [PHerc0813](LETTRES-PHerc0813.md), [du tri par placement](TRI-PLACEMENT.md) et
[de PHerc0800](LETTRES-PHerc0800.md).

**Résultat : aucune ligne de lettres confirmée sur vingt surfaces de plus.** Les 31 surfaces retenues par le tri du
23 décembre ont maintenant toutes été lues.

**Ajout du 25 décembre 2026 :** ce tri avait manqué PHerc1203 ([correction](TRI-PLACEMENT.md#correction--pherc1203)).
Ses 13 surfaces retenues ont été lues à leur tour : [aucune ligne de lettres](#ajout--les-13-surfaces-de-pherc1203).
Les 44 surfaces retenues sont donc lues.

**Ajout du 1er janvier 2027 :** le [prix First Letters est clos](https://scrollprize.org/2027_first_letters), ses 10 prix ont
été gagnés. D'après la [page des lauréats](https://scrollprize.org/winners), une équipe a notamment trouvé de l'écriture dans
PHerc0125, où nos lectures n'avaient rien confirmé. Nos résultats négatifs ne disaient donc rien de l'absence de texte.

Les cartes et le détail par surface ne sont pas publiés, et rien n'est envoyé au concours.

## Ce qui a été lu

| Lot | Surfaces | Aire lue |
|---|---|---|
| PHerc0800, deuxième lecture | z6272_w060, z10464_w080, z12272_w040, z16464_w040, z14064_w040, z9264_w100, z9872_w100, z8672_w080, z14064_w060, z12272_w060 | 57,6 cm² |
| PHerc0813 | z12496_w040, z6496_w060, z13088_w060, z13696_w060, z14304_w040 | 21,0 cm² |
| PHerc0125 | z7536_w095, z16544_w045, z16544_w060, z14144_w040, z10544_w035 | 24,3 cm² |

- **Deux surfaces de PHerc0800** sont juste sous le seuil de placement (0,151 et 0,148 pour 0,158).
- **Trois surfaces de PHerc0125** n'ont pas d'images de couches publiées. Elles ont été rendues depuis le volume, après un
  calage sur les deux autres surfaces du rouleau (corrélations de 0,97 et 0,95 avec les images publiées).

## Méthode

La même que pour les deux premiers essais : `argus-v3` et `reader-v3`, 17 couches centrées, sens normal puis couches
inversées, cartes mélangées, notes écrites avant d'ouvrir la clé. Un candidat demande au moins 3 formes de lettres alignées,
chez les deux modèles, dans le sens normal seulement.

## Un candidat faible, non confirmé

Au cours de ces lectures, un candidat faible a rempli la règle. Il a ensuite été soumis à des essais dont les seuils étaient
écrits avant les calculs :

- **un modèle d'une autre famille** (`ink_9um`) ne marque pas ces formes davantage que le fond ;
- **après recalage du placement** par `tifxyz_snap`, trop peu de ces formes subsistent.

Les deux essais échouent. Le candidat est abandonné.

## Ce que cela permet de dire

- **Aucune lettre confirmée** sur les surfaces retenues de PHerc0800, PHerc0813, PHerc0125 et PHerc1203.
- **Cela ne veut pas dire que ces rouleaux sont sans écriture.** Les tris ne retiennent que 44 surfaces sur 553, son score reste
  fragile, et une surface mal placée cache l'encre.
- **Ce document n'établit pas la sensibilité de la méthode** sur ce type de surfaces : un résultat négatif reste faible.

## Ajout : les 13 surfaces de PHerc1203

25 décembre 2026. **Aucune ligne de lettres** selon la même règle, écrite avant les cartes : 26 cartes mélangées, notes
écrites avant d'ouvrir la clé. Environ 61 cm² rendus.

Ce lot diffère des précédents :

- **Surfaces officielles tracées automatiquement** (`segments/raw/`, volume 20250820131727, 9,362 µm). Certaines peuvent
  se recouvrir : l'aire ne représente pas forcément autant de papyrus distinct.
- **Couches rendues par nos soins.** Le sens de lecture est fixé d'après l'axe central du rouleau, comme sur les surfaces
  calées de PHerc0125. Aucune image publiée de PHerc1203 n'a permis de vérifier ce sens ni la profondeur.

## Suite

Arrêter la recherche jusqu'à ce que des surfaces mieux placées soient publiées.

## Limites

- Lecture faite par un assistant IA, sans papyrologue.
- L'aveugle est partiel : les deux cartes d'une même surface ont la même forme.
- `argus-v3` est dérivé de `reader-v3` : les deux modèles ne sont pas indépendants.

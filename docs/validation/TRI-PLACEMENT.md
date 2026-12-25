# Trier les surfaces publiées par leur placement

23 décembre 2026. Script : [`placement_survey.py`](placement_survey.py). Suite de la
[recherche de lettres dans PHerc0813](LETTRES-PHerc0813.md). Aucune lecture d'encre ici.

**Résultat : PHerc0800 est le rouleau admissible dont les surfaces publiées sont les mieux placées, devant PHerc0813.
31 surfaces sur 531 atteignent le niveau des surfaces où des lettres se lisent. Le score reste un indice fragile.**

**Correction du 25 décembre 2026 : ce tri avait manqué PHerc1203**, qui passe en tête. Voir
[plus bas](#correction--pherc1203).

## Règle, écrite avant de mesurer les autres rouleaux

- **Score** : part des tuiles de la [carte T10](T10-carte-alignement.md) où la feuille est mesurable (fiabilité ≥ 3) et à 25 µm
  au plus du décalage habituel de la surface.
- **Repères** : 5 surfaces à lettres annotées (PHerc0841 × 3, PHerc1447 × 2), comparées aux 10 surfaces de PHerc0813 déjà lues.
- **Seuil** : le plus petit score des repères. Une surface est retenue à partir de ce seuil et de 3 cm².
- Si l'AUC entre repères et PHerc0813 est inférieure à 0,80, la mesure ne sert pas au tri.

## Repères

| Médiane par surface | 5 repères | 10 surfaces de PHerc0813 | AUC |
|---|---|---|---|
| Tuiles mesurables | 32 % | 23 % | 0,70 |
| Parmi elles, à plus de 25 µm | 35 % | 48 % | 1,00 |
| **Score** | **0,206** | **0,124** | **0,81** |

La barre est passée de justesse. Seuil : 0,158.

## Classement

| Rang | Rouleau | Surfaces mesurées | Dont ≥ 3 cm² | Retenues | Aire retenue | Score médian |
|---|---|---|---|---|---|---|
| 1 | PHerc0800 | 95 | 76 | **18** | 95 cm² | 0,106 |
| 2 | PHerc0813 | 75 | 60 | 8 | 40 cm² | 0,089 |
| 3 | PHerc0125 | 340 | 266 | 5 | 31 cm² | 0,057 |
| – | PHerc0826 | 3 | 2 | 0 | – | 0,086 |
| – | PHerc0257 | 6 | 4 | 0 | – | 0,047 |
| – | PHerc0268 | 6 | 4 | 0 | – | 0,009 |

- Rang selon la part de surfaces retenues. Les aires s'additionnent sans tenir compte d'éventuels recouvrements.
- Surfaces : [vesuvius-eligible-meshes](https://github.com/pscamillo/vesuvius-eligible-meshes).
- **Les 6 segments officiels de PHerc0800** sont nettement mieux placés (score médian de 0,456), mais font moins de 2,5 cm²
  chacun : ils ne sont pas retenus par la règle.
- Aucune surface trouvée pour PHerc0175A, 0175B, 0191, 0483A, 0483B, 0490A, 0490B, 1218 et 1545.

## Correction : PHerc1203

25 décembre 2026. Le bucket officiel range les surfaces de PHerc1203 dans un sous-dossier `segments/raw/`, que la recherche du
23 décembre n'avait pas ouvert. Mêmes règle, script et seuil, sur le volume 20250820131727 (9,362 µm).

| Rouleau | Surfaces mesurées | Dont ≥ 3 cm² | Retenues | Aire retenue | Score médian |
|---|---|---|---|---|---|
| PHerc1203 | 22 | 21 | **13** | 66 cm² | 0,202 |

- **PHerc1203 passe en tête** : 13 surfaces retenues sur 22, contre 18 sur 95 pour PHerc0800.
- **Ces 13 surfaces ont été lues ensuite, sans ligne de lettres** ([bilan](LETTRES-bilan.md#ajout--les-13-surfaces-de-pherc1203)).
  Ce sont des surfaces tracées automatiquement, dont certaines partent de points voisins et peuvent se recouvrir.
- [`surface_watch.py`](surface_watch.py) ouvre maintenant ce sous-dossier. Sa liste de référence est
  [`surfaces_connues.txt`](surfaces_connues.txt) : surfaces et volumes publiés au 25 décembre 2026 pour les 16 rouleaux
  admissibles.

## Contrôle après coup : le jugement visuel de l'atlas

L'[atlas](https://github.com/rodriguescarson/eligible-scroll-atlas) publie un avis visuel sur une partie des surfaces.

| Surfaces | Approuvées / rejetées à l'oeil | AUC du score |
|---|---|---|
| Toutes | 31 / 21 | 0,75 |
| Moins de 3 cm² | 25 / 9 | 0,90 |
| **Au moins 3 cm²** | 6 / 12 | **0,40** |

**Le score ne rejoint pas l'avis visuel sur les grandes surfaces, celles que la règle retient.** L'effectif est faible, mais cela
interdit de lire le classement comme une mesure de qualité établie.

**Suite :** les dix surfaces les mieux notées de PHerc0800 ont été lues, [sans ligne de lettres](LETTRES-PHerc0800.md).
Les autres surfaces retenues ont été lues ensuite ([bilan](LETTRES-bilan.md)).

## Limites

- Le score dit où la feuille est nette et régulière, pas où il y a de l'encre.
- Le seuil vient de 5 surfaces de deux rouleaux, dont les scans et les méthodes de tracé diffèrent.
- Une tuile non mesurable a un placement inconnu, pas forcément mauvais.

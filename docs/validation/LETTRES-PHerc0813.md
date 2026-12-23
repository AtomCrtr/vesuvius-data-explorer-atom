# Chercher des lettres dans PHerc0813

**Résultat : aucune ligne de lettres trouvée sur les dix surfaces.**

La méthode a été écrite le 23 décembre 2026, pendant le calcul et avant d'avoir regardé une seule carte. Le résultat a été
ajouté le même jour, sans changer la règle. Script :
[`ink_survey.py`](ink_survey.py). Suite de la [comparaison des modèles](ENCRE-annotations-humaines.md).

**Les cartes et le détail par surface ne sont pas publiés.** Les règles du [prix First Letters](https://scrollprize.org/prizes) interdisent de
rendre une découverte publique avant l'annonce officielle. Rien n'est envoyé au concours.

## Rouleaux admissibles au 23 décembre 2026

Seize rouleaux : PHerc0125, 0175A, 0175B, 0191, 0257, 0268, 0483A, 0483B, 0490A, 0490B, 0800, 0813, 0826, 1203, 1218 et 1545.
Vérifier la page du prix avant tout travail : la liste change vite.

PHerc0813 est choisi parce que 75 surfaces y sont déjà publiées et rendues, dont 52 d'au moins 4 cm², et que nous n'avons trouvé
aucun passage publié d'`argus-v3` ou de `reader-v3` sur l'ensemble. Un essai publié par d'autres sur 18 morceaux, avec d'autres
réglages, était négatif.

## Sources

- Surfaces : [pscamillo/vesuvius-eligible-meshes](https://github.com/pscamillo/vesuvius-eligible-meshes).
- Rendus et scores : [eligible-scroll-atlas](https://github.com/rodriguescarson/eligible-scroll-atlas), Carson Rodrigues,
  CC BY-NC 4.0.
- Modèles : [`argus-v3`](https://huggingface.co/ruiconte/argus-v3) et
  [`reader-v3`](https://huggingface.co/domenicor046/reader-v3) ; réseau : [ink-swarm](https://github.com/ruiconte/ink-swarm).

## Méthode

- **Dix surfaces.** Les 4 retenues par l'atlas : z5888_w020, z7696_w020, z12496_w060, z13088_w040. Puis les 6 meilleures selon le
  rang Hecate de l'atlas, parmi celles non rejetées à l'oeil, alignées à moins de 15° et d'au moins 3,4 cm² : z6496_w040,
  z13696_w040, z11904_w060, z12496_w080, z14304_w060, z11296_w040.
- **Lecture.** 17 couches centrées, tuiles de 384 pixels au pas de 192, sans rotation. Chaque surface est lue dans le sens normal,
  puis avec les couches inversées.
- **Contrôle fait avant.** Sur une zone de PHerc0841 où des lettres sont connues, corrélation avec la carte publiée de 0,99
  (`argus-v3`) et 0,98 (`reader-v3`). La part marquée comme encre passe de 33 à 8 % et de 11 à 2 % en couches inversées.

## Règle de lecture

- Les cartes normales et inversées sont mélangées, étiquettes masquées. On note celles qui montrent des traits de lettres alignés
  en lignes.
- **Candidat** : traits visibles chez les deux modèles, dans le sens normal seulement. Sinon : rien trouvé.
- Un candidat n'est pas une lettre lue.

## Résultat

- **Lecture à l'aveugle des 20 cartes : aucune ne montre de lettres alignées en lignes.** On y voit des taches, des bandes, le
  quadrillage des fibres et quelques traits isolés. Aucun candidat n'est retenu.
- **Contrôle de l'affichage**, fait après la lecture : sur PHerc0841, les lettres connues se voient nettement avec le même
  réglage de contraste, à une échelle encore plus réduite.

| Part de la surface marquée comme encre (43,6 cm² au total) | Sens normal | Couches inversées | Inversé / normal |
|---|---|---|---|
| `argus-v3` | 15,2 % | 8,3 % | 0,55 |
| `reader-v3` | 8,9 % | 3,8 % | 0,43 |
| Pour comparer, zone à lettres de PHerc0841, `argus-v3` | 33,3 % | 8,3 % | 0,25 |
| Pour comparer, zone à lettres de PHerc0841, `reader-v3` | 11,2 % | 1,6 % | 0,14 |

Les deux modèles marquent plus dans le sens normal sur 7 surfaces sur 10. Cela ne prouve pas la présence d'encre : les deux faces
d'une feuille de papyrus diffèrent, et cet écart peut suffire à l'expliquer. Les deux modèles ne sont pas non plus indépendants,
`argus-v3` étant dérivé de `reader-v3`.

## Limites

- Dix surfaces sur 75, choisies avec des indices qui viennent d'autres modèles. Le rouleau n'est pas écarté.
- Les surfaces sont un peu moins bien placées que celles où des lettres se lisent. Voir la vérification ci-dessous.
- Lecture faite par un assistant IA, sans papyrologue. Les 20 cartes ont été vues en réduction, 5 ont été relues en grand.
- L'aveugle est partiel : les deux cartes d'une même surface ont la même forme et se reconnaissent comme une paire.

## Vérification du placement, faite après la lecture

La [carte d'alignement T10](T10-carte-alignement.md) a été calculée sur les dix surfaces publiées, avec ses réglages par défaut.

| Mesure, par surface | Minimum | Médiane | Maximum |
|---|---|---|---|
| Tuiles où la position de la feuille est mesurable | 19 % | 23 % | 50 % |
| Dérive médiane de ces tuiles | 17,9 µm | 24,1 µm | 24,9 µm |
| Part de ces tuiles à plus de 25 µm | 40 % | 48 à 49 % | 50 % |

- La dérive est mesurée par rapport au décalage habituel de chaque surface, pas par rapport à l'encre.
- Sur les autres tuiles, la carte ne dit rien : le placement y est inconnu, pas forcément mauvais.
- Une surface a été recalée avec `tifxyz_snap`, puis relue par les deux modèles dans les deux sens : toujours aucune ligne de
  lettres. L'outil n'y trouve toutefois la feuille que pour 38 % des points.

**Correction du 23 décembre 2026.** Une première version de cette page concluait que le placement pouvait expliquer l'absence de
lettres autant que l'absence d'encre lisible, sans point de comparaison. Mesurées de la même façon, 5 surfaces où des lettres se
lisent ont aussi un placement imparfait : 32 % de tuiles mesurables, dont 35 % à plus de 25 µm (médianes), contre 23 % et 48 %
ici. Le placement affaiblit donc ce résultat négatif, mais ne suffit pas à l'expliquer. Détail :
[tri par placement](TRI-PLACEMENT.md).

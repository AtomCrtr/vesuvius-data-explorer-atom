# Chercher des lettres dans PHerc0800

**Résultat : aucune ligne de lettres trouvée sur les dix surfaces.**

Essai du 23 décembre 2026. Les surfaces et la règle ont été fixées avant de voir une seule carte. Même méthode, mêmes modèles et
même [script](ink_survey.py) que pour [PHerc0813](LETTRES-PHerc0813.md), où figurent les sources et le contrôle du calcul.
Les cartes et le détail par surface ne sont pas publiés, et rien n'est envoyé au concours.

## Ce qui existait déjà

Une équipe a recalé puis lu les 6 segments officiels de PHerc0800 (9,94 cm²) avec 7 modèles, sans trouver d'encre
([dépôt](https://github.com/madlyman299-art/pherc0800-wsmv3-snapped-surfaces-gate)). Les surfaces lues ici sont différentes : elles
viennent de [vesuvius-eligible-meshes](https://github.com/pscamillo/vesuvius-eligible-meshes). Nous n'avons trouvé aucune lecture
publiée de ces surfaces avec `argus-v3` ou `reader-v3`.

## Méthode

- **Dix surfaces :** les mieux notées du [tri par placement](TRI-PLACEMENT.md) parmi les 18 retenues, soit z9264_w040, z10464_w040,
  z9872_w040, z15264_w040, z5664_w040, z11072_w060, z9872_w060, z11072_w040, z8672_w040 et z11072_w080.
- **Lecture :** `argus-v3` et `reader-v3`, 17 couches centrées, sens normal puis couches inversées.
- **À l'aveugle :** 20 cartes mélangées, étiquettes masquées, notes écrites avant d'ouvrir la clé.
- **Candidat :** au moins 3 formes de lettres alignées, chez les deux modèles, dans le sens normal seulement.

## Résultat

- **Aucune des 20 cartes ne montre de ligne de lettres**, dans un sens ou dans l'autre. On y voit des taches, des bandes, le
  quadrillage des fibres et quelques traits isolés. Aucun candidat n'est retenu.

| Part de la surface marquée comme encre (42,7 cm² au total) | Sens normal | Couches inversées | Inversé / normal |
|---|---|---|---|
| `argus-v3` | 11,0 % | 16,2 % | 1,47 |
| `reader-v3` | 5,1 % | 7,6 % | 1,49 |

- **Les deux modèles marquent plus en couches inversées sur 7 surfaces sur 10**, à l'opposé de PHerc0813. Sur la zone à lettres de
  PHerc0841, le rapport est de 0,25 et 0,14. Ce bilan global ne va donc pas dans le sens de l'encre.
- **Il invite aussi à la prudence pour PHerc0813 :** un écart entre les deux sens peut apparaître sans lettre lisible, dans un sens
  comme dans l'autre.

## Limites

- Dix surfaces sur 95. Le rouleau n'est pas écarté.
- Le score de placement est fragile sur les surfaces d'au moins 3 cm² : bien notée ne veut pas dire bien placée.
- Le sens « normal » est celui des surfaces de l'équipe, d'après la
  [vérification géométrique de l'atlas](https://github.com/rodriguescarson/eligible-scroll-atlas/tree/main/repro/orientation),
  que nous n'avons pas refaite. Précision ajoutée le 23 décembre 2026 : la première version disait l'orientation non vérifiée.
- Les deux modèles ne sont pas indépendants : `argus-v3` est dérivé de `reader-v3`.
- Lecture faite par un assistant IA, sans papyrologue. Les 20 cartes ont été vues en réduction ; 3 ont été relues en grand, après
  ouverture de la clé.
- L'aveugle est partiel : les deux cartes d'une même surface ont la même forme.

# Phase 26 · Faux positifs, texture et tuilage

**Décision — écarter le filtre par vote.** Au seuil de 0,221, il élimine 11,94 % des faux positifs et conserve 84,38 % des vrais positifs. Les objectifs fixés étaient respectivement de 25 % et 90 % au minimum, avec une hausse du F1. Aucun des six essais retirant chacun un fragment ne satisfait ces conditions. Le logiciel reste inchangé.

## Effet des déplacements

Même modèle, volumes W2 et profondeur Z_out qu’en phase 24. Les trois nouvelles grilles déplacent les tuiles de 64 pixels selon X, Y ou les deux. On conserve une détection initiale si au moins deux grilles déplacées la confirment. On ne peut donc récupérer aucune détection manquée au départ.

Chaque pixel du carré central de 640 × 640 reçoit quatre contributions sur chacune des quatre grilles. Après masquage, les 20 zones fournissent 8 137 886 pixels. Le recadrage modifie les effectifs par rapport à la phase 24. Les mesures globales additionnent les pixels de toutes les zones. Les pixels voisins sont corrélés.

| Mesure au seuil | Grille initiale | Après vote |
|---|---:|---:|
| Vrais positifs | 239 872 | 202 406 |
| Faux positifs | 195 460 | 172 126 |
| Précision | 55,10 % | 54,04 % |
| Rappel | 19,38 % | 16,35 % |
| Taux de faux positifs | 2,83 % | 2,49 % |
| F1 | 0,2868 | 0,2511 |

Sur les 195 460 faux positifs initiaux, 153 258 (78,41 %) franchissent le seuil sur les trois grilles supplémentaires. La part située à plus de 301 µm du tracé passe de 25,78 % à 23,02 % parmi les erreurs restantes. Dans chacune des huit zones avec faux positifs, une seule composante connexe à huit voisins regroupe au moins 89 % de ces pixels. Ces résultats indiquent des erreurs spatialement concentrées et souvent stables face aux décalages testés.

| Fragment | Faux positifs initiaux | Éliminés | Vrais positifs initiaux | Conservés |
|---|---:|---:|---:|---:|
| Frag3 | 3 303 | 97,94 % | 6 154 | 46,78 % |
| Frag4 | 6 114 | 54,56 % | 27 897 | 85,17 % |
| Frag6 | 186 043 | 9,01 % | 205 821 | 85,40 % |

Frag1, Frag2 et Frag5 ne donnent aucune détection dans les cœurs. Frag6 concentre 95,18 % des faux positifs. Sans lui, le filtre en retire 69,78 %, mais garde seulement 78,23 % des vrais positifs et le F1 baisse de 0,0799 à 0,0636.

## Sensibilité des scores extrêmes

On classe séparément les pixels de chaque cœur sur chaque grille et on retient les 1 % les mieux notés, même sous le seuil. Sur 81 376 pixels sélectionnés au départ, 16 967 restent sélectionnés après vote. La part annotée comme encre augmente de 31,82 % à 45,27 %, mais seuls 7 681 des 25 893 pixels annotés initialement sélectionnés restent présents.

| Zone | Encre parmi les 1 % de la zone entière | Même sélection limitée au cœur | Classement recalculé dans le cœur | Après vote dans le cœur |
|---|---:|---:|---:|---:|
| Frag1-0 | 1 069 / 7 446 | 0 / 3 569 | 6 / 4 044 | 0 / 86 |
| Frag5-0 | 55 / 7 936 | 55 / 5 891 | 0 / 4 064 | 0 / 0 |

Sur Frag5-0, 86,54 % des 4 064 pixels du classement central appartiennent au même amas. Aucun ne conserve son rang dans le premier centile sur au moins deux autres grilles. La précision après vote est donc indéfinie. Sur Frag1-0, l’amas principal regroupe 98,14 % des 4 038 pixels hors tracé. Le classement extrême est sensible au tuilage dans ces deux cas. Les bords exclus et les faibles scores empêchent de généraliser ce constat aux détections au seuil.

## Indices de texture

Sur la moyenne des plans W2 30 et 31, la cohérence du tenseur de structure décrit l’orientation locale. On compare les pixels dans la même zone et la même tranche de score de largeur 0,025. Chaque groupe doit contenir au moins 50 pixels. Le plus petit effectif sert de poids. Les nombres de chaque paire correspondent aux pixels hors tracé puis aux pixels annotés comme encre.

| Sélection | Zones | Tranches retenues | Cohérence | Gradient | Contraste |
|---|---:|---:|---:|---:|---:|
| Seuil | 6 | 94 | 0,372 / 0,446 | 4,48 / 4,59 | 21,04 / 22,14 |
| Premier centile | 4 | 9 | 0,485 / 0,389 | 5,36 / 4,29 | 28,20 / 21,88 |

Au seuil, les tranches couvrent 190 301 faux et 204 509 vrais positifs. Frag6 domine la pondération et Frag3-0 présente le sens inverse pour la cohérence. Dans le premier centile, seules 6 805 observations hors tracé et 8 637 sur le tracé entrent dans la comparaison. Ni Frag1-0 ni Frag5-0 ne fournissent de tranche comparable. Sur le fond éloigné de quatre zones, la cohérence moyenne vaut 0,375 pour les faux positifs et 0,349 pour les vrais négatifs, sans appariement de score.

Aucune signature stable ne permet d’attribuer les erreurs à des fibres. Le tracé publié reste une référence imparfaite, notamment en raison du recalage entre scanner et infrarouge. Cette étude rétrospective réutilise des zones déjà examinées.

## Reproduction

- [Protocole](validation/phase26-protocol.md) et [calcul](validation/phase26.py) dans 98af917 et ca5e6b2. Les deux répétitions de la grille initiale sur Frag1-0 et Frag5-0 ont un écart maximal nul.
- [Empreintes des cartes](validation/phase26-scores.json) enregistrées dans 641fc58 avant relecture des annotations. [Résultats](validation/phase26-eval.json) et [contrôle](validation/phase26_audit.py) dans d8ef9a1. L’audit retrouve les 80 matrices et les deux comptages de phase 25. La suite standard hors réseau compte 378 succès, 13 tests ignorés et 8 désélectionnés.
- Depuis la racine du dépôt, avec les artefacts de phase 24, exécuter `python docs/validation/phase26.py run <data>` sous CUDA, puis `python docs/validation/phase26.py eval <data>` et `python docs/validation/phase26_audit.py <data>`. Remplacer `<data>` par le dossier historique des données. Les cartes locales restent dans `data/phase26`.

**Suite proposée.** Vérifier le recalage scanner et infrarouge à partir de repères indépendants de l’encre, en priorité sur Frag6-1 et Frag6-2 qui cumulent 163 329 faux positifs. Mesurer ensuite la sensibilité des erreurs aux incertitudes de recalage avant de développer un filtre de texture.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084).

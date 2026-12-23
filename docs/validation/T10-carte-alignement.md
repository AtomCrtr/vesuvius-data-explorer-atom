# T10 — Carte d'alignement et recalage : validation sur données réelles

Validation initiale du 18 novembre 2026 selon le protocole de la
[spécification](../tasks/T10-carte-alignement.md). Les sections 1 à 5 décrivent la campagne
initiale de la [PR #28](https://github.com/AtomCrtr/vesuvius-data-explorer-atom/pull/28).
La [section 6](#6-gel-strict-et-exemple-de-dérive-naturelle) présente le suivi après le gel strict.

- Script : [`T10_validation.py`](T10_validation.py), graine 7.
- Données brutes : [`t10-validation.json`](t10-validation.json).

## Bilan de la validation initiale

| Critère de la spécification | Seuil | Résultat |
|---|---|---|
| 1a. Dérive lente imposée (rampe de 0 à 40 µm) retrouvée à 2 pas près, tuiles fiables | ≥ 80 % | **96 %** (1 588 / 1 649 tuiles), de 88 % à 100 % selon le segment |
| 1b. Sauts de feuille artificiels localisés | ≥ 80 % | **Non validable sur données réelles** (section 4) |
| 2a. Après recalage d'une dérive imposée, dérive médiane | < 1 pas (≈ 9 µm) | **3,5 à 5,8 µm** sur les 7 segments mesurables |
| 2b. Recalage d'un segment publié : la fiabilité ne baisse pas | jamais | **tenu** : fiabilité médiane égale ou en hausse sur 8 / 8 |
| 3. Fibres visibles, rendus avant / après | 5 segments, 3 résolutions | **8 segments, 3 résolutions** ; fibres visibles ; gain quantitatif faible (section 3) |
| 4. Coût | documenté | 10 à 80 s par carte, 1 à 7 Gi-voxels décodés (section 5) |
| 5. Comparaison avec les outils voisins | documentée | [Comparaison fonctionnelle](../en/alignment-map.md#related-tools) |

La carte retrouve la dérive imposée sur la majorité des tuiles fiables, et le recalage réduit
le résidu. Sur les huit segments, la méthode de phase ne s'est activée sur aucune carte.

## 1. Échantillon et conditions

- **8 segments** `tifxyz-transformed` actuels, sur des volumes du bucket S3, un segment par volume,
  `x.tif` de 40 à 400 Kio, tirés avec la graine 7 :
  - 3 à environ 8 µm (9,362 et 8,64 µm), lus au niveau 0 ;
  - 3 à environ 2,4 µm (2,215 à 2,403 µm), niveau 2 ;
  - 2 à 1,129 µm (seuls 2 segments de cette classe remplissaient les conditions), niveau 3.
- Tuiles de 8 × 8 points (environ 160 voxels du niveau 0 de côté), portée ±200 µm, voxel de
  lecture ≤ 10 µm. Une tuile est **fiable** si sa fiabilité (hauteur du pic divisée par l'erreur
  type du profil moyen) est d'au moins 3.
- Recalage : plafond de 50 µm, lissage λ = 0,5.

## 2. Résultats par segment

| Classe | Segment | Voxel (µm) | Tuiles mesurées / fiables | Décalage habituel (µm) | Carte | Gi-voxels | 1a. Rampe retrouvée | 2a. Dérive (µm) avant → après | Pas (µm) | 2b. Fiabilité médiane | Intensité moyenne du rendu | Contraste des fibres (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ~8 µm | `20260226110425` | 9,362 | 214 / 108 | −10,5 | 10 s | 1,2 | 100 % (97) | 12,5 → **5,8** | 9,4 | 3,03 → 3,06 | 109,3 → 111,0 | 21,0 → 20,5 |
| ~8 µm | `20250919125754` | 8,64 | 1 401 / 403 | −14,4 | 41 s | 7,2 | 98 % (348) | 10,4 → **4,0** | 8,6 | 2,18 → 2,18 | 99,4 → 101,1 | 12,4 → 12,2 |
| ~8 µm | `20250502184658` | 8,64 | 252 / **0** | 3,2 | 12 s | 1,4 | — | — | 8,6 | 0,61 → 0,61 | 110,8 → 110,8 | 12,5 → 12,5 |
| ~2,4 µm | `20260220214732` | 2,403 | 582 / 131 | −7,8 | 67 s | 2,8 | 88 % (104) | 15,9 → **5,6** | 9,6 | 1,77 → 1,80 | 82,5 → 83,8 | 17,4 → 17,2 |
| ~2,4 µm | `20260226123353` | 2,399 | 224 / 58 | −11,7 | 28 s | 1,1 | 93 % (43) | 13,5 → **3,8** | 9,6 | 1,91 → 1,91 | 98,3 → 99,0 | 18,7 → 18,7 |
| ~2,4 µm | `20250825181928` | 2,215 | 509 / 356 | −5,2 | 53 s | 2,5 | 97 % (330) | 8,9 → **4,6** | 8,9 | 4,27 → 4,36 | 98,8 → 100,3 | 9,2 → 9,0 |
| ~1,1 µm | `20260226113324` | 1,129 | 683 / 284 | −6,4 | 31 s | 1,0 | 92 % (247) | 17,7 → **5,2** | 9,0 | 2,88 → 2,92 | 41,1 → 42,5 | 33,4 → 31,7 |
| ~1,1 µm | `20260316000000` | 1,129 | 615 / 489 | −8,5 | 80 s | 3,5 | 98 % (480) | 11,8 → **3,5** | 9,0 | 6,52 → 6,55 | 129,2 → 131,4 | 9,6 → 9,3 |

- **Décalage habituel** : médiane de −5 à −15 µm, comme dans l'audit d'I2 (environ −10 µm).
- **Un segment sans aucune tuile fiable** (`20250502184658`) : la carte le signale entièrement en
  zones « sans feuille » et le recalage ne le déplace pas. C'est le comportement voulu.
- **Part des tuiles fiables** : de 0 à 80 % selon le segment, médiane 36 %. La carte ne dit rien des
  autres tuiles, sinon qu'elles sont à revoir.
- **Cohérence spatiale**, mesurée à part sur 4 autres segments : la dérive d'une tuile fiable
  ressemble à celle de ses voisines (corrélation de 0,25 à 0,86 selon le segment pour
  une fiabilité ≥ 6). La carte mesure donc un signal, pas seulement du bruit, surtout sur les volumes à
  2,4 µm.

## 3. Recalage et fibres

**Segment décalé puis recalé.** Segment `20250825181928` de PHerc0500P2 (2,215 µm). En haut, le
segment publié ; au milieu, le même segment décalé le long de ses normales de 0 µm (à gauche) à
40 µm (à droite) ; en bas, après recalage vers le décalage habituel du segment publié
(option `--cible`) :

![Segment publié, décalé, recalé](t10-triptyque-20250825181928.png)

- Au milieu, la partie droite s'assombrit et les fibres s'y brouillent : la surface quitte la
  feuille.
- En bas, elle redevient semblable au segment publié. Intensité moyenne : 92,8 (publié), 89,7
  (décalé), 92,0 (recalé).
- Décalage mesuré par groupe de colonnes, de gauche à droite : publié −18, −4, −10, −2, −6 µm ;
  décalé −18, −10, −22, −27, −35 µm ; recalé −9, −3, −7, −5, −11 µm.

Cartes de dérive correspondantes (blanc : décalage habituel ; bleu ou rouge : dérive ; gris :
peu fiable) :

| Publié | Décalé | Recalé |
|---|---|---|
| ![](t10-carte-publie-20250825181928.png) | ![](t10-carte-decale-20250825181928.png) | ![](t10-carte-recale-20250825181928.png) |

**Cible du recalage.** Par défaut, le recalage ramène chaque tuile au décalage habituel **du
segment lui-même** : une dérive locale disparaît, mais un décalage d'ensemble reste. Sur le segment
décalé ci-dessus, le recalage par défaut laisse ainsi tout le segment à environ −24 µm, la moyenne
de la rampe. L'option `--cible` donne le décalage à viser : celui d'un état de confiance du segment,
ou l'habitude des segments publiés (environ −10 µm).

**Segments publiés recalés.** Ils sont déjà bien placés : le déplacement médian va de 0 à 3,4 µm, au
plus 50 µm (plafond). Les rendus avant / après se ressemblent beaucoup ; quelques zones sombres
s'éclaircissent :

![Segment publié avant (à gauche) et après recalage (à droite)](t10-recalage-publie-20250825181928.png)

**Mesure des fibres.** L'intensité moyenne du rendu augmente de 0,7 à 3,4 % sur les 7 segments
recalés : la surface se rapproche de la feuille. La mesure de contraste des fibres (énergie
passe-bande divisée par l'intensité moyenne) baisse de 0 à 5 %, en partie parce que son dénominateur
augmente. **Aucun gain de netteté des fibres n'est démontré** sur des segments publiés ; le gain est
net sur un segment dégradé volontairement.

Extraits des données PHerc0500P2 : Vesuvius Challenge, *CT Scans of Herculaneum Papyri*,
[citation](https://github.com/ScrollPrize/open-data#support-and-citation),
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) ; la licence MIT du code ne
s'applique pas à ces images.

## 4. Écart : les sauts de feuille par la phase

La spécification prévoit de convertir la dérive en phase avec l'espacement des feuilles `Δ`, puis de
localiser les sauts de feuille par les résidus de phase (I2, section 3.3). Sur données
synthétiques, cela fonctionne : une dérive de plus d'une feuille est déroulée et la ligne de saut
est signalée (tests automatiques).

**Sur les vraies données, l'espacement des feuilles n'est pas mesurable.** Profil moyen et
autocorrélation des profils de tuiles, sur 4 segments de 3 résolutions, portée jusqu'à ±400 µm :

- le profil montre la feuille suivie (un pic) et l'espace sombre qui la borde, mais **pas de
  feuilles voisines régulièrement espacées** ;
- l'autocorrélation ne présente pas de second pic net (au plus 0,05 du pic central, sous le seuil
  de 0,2 retenu) ;
- sur les 8 segments de validation, l'espacement n'est trouvé pour **aucun** : l'analyse de phase
  ne s'active pas.

Les feuilles d'un rouleau carbonisé sont comprimées, décollées et d'épaisseur variable : à l'échelle
d'une tuile, elles ne forment pas un réseau périodique. Le critère 1b ne peut donc pas être validé.
La détection reste dans le code (elle s'active seule si l'espacement est mesurable) ; un saut de
feuille sur données réelles n'apparaît aujourd'hui que comme une zone peu fiable ou une forte
dérive.

## 5. Coût

- Temps de la carte : 10 à 80 s par segment (de 224 à 1 401 tuiles mesurées), téléchargement
  compris depuis S3, dans l'environnement de validation.
- La carte lit tous les blocs Zarr que la surface traverse : de 1 à 7 Gi-voxels décodés. Chaque bloc
  n'est lu et décompressé qu'une fois par carte (cache de blocs décodés, lecture en parallèle).
- Les volumes publiés en HTTPS non compressés (Scroll 1) coûtent beaucoup plus : 2 Mo par bloc, de
  l'ordre de 4 à 8 Go pour un grand segment, soit plusieurs dizaines de minutes au débit mesuré ici
  (2,6 Mo/s). Les exécutions suivantes viennent du cache local (10 Gio au plus).

## 6. Gel strict et exemple de dérive naturelle

### Résultats sur les huit segments

La campagne du 19 novembre 2026 reprend les huit mêmes segments, la graine 7 et les paramètres
de la campagne initiale. La rampe est retrouvée à deux pas près sur **1 588 des 1 649 tuiles**
fiables à la fois sur la surface publiée et après application de la rampe, soit **96,3 %**.
Après recalage, la dérive médiane va de **4,4 à 8,8 µm** et reste sous un pas sur les sept
segments mesurables. Le segment sans tuile fiable garde un déplacement maximal nul.
[Données brutes de la campagne avec gel strict](t10-validation-gel-strict.json)

| Segment | Pas (µm) | Résidu médian après recalage de la rampe (µm) | Fiabilité médiane sur le segment publié, avant → après |
|---|---:|---:|---:|
| `20260226110425` | 9,36 | 7,45 | 3,028 → 2,923 |
| `20250919125754` | 8,64 | 5,96 | 2,183 → 2,177 |
| `20250502184658` | 8,64 | — | 0,611 → 0,611 |
| `20260220214732` | 9,61 | 8,54 | 1,773 → 1,760 |
| `20260226123353` | 9,60 | 8,06 | 1,912 → 1,910 |
| `20250825181928` | 8,86 | 5,17 | 4,267 → 4,362 |
| `20260226113324` | 9,03 | 8,77 | 2,877 → 2,678 |
| `20260316000000` | 9,03 | 4,36 | 6,523 → 6,550 |

Le score médian de fiabilité baisse sur **cinq segments sur huit**, avec une baisse maximale
de **0,20**. C'est le score utilisé dans le rapport initial pour juger le critère 2b.
L'absence de baisse observée sur la PR #28 ne se retrouve donc plus avec le gel strict.

### Dérive naturelle sur PHerc0814

Le segment publié `20260226110425` de **PHerc0814** (volume `20250804134230`, 9,362 µm)
présente une dérive locale. Parmi les tuiles déplacées avec une dérive initiale supérieure
à 25 µm en valeur absolue et une mesure fiable après recalage, la tuile **(5, 17)** présente
la plus forte réduction. Sa dérive signée passe de **+45,7 à +16,7 µm**, mesurée par rapport
à la référence initiale du segment (−10,48 µm). Son score de fiabilité passe de **4,37 à 4,77**.
Sur l'ensemble du segment, les **6 686 points valides des tuiles exclues** ont gardé leurs
coordonnées.

![Deux coupes CT dans PHerc0814 avec le tracé publié en cyan et le tracé corrigé en orange](t10-coupes-20260226110425.png)

Les deux coupes courbes suivent la ligne 44 et la colonne 140 de la grille tifxyz publiée
et échantillonnent le CT le long des normales à la surface. Les traits blancs délimitent la tuile.
Au centre, le tracé corrigé se rapproche de la même bande claire visible sur les coupes. La dérive
résiduelle et le choix de l'exemple après inspection limitent la portée de ce résultat.

Reproduction avec Matplotlib installé dans l'environnement du projet.

```bash
python docs/validation/T10_coupes.py t10-coupes-20260226110425.png
```

Données PHerc0814 par Vesuvius Challenge, *CT Scans of Herculaneum Papyri*.
[Citation des données](https://github.com/ScrollPrize/open-data#support-and-citation) ·
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)

## 7. Correctif de la transition et critère 2b révisé

### Diagnostic (22 novembre 2026)

Les tuiles recalées sont les tuiles fiables, souvent isolées : 101 sur 105, 248 sur 258 et 52
sur 52 touchent une tuile gelée sur les trois segments examinés. Avec le gel strict, la
correction s'atténuait sur une demi-tuile du côté recalé. Une tuile isolée ne recevait donc son
déplacement complet qu'au centre, soit environ 47 % en moyenne, avec un gradient interne qui
brouille son profil moyen. Variation de la fiabilité des tuiles recalées en bordure, et dérive
résiduelle médiane des tuiles fiables, selon la largeur de transition :

| Segment | Transition sur 4 points (gel strict) | 2 points | 1 point (en bloc) |
|---|---|---|---|
| `20260226110425` | −0,060 · 6,4 µm | +0,085 · 5,7 µm | +0,120 · 6,0 µm |
| `20260226113324` | −0,165 · 10,3 µm | −0,169 · 7,5 µm | −0,088 · 6,3 µm |
| `20260226123353` | −0,116 · 6,8 µm | −0,069 · 4,3 µm | +0,019 · 3,1 µm |

Les rares tuiles recalées entourées de tuiles recalées gagnent nettement (+0,39 et +0,17).
L'ancien critère 2b, la médiane sur **toutes** les tuiles, tombe près du seuil de 3 qui définit
une tuile libre : il dépend surtout de tuiles gelées dont la fiabilité varie de quelques
centièmes quand les normales sont recalculées au bord des zones déplacées.

Décision du PO : chaque tuile recalée est déplacée en bloc, ce qui laisse une marche à la
frontière, au plus égale au plafond de 50 µm. Le critère 2b est révisé avant toute nouvelle
mesure.

### Critères figés avant la campagne

- **1a** (inchangé) : rampe retrouvée à 2 pas près sur au moins 80 % des tuiles fiables.
- **2a** (inchangé) : après recalage de la rampe, dérive médiane sous 1 pas, sur chaque segment
  mesurable.
- **2b révisé**, sur chaque segment publié recalé :
  1. les points des tuiles non recalées sont identiques au bit près ;
  2. la fiabilité médiane des tuiles recalées ne baisse pas.
- Rapportés sans seuil : marche entre points voisins (p95 et maximum, en µm), médiane de
  toutes les tuiles (ancien 2b).
- **Échantillons.** A : les 8 segments de la graine 7. Il n'est plus aveugle, car trois de ses
  segments ont servi au diagnostic. B : 8 segments neufs, graine 8, en excluant ceux de A. Les
  critères se jugent sur B, et A est rapporté.
- Interdit après les mesures : changer un seuil, un paramètre (fiabilité ≥ 3, lissage 0,5,
  plafond de 50 µm) ou l'échantillon, ou ne rapporter qu'une partie des segments.

### Résultats (22 novembre 2026)

**Verdict sur B : 1a, 2a et 2b-1 tenus ; 2b-2 échoue sur 4 segments sur 8.** Les critères et
les paramètres restent ceux figés ci-dessus. Données :
[B](t10-validation-bloc-B.json) · [A, tirage de la graine 7](t10-validation-bloc-A.json) ·
[A, trois segments d'origine](t10-validation-bloc-A-origine.json).

**Glissement de l'échantillon A.** Le catalogue a grossi depuis le 18 novembre : la graine 7 a
tiré trois autres segments à environ 8 µm. Les trois segments d'origine ont été relancés à part
(`SEGMENTS=…`), si bien que A est rapporté tel qu'il est défini. B ne recoupe ni les uns ni les
autres.

| Échantillon · segment | Volume | 1a | 2a, dérive (µm) avant → après | 2b-2, fiabilité des tuiles recalées | Marche p95 / max (µm) |
|---|---|---:|---|---|---|
| B · `20250825181922` | `20250820143440` | 99 % | 9,2 → 4,3 | 6,093 → 6,136 | 1,0 / 36,6 |
| B · `20250919140325` | `20250521125136` | 98 % | 13,5 → 5,2 | 4,446 → **4,350** | 1,6 / 39,7 |
| B · `20250502185519` | `20250521151220` | — (1 tuile fiable) | — | 3,648 → **3,600** (1 tuile) | 0,0 / 5,4 |
| B · `20260226121302` | `20260309142202` | 89 % | 17,0 → 4,6 | 4,121 → 4,148 | 1,6 / 47,8 |
| B · `20260302000001` | `20260319133554` | 93 % | 17,4 → 4,6 | 6,436 → **6,360** | 1,7 / 49,6 |
| B · `20250904233748` | `20260304131111` | 89 % | 18,3 → 3,8 | 3,967 → 4,033 | 1,2 / 39,6 |
| B · `20260302000001` | `20260413113053` | 100 % | 10,8 → 3,8 | 8,374 → **8,240** | 0,8 / 27,1 |
| B · `20250929040153` | `20260521123630` | 98 % | 13,4 → 4,6 | 4,462 → 4,546 | 1,3 / 47,0 |
| A · `20260226110425` | `20250804134230` | 100 % | 14,5 → 5,8 | 4,470 → 4,599 | 1,9 / 45,7 |
| A · `20250919125754` | `20250521125136` | 98 % | 10,4 → 3,9 | 4,140 → **4,135** | 1,3 / 42,0 |
| A · `20250502184658` | `20250521151220` | — | — | aucune tuile recalée | 0 / 0 |
| A · `20260220214732` | `20260319124803` | 89 % | 16,2 → 4,9 | 3,858 → 3,877 | 1,0 / 40,6 |
| A · `20260226123353` | `20260309142202` | 93 % | 13,6 → 3,6 | 4,070 → 4,107 | 1,0 / 38,0 |
| A · `20250825181928` | `20250526151718` | 97 % | 8,9 → 4,5 | 5,319 → 5,373 | 1,3 / 34,2 |
| A · `20260226113324` | `20260521123630` | 92 % | 18,4 → 5,4 | 4,866 → **4,855** | 1,1 / 48,1 |
| A · `20260316000000` | `20260413113053` | 98 % | 11,9 → 3,6 | 8,170 → 8,212 | 0,7 / 31,2 |

- **2b-1 tient partout** : sur les 16 segments, les points des tuiles non recalées sont
  identiques au bit près.
- **2b-2** : 4 baisses sur 8 dans B (−0,05 à −0,13) et 2 sur 7 dans A (−0,005 et −0,011). Les
  baisses sont faibles devant les médianes (3,6 à 8,4), mais le critère « ne baisse pas »
  n'est pas tenu.
- **Ce que le recalage apporte** : la dérive médiane des tuiles fiables des segments publiés
  recalés baisse sur chaque segment mesurable, par exemple de 11,1 à 5,0 µm ou de 13,7 à 5,4 µm
  (champ `drift_abs_median_*` des JSON).
- **La marche** reste sous 2 µm au p95, mais atteint 50 µm au maximum, le plafond.
- Le segment `20260302000001` figure deux fois dans B, sur deux volumes : il s'agit
  probablement de la même surface, donc pas de deux mesures indépendantes.
- Hypothèse non testée pour les baisses : au bord d'une tuile, une marche de 40 à 50 µm incline
  les normales recalculées et brouille le profil. La tester demanderait un nouveau correctif,
  puis un échantillon neuf.

## 8. Reste à faire

- Comparaison avec `tifxyz_snap` (22 décembre 2026) : `tifxyz_snap` place mieux les segments que T10
  sur 9 segments sur 9. [Protocole et résultats](T10-comparaison-tifxyz-snap-protocole.md)
- Contrôle après `tifxyz_snap` (22 décembre 2026) : la carte T10 repère une partie des erreurs restantes,
  mais pas mieux qu'un indice tiré de `tifxyz_snap`. [Protocole et résultats](T10-controle-apres-snap.md)
- Encre après `tifxyz_snap` (22 décembre 2026) : sa sortie brute dégrade la détection d'encre sur les 9
  segments mesurés. [Protocole et résultats](T10-encre-apres-snap.md)
- Correction lissée de `tifxyz_snap` (23 décembre 2026) : aucun gain démontré sur l'encre.
  [Protocole et résultats](T10-encre-snap-lisse.md)
- Décision du PO (22 novembre 2026) : candidater en novembre en déclarant l'échec de 2b-2, puis
  tester en décembre l'hypothèse des marches sur un échantillon neuf.
- Section 9 : preuve sur dérive naturelle (faite). La candidature de novembre n’a pas été envoyée. Celle de décembre ne le sera pas non plus (décision du PO, 22 décembre 2026) ; le [dossier](T10-progress-prize-2026-12-en.md) est conservé.
- L'écart de la section 4 reste : les sauts de feuille ne sont pas revendiqués dans la candidature.

## 9. Dérive naturelle sur PHerc0814, règle figée avant calcul

L'exemple de la section 6 (tuile (5, 17)) avait été choisi après inspection. Cette règle,
commitée avec son [script](T10_derive_naturelle.py) avant toute exécution, le remplace pour la
candidature :

- **Segments** : tous les segments publiés non remplacés du volume `20250804134230` (PHerc0814,
  9,362 µm, codec standard).
- **Traitement** : carte, recalage et nouvelle carte avec les réglages par défaut de
  `vesuvius-qc carte --recaler` (tuile 8, fiabilité ≥ 3, lissage 0,5, plafond 50 µm, cible =
  décalage habituel du segment).
- **Population** : les tuiles recalées dont la dérive dépasse 25 µm en valeur absolue avant
  recalage. La dérive après recalage est mesurée par rapport à la référence de la carte d'avant.
- **Rapporté** : nombre de tuiles, part dont la dérive diminue, médianes avant et après,
  fiabilité avant et après. Aucun seuil de réussite : c'est une description.
- **Figure** : la tuile de la population à la plus forte dérive avant recalage, choisie sans voir
  le résultat. Deux coupes CT et le rendu aplati des 3 × 3 tuiles autour, avant et après.
- Interdit après calcul : changer de segments, de seuil, de réglages ou de tuile illustrée.

### Résultats (22 novembre 2026)

19 segments sur 19 traités, sans erreur, et tous ont des tuiles dans la population.
[Données](t10-derive-naturelle.json)

| | Avant | Après recalage |
|---|---:|---:|
| Tuiles recalées à \|dérive\| > 25 µm | 1 648 | — |
| \|Dérive\| médiane (quartiles) | 31,3 µm (27,8–37,6) | 14,4 µm (7,7–22,0) |
| Part dont la dérive diminue | — | 94,7 % |
| Part revenue sous 25 µm | — | 82 % |
| Part qui dépasse la cible (changement de signe) | — | 7 % |
| Fiabilité médiane | 4,60 | 4,50 |

Tuile illustrée par la règle : segment `20250925204843`, tuile (20, 57), dérive −49,9 → −32,5 µm.

![Coupes CT de la tuile (20, 57)](t10-coupes-20250925204843.png)

- Le tracé corrigé se déplace d'environ 18 µm vers la bande claire et reste sur la même feuille.
- La coupe du bas montre la marche à la frontière de tuile (colonnes 159-160) : les points de la
  tuile voisine sont gelés.
- Rendu aplati des 3 × 3 tuiles : les fibres restent visibles, sans gain net de netteté.
  [Rendu](t10-rendu-20250925204843.png)

Données PHerc0814 par Vesuvius Challenge, *CT Scans of Herculaneum Papyri*,
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

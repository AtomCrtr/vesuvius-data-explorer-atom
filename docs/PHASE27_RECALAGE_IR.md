# Phase 27 · Sensibilité des faux positifs au recalage de Frag6

**Aucune translation fiable ne ressort de la comparaison des contours.** Sur Frag6-1 et Frag6-2, on ne peut donc pas attribuer une fraction mesurée des 163 329 faux positifs au recalage. Dans une fenêtre de ±8 pixels natifs par axe, même le déplacement commun le plus favorable ne réduirait leur nombre que de 5,35 %. Cette limite porte sur une translation rigide et sur ces deux zones déjà connues. Aucune correction appliquée.

## Comparaison des images sans consulter le tracé

L’[image infrarouge publiée](https://dl.ash2txt.org/fragments/Frag6/PHerc51Cr4Fr8.volpkg/working/PHerc0051Cr04Fr08_53keV_3.24um/surface_processing/ir.png) et le masque ont 8 853 lignes et 6 205 colonnes. À partir des fenêtres natives de phase 24, le calcul compare les normes des gradients de l’infrarouge et de la moyenne des couches scanner 30 à 34. Chaque déplacement (ligne, colonne) indique où lire l’infrarouge par rapport au scanner. Les valeurs positives vont vers le bas et la droite. Un pixel natif mesure 3,24 µm.

| Zone | Corrélation à l’origine | Pic à σ 2 | Position | Position à σ 4 | Quadrants concordants |
|---|---:|---:|---:|---:|---:|
| Frag6-1 | 0,011 | 0,026 | (+32, +15) | (+32, +11) | 1/4 |
| Frag6-2 | −0,020 | 0,102 | (+32, +19) | (+32, +21) | 2/4 |

Les deux pics se situent en bord de recherche. Le [protocole](validation/phase27-protocol.md) exigeait notamment un pic intérieur et au moins trois quadrants concordants. Le signal IR peut lui-même contenir de l’encre. Les contours sont des indices indirects, sans repères anatomiques certifiés.

**Contrôle exploratoire supplémentaire.** Après avoir observé ces pics en bordure, la recherche a été étendue à ±96 pixels avant de relire le tracé. À σ 2 puis 4, les pics passent à (+62, +14) puis (+58, +65) sur Frag6-1 et à (−96, −29) puis (−62, −21) sur Frag6-2. Les quadrants restent discordants. La marge de sécurité du masque passe de 48 à 112 pixels. Le support de Frag6-2 diminue ainsi de 186 624 à 167 793 pixels. Cette extension ne confirme aucun décalage commun.

## Que pourrait changer une translation ?

Les prédictions initiales à 0,221 et les pixels valides des cœurs de phase 26 restent fixes. Seule la lecture du tracé change. Un gain compte un faux positif qui devient vrai et une perte le mouvement inverse. La différence mesure la réduction nette du nombre de faux positifs. Les résultats ci-dessous optimisent a posteriori ce bilan sur les deux zones ensemble.

| Limite par axe | Meilleur déplacement commun | Gains | Pertes | Réduction maximale | Hausse maximale |
|---|---:|---:|---:|---:|---:|
| ±4 px (12,96 µm) | (+4, −4) | 5 520 | 1 041 | 4 479 (2,74 %) | 4 273 |
| ±8 px (25,92 µm) | (+8, −8) | 10 990 | 2 259 | 8 731 (5,35 %) | 8 582 |
| ±16 px (51,84 µm) | (+16, −16) | 21 834 | 5 128 | 16 706 (10,23 %) | 16 787 |
| ±32 px (103,68 µm) | (+32, −32) | 44 456 | 12 818 | 31 638 (19,37 %) | 34 896 |

À ±32 pixels, deux translations optimisées séparément retireraient au maximum 17 284 faux positifs sur 107 217 pour Frag6-1 et 14 555 sur 56 112 pour Frag6-2. Il en resterait 131 490. Ces bornes dépendent du domaine exploré et ne couvrent ni rotation ni déformation locale.

Les pics de corrélation des images donnent une autre indication. Si on les appliquait malgré l’échec des critères, Frag6-1 gagnerait 10 849 pixels et en perdrait 5 105. Frag6-2 en gagnerait 2 931 et en perdrait 8 447. Le solde global de 228 (0,14 %) masque donc deux effets opposés. Les déplacements qui maximisent l’accord avec le tracé vont vers la gauche alors que les pics principaux vont vers la droite. Choisir les premiers à partir des annotations introduirait un biais.

## Vérification et suite

- [Protocole](validation/phase27-protocol.md) dans a86e06e. [Pics initiaux](validation/phase27-geometry.json) dans 5a2df94 et [recherche élargie](validation/phase27-wide.json) dans 001e365, avant relecture du tracé.
- [Calcul](validation/phase27.py), [résultats par zone](validation/phase27-eval.json), [grilles des gains et pertes](validation/phase27-maps.json) et [audit direct](validation/phase27_audit.py). Le premier calcul pondère les pixels natifs puis utilise la corrélation par FFT. Le second relit chaque pixel prédit positif pour les 8 450 comparaisons. Les effectifs concordent partout, y compris avec la phase 26 à l’origine.
- Depuis la racine du dépôt avec les données de phase 24, exécuter `python docs/validation/phase27.py geometry <data>`, puis remplacer `geometry` par `wide` et enfin `eval`. Lancer `python docs/validation/phase27_audit.py <data>`. Remplacer `<data>` par le dossier historique des données. La suite standard compte 383 succès, 13 tests ignorés et 8 désélectionnés.

**Phase suivante proposée.** Distinguer les erreurs proches du tracé de celles qui restent hors de l’encre pour toutes les translations testées. Mesurer leur concentration par composante et vérifier si les mêmes amas persistent sur les trois grilles décalées de phase 26. Ce contrôle ne dépend pas du choix d’une translation optimale.

Données [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084).

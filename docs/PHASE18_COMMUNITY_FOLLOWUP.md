# PHerc0343P · Matched depth order and tiling

**Brouillon, non envoyé · Draft, unsent**

Thanks for sharing the matched runs and the Villa check. We ran checkpoint A on PHerc0343P layers 02–63 with 256 px tiles. We froze the maps before opening the labels and selected the evaluation pixels before computing ROC-AUC. This was a non-blind follow-up. We already knew your results.

| Layer order and stride | Native grid, 301 µm exclusion | Approximate 8.64 µm grid |
|---|---:|---:|
| Ascending, 256 | 0.6150 | 0.6124 |
| Descending, 256 | 0.8967 | 0.9008 |
| Ascending, 128 | 0.6229 | 0.6208 |
| Descending, 128 | 0.9250 | 0.9306 |

At stride 128 with Hann blending, reversing the layers improved native-grid ROC-AUC by 0.3021 (95% paired component bootstrap interval 0.1810 to 0.3802, 10 components). With descending layers, switching from stride 256 to 128 added 0.0283. On the approximate grid, the descending map beat all 2,000 cyclic shifts of the labels. The ascending map beat 1,926.

Our closest match across 216 predefined interpretations missed the 2% reconstruction criterion. The largest discrepancy was 4.48% for PHerc0500P2 clean pixels. On PHerc0343P we obtained 248,410 ink and 1,986,709 clean pixels. We treated that comparison as descriptive. We could not verify layer hashes against your copy. Training independence is plausible but unverified for PHerc0343P.

Could you clarify which filtering step accounts for the change from 247,538 / 2,021,316 to 227,278 / 1,827,547 pixels between the two reports? Layer SHA-256 values would also help us check input identity.

Thanks to the Vesuvius Challenge team for the fragment data, registration and infrared tracings (CC BY-NC 4.0).

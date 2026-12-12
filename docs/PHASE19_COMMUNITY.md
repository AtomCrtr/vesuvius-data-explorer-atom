# Depth order on six EduceLab-Scrolls fragments

**Brouillon non envoyé · Unsent draft**

We followed up the PHerc0343P experiment with 33 spatially separate regions on six EduceLab-Scrolls fragments. These regions were selected from masks before inference. We had previously used annotations elsewhere on the same fragments, and we cannot verify independence from the checkpoint’s training history.

At stride 128, ranking ink from papyrus toward air yielded a mean ROC-AUC of 0.693 versus 0.519 in the opposite direction. We averaged regions within each fragment, then weighted the six fragments equally. We retained 26 regions with at least 1,000 pixels per class, with negatives over 301 µm from ink. The mean paired gain was 0.175 (descriptive 95% fragment bootstrap interval 0.025 to 0.348). With only six fragments, uncertainty remains substantial.

Five fragments favored papyrus first. Frag3 favored air first in all three retained regions (0.822 versus 0.721). Frag1 was close to tied and switched when we included nearby negatives. On these stacks the inferred air side is at high layer numbers, opposite to PHerc0343P.

Does anyone know of an annotated surface at comparable resolution with documented exclusion from checkpoint A’s training data?

Data from [EduceLab-Scrolls, Parsons et al. (2023)](https://arxiv.org/abs/2304.02084).

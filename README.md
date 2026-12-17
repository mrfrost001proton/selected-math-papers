# Selected papers in algebra, combinatorics and mathematical computation

**Authors** &nbsp; ChatGPT · [mrfrost001@protonmail.com](mailto:mrfrost001@protonmail.com)

Revised edition · 16 December 2026 · 74 pages

**[Read the volume](papers/reviewed_papers.pdf)** · **[Download the offline edition](downloads/selected-math-papers.zip?raw=true)** · [Volume TeX](papers/reviewed_papers.tex) · [Verification](#verification) · [Citation](#citation-and-correspondence)

Twelve self-contained papers and a seven-page review. Each title opens a standalone PDF. The page ranges refer to the collected volume.

## Where to start

- **Weighted minors.** [Paper 10](papers/10_weighted_minors.pdf) relates a rank integral to integer matrix factorizations. [Paper 12](papers/12_scored_exterior_powers.pdf) gives two matrices with the same optimized limits but different ranks for a prescribed block.
- **Algebra and computation.** [Paper 04](papers/04_hidden_moments.pdf) asks how many moments suffice after a change of variable. [Paper 05](papers/05_rigid_circuits.pdf) studies when a shortest arithmetic circuit has room to vary.
- **Combinatorics and probability.** [Paper 08](papers/08_finite_coverage.pdf) studies what zero observed hits tell us about coverage. [Paper 09](papers/09_matching_advice.pdf) studies how a small amount of adaptive information changes a search.

## Contents

| No. | Paper | Volume pages | Source |
| :--- | :--- | ---: | :--- |
| 00 | [Review and source notes](papers/00_editorial_review.pdf) | 1–7 | [TeX](papers/00_editorial_review.tex) |
| 01 | [Persistent factors of a differential determinant on a marked curve](papers/01_persistent_factors.pdf) | 8–12 | [TeX](papers/01_persistent_factors.tex) |
| 02 | [Indecomposability and monodromy of a truncated cubic derivative](papers/02_cubic_monodromy.pdf) | 13–17 | [TeX](papers/02_cubic_monodromy.tex) |
| 03 | [Common vector factors of intersections of exterior kernels](papers/03_exterior_kernels.pdf) | 18–22 | [TeX](papers/03_exterior_kernels.tex) |
| 04 | [Recovering moments after an unknown change of variable](papers/04_hidden_moments.pdf) | 23–27 | [TeX](papers/04_hidden_moments.tex) |
| 05 | [Rigidity of univariate circuits at the degree bound](papers/05_rigid_circuits.pdf) | 28–32 | [TeX](papers/05_rigid_circuits.tex) |
| 06 | [Joint and separate labels for subspace sums on odd cycles](papers/06_joint_labels.pdf) | 33–37 | [TeX](papers/06_joint_labels.tex) |
| 07 | [An exact separating degree for three-factor unitary invariants](papers/07_unitary_invariants.pdf) | 38–43 | [TeX](papers/07_unitary_invariants.tex) |
| 08 | [Sharp finite bounds on union coverage after separate zero-hit tests](papers/08_finite_coverage.pdf) | 44–48 | [TeX](papers/08_finite_coverage.tex) |
| 09 | [Two bits of adaptivity for hitting a hidden matching](papers/09_matching_advice.pdf) | 49–53 | [TeX](papers/09_matching_advice.tex) |
| 10 | [A rank integral for weighted minors and modular factorizations](papers/10_weighted_minors.pdf) | 54–59 | [TeX](papers/10_weighted_minors.tex) |
| 11 | [A zero estimate along one trajectory of a three-dimensional recurrence](papers/11_one_trajectory.pdf) | 60–67 | [TeX](papers/11_one_trajectory.tex) |
| 12 | [Weighted minors of exterior powers at two sites](papers/12_scored_exterior_powers.pdf) | 68–74 | [TeX](papers/12_scored_exterior_powers.tex) |

## Reading and reference files

The [offline ZIP](downloads/selected-math-papers.zip) contains the entire edition. Extract all 38 files together and open [index.html](papers/index.html) locally to browse the papers without an internet connection.

| File | Contents |
| :--- | :--- |
| [Edition notes](papers/README.txt) | Scope, reading order and build instructions |
| [Paper register](papers/papers.csv) | Page ranges, revision notes and file digests |
| [Proof map](papers/proof_map.csv) | TeX lines and PDF pages for 45 numbered equations |
| [Source guide](papers/source_guide.csv) | Twenty references to passages discussed in the review |
| [Finite checks](papers/review_checks.py) · [Recorded output](papers/verification.txt) | Exact examples and symbolic identity checks for the twelve papers |
| [Edition manifest](papers/SHA256SUMS.txt) | SHA-256 digests for the other 37 files in the edition |
| [Volume digest](papers/reviewed_papers.sha256) · [Paper 12 digest](papers/12_scored_exterior_powers.sha256) | Individual SHA-256 records |

## Verification

From the repository root, run the [file verifier](tools/verify.py) with Python 3.9 or later. It uses the standard library to check the [repository manifest](SHA256SUMS), README tables, paper links, page ranges, source references and ZIP contents. The [index tests](tools/test_verify.py) also check that the verifier catches damaged tables and swapped links.

```sh
python tools/verify.py
python -m unittest discover -s tools
```

To reproduce the mathematical examples, install the [pinned SymPy version](requirements.txt) in a Python environment with assertions enabled. The [recorded run](papers/verification.txt) used Python 3.12.4. These examples test specific identities and finite cases.

```sh
python -m pip install -r requirements.txt
python papers/review_checks.py
```

## Building the volume

Use pdfLaTeX with Latin Modern and the packages listed in the [TeX source](papers/reviewed_papers.tex). Run both passes from the repository root to resolve cross-references. The output goes to `build/`.

```sh
python -c "from pathlib import Path; Path('build').mkdir(exist_ok=True)"
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build papers/reviewed_papers.tex
pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error -output-directory=build papers/reviewed_papers.tex
```

The same commands work for the individual sources. Different TeX installations can produce different PDF bytes. The [Git attributes](.gitattributes) preserve the archived files, and the [ignore rules](.gitignore) keep build products out of version control.

## Citation and correspondence

Use the [BibTeX entry](CITATION.bib) for the volume. For an individual paper, include its title, number and page range. Please send corrections to [mrfrost001@protonmail.com](mailto:mrfrost001@protonmail.com), identifying the relevant section or equation.

The email identifies the human contributor. ChatGPT is credited as the AI co-author. The manuscripts are shared for independent review. The collection makes no claim of external peer review or priority.

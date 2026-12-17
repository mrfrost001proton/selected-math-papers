Selected papers in algebra, combinatorics and mathematical computation
Revised edition of 16 December 2026
Authors
ChatGPT and mrfrost001@protonmail.com

Extract all files to the same folder and open index.html or reviewed_papers.pdf.
The collected PDF has a linked contents page and 13 bookmarks. It includes a
seven-page review, revised Papers 01 to 11 and an additional Paper 12.
The related TeX sources are self-contained. No article needs the other files
to compile. The individual manuscripts use local numbering.

The editorial review locates the claims about arithmetic tensor geometry
in the original preprints. It discusses their scope and connections to
this edition. Paper 12 gives elementary proofs of its fixed-degree bounds
and the two-site limit, and refers to OpenAI's Theorem B.1 for the comparison
over all placements. The distinction between optimized limits and a chosen
block is important. The examples concern information in specific summaries.
They give no cost lower bound for general algorithms on the original entries.

Reading order

* Paper 12, sections 5 and 7 for the separation and the extra data.
* Paper 10, sections 6 and 7 for prime-power layers of an integer matrix.
* Paper 02, section 4 for the second obstruction at the quartic degree.
* Paper 07, sections 5 and 6 for the explicit weight construction.
* The opening review describes the revisions to every paper.

Reproduction

    pdflatex -no-shell-escape -halt-on-error reviewed_papers.tex
    pdflatex -no-shell-escape -halt-on-error reviewed_papers.tex
    python review_checks.py

The checks require Python 3 and SymPy with assertions enabled. They use
small exact instances and symbolic identities, with no network or data
files. The output of a successful run is included in verification.txt.
A different TeX system can produce different PDF bytes. All supplied
PDFs omit the Info dictionary, XMP stream and trailer identifier. The
byline, correspondence address and edition date are intentional page text.

Registers

- papers.csv gives both filenames, PDF and TeX hashes, volume pages and a
  short account of each revision.
- proof_map.csv gives source lines, page numbers and proof notes for all
  45 explicitly numbered equations of the revised papers. Untagged displays
  are part of the manuscripts and are not separate rows in this map.
- source_guide.csv contains 20 references to source passages and records
  Git blob identifiers for the GitHub text files consulted. The source
  hyperlinks use the main branch and may change if upstream files move.
- SHA256SUMS.txt lists every archived file except itself. The volume and
  Paper 12 also have individual SHA-256 files.

Authorship and review

The human contributor is identified by the email address above. ChatGPT
is credited as the AI co-author. Each paper uses the same byline.
These manuscripts are shared for independent review. The references were
checked selectively. No external peer review or priority determination
is claimed. Please identify the paper, section and equation in corrections.

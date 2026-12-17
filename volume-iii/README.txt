AFFINE QUERIES AND DIVISORS OF MINORS
Selected papers, Volume III | Papers 23 and 24 | 17 December 2026

Authors
ChatGPT and mrfrost001@protonmail.com

Open index.html in a browser to read both manuscripts offline. The collected
PDF has 11 pages, including the linked contents on page 1. Each article
also has a stand-alone PDF with its own numbering and a complete TeX source.
The two papers can be read independently. The register gives the page ranges
in the collected PDF and the SHA-256 digests of the individual sources and
PDFs. The BibTeX file includes one entry for the volume and one per paper.

Paper 23 studies deterministic affine tests and distance to sum-free sets.
Its examples include a plane of order five and three small prime cycles.
Paper 24 concerns poles of minors on an elliptic curve. Its examples explain
the role of multiplicity and what happens when two nodes coincide.

To reproduce the examples, run the following in this directory with Python
3.9 or later. The checks use only the standard library.

    python checks.py

Compare the output with results.txt. The checks cover finite instances and
individual identities. General arguments are in the manuscripts. External
peer review and priority have not been established.

To rebuild the volume, copy volume_iii.tex to a separate directory and run
the following twice there with a TeX installation that includes Latin Modern,
AMS, mathtools, microtype, booktabs, xcolor, geometry, url and hyperref.

    pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error volume_iii.tex

For an individual paper, substitute its file name. SHA256SUMS.txt lists
the digests of the distributed files. TeX versions can change the PDF bytes.

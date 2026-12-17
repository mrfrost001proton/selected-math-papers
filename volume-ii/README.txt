CURVES, FORMS AND FINITE MODELS
Selected papers, Volume II | Papers 13-22 | 17 December 2026
Authors: ChatGPT and mrfrost001@protonmail.com

Open index.html in a browser to read the collection offline. The volume is
46 pages long, including its contents page. Each article has an independent
PDF and a complete TeX source. References in the combined manuscript restart
for each paper. The individual papers have their own page numbers.

Papers 13 and 14 use the same geometric family. Read 15 before 16 for the
definition of translated marks. Each of the remaining papers stands alone.
The paper register lists titles, page ranges and SHA-256 digests. The BibTeX
file includes one entry for the volume and one for each paper.

For the finite checks, use Python 3.9 or later and SymPy 1.13.1. From this
directory run the following in a Python environment with SymPy installed.

    python checks.py

Compare the output with results.txt. The examples test selected consequences
of the proofs. External peer review and priority have not been established.

For a new build, copy the desired .tex file to a separate directory. Run
the following twice in that directory, substituting the name of the source
for an individual article. Use a TeX installation with Latin Modern, AMS,
mathtools, microtype, booktabs, xcolor, geometry, url and hyperref.

    pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error volume_ii.tex

The included SHA256SUMS.txt lists the file digests for this edition. TeX versions may change the PDF bytes.

# Marked norms, cyclic carries, and exact scalar recovery

An English-language, unsigned research note with complete proofs, executable
oracle-reduction pseudocode, exact operation counts, and independent finite checks.

## Read

[Open the PDF](marked_norms_scalar_recovery.pdf).
The [LaTeX source](marked_norms_scalar_recovery.tex), [verification code](verify.py),
[exact results](results.json), and [privacy audit](privacy_audit.json) accompany it.

## Mathematical scope

Two consecutive values of the specified even mark recover an oriented phase.
Cyclic carry tests recover the complete scalar with exactly
`2 * (ceil(log2(n)) + 1)` calls to an exact mark evaluator. This is an oracle
reduction, not a construction of that evaluator. A separate theorem gives the
sharp state-dimension bound `(n + 1) / 2` for stable linear realizations and a
corresponding degree-16 semilinear bound. No unrestricted nonlinear circuit
lower bound or solution of an unknown discrete logarithm is claimed.

The tests cover all 2,136 points of the six stated small fibres, plus six
known-scalar tests for the specified secp256k1 data. Reference mark oracles are
constructed only for verification. The tests do not replace the proofs.

## Rebuild and verify

The verification code uses only the Python standard library. The document build
also requires pdfLaTeX, Latin Modern and the LaTeX packages declared in the
source, plus PyMuPDF (`fitz`). Run with assertions enabled:

```sh
python3 verify.py
python3 build.py
sha256sum --check SHA256SUMS
```

The build checks exact results, compiles twice with shell escape disabled,
rejects overfull boxes and unresolved references, removes descriptive PDF
metadata and trailer identifiers, and audits the output. Build logs and
intermediate TeX files are not included in the publication.

## Document privacy

The article has no author line or date. The published PDF has no author, title,
subject, keywords, creator, producer, creation date, modification date, XMP,
trailer Info entry, document ID, or embedded attachments. Technical structure
such as page dimensions, fonts and the PDF version remains necessary.
References retain source titles and module paths without personal identifiers.

This applies to the document and its new supporting files. It does not erase
existing repository content or Git history, conceal the repository account, or
make the public GitHub publication untraceable.

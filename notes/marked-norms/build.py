#!/usr/bin/env python3
"""Compile the English note, rerun exact checks, and audit PDF privacy.
Requires Python 3, PyMuPDF, pdfLaTeX, and the LaTeX packages in the source.
No shell escape, personal metadata, attached files, or external network access.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import fitz

ROOT = Path(__file__).resolve().parent
STEM = 'marked_norms_scalar_recovery'


def run() -> None:
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    report = ROOT / 'results.json'
    expected = json.loads(report.read_text(encoding='utf-8')) if report.exists() else None
    subprocess.run([sys.executable, str(ROOT / 'verify.py')], cwd=ROOT, check=True)
    observed = json.loads(report.read_text(encoding='utf-8'))
    if expected is not None and observed != expected:
        raise RuntimeError('Exact verification output differs from the bundled reference.')
    with tempfile.TemporaryDirectory(prefix='marked-norm-build-') as tmp:
        work = Path(tmp)
        command = ['pdflatex', '-no-shell-escape', '-interaction=nonstopmode',
                   '-halt-on-error', '-output-directory=' + str(work),
                   str(ROOT / (STEM + '.tex'))]
        for _ in range(2):
            result = subprocess.run(command, cwd=ROOT, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if result.returncode:
                raise RuntimeError(result.stdout[-12000:])
        log = (work / (STEM + '.log')).read_text(errors='replace')
        if 'Overfull' in log or 'undefined references' in log:
            raise RuntimeError('Typesetting overflow or unresolved references.')
        doc = fitz.open(work / (STEM + '.pdf'))
        doc.set_metadata({})
        doc.del_xml_metadata()
        for key in ('Info', 'ID'):
            doc.xref_set_key(-1, key, 'null')
        doc.xref_set_key(doc.pdf_catalog(), 'Metadata', 'null')
        target = ROOT / (STEM + '.pdf')
        doc.save(target, garbage=4, deflate=True, clean=True, no_new_id=True)
        doc.close()
    doc = fitz.open(ROOT / (STEM + '.pdf'))
    private_fields = ('author', 'title', 'subject', 'keywords', 'creator',
                      'producer', 'creationDate', 'modDate', 'trapped')
    for key in private_fields:
        if doc.metadata.get(key):
            raise RuntimeError('Nonempty metadata field: ' + key)
    for key in ('Info', 'ID'):
        if doc.xref_get_key(-1, key)[0] != 'null':
            raise RuntimeError('Unexpected trailer key: ' + key)
    if doc.get_xml_metadata() or doc.embfile_count():
        raise RuntimeError('XMP or embedded attachments found.')
    text = '\n'.join(page.get_text() for page in doc)
    if re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text):
        raise RuntimeError('An email address appears in the document.')
    for value in ('/mnt/data/', '/home/', '/Users/'):
        if value in text.lower():
            raise RuntimeError('Identifying text found: ' + value)
    for page in doc:
        if list(page.annots() or []):
            raise RuntimeError('Unexpected PDF annotations.')
    if len(doc) != 8:
        raise RuntimeError('Unexpected pagination: ' + str(len(doc)))
    audit = {
        'language': 'English',
        'pages': len(doc),
        'author_and_descriptive_metadata': 'absent',
        'creation_and_modification_dates': 'absent',
        'xmp': 'absent',
        'trailer_info_and_id': 'absent',
        'attachments': 0,
        'personal_identifiers_in_extracted_text': 'none detected',
        'scope': 'Document privacy only; GitHub retains repository and commit history.',
        'verification': 'All six fibres and six known-scalar specialization tests passed.',
    }
    doc.close()
    (ROOT / 'privacy_audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    names = [STEM + '.pdf', STEM + '.tex', 'verify.py', 'results.json',
             'build.py', 'README.md', 'privacy_audit.json']
    lines = [hashlib.sha256((ROOT / name).read_bytes()).hexdigest() + '  ' + name for name in names]
    (ROOT / 'SHA256SUMS').write_text('\n'.join(lines) + '\n', encoding='ascii')
    print('PASS: eight-page English PDF; no descriptive metadata, dates, XMP, Info, or ID.')


if __name__ == '__main__':
    run()

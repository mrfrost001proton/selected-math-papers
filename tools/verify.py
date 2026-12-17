"""Verify the collected papers, index and offline archive with Python 3.9+.

Authors
ChatGPT and mrfrost001@protonmail.com
"""

import csv
from hashlib import sha256
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile


ROOT = Path(__file__).resolve().parents[1]
PAPERS = ROOT / "papers"
ZIP = ROOT / "downloads" / "selected-math-papers.zip"
SECOND = ROOT / "volume-ii"
ZIP_II = ROOT / "downloads" / "selected-math-papers-volume-ii.zip"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def manifest(path):
    entries = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        value, name = line.split("  ", 1)
        check(re.fullmatch(r"[a-f0-9]{64}", value), f"Invalid digest for {name}")
        check(name and not name.startswith("/") and "\\" not in name
              and ":" not in name and ".." not in PurePosixPath(name).parts,
              f"Invalid entry in {path.name}")
        check(name not in entries, f"Duplicate entry {name}")
        check(digest(path.parent / name) == value, f"SHA-256 mismatch for {name}")
        entries[name] = value
    return entries


def records(name, directory=PAPERS):
    with (directory / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check_index(rows, files, second_rows):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    headings = {re.sub(r"[^a-z0-9 -]", "", t.lower()).replace(" ", "-")
                for t in re.findall(r"^#+ (.+)$", text, re.MULTILINE)}
    targets = set(files) | {"SHA256SUMS"}
    found = set()
    for url in re.findall(r"\]\(([^)\s]+)\)", text):
        if url.startswith("#"):
            check(url[1:] in headings, f"Unknown section {url}")
        elif not url.startswith(("https://", "mailto:")):
            name = url.split("?", 1)[0].split("#", 1)[0]
            check(name in targets, f"Unknown path {name}")
            found.add(name)
    missing = targets - found - {"README.md"}
    check(not missing, f"No link for {sorted(missing)}")
    indexed, volume_two = [], []
    for table in re.findall(r"(?:^\|[^\n]*\n?)+", text, re.MULTILINE):
        grid = [[s.strip() for s in line.strip("|").split("|")]
                for line in table.splitlines()]
        check(len(grid) > 2 and all(len(r) == len(grid[0]) for r in grid),
              "Invalid README column count")
        check(all(re.fullmatch(r":?-{3,}:?", c) for c in grid[1]),
              "Invalid table delimiter")
        if grid[0][0] == "No.":
            indexed.extend(grid[2:])
        if grid[0][0] == "Paper":
            volume_two.extend(grid[2:])
    check(len(volume_two) == len(second_rows) == 10, "Volume II article count")
    page = 2
    for i, (entry, meta) in enumerate(zip(volume_two, second_rows), 13):
        start, end = int(meta["volume_from"]), int(meta["volume_to"])
        number = str(i)
        check(start == page and start <= end and meta["paper"] == number,
              f"Unexpected pages or number at {number}")
        page = end + 1
        check(entry == [number, f"[{meta['title']}](volume-ii/{meta['pdf']})",
                        f"{start}–{end}", f"[TeX](volume-ii/{meta['tex']})"],
              f"README mismatch for paper {number}")
        check(meta["authors"] == "ChatGPT and mrfrost001@protonmail.com",
              f"Credit mismatch at {number}")
        for kind in ("pdf", "tex"):
            check(files["volume-ii/" + meta[kind]] == meta["sha256_" + kind],
                  f"Register mismatch for {meta[kind]}")
    check(page == 47, "Volume II must end on page 46")
    check(len(indexed) == len(rows), "Paper count mismatch")
    page = 1
    for i, (entry, meta) in enumerate(zip(indexed, rows)):
        start, end = int(meta["volume_from"]), int(meta["volume_to"])
        number = f"{i:02d}"
        check(start == page and start <= end and meta["paper"] == number,
              f"Unexpected pages or number at {number}")
        page = end + 1
        check(entry == [number, f"[{meta['title']}](papers/{meta['pdf']})",
                        f"{start}–{end}", f"[TeX](papers/{meta['tex']})"],
              f"README mismatch for paper {number}")
        for kind in ("pdf", "tex"):
            check(files["papers/" + meta[kind]] == meta["sha256_" + kind],
                  f"Register mismatch for {meta[kind]}")
    check(page == 75, "The volume must cover pages 1 through 74")


def check_map(rows):
    by_id = {row["paper"]: row for row in rows}
    volume = (PAPERS / "reviewed_papers.tex").read_text("utf-8").splitlines()
    entries = records("proof_map.csv")
    for item in entries:
        row = by_id[item["article"]]
        check(item["tex_source"] == row["tex"], "Mismatched TeX source")
        section = (PAPERS / row["tex"]).read_text("utf-8").splitlines()
        a, b = int(item["tex_line"]), int(item["volume_line"])
        check(1 <= a <= len(section) and 1 <= b <= len(volume)
              and section[a-1].strip() == volume[b-1].strip(),
              f"Source mismatch at {row['tex']} line {a}")
        page = int(item["volume_page"])
        i, j = int(row["volume_from"]), int(row["volume_to"])
        check(i <= page <= j and i + int(item["article_page"]) - 1 == page,
              f"Page mismatch at {row['tex']} line {a}")
    return len(entries)


def check_second(files, rows):
    entries = manifest(SECOND / "SHA256SUMS.txt")
    entries["SHA256SUMS.txt"] = digest(SECOND / "SHA256SUMS.txt")
    check(entries == {k[len("volume-ii/"):]: v for k, v in files.items()
                      if k.startswith("volume-ii/")}, "Volume II manifest mismatch")
    with zipfile.ZipFile(ZIP_II) as archive:
        check(sorted(archive.namelist()) == sorted(entries), "Volume II ZIP contents")
        for name, value in entries.items():
            check(sha256(archive.read(name)).hexdigest() == value,
                  f"Volume II archive mismatch for {name}")
    index = (SECOND / "index.html").read_text(encoding="utf-8")
    urls = set(re.findall(r'href="([^"]+)"', index))
    check(all(u in entries or u.startswith("mailto:") for u in urls),
          "Unknown link in offline index")
    volume = (SECOND / "volume_ii.tex").read_text(encoding="utf-8")
    citations = (SECOND / "citations.bib").read_text(encoding="utf-8")
    pos = 0
    for record in rows:
        number = record["paper"]
        check({record["pdf"], record["tex"]} <= urls, f"Missing paper {number}")
        check("selected2026paper" + number + "," in citations and
              "volume-ii/" + record["pdf"] in citations, f"Missing citation for {number}")
        tex = (SECOND / record["tex"]).read_text(encoding="utf-8")
        body = tex.split(r"\begin{document}", 1)[-1].split(r"\end{document}", 1)[0].strip()
        check(r"\beginpaper{" + number + "}" in body, f"Wrong article number {number}")
        check(volume.count(body) == 1 and volume.find(body) >= pos,
              f"Volume II source mismatch at {number}")
        pos = volume.index(body) + len(body)
    return len(entries)


def main():
    files = manifest(ROOT / "SHA256SUMS")
    edition = manifest(PAPERS / "SHA256SUMS.txt")
    edition["SHA256SUMS.txt"] = digest(PAPERS / "SHA256SUMS.txt")
    check(edition == {k[7:]: v for k, v in files.items() if k.startswith("papers/")},
          "Edition and repository manifests differ")
    for sidecar in ("reviewed_papers.sha256", "12_scored_exterior_powers.sha256"):
        manifest(PAPERS / sidecar)
    with zipfile.ZipFile(ZIP) as archive:
        check(sorted(archive.namelist()) == sorted(edition), "ZIP file list mismatch")
        for name, value in edition.items():
            check(sha256(archive.read(name)).hexdigest() == value, f"ZIP mismatch for {name}")
    rows = records("papers.csv")
    second_rows = records("papers.csv", SECOND)
    check_index(rows, files, second_rows)
    second_count = check_second(files, second_rows)
    count = check_map(rows)
    print(f"Verified {len(files)} SHA-256 records and {len(edition)+second_count} archived files.")
    print(f"Checked {len(rows)+len(second_rows)} index entries and {count} Volume I equation references.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, csv.Error, zipfile.BadZipFile, IndexError) as error:
        sys.exit(f"Verification failed. {error}")

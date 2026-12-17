"""Verify the collected papers, index and offline archives with Python 3.9+.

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
THIRD = ROOT / "volume-iii"
ZIP_III = ROOT / "downloads" / "selected-math-papers-volume-iii.zip"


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


def check_index(rows, files, second_rows, third_rows):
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
    indexed, volume_two, volume_three = [], [], []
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
        if grid[0][0] == "Article":
            volume_three.extend(grid[2:])
    check_table(files, indexed, rows, PAPERS, 0, 13, 1, 74)
    check_table(files, volume_two, second_rows, SECOND, 13, 10, 2, 46)
    check_table(files, volume_three, third_rows, THIRD, 23, 2, 2, 11)


def check_table(files, grid, rows, directory, first_number, count, first_page, last_page):
    prefix = directory.name + "/"
    check(len(grid) == len(rows) == count, f"Article count for {directory.name}")
    page = first_page
    for i, (entry, meta) in enumerate(zip(grid, rows), first_number):
        start, end = int(meta["volume_from"]), int(meta["volume_to"])
        number = f"{i:02d}"
        check(start == page and start <= end and meta["paper"] == number,
              f"Unexpected pages or number at {number}")
        page = end + 1
        check(entry == [number, f"[{meta['title']}]({prefix}{meta['pdf']})",
                        f"{start}–{end}", f"[TeX]({prefix}{meta['tex']})"],
              f"README mismatch for paper {number}")
        if directory != PAPERS:
            check(meta["authors"] == "ChatGPT and mrfrost001@protonmail.com",
                  f"Credit mismatch at {number}")
        for kind in ("pdf", "tex"):
            check(files[prefix + meta[kind]] == meta["sha256_" + kind],
                  f"Register mismatch for {meta[kind]}")
    check(page == last_page + 1, f"Last page mismatch for {directory.name}")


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


def check_collection(files, rows, directory, archive_path):
    prefix = directory.name + "/"
    stem = directory.name.replace("-", "_")
    entries = manifest(directory / "SHA256SUMS.txt")
    entries["SHA256SUMS.txt"] = digest(directory / "SHA256SUMS.txt")
    check(entries == {k[len(prefix):]: v for k, v in files.items()
                      if k.startswith(prefix)}, f"{directory.name} manifest mismatch")
    with zipfile.ZipFile(archive_path) as archive:
        check(sorted(archive.namelist()) == sorted(entries), f"{directory.name} ZIP contents")
        for name, value in entries.items():
            check(sha256(archive.read(name)).hexdigest() == value,
                  f"{directory.name} archive mismatch for {name}")
    index = (directory / "index.html").read_text(encoding="utf-8")
    urls = set(re.findall(r'href="([^"]+)"', index))
    check(all(u in entries or u.startswith("mailto:") for u in urls),
          "Unknown link in offline index")
    volume = (directory / (stem + ".tex")).read_text(encoding="utf-8")
    citations = (directory / "citations.bib").read_text(encoding="utf-8")
    pos = 0
    for record in rows:
        number = record["paper"]
        check({record["pdf"], record["tex"]} <= urls, f"Missing paper {number}")
        check("selected2026paper" + number + "," in citations and
              prefix + record["pdf"] in citations, f"Missing citation for {number}")
        tex = (directory / record["tex"]).read_text(encoding="utf-8")
        body = tex.split(r"\begin{document}", 1)[-1].split(r"\end{document}", 1)[0].strip()
        check(r"\beginpaper{" + number + "}" in body, f"Wrong article number {number}")
        check(volume.count(body) == 1 and volume.find(body) >= pos,
              f"{directory.name} source mismatch at {number}")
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
    third_rows = records("papers.csv", THIRD)
    check_index(rows, files, second_rows, third_rows)
    second_count = check_collection(files, second_rows, SECOND, ZIP_II)
    third_count = check_collection(files, third_rows, THIRD, ZIP_III)
    archived = len(edition) + second_count + third_count
    indexed = len(rows) + len(second_rows) + len(third_rows)
    count = check_map(rows)
    print(f"Verified {len(files)} SHA-256 records and {archived} archived files.")
    print(f"Checked {indexed} index entries and {count} Volume I equation references.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, csv.Error, zipfile.BadZipFile, IndexError) as error:
        sys.exit(f"Verification failed. {error}")

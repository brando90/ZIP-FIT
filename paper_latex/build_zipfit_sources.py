"""Build three single-entry archives and compile each unpacked archive in isolation.

Run from any directory with Python 3.9+, latexmk, pdfLaTeX, BibTeX and Poppler.
No network, auxiliary files or existing output PDFs are needed.
"""
import gzip
from hashlib import sha256
import io
import os
from pathlib import Path
import re
import subprocess
import tarfile
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "DMLR_2026_ZipFit_v2"
DMLR = "00_dmlr_zipfit_v2"
ARXIV = "00_arxiv_zipfit_v3"
TMLR = "00_tmlr_zipfit_v2_anon"
TARGETS = {DMLR: "DMLR_2026_ZipFit_v2", ARXIV: "arXiv_ZipFit_v3",
           TMLR: "TMLR_2026_ZipFit_v2_anon"}
ANON_LEAK = re.compile(
    r"cs\s*197|sherlock|skampere|mercury[12]|experiments/|obbad|mlauzi|brando90|brando9@|stair-lab|stanford\s+(?:university|school)|"
    r"@(?:cs\.)?stanford\.edu|github\.com/[^/\s]+/zip[-_]fit|/Users/|/dfs/scratch", re.I)
AUTHORS = ["Elyas Obbad", "Brando Miranda", "Iddah Mlauzi", "Rylan Schaeffer",
           "Kamal Obbad", "Suhana Bedi", "Sanmi Koyejo"]


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def inputs(stem):
    files = {p.name: p.read_bytes() for p in SRC.glob("*.tex") if not p.name.startswith("00_")}
    files[stem + ".tex"] = (SRC / (stem + ".tex")).read_bytes()
    if stem == TMLR:
        # Remove private full-line editorial comments. Inline TeX percent signs
        # can control spacing, so leave those in place.
        for name, data in files.items():
            files[name] = b"".join(line for line in data.splitlines(keepends=True)
                                   if not line.lstrip().startswith(b"%"))
    if stem == ARXIV:
        # Inline the named wrapper so automated compilers see one documentclass.
        entry = files[stem + ".tex"]
        marker = b"\\input{00_dmlr_zipfit_v2}"
        check(entry.count(marker) == 1, "unexpected arXiv wrapper")
        body = (SRC / (DMLR + ".tex")).read_bytes().split(b"\n", 1)[1]
        files[stem + ".tex"] = entry.replace(marker, body)
    styles = ["tmlr.sty", "tmlr.bst", "fancyhdr.sty"] if stem == TMLR else ["dmlr2e.sty"]
    for name in styles + ["iclr2025_conference.bib", "references_rylan.bib"]:
        files[name] = (SRC / name).read_bytes()
    # Only the graphics used by the manuscript. Never exclude nested PDF figures.
    for name in ("diagrams/zip-fit-final-schematic.png", "plots/af_all_models3.png",
                 "plots/af_remaining_plot.png", "plots/ce_loss_combined.png",
                 "plots/code_all_models.png", "plots/fig_length_window_ablation.pdf",
                 "plots/fig_zdict_scaling.pdf", "plots/more_alignment_lower_loss.png",
                 "plots/remove_misaligned_data2.png", "plots/runtime_zip_fit_vs_dsir_code.png",
                 "plots/zipf.png"):
        files[name] = (SRC / name).read_bytes()
        if stem == TMLR:
            info = files[name].decode("latin1")
            if name.endswith(".pdf"):
                info += subprocess.check_output(["pdfinfo", SRC / name]).decode()
            check(not ANON_LEAK.search(info) and not any(a in info for a in AUTHORS),
                  "identifying figure metadata in " + name)
    return files


def build(directory, stem):
    env = os.environ.copy()
    for key in ("TEXINPUTS", "BIBINPUTS", "BSTINPUTS", "TEXMFOUTPUT"):
        env.pop(key, None)
    env.update(SOURCE_DATE_EPOCH="1798675200", FORCE_SOURCE_DATE="1")
    r = subprocess.run(["latexmk", "-norc", "-pdf", "-halt-on-error", "-interaction=nonstopmode",
                        stem + ".tex"], cwd=directory, env=env, text=True, errors="replace",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    check(r.returncode == 0, r.stdout[-3000:])
    log = (directory / (stem + ".log")).read_text(errors="replace")
    issues = [line for line in log.splitlines() if re.search(
        r"Overfull|undefined|multiply defined|same identifier|^!|LaTeX Warning:|Package .* Warning:", line, re.I)]
    check(not issues, (stem, issues[:10]))
    pdf = directory / (stem + ".pdf")
    text = subprocess.check_output(["pdftotext", "-layout", pdf, "-"]).decode()
    check("??" not in text and "TBD" not in text and "XXXX" not in text, "unresolved text")
    check("33.86" in text and "0.00360" in text and "0.18936" in text, "missing Python results")
    check("119/120" in text and "0.983" in text, "missing agreement check")
    check(all(v in text for v in ("5.128", "5.380", "5.367", "0.239", "0.00004")),
          "missing matched lexical contrasts")
    first = text.split("\f")[0]
    if stem == TMLR:
        meta = subprocess.check_output(["pdfinfo", "-url", pdf]).decode()
        meta += subprocess.check_output(["pdfinfo", pdf]).decode()
        check("Anonymous authors" in first and not any(a in first for a in AUTHORS), "byline")
        check(not re.search(r"Koyejo|Schaeffer|Miranda|Bedi|Mlauzi|Obbad", first.split("Abstract")[0]), "author in byline")
        # Bibliographic citations to prior work by individual authors are legitimate.
        check(not ANON_LEAK.search(text + meta), "identifying affiliation, contact or repository")
    else:
        check(all(a in first for a in AUTHORS), "incomplete author list")
    return text


def package(stem):
    files = inputs(stem)
    filename = TARGETS[stem] + "_source.tar.gz"
    with TemporaryDirectory(prefix="zipfit-source-") as scratch:
        base = Path(scratch)
        fresh, replay = base / "fresh", base / "replay"
        for name, data in files.items():
            path = fresh / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)
        text = build(fresh, stem)
        bbl = stem + ".bbl"
        files[bbl] = (fresh / bbl).read_bytes()
        archive = base / filename
        with archive.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w") as tar:
                for name, data in sorted(files.items()):
                    if stem == TMLR and name.endswith((".tex", ".bbl", ".bib", ".sty", ".bst")):
                        check(not ANON_LEAK.search(data.decode(errors="replace")), "identity in " + name)
                    member = tarfile.TarInfo(name)
                    member.size = len(data)
                    tar.addfile(member, io.BytesIO(data))
        with tarfile.open(archive, "r:gz") as tar:
            check(tar.getnames() == sorted(files), "archive manifest mismatch")
            for item in tar:
                check(item.isfile() and item.name in files, "unexpected member")
                path = replay / item.name
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(tar.extractfile(item).read())
                check(path.read_bytes() == files[item.name], "member mismatch")
        check(build(replay, stem) == text, "extracted archive differs from clean build")
        pdf = stem + ".pdf"
        (SRC / pdf).write_bytes((replay / pdf).read_bytes())
        if stem == DMLR:
            (SRC / bbl).write_bytes(files[bbl])
        (ROOT / filename).write_bytes(archive.read_bytes())
        print(filename, len(files), "files,", text.count("\f"), "pages, sha256",
              sha256(archive.read_bytes()).hexdigest(), flush=True)


if __name__ == "__main__":
    for target in TARGETS:
        package(target)

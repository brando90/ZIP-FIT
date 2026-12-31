"""Build the anonymous eight-page article in isolation using the journal toolchain."""
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
STEM = "00_tmlr_zipfit_short_anon"


def main():
    archive = runpy.run_path(str(HERE.parents[1] / "build_zipfit_sources.py"))
    check = archive["check"]
    with tempfile.TemporaryDirectory(prefix="zipfit-short-") as scratch:
        directory = Path(scratch)
        for file in ("tmlr.sty", "tmlr.bst", "fancyhdr.sty",
                     "iclr2025_conference.bib", "references_rylan.bib"):
            shutil.copyfile(HERE.parent / file, directory / file)
        source = (HERE / (STEM + ".tex")).read_text()
        check(not archive["ANON_LEAK"].search(source), "identity in short article")
        (directory / (archive["TMLR"] + ".tex")).write_text(source)
        # Use the journal entry point for the same log, byline, link and metadata checks.
        text = archive["build"](directory, archive["TMLR"])
        pdf = directory / (archive["TMLR"] + ".pdf")
        pages = [p for p in text.split("\f") if p.strip()]
        references = [i for i, p in enumerate(pages, 1)
                      if re.search(r"^\s*References\s*$", p, re.M)]
        check(references == [9], f"Expected references on page 9, found {references}")
        check("Conclusion" in pages[7], "Missing conclusion on page 8")
        for value in ("5.128", "5.380", "5.367", "0.252", "0.205", "0.301",
                      "0.239", "0.190", "0.288", "0.00004"):
            check(value in pages[6], f"Missing lexical result on page 7: {value}")
        check(all(len(p.split()) > 250 for p in pages[:8]), "Sparse body page")
        check("Type 3" not in subprocess.check_output(["pdffonts", pdf], text=True),
              "Type 3 fonts in short article")
        shutil.copyfile(pdf, HERE / (STEM + ".pdf"))
        print(f"{STEM}.pdf: 8 body pages, references from page 9, {len(pages)} total")
        print("Passed journal log, reference, font, byline, metadata and link checks.")


if __name__ == "__main__":
    main()

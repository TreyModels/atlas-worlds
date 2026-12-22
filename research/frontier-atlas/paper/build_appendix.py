"""Regenerate the complete source listings and inventory the result tables."""
from pathlib import Path
import csv

PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parent
MODEL = ROOT / "model"
LANGUAGES = {".py": "python", ".c": "c", ".js": "javascript", ".html": "html", ".css": "css", ".sh": "bash"}


def main():
    sources = [path for path in MODEL.rglob("*") if path.is_file() and path.suffix in LANGUAGES]
    sources.extend([Path(__file__).resolve(), ROOT / "sources/fetch-original.sh"])
    appendix = [
        "# Electronic Appendix C. Complete source listings",
        "",
        "The executable copies in the research package are canonical. Regenerate this display with "
        "`python paper/build_appendix.py`. Input data recipes accompany each run in the runbook.",
        "",
    ]
    for path in sorted(sources):
        name = path.relative_to(ROOT).as_posix()
        link = path.relative_to(PAPER).as_posix() if path.parent == PAPER else "../" + name
        appendix.extend((f"## {name}", "", f"[Executable source]({link})", "",
                         "~~~~" + LANGUAGES[path.suffix], path.read_text().rstrip(), "~~~~", ""))
    (PAPER / "source-appendix.md").write_text("\n".join(appendix).rstrip() + "\n")
    files = [p for p in MODEL.rglob("*.csv") if any(part == "results" or part.endswith("-results")
                                                     for part in p.relative_to(MODEL).parts)]
    with (PAPER / "archive-index.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["path_from_project_root", "data_rows", "columns"])
        for path in sorted(files):
            with path.open(newline="") as content:
                rows = csv.reader(content)
                header = next(rows)
                writer.writerow([path.relative_to(ROOT).as_posix(), sum(1 for _ in rows), "; ".join(header)])
    print(f"Listed {len(sources)} source files and indexed {len(files)} result tables")


if __name__ == "__main__":
    main()

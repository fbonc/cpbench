"""Run python3 explorer/build_explorer.py to rebuild the offline results explorer."""
import csv
import json
from pathlib import Path

EXPLORER_DIR = Path(__file__).resolve().parent
SOURCE = EXPLORER_DIR.parent / "analysis" / "healthcp_bench_results.csv"


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)
    if not rows or any(len(r) != len(header) for r in rows):
        raise ValueError("Empty input or inconsistent row lengths")
    # Dictionary-encode strings, retaining the exact means, spreads and n annotations.
    vocabulary = {"": 0}
    codes = [[vocabulary.setdefault(x, len(vocabulary)) for x in row] for row in rows]
    data = json.dumps([header, list(vocabulary), codes], separators=(",", ":"))
    template = (EXPLORER_DIR / "explorer.template.html").read_text(encoding="utf-8")
    if template.count("__CPBENCH_DATA__") != 1:
        raise ValueError("Expected one data placeholder")
    output = EXPLORER_DIR / "results.html"
    output.write_text(template.replace("__CPBENCH_DATA__", data.replace("<", r"\u003c")), encoding="utf-8")
    print(f"{len(rows):,} rows written to {output}")


if __name__ == "__main__":
    main()

"""Bundle every parsed volume into web/data.json for the findings explorer.

  python -m audit.export_web

Only leaf findings go in (a heading whose content is all in sub-paragraphs is not repeated), and "no material
issues" paragraphs are left out. Categories are the keyword baseline and are labelled as a draft in the app.
"""
import csv
import json

from .categories import classify, leaves
from .parse import FINDINGS, ROOT

WEB = ROOT / "web"
PART_NAMES = {"financial_statements": "Financial statements", "lawfulness": "Lawfulness and use of public resources",
              "internal_controls": "Internal controls, risk and governance"}


def main():
    with open(ROOT / "sources.csv", encoding="utf-8") as f:
        sources = {r["file"].rsplit(".", 1)[0]: r for r in csv.DictReader(f)}
    volumes, rows = [], []
    for path in sorted(FINDINGS.glob("*.jsonl")):
        src = sources.get(path.stem)
        if not src:
            print(f"skip {path.name}: not in sources.csv")
            continue
        vid = len(volumes)
        volumes.append({"id": path.stem, "year": src["year"], "volume": src["volume"], "url": src["url"]})
        for r in leaves([json.loads(l) for l in open(path, encoding="utf-8")]):
            rows.append([vid, r["entity"], r["county_no"], r["entity_type"], r["part"], r["subsection"] or "", r["para"], r["pages"],
                         r["title"], r["text"], classify(r["title"])])
    WEB.mkdir(exist_ok=True)
    out = WEB / "data.json"
    payload = {"volumes": volumes, "parts": PART_NAMES,
               "fields": ["volume", "county", "county_no", "entity_type", "part", "subsection", "para", "pages", "title", "text", "category"],
               "findings": rows}
    out.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{out}: {len(rows)} findings from {len(volumes)} volumes, {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

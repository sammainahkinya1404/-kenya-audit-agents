"""Draw a random sample of parsed findings and check each one against the PDF.

  python -m audit.spotcheck data/raw/county-executives-2023-24.pdf --n 30 --seed 1

Automatic checks per finding:
  heading   the "637. Title" heading is on the first listed page
  entity    the county header in force on that page is the same county
  amounts   every amount extracted appears on the finding's pages
  end       the finding's last words appear on its last page (it didn't swallow the next finding or lose its tail)
It also prints the title and the start and end of the text, for a person to read against the PDF. That reading
is what the verdict column in the output CSV is for.
"""
import argparse
import csv
import json
import random
import re

from .parse import ENTITY, FINDINGS, ROOT, _name, clean


def main(argv=None):
    import pymupdf
    p = argparse.ArgumentParser()
    p.add_argument("pdf")
    p.add_argument("--n", type=int, default=30)
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args(argv)

    doc = pymupdf.open(a.pdf)
    pages = [" ".join(clean(l) for l in pg.get_text().splitlines() if clean(l)) for pg in doc]
    raw_lines = [[clean(l) for l in pg.get_text().splitlines()] for pg in doc]
    # county in force on each page = the last entity header at or before it
    county, by_page = None, []
    for lines in raw_lines:
        for l in lines:
            m = ENTITY.match(l)
            if m:
                county = _name(m.group(2))
        by_page.append(county)

    stem = a.pdf.replace("\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0]
    rows = [json.loads(l) for l in open(FINDINGS / f"{stem}.jsonl", encoding="utf-8")]
    sample = sorted(random.Random(a.seed).sample(range(len(rows)), a.n))

    out = []
    for idx in sample:
        r = rows[idx]
        first, last = r["pages"][0] - 1, r["pages"][-1] - 1
        span = " ".join(pages[first:last + 1]).replace(" ", "")
        heading = any(re.match(rf"^{re.escape(r['para'])}\.?\s", l) or l.rstrip(".") == r["para"] for l in raw_lines[first])
        # the county header for a finding can sit on the same page, before it
        entity = by_page[first] == r["entity"] or (first > 0 and by_page[first - 1] == r["entity"])
        amounts = all(f"{v:,.0f}".replace(",", "") in span.replace(",", "") for v in r["amounts_kshs"])
        tail = r["text"][-40:].replace(" ", "")
        has_subparas = any(x["parent"] == r["para"] and x["entity"] == r["entity"] for x in rows)
        # a heading whose content is all in sub-paragraphs (639 -> 639.1, 639.2) legitimately has no text
        end = (tail in pages[last].replace(" ", "")) if tail else (has_subparas or r.get("no_issue", False))
        checks = {"heading": heading, "entity": entity, "amounts": amounts, "end": end}
        out.append({"idx": idx, "entity": r["entity"], "para": r["para"], "part": r["part"],
                    "pages": "-".join(map(str, r["pages"])), "title": r["title"], **checks,
                    "n_amounts": len(r["amounts_kshs"]), "verdict": "", "notes": ""})
        print(f"\n#{idx} {r['entity']} para {r['para']} pages {r['pages']} [{r['part']} / {r['subsection']}]")
        print(f"  title: {r['title']}")
        print(f"  start: {r['text'][:160]}")
        print(f"  end:   {r['text'][-120:]}")
        print("  checks: " + "  ".join(f"{k}={'ok' if v else 'FAIL'}" for k, v in checks.items()))

    dest = ROOT / "data" / f"spotcheck-{stem}-seed{a.seed}.csv"
    if dest.exists():  # a saved spot-check holds hand-written verdicts; never overwrite it
        dest = ROOT / "data" / f"spotcheck-{stem}-seed{a.seed}-rerun.csv"
    with open(dest, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    for k in ("heading", "entity", "amounts", "end"):
        print(f"{k}: {sum(o[k] for o in out)}/{len(out)}")
    print(f"-> {dest}")


if __name__ == "__main__":
    main()

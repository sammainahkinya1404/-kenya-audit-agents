"""Labelling sheets for the gold set.

  python -m audit.label pilot            -> data/labels/pilot.csv: 50 findings to label by hand
  python -m audit.label check pilot      -> checks a filled sheet for typos and missing fields

The sample is spread across counties (at most 2 per county) and across the three report parts in proportion
to their size, so the pilot sees the variety the test set will. Label from the full text, using
docs/categories.md. Leave the model and keyword columns out of sight: they don't exist in this sheet on purpose.
"""
import collections
import csv
import json
import random
import re
import sys

from .categories import CATEGORIES, leaves
from .parse import ROOT

LABELS = ROOT / "data" / "labels"
SOURCE = ROOT / "data" / "findings" / "county-executives-2023-24.jsonl"
KEYS = [k for k, _, _ in CATEGORIES] + ["other"]
FIELDS = ["primary", "secondary", "amount_in_question", "law_cited", "department", "repeat_finding", "notes"]


def pilot(n=50, seed=11, per_county=2):
    LABELS.mkdir(parents=True, exist_ok=True)
    out = LABELS / "pilot.csv"
    if out.exists():
        raise SystemExit(f"{out} exists and may hold your labels; delete it yourself if you really want a new one")
    rows = leaves([json.loads(l) for l in open(SOURCE, encoding="utf-8")])
    rng = random.Random(seed)
    by_part = collections.defaultdict(list)
    for r in rows:
        by_part[r["part"]].append(r)
    quota = {p: round(n * len(v) / len(rows)) for p, v in by_part.items()}
    quota[max(quota, key=quota.get)] += n - sum(quota.values())
    taken, per = [], collections.Counter()
    for part, want in quota.items():
        pool = by_part[part][:]
        rng.shuffle(pool)
        got = 0
        for r in pool:
            if got == want:
                break
            if per[r["entity"]] < per_county:
                taken.append(r)
                per[r["entity"]] += 1
                got += 1
    rng.shuffle(taken)  # mixed order, so you don't label one county or part in a block
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "county", "para", "pages", "part", "title", "text", *FIELDS])
        for i, r in enumerate(taken, 1):
            w.writerow([f"P{i:02d}", r["entity"], r["para"], "-".join(map(str, r["pages"])), r["part"], r["title"],
                        r["text"], *[""] * len(FIELDS)])
    print(f"wrote {out}: {len(taken)} findings, {len(per)} counties, " +
          ", ".join(f"{p} {sum(r['part'] == p for r in taken)}" for p in quota))


AMOUNT = re.compile(r"^\d+(\.\d+)?$")


def check(name):
    path = LABELS / f"{name}.csv"
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    problems, done = [], 0
    for r in rows:
        if not r["primary"].strip():
            continue
        done += 1
        p, s = r["primary"].strip(), r["secondary"].strip()
        if p not in KEYS:
            problems.append(f"{r['id']}: primary '{p}' is not a category")
        if s and s not in KEYS:
            problems.append(f"{r['id']}: secondary '{s}' is not a category")
        if s and s == p:
            problems.append(f"{r['id']}: secondary is the same as primary")
        a = r["amount_in_question"].replace(",", "").strip()
        if a and a.lower() != "none" and not AMOUNT.match(a):
            problems.append(f"{r['id']}: amount '{r['amount_in_question']}' should be a plain number in Kshs, or none")
        if r["repeat_finding"].strip().lower() not in ("", "yes", "no", "unclear"):
            problems.append(f"{r['id']}: repeat_finding should be yes, no or unclear")
        if p == "other" and not r["notes"].strip():
            problems.append(f"{r['id']}: 'other' needs a note saying what it is")
    print(f"{path.name}: {done}/{len(rows)} labelled")
    print("\n".join(problems) if problems else "no problems found")
    if done:
        c = collections.Counter(r["primary"].strip() for r in rows if r["primary"].strip())
        print("primary: " + ", ".join(f"{k} {v}" for k, v in c.most_common()))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "pilot":
        pilot()
    elif cmd == "check" and len(sys.argv) > 2:
        check(sys.argv[2])
    else:
        print(__doc__)

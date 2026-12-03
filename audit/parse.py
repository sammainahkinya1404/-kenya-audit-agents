"""Split an Auditor-General county volume into one record per audit finding.

  python -m audit.parse data/raw/county-executives-2023-24.pdf

This is the structural layer, not the research: it uses the reports' own numbering ("637.", "639.1") and section
headings, so it needs no model. Every record keeps its page numbers, so any later claim can be traced back to
the report. Output: data/findings/<pdf name>.jsonl
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FINDINGS = ROOT / "data" / "findings"

ENTITY = re.compile(r"^COUNTY (EXECUTIVE|ASSEMBLY) OF (.+?)\s*[-–]?\s*NO\.?\s*(\d+)\s*$", re.I)
PARTS = [  # (pattern, part); first match wins
    # tolerant of the reports' own typos: "REPRORT ON THE FINANCIAL STATEMENTS", "REPORT ON LAWFULESS"
    (re.compile(r"^REP\w{0,2}RT ON (THE )?FINANCIAL STATEMENTS?$", re.I), "financial_statements"),
    (re.compile(r"^REP\w{0,2}RT ON (THE )?LAWFU", re.I), "lawfulness"),
    (re.compile(r"^REP\w{0,2}RT ON (THE )?EFFECTIVENESS OF INTERNAL", re.I), "internal_controls"),
]
SUBSECTION = re.compile(r"^(Basis (for|of) (Qualified |Adverse |Disclaimer of )?(Opinion|Conclusion)|Emphasis of Matters?|Other Matters?|Key Audit Matters?)$", re.I)
HEADING = re.compile(r"^(\d{1,4})(?:((?:\.\d{1,2}){1,2})\.?|\.)\s+([A-Z(].*)$")  # "639." / "639.1" / "639.1.2"; "30 June" is not one
AMOUNT = re.compile(r"Kshs?\.?\s?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)", re.I)
BARE_NUMBER = re.compile(r"^\d{1,4}(\.\d{1,2}){0,2}\.?$")
NO_ISSUE = re.compile(r"^There (were|was) no (material|significant|reportable) (issues?|matters?)", re.I)
DANGLING = re.compile(r"(\b(and|of|for|the|in|on|to|at|by|with|from)|[-–,&])$", re.I)


def clean(line):
    return " ".join(line.split())


def parse_pages(pages, source=""):
    """pages: list of page texts. Returns a list of finding dicts."""
    findings, cur = [], None
    entity = part = subsection = None
    last_top = None

    def close():
        nonlocal cur
        if cur:
            cur["text"] = " ".join(cur.pop("lines")).strip()
            cur["amounts_kshs"] = [float(a.replace(",", "")) for a in AMOUNT.findall(cur["title"] + " " + cur["text"])]
            # "There were no material issues noted ..." is a numbered paragraph, but it reports no finding
            cur["no_issue"] = bool(NO_ISSUE.match(cur["title"]))
            findings.append(cur)
        cur = None

    for pno, page in enumerate(pages, 1):
        # a page is plain text, or a list of (line, is_bold) from the PDF; bold tells headings from body text
        pairs = [(l, None) for l in page.splitlines()] if isinstance(page, str) else page
        pairs = [(clean(l), b) for l, b in pairs if clean(l)]
        # page numbers sit alone on the first or last line
        if pairs and pairs[-1][0].isdigit():
            pairs.pop()
        if pairs and pairs[0][0].isdigit():
            pairs.pop(0)
        # some headings put the number alone on a line ("23.") and the title on the next
        joined = []
        for l, b in pairs:
            if joined and BARE_NUMBER.match(joined[-1][0]):
                joined[-1] = (joined[-1][0] + " " + l, b)
            else:
                joined.append((l, b))
        lines = [l for l, _ in joined]
        bold = [b for _, b in joined]
        i = 0
        while i < len(lines):
            line = lines[i]
            m = ENTITY.match(line)
            if m:
                close()
                entity = {"type": m.group(1).lower(), "name": _name(m.group(2)), "number": int(m.group(3))}
                part = subsection = last_top = None
                i += 1
                continue
            hit, used = _part(lines, i)
            if hit:
                close()
                part, subsection = hit, None
                i += used
                continue
            if SUBSECTION.match(line):
                close()
                subsection = line
                i += 1
                continue
            m = HEADING.match(line)
            # not checked against bold: "786. There were no material issues" has a bold number and a plain sentence
            if m and entity and _plausible(m, last_top):
                top, sub, title = int(m.group(1)), m.group(2) or "", m.group(3)
                # a long heading wraps onto the next line: with the PDF's bold flags, the next line belongs to the
                # title if it is bold too; with plain text, if the title ends mid-phrase ("... and")
                while i + 1 < len(lines) and not _starts_something(lines[i + 1]) and (
                        bold[i + 1] if bold[i + 1] is not None else DANGLING.search(title)):
                    i += 1
                    title += " " + lines[i]
                close()
                if not sub:
                    last_top = top
                cur = {"source": source, "entity": entity["name"], "entity_type": entity["type"],
                       "county_no": entity["number"], "part": part, "subsection": subsection,
                       "para": f"{top}{sub}", "parent": f"{top}{sub}".rsplit(".", 1)[0] if sub else None,
                       "title": title.strip(), "pages": [pno], "lines": []}
                i += 1
                continue
            if cur:
                cur["lines"].append(line)
                if cur["pages"][-1] != pno:
                    cur["pages"].append(pno)
            i += 1
    close()
    return findings


def _part(lines, i):
    """(part, lines used) if a report-part heading starts at line i. Justified headings are sometimes broken into
    one word per line ("REPORT" / "ON" / "EFFECTIVENESS" ...), so capital-letter lines are joined first."""
    joined = lines[i]
    if joined != joined.upper():  # part headings are in capitals; "Report on Lawfulness ..." mid-sentence is body text
        return None, 0
    for used in range(1, 13):
        hit = next((p for rx, p in PARTS if rx.match(joined)), None)
        if hit:
            return hit, used
        if i + used >= len(lines) or not lines[i].startswith("REP") or lines[i + used] != lines[i + used].upper():
            break
        joined += " " + lines[i + used]
    return None, 0


def _starts_something(line):
    """True when a line can't be the rest of a title: another heading, or a bold table header ("Item", "(Kshs)")."""
    if line in ("Item", "No.", "S/No.") or "Kshs" in line:
        return True
    return bool(HEADING.match(line) or ENTITY.match(line) or SUBSECTION.match(line) or any(rx.match(line) for rx, _ in PARTS))


def pdf_pages(doc):
    """Each page as a list of (line text, is_bold). A line counts as bold when all its visible text is bold."""
    pages = []
    for page in doc:
        lines = []
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                spans = [sp for sp in line["spans"] if sp["text"].strip()]
                if spans:
                    text = "".join(sp["text"] for sp in line["spans"])
                    lines.append((text, all(sp["flags"] & 16 or "Bold" in sp["font"] for sp in spans)))
        pages.append(lines)
    return pages


def _name(s):
    """MURANG'A -> Murang'a, NAIROBI CITY -> Nairobi City, TAITA/TAVETA -> Taita/Taveta"""
    s = s.strip().replace("’", "'").replace("`", "'")  # older volumes write MURANG’A with a curly apostrophe
    return re.sub(r"[A-Za-z]+('[A-Za-z]+)?", lambda w: w.group(0).capitalize(), s)


def _plausible(m, last_top):
    """Paragraph numbers rise through a volume; this rejects numbered list items and stray numbers in tables."""
    top, sub = int(m.group(1)), m.group(2)
    if sub:
        return top == last_top
    return last_top is None or last_top < top <= last_top + 10


def main(argv=None):
    import pymupdf
    argv = argv or sys.argv[1:]
    if not argv:
        raise SystemExit(__doc__)
    pdf = Path(argv[0])
    doc = pymupdf.open(pdf)
    findings = parse_pages(pdf_pages(doc), source=pdf.name)
    FINDINGS.mkdir(parents=True, exist_ok=True)
    out = FINDINGS / f"{pdf.stem}.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for r in findings:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    entities = {(r["entity_type"], r["entity"]) for r in findings}
    print(f"{pdf.name}: {doc.page_count} pages, {len(entities)} entities, {len(findings)} findings -> {out}")
    for p in ("financial_statements", "lawfulness", "internal_controls", None):
        print(f"  {p or 'no part (check)'}: {sum(r['part'] == p for r in findings)}")


if __name__ == "__main__":
    main()

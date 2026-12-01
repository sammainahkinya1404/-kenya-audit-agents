"""Download the report volumes listed in sources.csv into data/raw.

  python -m audit.fetch

The Auditor-General's site (oagkenya.go.ke) shows a browser check to scripts. Don't try to get around it: open those
links in a browser and save the PDF under data/raw with the file name from sources.csv. Mirrors (county and
Parliament sites) download directly.
"""
import csv
import urllib.request

from .parse import ROOT

RAW = ROOT / "data" / "raw"


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    with open(ROOT / "sources.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    manual = []
    for r in rows:
        out = RAW / r["file"]
        if out.exists():
            print(f"have  {r['file']}")
            continue
        req = urllib.request.Request(r["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = resp.read()
        if not body.startswith(b"%PDF"):
            manual.append(r)
            print(f"SKIP  {r['file']}: the site returned a web page, not a PDF")
            continue
        out.write_bytes(body)
        print(f"got   {r['file']} ({len(body) / 1e6:.1f} MB)")
    if manual:
        print("\nDownload these in a browser and save them under data/raw:")
        for r in manual:
            print(f"  {r['file']}  <-  {r['url']}")


if __name__ == "__main__":
    main()

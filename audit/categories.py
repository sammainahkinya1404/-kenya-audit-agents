"""Draft categories for audit findings, and a keyword baseline that assigns them from the title.

  python -m audit.categories data/findings/county-executives-2023-24.jsonl

The keyword rules are a BASELINE to compare models against, and a way to see how well the categories cover the
data. They must not be used to make the gold labels: those are labelled by hand from the full finding text
(see docs/categories.md), or the evaluation would be circular.

Rules are tried in order; the first match wins, so more specific categories come first.
"""
import collections
import csv
import json
import re
import sys

from .parse import ROOT

CATEGORIES = [
    # (key, short description, title keywords)
    ("prior_year_matters", "The report's note that last year's findings are still unresolved",
     r"prior years?.{0,3} (audit )?(matters|issues)|prior years? unresolved|unresolved prior|follow.?up of prior|implement(ation of)? audit recommendations"),
    ("statutory_deductions", "Deductions or levies taken but not paid on (PAYE, pensions, NITA, NHIF/SHIF, loans)",
     r"remit|statutory (dues|deductions)|nita|pension contribution"),
    ("wage_bill_payroll", "Pay: wage bill limits, the one-third rule, payroll outside IPPD, allowances, salary inaccuracies",
     r"one.third|a third of|wage bill|payroll|salar|allowance|compensation of employees|gratuity|ippd|personnel emoluments|overpayment|medical (cover|insurance)"),
    ("staffing_compliance", "Who is employed: ethnic balance, disability quota, establishment, casuals, acting posts, retirement",
     r"cohesion|ethnic|disabilit|staff establishment|casual|acting|recruit|promotion|retirement|staff (composition|ratio)|understaff|human resource|training committee|staff (records|files)|employment|interns|interim basis|aged over|career progression|chief officers"),
    ("pending_bills", "Unpaid bills and accounts payable, including whether they are genuine",
     r"pending (bills|accounts payable)|accounts payable|first charge"),
    ("budget_execution", "Budget performance, late releases from the Exchequer, fiscal responsibility limits",
     r"budget|appropriation|reallocation|exchequer|fiscal responsibility|development expenditure|absorption|over.?commitment|commitment"),
    ("financial_reporting", "Errors in the financial statements: variances, misclassification, IFMIS mismatches, voided transactions",
     r"inaccura|variance|misclassif|ifmis|voided|reconcil|disclos|financial statement|cash and cash equivalents|accounting standards|presentation|comparative|deposits and retention|retention money|receivables|balances|contingent liabilit|cut-off|after the end of the financial year|outside the financial reporting period|overstatement|understatement|accounting framework|debt management|accrual|ipsas|unclaimed deposits|non-submission"),
    ("procurement", "How goods, works and services were bought: tendering, contract awards, e-procurement, variations",
     r"procure|tender|contract (award|sum|variation)|award of contract|e-procurement|prequalif|framework contract|direct purchase|variation|sourcing|lease|leasing|signing of contract|terms of agreement"),
    ("projects", "Whether paid-for projects exist, are finished, work, and give value for money",
     r"project|stalled|delay|incomplete|non.functional|idle|not in use|unutilized|under.?utili|construction|rehabilitation|completion|implementation of (contracts|works)|value for money|works at|installation|feasibility|road|murram|gravel|bitumen|borehole|water|hospital|dispensary|health cent|market|slaughter|stadium|residence|supply and delivery|building plans"),
    ("assets", "Ownership documents, asset registers, tagging, land, vehicles and equipment",
     r"ownership|title deed|asset register|assets register|fixed assets|tag\b|tagging|motor vehicle|vehicle|logbook|insur|assets of defunct|assets management|management of (non-current )?assets|drugs|grounded|unserviceable|land|assets without|idle assets|disposal|inventory|stores?\b"),
    ("revenue", "The county's own revenue: targets, collection, systems, banking of collections",
     r"revenue|own.source|collection|fees and charges|cess|single business permit|rates"),
    ("cash_imprest_banking", "Imprests, bank accounts, cash management",
     r"imprest|bank account|commercial bank|dormant|cash vote|petty cash|cashbook|bank balances"),
    ("transfers_grants", "Money sent to other bodies: Council of Governors, county funds, grants, national government functions",
     r"council of governors|grants|transfers to|fund\b|bursar|scholarship|national government functions|frontier counties|economic bloc|county assembly"),
    ("unsupported_expenditure", "Spending without adequate documents to show it was proper",
     r"unsupported|unaccounted|undocumented|unvouched|unexplained expenditure|irregular (payment|expenditure)|ineligible|legal|avoidable|wasteful|hospitality|fuel|travel|irregular|unauthori[sz]ed|un-?approved|unjustified|advance payment|subscription|expenses|expenditure"),
    ("governance_controls", "Internal audit, audit committee, risk, fraud and ICT policies, systems",
     r"audit committee|internal audit|risk|fraud|policy|policies|ict|information technology|disaster recovery|governance|board|strategic plan|manual|segregation|controls?\b|system|county attorney|legal department|county governments act|planning|performance (objectives|contract)"),
]
_COMPILED = [(k, re.compile(rx, re.I)) for k, _, rx in CATEGORIES]


def classify(title):
    return next((k for k, rx in _COMPILED if rx.search(title)), "other")


def leaves(findings):
    """Findings whose content is not split into sub-paragraphs (the parent heading of 639.1, 639.2 is dropped)."""
    parents = {(r["entity"], r["parent"]) for r in findings if r["parent"]}
    return [r for r in findings if (r["entity"], r["para"]) not in parents and not r.get("no_issue")]


def main(argv=None):
    argv = argv or sys.argv[1:]
    path = argv[0] if argv else str(ROOT / "data" / "findings" / "county-executives-2023-24.jsonl")
    rows = leaves([json.loads(l) for l in open(path, encoding="utf-8")])
    for r in rows:
        r["category_rules"] = classify(r["title"])
    counts = collections.Counter(r["category_rules"] for r in rows)
    by_county = collections.defaultdict(set)
    for r in rows:
        by_county[r["category_rules"]].add(r["entity"])
    print(f"{len(rows)} leaf findings")
    for k, n in counts.most_common():
        print(f"  {n:5d}  {n / len(rows):5.1%}  {len(by_county[k]):2d} counties  {k}")
    out = ROOT / "data" / "categories-rules-draft.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["entity", "para", "part", "category_rules", "title"])
        w.writerows([r["entity"], r["para"], r["part"], r["category_rules"], r["title"]] for r in rows)
    print(f"-> {out}")
    return rows


if __name__ == "__main__":
    main()

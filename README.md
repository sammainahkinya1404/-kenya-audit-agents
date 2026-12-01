# Reading Kenya's county audit reports with small AI agents

Every year the Auditor-General audits all 47 county governments and publishes the results: about 550 pages for
the County Executives alone, plus volumes for County Assemblies and county entities. The findings are
specific (unsupported spending, stalled projects, pending bills, payroll irregularities, each with amounts and the
law broken), but almost nobody can use them at that size. County Assembly members, journalists and citizens
can't easily answer simple questions: which counties have the same unresolved problem three years running, how
much spending was unsupported, or whether a county acted on last year's findings.

This project builds and evaluates agents that turn these reports into a structured, cited record of findings,
small enough to run on an ordinary laptop with no GPU and no paid API. A county assembly or newsroom can run it
on its own machine.

**Why this is new.** Audit benchmarks for language models exist for corporate filings: XBRL
([FinAuditing](https://arxiv.org/abs/2510.08886)), and 10-K reports and fraud cases
([AuditFraudBench](https://arxiv.org/pdf/2606.08345)). [AuditWen](https://arxiv.org/abs/2410.10873) fine-tunes a
model for Chinese audit tasks and notes there is no established audit benchmark. None of them work on
public-sector audit reports, African sources, or models that run locally.

## Research questions

1. **Extraction under a budget.** How accurately can small local models (up to about 4B parameters, CPU only)
   turn a finding into structured fields: category, amount in question, law cited, responsible department?
   How does that compare with large models, and does an agent with tools beat a single pass? The tools are
   page lookup, a calculator, and checking the output against a schema.
2. **Numbers that hold up.** How often do models invent or mix up amounts in table-heavy text? Does forcing
   every number to point to a span in the report remove those errors?
3. **Following a problem over time.** Can an agent link a finding to the same issue in earlier years' reports,
   and tell whether it was resolved? The reports' own "Unresolved Prior Year Matters" paragraphs give
   partial ground truth for this.

## Data

Public reports from the [Office of the Auditor-General](https://www.oagkenya.go.ke/), listed in
[sources.csv](sources.csv). Nothing has to be collected. The only manual work is checking a test set of a few
hundred extracted findings against the PDF.

`audit/parse.py` splits a volume into one record per finding, using the reports' own numbering and headings.
No model is involved. Every record keeps its county, section and page numbers, so any number can be traced
back to the report.

| Volume | Pages | Counties | Findings | Financial statements | Lawfulness | Internal controls |
|---|---|---|---|---|---|---|
| County Executives 2023/24 | 555 | 47 | 1,714 | 428 | 1,085 | 201 |

The parsed findings are in `data/findings/` (JSON Lines, one finding per line). Spot-checks against the PDF:
`data/spotcheck-*.csv`. Draft finding categories and the labelling guide: [docs/categories.md](docs/categories.md).

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; on Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -t .
python -m audit.fetch           # downloads what it can, lists what to save by hand
python -m audit.parse data/raw/county-executives-2023-24.pdf
```

## A note on publishing results

These are findings by the Auditor-General, not proven wrongdoing, and many are later resolved before the County
Public Accounts Committee. Anything shared publicly from this project should quote the report, cite the
paragraph and page, and say "the Auditor-General reported", not "county X stole".

## Plan

See [TODO.md](TODO.md).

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

**What is new.** Extracting findings from public audit reports has been tried before: with classical NLP on
Mexican state audit reports ([Beltran, 2023](https://www.cambridge.org/core/journals/data-and-policy/article/fiscal-data-in-text-information-extraction-from-audit-reports-using-natural-language-processing/F4CAA159BD8C5C71873D85FCF1E4AA96)),
and with a cloud LLM on Brazilian municipal audits, where malformed output made more than half the reports
unusable ([Cuerrier, 2025](https://reflexion.hec.ca/docs/memoires/cuerrier_joel_m2025.pdf)). What doesn't exist:
a hand-labelled benchmark for audit findings, models that run locally rather than through a paid API, checks
that every amount is traced to the report, and any text-based work on an African audit office. See
[docs/related-work.md](docs/related-work.md).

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
| County Executives 2021/22 | 546 | 47 | 1,707 | 671 | 878 | 158 |
| County Assemblies 2022/23 | 219 | 47 | 620 | 251 | 272 | 97 |

Each volume was spot-checked on a random 30 findings against the PDF (`data/spotcheck-*.csv`). The older
volumes needed the parser to cope with the reports' own typos ("REPRORT", "LAWFULESS") and headings broken
into one word per line. Paragraphs that say "There were no material issues" are kept but flagged `no_issue`.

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

## Findings explorer (web app)

`web/` is a single-page app for searching every finding by county, year, section, category or keyword. Each
finding shows its full text with the amounts highlighted, a citation, a link to its page in the report, and
similar findings for the same county in other years. Filters and the open finding are kept in the address, so
a link to one finding can be shared.

```bash
python -m audit.export_web                 # rebuild web/data.json after parsing new volumes
python -m http.server 8000 --directory web # then open http://localhost:8000
```

It is static files only. The live copy is at https://sammainah.com/audit/ (in the portfolio repo under `audit/`,
with the site's analytics and link-preview tags added). After rebuilding `web/data.json`, copy it there too.

## A note on publishing results

These are findings by the Auditor-General, not proven wrongdoing, and many are later resolved before the County
Public Accounts Committee. Anything shared publicly from this project should quote the report, cite the
paragraph and page, and say "the Auditor-General reported", not "county X stole".

## Plan

See [TODO.md](TODO.md).

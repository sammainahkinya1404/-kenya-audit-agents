# Related work (first pass, December 2026)

What has been done, and what this project adds. "Read" means the paper itself was read; "seen" means only
abstracts, summaries or snippets so far.

## Extracting findings from public-sector audit reports (closest work)

**Beltran (2023), "Fiscal data in text: information extraction from audit reports using NLP",** *Data &
Policy* 5, e7. [Link](https://www.cambridge.org/core/journals/data-and-policy/article/fiscal-data-in-text-information-extraction-from-audit-reports-using-natural-language-processing/F4CAA159BD8C5C71873D85FCF1E4AA96).
*Partly read.*
- Source: scanned municipal audit reports from Sinaloa's state audit institution, Mexico. 321 reports, 18
  municipalities, 2008–2016, Spanish, run through OCR.
- Method: logistic regression to find relevant paragraphs, then a spaCy NER model trained from scratch for
  MONEY and DISCREPANCY. The target is the total value of budget discrepancies per audit. No LLMs.
- Evaluation: F1 0.91 for the paragraph classifier (about 1,300 labelled paragraphs) and 0.93 for NER
  (150 paragraphs).
- Uses the extracted totals for analysis across years: earlier discrepancies predict later ones.
- Code and data reported as released (repository not yet checked).

**Cuerrier (2025), "Enhancing corruption detection through large language models: evidence from randomized
audits in Brazil",** M.Sc. thesis, HEC Montréal. [Link](https://reflexion.hec.ca/docs/memoires/cuerrier_joel_m2025.pdf).
*Read in part.*
- Source: CGU municipal audit reports, Brazil, 2006–2024.
- Method: Gemini through Google's Vertex AI API, extracting the types of irregularity, financial implications
  and regulatory violations, and classifying findings into categories (mismanagement, embezzlement,
  over-invoicing...).
- Malformed JSON output meant **only 47% of the reports could be used**, even after resubmitting them to the
  API for correction.
- The extraction is used for an economics question (do audits displace corruption?). It is not evaluated
  against hand labels in the parts read so far.

**Practice in audit offices.** The [OECD (2026) report on AI in public audit](https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/05/the-state-of-artificial-intelligence-in-public-audit_35d068d9/f4a6c658-en.pdf)
describes Norway's audit office training a model on 1,072 hand-labelled reports, and a corpus of 3,189 public
audit reports whose main difficulty was standardisation. [INTOSAI's 2025 congress paper](https://intosai.org/fileadmin/downloads/news/2025/2025_11_06_INCOSAI_XXV_Theme_II_Discussion_Paper.pdf)
names LLMs pulling the significant findings out of thousands of pages as a use case. *Seen.*

## Audit benchmarks for language models (corporate, not public sector)

- [FinAuditing](https://arxiv.org/abs/2510.08886): XBRL filings; retrieval, extraction and numerical
  reasoning. *Seen.*
- [AuditFraudBench](https://arxiv.org/pdf/2606.08345): 10-K/10-Q filings and enforcement cases. *Seen.*
- [AuditWen](https://arxiv.org/abs/2410.10873): an LLM fine-tuned for Chinese audit tasks; says there is no
  established audit benchmark. *Seen.*

## Tabular studies of African government audits (no text)

- South African municipal audit opinions predicted from 13 financial ratios, 2012–2018 (AUC about 0.69):
  [Univ. of Johannesburg](https://pure.uj.ac.za/en/publications/an-analysis-of-local-government-financial-statement-audit-outcome/). *Seen.*
- [Pamba (2026)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7541103): early-warning models for adverse
  audit outcomes in 257 South African municipalities (XGBoost, AUC 0.91). *Seen.*
- Nothing found yet that works on the **text** of Kenyan, Nigerian, Ghanaian or South African audit reports.

## Small models on long financial documents

- [Multi-stage field extraction from financial documents](https://arxiv.org/abs/2510.23066v1): small
  vision-language models after narrowing to relevant pages. *Seen.*
- [Hybrid long documents](https://arxiv.org/html/2412.20072v2): text plus tables in financial reports. *Seen.*
- [FinLoRA](https://arxiv.org/pdf/2412.11378): fine-tuning quantised financial models. *Seen.*
- No 2026 evaluation found of quantised small models on CPU for long, table-heavy public documents.

## What this project adds

So "nobody has extracted findings from public audit reports" is **wrong**: Mexico (2023) and Brazil (2025)
have, and audit offices are exploring it. What is still missing:

1. **A labelled benchmark.** Beltran evaluated two narrow fields on small samples; Cuerrier lost 53% of reports
   to malformed output and reports no extraction accuracy. A released, hand-labelled test set of findings
   (category, amount in question, law cited, repeat) with a fixed protocol does not exist.
2. **Models that run locally.** Both LLM-era efforts depend on cloud APIs. Audit offices, county assemblies and
   newsrooms in Kenya may not be able or allowed to send documents abroad, or to pay per page.
3. **Numbers that can be trusted.** Every amount should point to a span in the report. Neither paper measures
   invented or mixed-up amounts.
4. **Kenya, and Africa.** No text-based work on any African audit office's reports was found.
5. **Following findings across years** at the level of individual findings, using the reports' own
   "unresolved prior year matters" as partial ground truth.

## To read in full

Beltran (2023) and its repository; the rest of Cuerrier (2025), especially the prompt and output schema; the
OECD (2026) chapter on text analytics; FinAuditing.

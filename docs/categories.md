# Finding categories (draft v0.1)

Drafted from the titles of the 1,558 leaf findings in the 2023/24 County Executives volume. A leaf finding is
one not split into sub-paragraphs. The categories follow the subjects the Auditor-General's reports actually
cover, not a textbook list. Each finding gets **one primary category**, and optionally **one secondary**
where the finding is clearly about two things. For example, an irregular procurement for a road that was never
finished is `procurement`, with `projects` as the secondary.

These definitions are the labelling guide for the gold test set. Label from the **full finding text**, not the
title. Many titles ("Department of Health", "Level 4 Hospitals", "Signing of Contract") mean nothing on their own.

| Key | What it covers | Typical titles |
|---|---|---|
| `projects` | Whether projects that were paid for exist, are finished, work, and give value for money | Stalled construction of ECDE centre; Delay in implementation of projects; Non-functional solar backup |
| `wage_bill_payroll` | Pay: the wage bill limit, the one-third of basic salary rule, payroll outside IPPD, allowances, salary errors | Non-compliance with one-third of basic salary rule; High wage bill above allowed threshold |
| `financial_reporting` | Errors in the financial statements: variances, misclassification, IFMIS mismatches, voided transactions, disclosures | Unexplained voided transactions; Misclassification of expenditure; Variances with IFMIS |
| `staffing_compliance` | Who is employed and how: ethnic balance, the disability quota, staff establishment, casuals, acting posts, retirement age | Non-compliance with National Cohesion and Integration Act; Irregular engagement of casuals |
| `procurement` | How things were bought: tendering, contract awards, e-procurement, variations, leases | Irregular procurement of consultancy services; Failure to implement e-procurement |
| `unsupported_expenditure` | Spending without documents to show it was proper, or that wasn't allowed | Unsupported legal fees; Unsupported domestic travel; Irregular training expenses |
| `budget_execution` | Budget performance, late Exchequer releases, fiscal responsibility limits on development spending, reallocations | Budgetary control and performance; Late exchequer releases |
| `governance_controls` | Internal audit, audit committee, risk, fraud and ICT policies, systems, follow-up of oversight recommendations | Lack of risk management policy; Non-establishment of an audit committee |
| `assets` | Ownership documents, asset registers, tagging, land, vehicles, equipment, stores | Assets without ownership documents; Grounded motor vehicles |
| `pending_bills` | Unpaid bills and accounts payable, including whether they are genuine | Pending accounts payables; Authenticity of pending bills |
| `prior_year_matters` | The report's own note that earlier findings are still unresolved | Unresolved prior year matters |
| `transfers_grants` | Money sent to other bodies: Council of Governors, county funds, grants, bursaries | Irregular payments to Council of Governors; Failure to operationalize climate change fund |
| `cash_imprest_banking` | Imprests, bank accounts, cash management | Long outstanding imprests; Irregular operation of accounts in commercial banks |
| `revenue` | The county's own revenue: targets, collection, systems | Under-collection of own source revenue; Revenue management system |
| `statutory_deductions` | Deductions or levies withheld but not paid over (PAYE, pensions, NITA, SHIF) | Unremitted payroll deductions; Failure to remit NITA levy |
| `other` | Fits none of the above; write a note | |

## Deciding hard cases

1. **What went wrong, not where.** A stalled hospital ward is `projects`, not health. Department and sector
   are separate fields.
2. **Procurement vs projects.** If the problem is how the contract was awarded or priced, use `procurement`. If
   it is what was delivered (stalled, incomplete, unused), use `projects`. If both, the one the report's
   conclusion sentence is about is primary.
3. **Unsupported vs financial reporting.** Missing documents for spending is `unsupported_expenditure`. Numbers
   that don't agree or are in the wrong place is `financial_reporting`.
4. **Payroll vs staffing.** Money paid to staff is `wage_bill_payroll`. Who was hired or kept, and whether that
   was lawful, is `staffing_compliance`.
5. **The last sentence helps.** Findings end with a fixed phrase: "the accuracy and completeness ... could not
   be confirmed" usually means financial reporting; "Management was in breach of the law" means a compliance
   finding; "value for money ... could not be confirmed" usually means projects.

## Open questions for the labelling pilot

- Several leftovers are about **climate change** regulations, funds and reports (6+ findings, many counties).
  Keep them in `governance_controls` / `transfers_grants`, or give them their own category? Climate finance is
  a live policy topic, so a separate category may be worth it if the count holds across years.
- **Court cases and legal costs** currently fall under `unsupported_expenditure` or `other`. Consider a
  `legal_liabilities` category.
- **Municipalities** not set up or not given their functions (a devolution issue) are currently `other`.

## Keyword baseline

`python -m audit.categories` assigns categories from titles with keyword rules. Results on the 2023/24 volume:
5% left as `other`. Reading a random 40 by hand, about 34 were right (about 85%). Most errors came from titles
that name one thing and are about another. The rules are a **baseline** for the models to beat, and must never
be used to make gold labels.

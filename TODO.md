# To do

## Week 1: data and the structural layer
- [x] Parser for the County Executives volume: 47 counties, 1,714 findings (paragraphs numbered up to three levels, e.g. 202.6.1), no gaps in the paragraph numbering (2023/24)
- [x] Tests for the parser
- [x] County Executives 2021/22 and County Assemblies 2022/23 (mirrors on the Nairobi City County Assembly site): parsed, spot-checked 30/30 each. Fixed: typos in section headings, headings split one word per line, "Basis of Conclusion", a date line read as a heading, "no material issues" paragraphs.
- [ ] Download in a browser (oagkenya.go.ke blocks scripts; links in sources.csv): County Executives 2022/23, 2020/21, 2019/20; County Assemblies 2023/24. Then parse and spot-check each. With 2019/20 to 2023/24 we have five consecutive years for following findings over time.
- [x] Spot-check 30 random findings against the PDF (`python -m audit.spotcheck`, seed 1; results in `data/spotcheck-county-executives-2023-24-seed1.csv`). Counties, sections, pages and amounts were right in 30/30. Titles were cut short in 4/30 when they wrapped onto a second line; fixed by reading bold text from the PDF, and a guard stops bold table headers joining a title. Now 30/30.
- [x] Fresh sample after the fix (seed 2, not used for fixing): 30/30 correct on title, county, section, pages and amounts. 0 errors in 30. With a sample this size the true error rate could still be up to about 10% (rule of three), so check again when labelling the gold set.
- [x] First related-work search ([docs/related-work.md](docs/related-work.md)). Found two close prior works (Mexico 2023, Brazil 2025), so the README's novelty claim was corrected.
- [ ] Read in full: Beltran (2023) and its repository, the rest of Cuerrier (2025), the OECD (2026) chapter on text analytics, FinAuditing.

## Week 2: the target schema and a gold test set
- [x] Draft the category list from the titles: 15 categories + other, in [docs/categories.md](docs/categories.md), with rules for hard cases. Keyword baseline (`python -m audit.categories`): 5% left as other, about 85% right on a hand-read sample of 40.
- [ ] Labelling pilot (sheet ready: `data/labels/pilot.csv`, 50 findings from 34 counties; how-to in docs/categories.md): label 50 findings from the full text with the guide; settle the open questions (climate change, legal liabilities, municipalities); freeze the categories as v1.0 before labelling the test set.
- [ ] Fields per finding: category, amount in question (not just any amount mentioned), law or regulation cited, department, and whether it repeats from a prior year.
- [ ] Hand-label about 300 findings across at least 15 counties as the test set. Write the labelling rules down before starting, then label a second time a week later to measure your own consistency.

## Week 3: models and agents
- [ ] Baselines on the test set: regex + rules, a small local model in one pass (Qwen3 1.7B/4B, Gemma, Phi, quantised on CPU), and a large model as the upper bound.
- [ ] Agent version: the model can open pages, use a calculator and must cite a span for every number; outputs failing the schema are retried.
- [ ] Measure field accuracy, invented numbers, time per finding and peak RAM on the laptop.

## Week 4: across years, and writing up
- [ ] Link findings across years for the same county; evaluate against the "Unresolved Prior Year Matters" paragraphs.
- [ ] Error analysis: where small models fail (tables, long findings, several amounts).
- [ ] Release the code, the parsed findings and the labelled test set; write the paper.
- [ ] LinkedIn post: one striking, carefully worded finding from the data (quoted and cited), plus what small local models can and can't do with it.

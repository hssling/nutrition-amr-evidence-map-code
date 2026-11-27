# Nutrition–zoonoses–antimicrobial resistance nexus in India: analysis code and data

Code and record-level data for the scoping review *The nutrition–zoonoses–antimicrobial resistance
nexus in India: a scoping review with evidence mapping and policy-coherence analysis*.

## Contents

| Path | Content |
|---|---|
| `data/Supplementary_Data_File_S1.xlsx` | All record-level datasets (nine sheets): unique records, gate exclusions with reasons, exclusion-audit sample, targeted re-screen, eligibility decisions with reasons, charted evidence map (934 records), charting-validation sample, three-domain records with full-text check, policy-coherence ratings with extracted provisions. A README sheet describes each sheet. |
| `code/` | Python scripts for the search, screening, charting, validation, tables and figures. |

## Order of execution

| Script | Step |
|---|---|
| `run_search.py`, `search_blocks.py` | Search PubMed, Europe PMC and OpenAlex with the Boolean strings; deduplicate |
| `screen.py` | Three automated gates with coded exclusion reasons |
| `stage2_prepare.py` | Source-type and duplicate-version checks; reading sheets for eligibility assessment |
| `stage2_apply.py` | Apply eligibility decisions and add records recovered from gate exclusions |
| `validation_samples.py` | Draw the exclusion-audit and charting-validation samples (fixed seed) |
| `rescue_prepare.py` | Targeted re-screen of gate exclusions |
| `chart.py` | Rule-based charting of included records |
| `validate_charting.py`, `validation_summary.py` | Agreement between rules and reading; Wilson confidence intervals |
| `fulltext_check.py` | Full-text check of records coded to all three domains (Europe PMC) |
| `build_tables.py`, `make_figures.py` | Table 2 and Figures 1–4 from the data |

Requirements: Python 3 with `matplotlib` and `openpyxl`; network access for the search and full-text steps.
Set a contact address in `run_search.py` (`MAIL`) before querying NCBI or OpenAlex. Abstract text is not
redistributed; records are identified by DOI, PubMed identifier and title.

Search date: 30 August 2026. Eligibility, charting rules and the policy rubric are described in the
article's supplementary material (Supplementary Tables S1–S5).

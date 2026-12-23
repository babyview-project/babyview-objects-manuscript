# The number check

Every number the text reports is one row in these files. `code/notebooks/07_number_check.ipynb` reads each row, looks the
value up in its table, rounds it to the decimals printed and compares. The result is `results/number_check.csv`.

| File | Covers |
|---|---|
| `methods.csv` | Methods, and the dataset sizes in Results |
| `part1.csv` | Results: detection, validation, category frequencies and depictions; SI 1.1 to 1.3 |
| `part2.csv` | Results: comparison datasets and exemplar similarity; SI 1.4 and 1.7 |
| `part3.csv` | Results: category geometry, domain clustering, individual children and age; SI 1.5 and 1.6 |
| `checklist.csv` | the full test statistics (exact p, effect sizes, intervals, equivalence tests, Bayes factors) in any section |

The tables in `exact_statistics/` are not listed row by row: `06_exact_statistics` writes them straight from the result tables.
Design constants (0.2 Hz, 10,000 draws) and values cited from other papers are not listed either.

## Columns

| Column | Meaning |
|---|---|
| `id` | unique key |
| `file` | the manuscript file: `results.tex`, `methods.tex` or `supplemental.tex` |
| `anchor` | a short, exact piece of the text around the number |
| `text` | the number as printed, without LaTeX: `.77`, `1,430`, `<.001`, `3.2e-11` (for 3.2 x 10^-11) |
| `description` | what the number is |
| `source` | its table: `results/tables/...` (recomputed by notebooks 01 to 05) or `data/...` |
| `query` | a pandas query that selects the row(s); empty = all rows |
| `column` | the column to read |
| `agg` | how to combine several rows: `first` (default), `min`, `max`, `mean`, `count`, ... |
| `transform` | a change of unit, such as `x100` for a percentage |
| `note` | optional |

The full list of `agg` and `transform` values is at the top of `code/bvobjects/numbers.py`.

## What the result says

`value` is the number found and `matches` says whether it equals `text` after rounding. If the manuscript's .tex files are
in `code/manuscript/` (they are not part of this repository), `anchor_found` says whether the anchor is still in the text.

## When the manuscript changes

If a number changes, change `text`, and `source`, `query` or `column` if it now comes from elsewhere. If only the wording
around it changes, change `anchor`. Then run `./code/run 07_number_check`.

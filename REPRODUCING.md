# Reproducing the results

## Run everything

After the installation in the README:

```bash
./code/run
```

The run prints one line per notebook and ends with the number check (times on 4 cores):

```
[1/3] Checking data/ against data/MANIFEST.json
data/: 62 files checked against MANIFEST.json; 0 problems

[2/3] Running the notebooks
  01_validation         done (5 s)
  02_frequency          done (6 s)
  03_exemplars          done (47 s)
  04_structure          done (220 s)
  05_children_and_age   done (171 s)
  06_exact_statistics   done (3 s)
  07_number_check       done (2 s)

[3/3] Writing results/INDEX.txt
Number check: 463 numbers in the manuscript; 463 match their source table
```

## Which file makes which figure and table

Outputs are in `results/figures/` and `results/tables/`, named by their number in the paper.

| Paper | Output | Made by |
|---|---|---|
| Fig. 2 | `Fig2` | `02_frequency` |
| Fig. 4 | `Fig4` | `04_structure`, section 6 |
| Fig. 5 | `Fig5` | `04_structure`, section 5 |
| Supplemental Figs. A1, A2 | `FigA1`, `FigA2` | `01_validation` |
| Supplemental Figs. A3, A4 | `FigA3`, `FigA4` | `02_frequency` |
| Supplemental Fig. A7 | `FigA7` | `03_exemplars` |
| Supplemental Fig. A12 | `FigA12a`, `FigA12b` | `04_structure`, section 5 |
| Supplemental Fig. A13 | `FigA13` | `04_structure`, section 6 |
| Supplemental Fig. A14 | `FigA14` | `05_children_and_age` |
| Ranges in the text (e.g., all q ≥ .53) | `06_exact_statistics/`: four tables, also in `exact_statistics/` | `06_exact_statistics` |
| Figs. 1, 3; Supplemental Figs. A5, A6, A8 to A11, A15 | not made here: they show images from children's homes | `code/pipeline/`, step 6 |

In Fig. 5C and Supplemental Fig. A12, dots are the units behind each bar: domains in Fig. 5C, categories in Fig. A12
(the categories' values average exactly to the bar; `stats.category_dsd`).

## Trace one number from the text

Every number the manuscript reports is a row of `code/number_check/*.csv`. For example, the difference between
BabyView's RDM agreement with VEDB and with THINGS (.30, 95% CI [.26, .36]):

1. Find the row: search the `text` and `description` columns of `code/number_check/part3.csv` (or `results/number_check.csv`
   after a run, which adds the value found and whether it matches).
2. Its `source` is `results/tables/04_structure/rdm_agreement_differences.csv`, its `query` is
   `model == 'dinov3' and x == 'vedb' and y == 'things'` and its `column` is `diff`.
3. That table is written in `code/notebooks/04_structure.ipynb`, section 3 ("RDM agreement"), from the RDMs built in the
   notebook's first cell; the measures are in `code/bvobjects/stats.py`.

A `source` under `data/precomputed/` is a table from the restricted pipeline; `data/precomputed/PROVENANCE.csv` names the
script in `code/pipeline/` that wrote it.

## Rerun one part

```bash
./code/run 04_structure 07_number_check
```

or open a notebook in Jupyter (`code/notebooks/`) and run its cells in order. Notebooks 01 to 05 do not depend on each
other. Notebook 06 formats tables from 02, 04 and 05, and notebook 07 checks the tables of all the others, so run them
last.

## Change an analysis

The notebooks import their measures from `code/bvobjects/stats.py` and their inputs from `code/bvobjects/data.py`, so a
change in one place (for example a different number of bootstrap draws, `N_BOOT` at the top of a notebook, or another
category list in `data/categories/`) reaches every analysis that uses it. The number check then shows which numbers in
the text would change.

## If something goes wrong

| Message | Reason and fix |
|---|---|
| `changed: embeddings/... (a Git LFS pointer: run 'git lfs pull')` | the clone has placeholders instead of the embedding files; run `git lfs install && git lfs pull` |
| `missing: ...` or `changed: ...` in step 1 | a file in `data/` differs from the released one; restore it with `git checkout -- data` |
| a notebook `failed` | the last lines of its log are printed; the full log is `results/notebooks/<notebook>.log` |
| `FileNotFoundError` for a file in `results/tables/` in notebook 06 or 07 | an earlier notebook has not run yet; run `./code/run` once |
| last decimals differ from ours | expected across platforms: differences are around 1e-14. One covariate check in the age models (`slope_cov`, `p_cov` in `age_slopes.csv`, not reported as a number in the paper) can move in the third decimal, because its optimizer stops at slightly different points |

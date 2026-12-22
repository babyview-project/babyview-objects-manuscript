# Reproducing the results

## Run everything

On Code Ocean press **Reproducible Run**. Locally, after the installation in the README:

```bash
./code/run
```

The run prints one line per notebook and ends with the number check (times on 4 cores):

```
[1/3] Checking data/ against data/MANIFEST.json
data/: 59 files checked against MANIFEST.json; 0 problems

[2/3] Running the notebooks
  01_validation         done (5 s)
  02_frequency          done (6 s)
  03_exemplars          done (47 s)
  04_structure          done (220 s)
  05_children_and_age   done (171 s)
  06_number_check       done (2 s)

[3/3] Writing results/INDEX.txt
Number check: 373 numbers in the manuscript; 373 match their source table
```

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
./code/run 04_structure 06_number_check
```

or open a notebook in Jupyter (`code/notebooks/`) and run its cells in order. Notebook 06 reads the tables the others
wrote, so run it last.

## Change an analysis

The notebooks import their measures from `code/bvobjects/stats.py` and their inputs from `code/bvobjects/data.py`, so a
change in one place (for example a different number of bootstrap draws, `N_BOOT` at the top of a notebook, or another
category list in `data/categories/`) reaches every analysis that uses it. The number check then shows which numbers in
the text would change.

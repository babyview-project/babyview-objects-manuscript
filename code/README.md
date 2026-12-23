# Code

## The Reproducible Run

`run` checks `data/` against `data/MANIFEST.json`, executes the seven notebooks in `notebooks/` in order, and writes
`results/` (see the top-level README). Each notebook starts with a **Workflow** cell that says which part of the paper
it reproduces and lists its steps; the analysis code is in the notebook itself, and each step writes its table to
`results/tables/<notebook>/` before the next step uses it.

| Notebook | Tables (`results/tables/`) | Figures |
|---|---|---|
| `01_validation` | `crowd_precision.csv` | A1, A2 |
| `02_frequency` | `prevalence.csv`, `long_tail_powerlaw.csv` (150 categories), `long_tail_795_categories.csv`, `depiction_tests.csv`, `age_frequency_tests.csv` | 2, A3, A4 |
| `03_exemplars` | `similarity_categorywise.csv`, `similarity_by_domain.csv`, `similarity_summary.csv`, `similarity_everyday_vs_curated.csv`, `depiction_similarity_vs_rdm.csv`, `everyday_vs_curated_ttest.csv`, `format_tests.csv` | A7 |
| `04_structure` | `clustering_strength.csv`, `clustering_differences.csv`, `clustering_noninferiority.csv`, `masking_equivalence.csv`, `rdm_agreement_bv.csv`, `rdm_agreement_differences.csv`, `clustering_by_format.csv`, `fig5_clustering.csv`, `fig5_clustering_by_domain.csv`, `fig5_agreement.csv`, `clustering_depicted_vs_datasets.csv`, `clustering_795_categories.csv`, `clustering_by_format_564_categories.csv` | 4, 5, A12a, A12b, A13 |
| `05_children_and_age` | `children_rdm_stats.csv`, `children_rdm_pairs.csv`, `age_windows.csv`, `age_slopes.csv` (and `_min75_categories` versions), `children_vs_things_ttest.csv`, `age_tests.csv` | A14 |
| `06_exact_statistics` | `domain_differences.csv`, `domain_differences_real_objects.csv`, `individual_children.csv`, `other_tests.csv` (copies in `exact_statistics/`) | |
| `07_number_check` | `results/number_check.csv` | |

Every random draw has a fixed seed (stated in the notebook), so a rerun gives the same tables.

### Columns that recur in the result tables

| Column | Meaning |
|---|---|
| `version` | BabyView with all formats (`bv_all`), real objects only (`bv_real`) or depicted exemplars only (`bv_depicted`) |
| `vs`, `dataset` | the comparison dataset: `vedb`, `lvis`, `things`, `imagenet` |
| `group`, `domain` | THINGS-27 domain; `ALL` = overall |
| `delta_sd`, `dsd` | domain clustering Δ/SD: mean distance between domains minus mean distance within, divided by the SD of all distances. For one domain: its distances to other domains minus those within it |
| `diff` | BabyView minus the other dataset, unless the notebook says otherwise |
| `lo`, `hi` / `ci_low`, `ci_high` | 95% interval |
| `se` | bootstrap standard error |
| `p`, `p_boot` | two-sided p; bootstrap p values cannot be smaller than 2 / draws (.0002 for 10,000) |
| `q`, `q_bh` | p corrected within its family of tests (Benjamini–Hochberg) |
| `margin`, `p_equivalence`, `p_noninferiority` | margin and p of the equivalence (two one-sided tests) or noninferiority test |
| `bf01`, `bf01_narrow`, `bf01_wide` | Bayes factor for no correlation, uniform prior (κ = 1), and with κ = 0.5 and 2 |
| `slope` | change per year of age within children (linear mixed-effects model) |

### Which test is where

| Test | Function (`bvobjects/stats.py`) | Used in |
|---|---|---|
| Category bootstrap within domains (10,000 draws) | `draws`, `dsd`, `group_dsd`, `p_boot` | 04, 05 (`draws` also in 03) |
| Label permutation (2,000) | `p_perm` | 04 |
| Equivalence | `p_equivalence` | 02, 03, 04, 05 |
| Noninferiority | `p_noninferior` | 04 |
| Bayes factor for a correlation | `bf01_correlation` | 03 |
| Correction for several tests | `bh` | 04, 05 |
| Mixed-effects model of age within children | `add_age`, `mixed` | 05; for frequencies, `pipeline/analysis/objects/age_frequency.py` |

## `bvobjects/`

| Module | What it holds |
|---|---|
| `data.py` | paths (`data/`, `results/`; override with `BVO_DATA`, `BVO_RESULTS`), the category sets and domains, loaders for every input |
| `stats.py` | the measures and tests of the Methods: power-law fit, RDMs, Δ/SD overall and per domain, within-domain category bootstrap, permutation and bootstrap p values, Benjamini–Hochberg, equivalence and noninferiority tests, Bayes factors for correlations, the age mixed models |
| `figures.py` | one function per data figure; layout only (the notebooks compute what is drawn) |
| `style.py` | fonts and the dataset, domain and format colors |
| `numbers.py` | the number check (rules in its docstring) |
| `manifest.py` | the data check (`python -m bvobjects.manifest`) |

## `number_check/`

How to read and edit these files: [`number_check/README.md`](number_check/README.md).

One row per number in the manuscript (`methods.csv`, `part1.csv`, `part2.csv`, `part3.csv`, one per part; `checklist.csv`: the full test statistics): the number as
printed, a short snippet of the text next to it (`anchor`), what it is, and where it comes from: a table (`source`),
a pandas query selecting the row(s), the column, and an aggregation or transform where needed. Tables under
`results/tables/` are recomputed by the notebooks; tables under `data/precomputed/` come from `pipeline/`. To also
check that every anchor still occurs in the manuscript, put the .tex files in `manuscript/`.

## `pipeline/`

The scripts that made `data/` from the videos: detection with Qwen3.8-27B, DINOv3 embeddings, VEDB and the curated
datasets, the gold-set, crowd and domain-review studies, and the analyses that need per-box or per-frame data. They need
the restricted BabyView videos and are not run here; [`pipeline/README.md`](pipeline/README.md) lists them in the order
they were run, and `data/precomputed/PROVENANCE.csv` names the script behind each precomputed table.

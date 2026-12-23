# Changelog

## Revision, December 2026 (current)

- **Statistics in full.** Exact p values, effect sizes and 95% intervals for the tests in the text; equivalence and
  noninferiority tests and Bayes factors for results that were not significant (notebooks 02 to 05, `bvobjects/stats.py`).
- **Shorter statistics in the paper.** The text gives estimates and intervals, and SI 1.3 to 1.5 give the full tests of the
  main comparisons. `exact_statistics/other_tests.csv` now also lists the tests with masked backgrounds, by image sharpness
  and under the CDI domains. The number check follows the current text (463 numbers).
- **Exact values of grouped tests.** Where the text gives a range for several tests, `exact_statistics/` lists each value; the new
  notebook `06_exact_statistics` makes these tables. The number
  check is now notebook `07_number_check`.
- **Figures show the data behind the bars.** Fig. 5C: one dot per domain. Supplemental Fig. A12: one dot per category.
- **Figure numbers follow the paper.** Supplemental figures from A8 on moved down by one (the former A13a and A13b are now
  A12a and A12b), and so did their file names.
- **New data tables.** `counts/depicted_share_by_unit.csv`, `precomputed/frequency/age_frequency_slopes.csv` and
  `precomputed/frequency/age_frequency_domains.csv`.
- **One source for the per-domain tests.** The number check reads the per-domain q values from notebook 04, the run shown in
  Supplemental Fig. A12, instead of an earlier bootstrap run. The conclusions are the same.

## Revision, first version, December 2026

Rebuilt around the new analyses: Qwen3.8-27B detections with an open vocabulary, DINOv3 embeddings, adults' egocentric video
(VEDB), LVIS and ImageNet, the 150-category main set, and de-identified data that run without the videos.

## Original submission

Git tag `submission-2025`: the YOLOE and CLIP pipeline with 129 categories.

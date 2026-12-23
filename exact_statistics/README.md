# Exact statistics

Some sentences in the paper give only an interval, or summarize several tests with a range, such as "all q ≥ .53". These tables list each test.

| File | Tests | Ranges it covers |
|---|---|---|
| `domain_differences.csv` | BabyView minus each dataset within each of the nine domains, 150 categories, with all formats and with real objects only | SI 1.5, "Individual domains"; Supplemental Fig. A12A |
| `domain_differences_real_objects.csv` | the same on the 136 categories every dataset has as real objects, and BabyView with all formats minus real objects only | SI 1.5; Supplemental Fig. A12B |
| `individual_children.csv` | each of the 18 children against THINGS on the same categories, and the permutation test of each domain | Results, individual children; Supplemental Fig. A14 |
| `other_tests.csv` | change with age in category frequencies, domain shares and category structure; noninferiority tests; the stricter .70 category rule; CDI domains; masked backgrounds; image sharpness | Results; Methods, "Statistical inference"; SI 1.1, 1.2 and 1.5 to 1.7 |

## Reading the tables

- **Differences** are BabyView (or the child) minus the other dataset, in Δ/SD, with 95% intervals in brackets.
- **p** comes from 10,000 bootstrap draws of categories within domains (smallest possible value .0002) unless noted. The
  stricter rule uses 2,000 draws; the permutation tests of the children use 2,000 permutations (smallest value .0005).
  Slopes with age are z tests from linear mixed-effects models.
- **q** is p corrected for the related tests (Benjamini–Hochberg). An empty cell means no correction was applied.
- **Equivalence or noninferiority p** is the test against the margins given in Methods.
- In `individual_children.csv`, children are numbered 1 to 18 by recorded frames, as in Supplemental Fig. A14. Six domains
  have permutation p = .0005 in every child; the file lists the other three (home decor, tool, vehicle).

## Where they come from

`code/notebooks/06_exact_statistics.ipynb` writes these files to `results/tables/06_exact_statistics/`; the copies here can
be read without running anything. To make them again: `./code/run`.

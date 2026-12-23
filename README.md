# BabyView Objects: code and reproducibility capsule

Code, de-identified data and a fixed compute environment for *Characterizing the visual representation of objects from
the child's view* (Yang, Sepuri, Tan, Aw, Frank & Long). The repository follows the Code Ocean capsule layout. The
version for the original submission is the git tag `submission-2025`.

| | |
|---|---|
| GitHub | https://github.com/babyview-project/babyview-objects-manuscript |
| Code Ocean | https://doi.org/10.24433/CO.0860553.v2 (submission version: v1) |
| Browse the categories and example crops | https://ucsdlearninglabs.org/babyview-objects/ |
| Step by step | [`REPRODUCING.md`](REPRODUCING.md) |

## Layout

| | |
|---|---|
| `code/run` | the Reproducible Run: checks `data/`, runs the six notebooks, writes `results/` |
| `code/notebooks/` | one notebook per part of the Results; each lists its workflow and computes its tables and figures |
| `code/bvobjects/` | the small library the notebooks import: data loaders (`data.py`), measures and tests (`stats.py`), figures (`figures.py`), style, the number check |
| `code/number_check/` | every number the manuscript reports, with the table, row and column it comes from |
| `code/pipeline/` | the scripts that made `data/` from the videos (restricted data; not run here) |
| `data/` | de-identified category-level data, and result tables from the restricted pipeline ([`data/README.md`](data/README.md)) |
| `environment/` | Dockerfile and pinned Python packages |

## Where the data are

| Data | Where |
|---|---|
| Category counts, embedding sums and means, validation summaries, result tables | this repository, `data/` (CC0) |
| BabyView videos (2025.2 release) | Databrary, https://www.databrary.org/volume/1882, under the BabyView data-use agreement |
| VEDB videos | Databrary, https://www.databrary.org/volume/1612 |
| THINGS, LVIS, ImageNet images | https://osf.io/jum2f, https://www.lvisdataset.org, https://image-net.org (under their own terms) |
| Object crops from children's views (screened and checked by a person) | https://ucsdlearninglabs.org/babyview-objects/ |

Frames, crops, detection boxes and per-box embeddings are derived from the BabyView videos and are shared only under
the BabyView data-use agreement. Children appear as `participant_01` to `participant_35`.

## 1. System requirements

- Linux or macOS (Windows through WSL2, or Code Ocean). Python 3.12 (tested 3.12.8) with the packages in
  [`environment/requirements.txt`](environment/requirements.txt). No GPU.
- 4 GB of RAM; 250 MB of disk for `data/`.
- Git LFS (https://git-lfs.com) to fetch the four embedding files (`data/embeddings/*.npz`).

## 2. Installation

Code Ocean: open the capsule and press **Reproducible Run**.

Locally (about 2 minutes):

```bash
git lfs install
git clone https://github.com/babyview-project/babyview-objects-manuscript.git
cd babyview-objects-manuscript
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r environment/requirements.txt
```

## 3. Demo: the Reproducible Run

```bash
./code/run                    # everything, about 8 minutes on 4 cores
./code/run 06_number_check    # only the number check, under a minute (after one full run)
```

| Notebook | Paper | Figures |
|---|---|---|
| `01_validation` | Methods: detection validation, the category sets; SI 1.1 | Supplemental Figs. A1, A2 |
| `02_frequency` | Results: how often children see each category; SI 1.2 | Fig. 2; Supplemental Figs. A3, A4 |
| `03_exemplars` | Results: children's exemplars against each dataset's; SI 1.4 | Supplemental Fig. A8 |
| `04_structure` | Results: category geometry and domain clustering; SI 1.5 | Figs. 4, 5; Supplemental Figs. A13, A14 |
| `05_children_and_age` | Results: individual children; SI 1.5: children and age | Supplemental Fig. A15 |
| `06_number_check` | every number in the text | |

Expected output, in `results/`: `notebooks/` (the executed notebooks), `figures/` (the figures above, as PDF and PNG,
named as in the paper), `tables/` (every recomputed table, one folder per notebook), `number_check.csv`. The run ends
with "Number check: 594 numbers in the manuscript; 594 match their source table".

## 4. What is not rerun here

Figures that show images from children's homes (Figs. 1 and 3, Supplemental Figs. A5–A7, A9–A12, A16) and analyses
that need per-box or per-frame data (format shares, background removal, blur, repeated views, the gold-set and crowd
scoring) need the restricted videos. Their code is in `code/pipeline/`; their results are the tables in
`data/precomputed/`, which the number check covers.

## License

Code: MIT ([`code/LICENSE`](code/LICENSE)). Data: CC0 1.0 ([`data/LICENSE`](data/LICENSE)). Lato fonts
(`code/bvobjects/fonts/`): SIL Open Font License.

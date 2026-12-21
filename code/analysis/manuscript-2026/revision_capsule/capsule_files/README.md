# BabyView Objects: code and reproducibility capsule

Code, de-identified data and a fixed compute environment for *Characterizing the visual representation of objects from
the child's view* (Yang, Sepuri, Tan, Aw, Frank & Long). This repository follows the Code Ocean capsule layout and is
the single source for the paper's code and shareable data. The version for the original submission is kept as the git
tag `submission-2025` (Code Ocean: https://doi.org/10.24433/CO.0860553.v1).

| | |
|---|---|
| `code/` | every script used for the revision: detection and naming with Qwen3.8-27B (`code/annotation/qwen_pilot/`), the VEDB processing (`code/analysis/vedb-1612/`), the comparison datasets (`code/analysis/comparison-datasets/`), human validation (`code/annotation/gold_set/`, `crowd_core182/`, `category_audit/`, `domain_review/`), all analyses and figures (`code/analysis/qwen-open-vocab/`), the original submission's scripts (`code/analysis/manuscript-2026/scripts/`) and the exporter that builds this capsule (`code/analysis/manuscript-2026/revision_capsule/`) |
| `code/run` | the Reproducible Run: recomputes the statistics and data figures from `data/` and checks every number in the manuscript |
| `data/` | de-identified tables the analyses read (described in [`data/README.md`](data/README.md)) |
| `environment/` | Dockerfile and pinned Python packages |
| `results/` | written by `code/run` |

## Where the data are

| Data | Where |
|---|---|
| Category-mean embeddings, per-child and per-session counts and embedding sums, format counts, scene statistics, mappings, crowd and gold-set summaries, every result table | this repository, `data/` (CC0) |
| BabyView videos (2025.2 release) | Databrary, https://www.databrary.org/volume/1882, under the BabyView data-use agreement |
| VEDB videos | Databrary, https://www.databrary.org/volume/1612 |
| THINGS, LVIS, ImageNet images | https://osf.io/jum2f, https://www.lvisdataset.org, https://image-net.org (under their own terms) |
| Object crops from children's views (9,134, screened and checked by a person) | browsable at https://ucsdlearninglabs.org/babyview-objects/ |

Frames, crops, detection boxes and per-box embeddings of BabyView are derived from the videos and are shared only under
the BabyView data-use agreement. Children appear as `participant_01`..`participant_35` (most recorded hours first),
video IDs are replaced by codes, and coders by CoderA/CoderB.

## 1. System requirements

- Linux or macOS (Windows through WSL2 or Code Ocean); Python 3.12 (tested 3.12.8); packages in
  [`environment/requirements.txt`](environment/requirements.txt). No GPU and no non-standard hardware.
- About 2 GB of free disk for the working copy; 8 GB of RAM.
- Git LFS (https://git-lfs.com) to fetch the embedding sums (`data/**/sums_dinov3.npz`).
- The detection, embedding, depth and segmentation scripts in `code/` need the restricted videos and NVIDIA GPUs; they
  are included so every step can be read and rerun with data access, but the Reproducible Run does not call them.

## 2. Installation

Code Ocean: open the capsule and press **Reproducible Run** (the environment is built from `environment/`).

Locally (about 2 minutes):

```bash
git lfs install
git clone https://github.com/babyview-project/babyview-objects-manuscript.git
cd babyview-objects-manuscript
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r environment/requirements.txt
```

## 3. Demo and expected output

```bash
./code/run            # about 10 minutes on 4 cores
./code/run numbers    # only the number check, under a minute
```

`code/run` recomputes the similarity, prevalence, long-tail, RDM, domain-clustering and age statistics from the
category-level data, redraws the data figures, and then checks every number the manuscript reports
(`code/analysis/qwen-open-vocab/text_numbers.py`; one row per number, with the table, row and column it comes from, in
`data/analysis/qwen-open-vocab/results/numbers/text_numbers_spec/`). It ends with the number of values checked and
none mismatched. Outputs: `results/run_log.txt`, `results/figures/`, `results/tables/`, `results/INDEX.txt`.

## 4. Figures

Redrawn from `data/`: Fig. 2 (exemplar tiles shown in gray), Fig. 4, Fig. 5 and the data panels of the Supplemental
figures. Figures that show images from children's homes (Fig. 1A, Fig. 3 and the image panels of the Supplemental
figures) need the restricted videos and are not redrawn here. Statistics that need per-box data (format shares per
frame, background removal, the crowd and gold-set scoring) are provided as result tables, and the number check covers
them.

## License

Code: MIT ([`code/LICENSE`](code/LICENSE)). Data: CC0 1.0 ([`data/LICENSE`](data/LICENSE)). Lato fonts
(`code/analysis/qwen-open-vocab/fonts/`): SIL Open Font License.

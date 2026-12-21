# Data

The de-identified tables the code reads, in the same folder layout as `code/` (`code/run` copies the two into one
working tree). Only files that the notebooks read or that the number check cites are included. Children are
`participant_01`..`participant_35` (most recorded hours first); BabyView video IDs are replaced by per-child codes and
frame numbers are dropped; coders are CoderA/CoderB; crowd raters have numeric codes.

| Data | Path (under `analysis/objects/` unless noted) |
|---|---|
| Category-mean DINOv3 embeddings and counts for BabyView, VEDB, THINGS, LVIS and ImageNet | `out/crossdataset_renamed*/tables_dinov3.npz` |
| Per-child category embedding sums and counts (all formats; real objects) | `out/open_renamed*/sums_dinov3.npz` (Git LFS) |
| Per-child, per-month embedding sums and frame ages (age analyses) | `out/dev_within_child_renamed_things27/` (Git LFS) |
| VEDB category embedding sums, pooled over the 709 adult sessions | `out/open_vedb_renamed*/sums_dinov3.npz` (Git LFS) |
| Frames per child / session and category; format counts per child / session and category | `out/open*_renamed*/frames_by_child.csv`, `out/bv_vedb_renamed/unit_category_format.csv.gz` |
| Category lists and domains | `data/included_categories_*.txt`, `data/category_domains_things27.csv` (top-level `data/`) |
| Mapping of THINGS, LVIS and ImageNet items to categories | `mapping/` |
| Crowd study: category precision, crop list (category and format only) | `annotation/crowd_study/out/` |
| Gold set: scorecards, agreement between coders, frame strata | `annotation/gold_set/out/` |
| Result tables, including those computed from restricted per-box data, and the number check's specification | `results/` (`results/numbers/text_numbers_spec/`) |

Folder suffixes name the data version: `_renamed` = the analyzed labels (after generic names were re-queried),
`_things27` = THINGS-27 domains, `_core` = the 150 main-set categories.

Not included (shared only under the BabyView data-use agreement, Databrary volume 1882): videos, frames, object crops,
detection boxes, per-box embeddings and segmentation masks. VEDB videos: Databrary volume 1612. THINGS, LVIS and
ImageNet: from their own sites.

# Data

De-identified tables read by `code/`, in the project repository's layout (`code/run` copies `code/` and `data/` into
one tree). Children are `participant_01`..`participant_35` (most recorded hours first); BabyView video IDs are replaced
by per-child codes and frame numbers are dropped; coders are CoderA/CoderB; crowd raters have numeric codes.

| Data | Path |
|---|---|
| Category-mean DINOv3 embeddings and counts for BabyView, VEDB, THINGS, LVIS and ImageNet | `analysis/qwen-open-vocab/out/crossdataset_renamed*/tables_dinov3.npz` |
| Per-child category embedding sums and counts (all formats; real objects) | `analysis/qwen-open-vocab/out/private/open_renamed*/sums_dinov3.npz` (Git LFS) |
| Per-child, per-month embedding sums (age analyses) and frame ages | `analysis/qwen-open-vocab/out/private/dev_within_child_renamed_things27/` (Git LFS) |
| VEDB category embedding sums, pooled over the 709 adult sessions | `analysis/qwen-open-vocab/out/private/open_vedb_renamed*/sums_dinov3.npz` (Git LFS) |
| Frames per child / session and category; format counts per child / session and category | `out/private/open*_renamed*/frames_by_child.csv`, `out/private/bv_vedb_renamed/unit_category_format.csv.gz` |
| Per-frame scene statistics (object counts and sizes, child age) | `out/private/bv_vedb_renamed/frames.csv.gz` |
| Mappings to THINGS, LVIS and ImageNet; domain assignments; category lists | `analysis/qwen-open-vocab/mapping/`, `data/category_domains_things27.csv`, `data/included_categories_*.txt` |
| Crowd study: category precision, rater summaries, crop list (category and format only) | `annotation/crowd_core182/out/private/` |
| Gold set: scorecards, interrater agreement, frame strata | `annotation/gold_set/out/private/` |
| Every aggregate result table, and the specification of each number in the manuscript | `analysis/qwen-open-vocab/results/` |

Folder names such as `out/private/` follow the repository; their contents here are de-identified.

Not included (shared only under the BabyView data-use agreement, Databrary volume 1882): videos, frames, object crops,
detection boxes, per-box embeddings, depth maps and segmentation masks. VEDB videos: Databrary volume 1612. THINGS,
LVIS and ImageNet: from their own sites.

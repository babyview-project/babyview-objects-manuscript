# Code

`run` is the Reproducible Run; `run_all.sh` lists its steps. The tree follows the project repository:

| Folder | What |
|---|---|
| `annotation/qwen_pilot/` | Qwen3.8-27B detection, naming, format labels and generic-name re-queries (vLLM), for BabyView and VEDB; DINOv3 crop embeddings; Depth Pro and SAM 3 runs; the detection store |
| `analysis/vedb-1612/` | VEDB download, frame extraction, adult-session list |
| `analysis/comparison-datasets/` | THINGS, LVIS and ImageNet preparation and embeddings |
| `annotation/gold_set/` | gold-set sampling and scoring against the trained coders' corrections |
| `annotation/crowd_core182/` | crowd rating study (sampling, pages, scoring, precision) |
| `annotation/category_audit/`, `annotation/domain_review/` | coder audit of category names; domain assignment review |
| `analysis/qwen-open-vocab/` | WordNet mapping, all analyses, figures, the number check (`text_numbers.py`), the figure style and fonts |
| `analysis/qwen-open-vocab/explorer_public/` | tables and crop pipeline of the public explorer (https://ucsdlearninglabs.org/babyview-objects/) |
| `analysis/manuscript-2026/scripts/` | scripts of the original submission |
| `analysis/manuscript-2026/revision_capsule/` | the exporter that builds this capsule from the project repository |

Scripts that read videos, frames or per-box data run only with BabyView data access; their outputs are in `data/`.
Run figure and analysis scripts with `QOV_LABELS=renamed QOV_CATS=core QOV_DOMAINS=things27` (set by `run_all.sh`).

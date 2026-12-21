# Code

Everything here was used for the revised manuscript or the response letter. Part A reruns from `data/`; Part B needs
the restricted BabyView videos (Databrary volume 1882, BabyView data-use agreement) and GPUs, and its outputs are the
tables in `data/`.

## Part A: the Reproducible Run (`run`, `notebooks/`)

`run` executes the six notebooks in order. Each notebook runs scripts from `analysis/objects/` (their printed output is
kept in the executed notebook) and shows the figures they draw.

| Notebook | Paper | Scripts (`analysis/objects/`) |
|---|---|---|
| `01_validation` | Supplemental Figs. A1, A2 | `figures_manuscript.py validation` (gold-set scorecard), `figure_crowd_precision.py` |
| `02_frequency` | Results, frequency; Fig. 2; Supplemental Figs. A3, A4; SI 1.2 | `frequency_and_similarity.py` (prevalence, long tail, similarity), `long_tail_all_categories.py` (808 categories), `figures_main.py`, `figures_manuscript.py long_tail` |
| `03_exemplars` | Results, exemplars; Supplemental Fig. A8; SI 1.5 | `everyday_vs_curated.py` (paired test), `depictions_similarity_vs_structure.py`, `figure_similarity_by_category.py` |
| `04_structure` | Results, category geometry; Figs. 4, 5; Supplemental Figs. A13, A14; SI 1.6 | `category_structure.py` (RDMs, Δ/SD), `rdm_agreement_differences.py`, `clustering_by_format.py`, `figure_structure.py`, `figures_manuscript.py clustering`, `structure_all_categories.py` (808 categories), `structure_by_format.py` |
| `05_children_and_age` | Individual children (Supplemental Fig. A15); age (SI 1.5) | `individual_children.py`, `age_within_child.py` (twice: at least 100, then at least 75 categories per window) |
| `06_number_check` | every number in the text | `check_numbers.py` |

Shared modules: `variant.py` (which data version a script reads: analyzed labels, THINGS-27 domains, the 150
main-set categories; `run` sets it), `body_parts.py`, `unit_shares.py`, `domain_clustering.py`, `data_driven_clusters.py`,
`power_law.py`, `mixed_models.py`, `child_month_density.py`, `rdm_display.py`, `structure_panels.py`,
`clustering_panels.py`, `detection_panels.py`, `gold_set_panels.py`, `fig_style.py`, `plot_style.py`, `fonts/` (Lato).

## Part B: from videos to the shared tables (restricted data)

In the order they were run. Shell scripts are the launchers used on the lab's GPU servers.

**1. Frames and detections** (`annotation/detection/`)
- BabyView: every 5th frame of the 1 fps frames (one frame every 5 s) of the 2025.2 release; VEDB: the same, from the
  709 adult sessions (`vedb_frame_list.py`; `analysis/vedb/`: `extract_frames.sh`, `vedb_config.py`, `adult_sessions.py`).
- `detect_objects.py` (`run_detection_babyview.sh`, `run_detection_vedb.sh`): Qwen3.8-27B, run locally with vLLM, names
  every object in each frame, with its box and format (prompts in `detection_prompts.py`);
  `sampling_temperature.py`: the choice of sampling temperature (Methods).
- `rename_generic_labels.py` (`run_rename_generic_labels.sh`): generic names ("toy", "animal") sent back to the model for
  a specific name; `apply_renamed_labels.py` writes the analyzed labels; `category_hierarchy.py`: basic-level name and
  generic flag per category.
- `embed_boxes.py` (`run_embed_boxes.sh`, `run_embed_boxes_vedb.sh`): DINOv3 embedding of every box; `embed_things.py`:
  THINGS images; `qwen_store.py`, `qwen_data.py`: readers.
- `sam3_masks.py`, `sam3_masks_lvis.py`, `embed_masked_boxes.py` (`run_sam3_masks.sh`): SAM 3 object masks and
  background-removed embeddings (background control).

**2. Curated datasets** (`analysis/curated_datasets/data_prep/`): ImageNet and LVIS download, unpacking and embedding;
`analysis/objects/embed_lvis_crops.py`: LVIS box crops.

**3. Human validation** (`annotation/`)
- `gold_set/`: `sample_frames.py` (1,000 frames), `build_coding_tasks.py` (the model's boxes as a starting point for the
  coders), `score_detections.py` (precision, recall, names, formats, agreement between coders),
  `scorecard_uncertainty.py`; coders' instructions in `CODER_INSTRUCTIONS.md`.
- `crowd_study/`: `sample_crops.py` (30 boxes per core category), `face_check.py`, `practice_and_attention_checks.py`,
  `build_study.py`, `split_sessions.py`, `score_ratings.py` (category precision and the inclusion rule).
- `domain_review/`: two coders assigned each core category to a THINGS-27 domain (`make_domain_review.py`,
  `CODER_INSTRUCTIONS.md`); `make_domain_decisions.py`, `domain_review_fixes.py`: the final assignments;
  `analysis/objects/things27_domains.py`: the domain table.

**4. Category tables** (`analysis/objects/`)
- `category_embedding_sums.py`: per child (BabyView) and per session (VEDB) DINOv3 sums and counts per category;
  `frames_sampled.py`; `child_month_sums.py` (per child and month of age).
- `wordnet_senses.py`, `map_curated_datasets.py`: each category's WordNet sense and the THINGS, LVIS and ImageNet items
  mapped to it; `category_tables.py`: category means for all five datasets; `things27_inputs.py`.
- `format_tables.py`, `format_counts_by_child.py`, `format_classifier.py` (format of LVIS and ImageNet objects):
  visual-format shares; `scene_and_sample_tables.py`, `sample_adults_only.py`: scene statistics and the embedding sample.

**5. Analyses on per-box or per-frame data** (`analysis/objects/`; results in `data/analysis/objects/results/`)
- Controls: `blur_control.py` (sharp crops only), `background_shift.py` and `background_removed_structure.py`
  (background removal), `repeated_views.py`, `controls_data.py` and `controls.py` (label-permutation null, prevalence).
- `age_frequency.py` (category frequencies with age), `replication_original_categories.py` (the original 129 categories
  with the new detector, SI 2.1), `similarity_frequency_check.py`, `crossdataset_notebook.py` (writes and runs the
  cross-dataset notebook: RDM agreement and clustering for every dataset).
- Numbers that have no table of their own: `numbers_methods.py`, `numbers_structure.py`, `numbers_children_crowd.py`,
  `numbers_table.py`.

**6. Figures that show images from children's homes**: `figure1.py`, `figure1_pipeline.py`,
`figure1/figure1_datasets.py` (Fig. 1); `figure3_exemplars.py` (Fig. 3); `montage_candidates.py`, `montages.py`,
`montage_tiles.py` (Supplemental Figs. A5–A7, A9–A12); `figure_background_examples.py` (Supplemental Fig. A16).

The analyses of the original pipeline reported in SI 2 (CLIP filter, YOLOE) are in the submission version of this
capsule (git tag `submission-2025`, Code Ocean 10.24433/CO.0860553.v1).

# The restricted pipeline: from videos to the tables in `data/`

These scripts need the BabyView videos (Databrary volume 1882, under the BabyView data-use agreement) and, for detection
and embedding, NVIDIA GPUs. The Reproducible Run does not call them. They are kept as they were run, in the folder
layout of the lab's repository (`analysis/objects/` reads its inputs from `analysis/objects/out/`, `annotation/` from
`annotation/*/out/`), so that every step can be read and, with data access, rerun.

Their outputs are the inputs in `data/` (category counts, embedding sums and means, validation summaries) and the
tables in `data/precomputed/`; `data/precomputed/PROVENANCE.csv` names the script that wrote each table. The analyses
that run from `data/` are in `code/notebooks/`, rewritten from the scripts that first ran them (which are left out
here); the notebooks give the same tables and figures. A few of those scripts stay here because a script below imports
them (`category_structure.py`, `figure_structure.py`, `check_numbers.py`).

In the order they were run. Shell scripts are the launchers used on the lab's GPU servers.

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

**5. Analyses on per-box or per-frame data** (`analysis/objects/`; results in `data/precomputed/`)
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

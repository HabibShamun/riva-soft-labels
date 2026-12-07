# RIVA frozen experiment protocol

Protocol version 1.0 — 2026-10-16. Freeze this document and the index hashes before any model training. Do not tune or select models from held-out test results.

## Dataset and accounting

- The RIVA paper reports 26,158 annotation rows for 15,949 cells. The released annotations split into 17,716 multi-expert rows and 8,442 single-expert rows; these sum to the paper total. The local vote table reproduces that split. See the [RIVA paper](https://www.nature.com/articles/s41597-025-06280-2) and [dataset record](https://zenodo.org/records/17288879).
- All 17,716 multi-expert rows match the project exports by image filename, raw label, and coordinates rounded to five decimal places. For modeling, repeated same-label rows from the same annotator on a clustered cell are collapsed to one annotator vote. Two such rows are retained in the audit as duplicate-row metadata.
- The local release has 2,139 cells with one label from each of the four anonymous annotator slots after this deduplication. The paper reports 2,156. This 17-cell release discrepancy remains unresolved and will be reported as such; no cells will be added or inferred to force agreement with the paper count.
- Patient identifiers are not available. Folds are grouped by the filename-derived slide/sample key and must be described as slide/sample-grouped, not patient-grouped.

## Splits and population

- Use the frozen five outer folds in `riva_cell_crop_index_expanded.csv`. The `split` field is the role assigned from the slide-group split. Each cell must occur exactly once as `test` across the five folds; the exporter asserts this.
- The hard-label audit contains 14,626 cells with a unique majority label. Tied cells remain excluded from the primary hard-label task via `primary_label_split`, but remain assigned to slide-group roles in `split` for vote-distribution analyses.
- The leave-one-annotator-out (LOAO) comparison uses the 2,139 clean four-slot cells. For each omitted slot A, the reference distribution is the normalized vote histogram from the other three slots. Keep all cells, including three-way splits, for the primary distribution score.

## Primary comparison

Research question: on the same held-out cells, do soft targets from the other three annotators produce better probabilistic predictions than hard majority targets?

- For each omitted annotator A and outer fold, train a hard-target model and a soft-target model on the same training cells: clean four-slot training cells for which the other three labels have a unique majority. The hard target is that majority class; the soft target is the three-vote class distribution. This keeps training examples matched between methods.
- Evaluate both models on every clean four-slot test cell, including cells where the three reference labels are all different. Select checkpoints using validation multiclass Brier score against the same three-slot vote distribution.
- Primary metric: per-cell multiclass Brier score, `sum_k (p_k - q_k)^2` over the eight harmonized classes, averaged over test cells and then equally across the four omitted annotators. Lower is better. Compare soft versus hard scores as paired differences, with 95% confidence intervals from slide-group bootstrap resampling.
- Human reference: score the omitted annotator's one-hot label against the same three-slot distribution, using the same Brier definition and test cells.

## Fixed training setup

- Backbone: ImageNet-pretrained ResNet-50; input: existing 192×192 crops; eight harmonized classes.
- Training augmentation: random horizontal/vertical flips and rotation up to 10 degrees. Apply ImageNet normalization to train, validation, and test inputs.
- Optimizer: AdamW, learning rate 3e-4, weight decay 1e-4; batch size 32; cosine annealing; maximum 12 epochs; patience 4 based on validation Brier score. Use the same settings for hard and soft targets.
- Seeds: first run seed 42 end-to-end; then repeat with seeds 2026 and 31415. Preserve identical fold assignments across seeds. The first run is a pipeline check and is not a basis for changing the frozen protocol based on test results.

## Secondary analyses

- Majority agreement, accuracy, macro-F1, and Cohen's kappa on only the cells where the three-slot reference has a unique majority. Report the valid denominator and excluded three-way splits separately for each omitted slot.
- Pairwise Cohen's kappa among annotators on the shared clean four-slot cells; per-class recall, precision, F1, and specificity from pooled out-of-fold predictions. Report ASCH, ASCUS, and SCC fold supports; use pooled out-of-fold estimates and slide-group bootstrap intervals for unstable rare-class results.
- Report annotation-count strata and cell counts by fold. The current tables are `riva_fold_test_class_counts.csv`, `riva_fold_test_vote_strata.csv`, and `riva_fold_test_slot_vote_strata.csv`.

## Provenance and hash

`riva_protocol_manifest.json` records SHA-256 hashes for this index and the fold-assignment files. The hash is kept in a sidecar because inserting a file's own hash into the file changes that hash.

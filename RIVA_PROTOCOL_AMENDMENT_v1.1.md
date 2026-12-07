# RIVA protocol amendment v1.1

Date: 2026-12-06
Amends: `RIVA_FROZEN_EXPERIMENT_PROTOCOL.md` v1.0 (2026-10-16), SHA-256 `91d0a3ab19331f5d0f470428f1fa0205e22fd57a8a388266ef37f7f2f2dfe253`
Frozen index (unchanged): `riva_cell_crop_index_expanded.csv`, SHA-256 `b3e4fa372b22559df47f64cf244961493640d66b8f182079cc6b967d04809dd3`

We wrote this amendment after seeing test results from two earlier runs. Anything here that differs from v1.0 is post hoc, and we report it that way.

v1.0 still applies unless changed below. We are not changing the cohort, folds, primary metric, primary comparison (soft vs hard), backbone, hyperparameters or seeds.

## 1. Reasons for the amendment

We made three changes after freezing v1.0 and did not record them at the time.

1. We added a third arm: hard targets with label smoothing (ε = 0.10). v1.0 compared hard and soft targets only.
2. We ran seed 42 twice and got different results. The first run gave a soft − hard Brier difference of −0.0232 (95% CI −0.0395 to −0.0106), with annotator_3 favouring hard targets. We lost its per-cell outputs. We ran it again after seeing those results, and the second run (`riva_2nd_run`) gave −0.0629 (−0.0781 to −0.0422), with soft ahead for all four omitted annotators.
3. Our full-study notebook dropped the index hash check that `build_riva_loso_notebook.py` had.

The provenance was also incomplete. In `output.ipynb`, only 50 of the 180 models were trained in that session, and the other 130 were loaded from earlier sessions. Some audit cells never ran, and others were edited outside the source notebook. So no single executed record shows which code produced our results.

## 2. Arms

| Arm | Source | Role |
|---|---|---|
| Hard majority targets, cross-entropy | v1.0 | Primary comparator |
| Soft three-vote targets, cross-entropy | v1.0 | Primary |
| Hard targets with label smoothing, ε = 0.10 | Added post hoc (v1.1) | Secondary (LS vs hard). Soft vs LS is exploratory. |

The research question is the same as in v1.0: on the same held-out cells, do soft targets give better probabilistic predictions than hard majority targets? Label smoothing is a control for generic softening of the target, not a co-primary hypothesis. We will describe it this way throughout the manuscript, including the introduction.

## 3. Clean re-run (run 3)

- We will retrain all 180 models (3 arms × 3 seeds × 5 folds × 4 omitted annotators) with `RIVA_v1.1_clean_full_run.ipynb`, in a new output folder, and run all analyses in the same notebook.
- The notebook checks the index SHA-256 against the value above before training, and stops if the check fails.
- Each model records a code fingerprint and a session id. Aggregation fails if the fingerprints differ. The number of training sessions is written to `riva_v11_provenance.json`, and we will report it. We plan to run it as a single Kaggle "Save & Run All" commit.
- Run 3 is our primary result, whichever way it points. We will not repeat or replace it because of its test results. If it fails for technical reasons (a crash, a timeout or a hash failure), we may resume it with the same code, and we will say so.
- We will report runs 1 and 2 in the supplement: both seed-42 estimates, and all three seeds from run 2.
- Training uses two GPUs (DataParallel) with mixed precision, as before. This is not bit-reproducible, and we will state that.

Implementation changes that do not affect the design: the DataLoader shuffle uses a seeded generator, `NUM_WORKERS` is 2 instead of 0, and validation and test logits are saved. Checkpoint selection is unchanged (lowest validation Brier against q, patience 4).

## 4. Post hoc analyses

We label all of these as post hoc. None of them is used to choose models, hyperparameters or arms.

1. Metrics scored against the three-annotator majority on unique-majority cells: accuracy, balanced accuracy, 8-class macro F1, Cohen's kappa, NLL and top-label ECE (15 equal-width bins). We also report soft NLL against q, and note that, like Brier against q, it rewards matching q.
2. Human comparison by top-1 agreement with the three-annotator majority, for the held-out annotator and for the model's argmax, on the same cells. The difference gets a paired slide-cluster bootstrap CI. We keep the model-vs-human Brier comparison only as context, because a one-hot label has a floor (0.222 on a 2–1 split) and a probability vector does not.
3. Brier by reference vote pattern (3–0–0, 2–1–0, 1–1–1) and by majority class.
4. Temperature scaling. Each model gets one temperature, fitted on its validation logits by minimising soft NLL against validation q, and applied to its test logits. This checks whether the soft-vs-hard gap is only a calibration effect.
5. Inference checks: a slide-weighted bootstrap, per-fold estimates, a leave-one-slide-group-out range, and run-level soft-vs-hard wins with the exceptions listed. The primary estimate is unchanged from v1.0: cell-weighted, averaged equally over omitted annotators, with a percentile CI from resampling slide groups. The combined CI averages seeds within each cell, so it covers slide sampling only, and we report seed variation from the per-seed estimates.
6. Class-prior baseline. The proposal promised it, but we never ran it. Each task predicts the mean training q.
7. Inter-annotator agreement on the 2,139 cells: pairwise Cohen's kappa and Fleiss' kappa.

## 5. Rare classes

Counting unique cells that are a three-annotator majority in at least one omitted-annotator task: ASCH has 10 cells from 4 slide groups, ASCUS has 5 from 3, and SCC has 6 from 1, all in fold 1. In both earlier runs, every arm had zero recall for these classes in every seed.

- We keep the 8-class training from v1.0. For each class we report recall, precision, F1 and specificity, with supports as task rows, unique cells and slide groups. We leave specificity blank for classes that are never predicted. For zero recall, we give an approximate one-sided 95% upper bound computed on unique cells. We flag classes with fewer than 20 unique majority cells. The paper will state plainly that the models do not detect ASCH, ASCUS or SCC.
- As a post hoc, evaluation-only analysis, we sum the output probabilities into three tiers: negative (NILM, INFL, ENDO), low grade (ASCUS, LSIL) and high grade (ASCH, HSIL, SCC). No models are retrained for this.
- Decision (2026-12-06, before run 3): we will not train class-weighted, merged-class or class-excluded arms.

## 6. Cohort count (2,139 vs 2,156)

This is unresolved. The frozen index has 11,261, 1,308, 1,241 and 2,139 cells with one, two, three and four annotators. That implies 26,156 annotation rows, which is 26,158 minus the 2 collapsed duplicate rows. So the duplicate collapse explains at most 2 of the 17 missing four-annotator cells, and at least 15 come from upstream. That could be the source `cluster_idx` assignment, a different counting rule, or a different release. We will archive the script that built `riva_cell_crop_index_expanded.csv` with the code. `trace_four_annotator_count.py` counts four-annotator clusters in the raw file before and after the collapse, and we will report its output. We will not add or infer cells.

We will also report that the local images give 111 filename-derived slide groups, while the data paper reports 115 samples.

## 7. Reporting

- We describe the design as slide/sample-grouped (33 groups among the clean four-slot cells), because patient identifiers are not available.
- We report the uneven fold sizes. Test sets have 251 to 716 cells and validation sets 103 to 524 cells, and fold 2 selects checkpoints on 103 cells.
- We make no claim that the model outperforms clinicians or annotators.
- Grad-CAM goes in the supplement only, as exploratory. Cells are drawn at random, with a fixed seed, within each majority class.
- We will release the code, frozen fold assignments, this amendment and the executed notebook publicly (GitHub, archived on Zenodo with a DOI).

## 8. Hashes

Before run 3, we record the SHA-256 of this file and of `RIVA_v1.1_clean_full_run.ipynb` in `riva_protocol_manifest_v1.1.json`, together with the unchanged v1.0 hashes. We will not edit this file after run 3 starts. Any later change needs a v1.2 amendment.

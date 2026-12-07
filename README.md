# Soft vs hard training targets on RIVA cervical cytology

We compare three ways of training a cell classifier on the four-annotator subset of the RIVA Pap-smear dataset: the hard majority label, the soft vote distribution of three annotators, and label smoothing. Models are scored on held-out cells against the vote distribution of the annotators who were not left out, using multiclass Brier score. Folds are grouped by slide/sample, and each annotator is left out in turn.

## What this repository is right now

This is a snapshot of the analysis plan, committed **before** the final training run. It holds the protocol, the amendment, the hash manifests and the notebook we will run. It contains no data, results or trained models. We committed it now so there is a dated record that the plan and code were fixed before run 3 started.

The RIVA images and annotations are not ours. They are available from the original authors (Perez Bianchi et al., *Scientific Data* 2025, doi:10.1038/s41597-025-06280-2; data at doi:10.5281/zenodo.17288879) under CC BY-NC 4.0.

## Files

| File | What it is |
|---|---|
| `experiment/RIVA_FROZEN_EXPERIMENT_PROTOCOL.md` | Original protocol, v1.0, frozen on 2026-10-16 before any training. |
| `experiment/riva_protocol_manifest.json` | v1.0 hashes of the protocol, the cell index and the fold-assignment files. |
| `experiment/scripts/freeze_riva_protocol.py` | Script that checked the index and wrote the v1.0 manifest. |
| `revised/protocol/RIVA_PROTOCOL_AMENDMENT_v1.1.md` | Amendment, v1.1. It records the label-smoothing arm, the repeated seed-42 run, the clean re-run and the post hoc analyses. |
| `revised/protocol/riva_protocol_manifest_v1.1.json` | Hashes of the amendment and the notebook, plus the unchanged v1.0 hashes. |
| `revised/notebook/RIVA_v1.1_clean_full_run.ipynb` | Notebook for run 3. It trains all 180 models and runs every analysis. Not yet executed. |

## SHA-256 hashes

| File | SHA-256 |
|---|---|
| `experiment/RIVA_FROZEN_EXPERIMENT_PROTOCOL.md` | `91d0a3ab19331f5d0f470428f1fa0205e22fd57a8a388266ef37f7f2f2dfe253` |
| `experiment/riva_protocol_manifest.json` | `6781a0fde81478db502eaa7dce058836646cea88cc7a7468866f04424e797316` |
| `experiment/scripts/freeze_riva_protocol.py` | `b29f0af13cafa48d9e9ba5a9263605225046c61e6719edf58d420bb8906b0c07` |
| `revised/protocol/RIVA_PROTOCOL_AMENDMENT_v1.1.md` | `2403ea076b977d81941603326ec0a7b3debf495defe2e5a10d0a9eb2eca78e39` |
| `revised/protocol/riva_protocol_manifest_v1.1.json` | `d87003dbf59b118ce897be76786d3747e1a03342a06409bcd6369bead6226814` |
| `revised/notebook/RIVA_v1.1_clean_full_run.ipynb` | `ee3722be3fed2359d11bfe0ac92c711f789e854b97dcf904a634249926034779` |

The cell index itself (`riva_cell_crop_index_expanded.csv`) is not included, because it is derived from the RIVA data. Its frozen hash is `b3e4fa372b22559df47f64cf244961493640d66b8f182079cc6b967d04809dd3`. The notebook checks this hash before it trains anything.

### Checking the hashes

From the repository root:

```bash
sha256sum experiment/RIVA_FROZEN_EXPERIMENT_PROTOCOL.md experiment/riva_protocol_manifest.json \
  experiment/scripts/freeze_riva_protocol.py revised/protocol/RIVA_PROTOCOL_AMENDMENT_v1.1.md \
  revised/protocol/riva_protocol_manifest_v1.1.json revised/notebook/RIVA_v1.1_clean_full_run.ipynb
```

On macOS, use `shasum -a 256` instead of `sha256sum`. On Windows: `certutil -hashfile <file> SHA256`.

If a hash doesn't match on Windows, git may have converted the line endings. Clone with `git -c core.autocrlf=false clone ...` and check again.

On 2026-12-07 we fixed a bug in the notebook's code-fingerprint cell. The first Kaggle run stopped at that cell, after the hash checks and before any model was trained. The fix is recorded in `riva_protocol_manifest_v1.1.json`, together with the previous notebook hash.

The commit date of this snapshot is the timestamp for the plan. Any later change to these files needs a new amendment (v1.2). These files are not edited in place.

## Still to come

- The executed notebook from run 3, its output tables and figures, and `riva_v11_provenance.json`.
- The script that builds the cell index, and the frozen fold-assignment files.
- The diagnostic for the 2,139 vs 2,156 four-annotator cell count.
- A Zenodo archive with a DOI once the paper is submitted.

## Notes

- Patient identifiers are not available, so the validation is grouped by slide/sample, not by patient.
- This is a methods comparison on one dataset. It is not a clinical tool and has not been clinically validated.
- Parts of the protocol amendment and the notebook were drafted with AI assistance and reviewed by the authors.

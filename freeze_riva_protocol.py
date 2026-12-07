"""Validate and hash the frozen RIVA index and protocol sidecar."""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
AUDIT_DIR = ROOT / "output_dir" / "riva_label_audit"
INDEX = AUDIT_DIR / "riva_cell_crop_index_expanded.csv"
PROTOCOL = ROOT / "RIVA_FROZEN_EXPERIMENT_PROTOCOL.md"
MANIFEST = ROOT / "riva_protocol_manifest.json"
KAGGLE_DIR = ROOT / "KAGGLE_RIVA_UPLOAD"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    required = [
        INDEX,
        PROTOCOL,
        AUDIT_DIR / "riva_grouped_cv_manifest.csv",
        AUDIT_DIR / "riva_grouped_cv_slide_assignments.csv",
        AUDIT_DIR / "riva_fold_test_class_counts.csv",
        AUDIT_DIR / "riva_fold_test_vote_strata.csv",
        AUDIT_DIR / "riva_fold_test_slot_vote_strata.csv",
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing frozen protocol inputs:\n" + "\n".join(missing))

    index = pd.read_csv(INDEX, keep_default_na=False)
    cell_rows = index.drop_duplicates("cell_id")
    test_counts = index[index["split"] == "test"].groupby("cell_id").size()
    if len(cell_rows) != 15949 or len(index) != 15949 * 5:
        raise RuntimeError("Unexpected expanded-index shape")
    if len(test_counts) != len(cell_rows) or (test_counts != 1).any():
        raise RuntimeError("Each cell must appear exactly once in test across folds")
    if index.groupby("cell_id")["fold"].nunique().min() != 5:
        raise RuntimeError("Each cell must have one row for each of five folds")
    if index.groupby(["fold", "slide_group"])["split"].nunique().max() != 1:
        raise RuntimeError("A slide group has multiple roles within a fold")

    clean_four = cell_rows[
        (pd.to_numeric(cell_rows["n_slot_votes"], errors="coerce") == 4)
        & (pd.to_numeric(cell_rows["n_slot_annotators"], errors="coerce") == 4)
    ]
    slot_votes = pd.read_csv(AUDIT_DIR / "riva_annotation_votes.csv", keep_default_na=False)
    multi_slot_rows = slot_votes[
        (slot_votes["source"] == "multi_rater_cluster")
        & slot_votes["annotator"].str.match(r"annotator_[1-4]$")
    ]

    hash_targets = {
        "expanded_index": INDEX,
        "grouped_cv_manifest": AUDIT_DIR / "riva_grouped_cv_manifest.csv",
        "slide_assignments": AUDIT_DIR / "riva_grouped_cv_slide_assignments.csv",
        "protocol": PROTOCOL,
    }
    manifest = {
        "protocol_version": "1.0",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "sha256": {name: sha256(path) for name, path in hash_targets.items()},
        "verified_structure": {
            "expanded_index_rows": int(len(index)),
            "unique_cells": int(index["cell_id"].nunique()),
            "folds": sorted(map(int, index["fold"].unique())),
            "test_occurrences_per_cell": 1,
            "slide_group_roles_per_fold": 1,
            "clean_four_slot_cells_after_duplicate_collapse": int(clean_four["cell_id"].nunique()),
            "multi_expert_raw_vote_rows": int(len(multi_slot_rows)),
        },
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    if KAGGLE_DIR.is_dir():
        for path in [PROTOCOL, MANIFEST, *required[4:]]:
            shutil.copy2(path, KAGGLE_DIR / path.name)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

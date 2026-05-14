"""
Parses Label Studio annotation exports and produces all_evaluations_long_format.csv.

Each row is one annotation of one image by one annotator, with columns for
model, asset, style, run, task_code, task_family, and per-metric scores.

Usage:
  python build_evaluations_csv.py

Requires the jsons/ directory alongside this script with the Label Studio exports.
Output: all_evaluations_long_format.csv (same directory as this script).
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

import pandas as pd

BASE_DIR        = Path(__file__).resolve().parent
DATA_DIR        = BASE_DIR.parent / "data"
ANNOTATIONS_DIR = DATA_DIR / "annotations"
OUTPUT_CSV      = DATA_DIR / "all_evaluations_long_format.csv"

JSON_FILES = [
    ANNOTATIONS_DIR / "project-27-at-2026-03-16-20-13-4420904f.json",  # text_to_image
    ANNOTATIONS_DIR / "project-29-at-2026-03-16-20-12-0f69b725.json",  # image_edit
    ANNOTATIONS_DIR / "project-26-at-2026-03-16-20-14-d351b133.json",  # animation
    ANNOTATIONS_DIR / "project-1-at-2026-04-15-15-27-2b03a4d3.json",   # animation
    ANNOTATIONS_DIR / "project-9-at-2026-05-06-05-37-44927755.json",   # animation
    ANNOTATIONS_DIR / "project-11-at-2026-05-06-05-41-133952cf.json",  # image_edit
    ANNOTATIONS_DIR / "project-12-at-2026-05-06-05-44-34ab3495.json",  # text_to_image
]

# Same person can have different numeric IDs across projects; map to stable labels.
ANNOTATOR_MAP: dict[tuple[str, int], str] = {
    ("project-29", 26): "Annotator 1",
    ("project-27", 14): "Annotator 2",
    ("project-27", 24): "Annotator 3",
    ("project-26", 14): "Annotator 2",
    ("project-26", 24): "Annotator 3",
    ("project-26", 25): "Annotator 4",
    ("project-1",   2): "Annotator 1",
    ("project-12",  2): "Annotator 1",
    ("project-11",  1): "Annotator 2",
    ("project-9",   3): "Annotator 3",
    ("project-9",   4): "Annotator 4",
}

TASK_LABELS = {
    "01_generated":          "GENERATE",
    "02_edited":             "EDIT",
    "03_opening_animation":  "OPENING_ANIMATION",
    "03_variations_base":    "VARIATIONS_BASE",
    "04_variations_edited":  "VARIATIONS_EDITED",
    "03_off_state":          "OFF_STATE",
    "04_sprite_sheet":       "SPRITE_SHEET",
    "03_walk_cycle":         "WALK_CYCLE",
    "03_flight_cycle":       "FLIGHT_CYCLE",
    "04_idle":               "IDLE",
    "05_jump":               "JUMP",
    "06_attack":             "ATTACK",
    "07_hurt":               "HURT",
    "08_full_sprite_sheet":  "FULL_SPRITE_SHEET",
    "08_door_entry":         "DOOR_ENTRY",
    "09_full_sprite_sheet":  "FULL_SPRITE_SHEET",
}

TASK_CODE_TO_FAMILY = {
    "01_generated":          "text2img",
    "02_edited":             "edit",
    "03_opening_animation":  "animation",
    "03_variations_base":    "animation",
    "04_variations_edited":  "animation",
    "03_off_state":          "animation",
    "04_sprite_sheet":       "animation",
    "03_walk_cycle":         "animation",
    "03_flight_cycle":       "animation",
    "04_idle":               "animation",
    "05_jump":               "animation",
    "06_attack":             "animation",
    "07_hurt":               "animation",
    "08_full_sprite_sheet":  "animation",
    "08_door_entry":         "animation",
    "09_full_sprite_sheet":  "animation",
}

TASK_FAMILY_METRICS = {
    "animation": [
        "frame_count_accuracy",
        "frame_separability",
        "frame_distinctness",
        "identity_consistency",
        "semantic_prompt_correspondence",
    ],
    "edit": [
        "semantic_prompt_correspondence",
        "constraint_prompt_correspondence",
        "edit_preservation",
    ],
    "text2img": [
        "semantic_prompt_correspondence",
        "constraint_prompt_correspondence",
    ],
}

ALL_METRICS = sorted({m for metrics in TASK_FAMILY_METRICS.values() for m in metrics})

URL_PATTERN = re.compile(
    r"^output_(?P<model>.+?)_"
    r"(?P<asset>block_tiles|background|door|question_block|ground_enemy|flying_enemy|player)_"
    r"style(?P<style>\d+)_run(?P<run>\d+)_"
    r"(?P<task_code>\d+_[^.]+)\.png$"
)


def _normalize(text: str) -> str:
    return " ".join(str(text).replace("\xa0", " ").split()).strip().lower()


def map_score(metric_name: str, raw_choice: str) -> float:
    txt = _normalize(raw_choice)

    if metric_name in {"frame_count_accuracy", "frame_separability", "frame_distinctness", "edit_preservation"}:
        if txt == "sim":    return 1.0
        if txt in {"não", "nao"}: return 0.0

    if metric_name in {"identity_consistency", "semantic_prompt_correspondence", "constraint_prompt_correspondence"}:
        if txt.startswith("2"): return 2.0
        if txt.startswith("1"): return 1.0
        if txt.startswith("0"): return 0.0

    return math.nan


def parse_image_metadata(filename: str | None) -> dict:
    if not filename:
        return {"model": None, "asset": None, "style": None, "run": None, "task_code": None, "task_label": None}
    match = URL_PATTERN.match(filename)
    if not match:
        return {"model": None, "asset": None, "style": None, "run": None, "task_code": None, "task_label": None}
    info = match.groupdict()
    info["style"] = int(info["style"])
    info["run"]   = int(info["run"])
    info["task_label"] = TASK_LABELS.get(info["task_code"], info["task_code"])
    return info


def detect_task_family(metric_scores: dict) -> str | None:
    names = set(metric_scores)
    if {"frame_count_accuracy", "frame_separability", "frame_distinctness"}.issubset(names):
        return "animation"
    if "edit_preservation" in names:
        return "edit"
    if {"semantic_prompt_correspondence", "constraint_prompt_correspondence"}.issubset(names):
        return "text2img"
    return None


def load_tasks_from_json(json_path: Path) -> list[dict]:
    project_prefix = json_path.name.split("-at-")[0]

    with json_path.open("r", encoding="utf-8") as f:
        tasks = json.load(f)

    rows = []
    for task in tasks:
        data        = task.get("data", {})
        annotations = task.get("annotations", [])

        for annotation in annotations:
            results = annotation.get("result", [])
            if not results:
                continue

            raw_id = annotation.get("completed_by")
            annotator = ANNOTATOR_MAP.get((project_prefix, raw_id), f"{project_prefix}:ID{raw_id}")

            metric_scores = {
                item["from_name"]: map_score(item["from_name"], item["value"]["choices"][0])
                for item in results
                if item.get("from_name") and item.get("value", {}).get("choices")
            }

            image_name = next(
                (Path(str(data[k])).name for k in ("image", "edited_image", "original_image") if data.get(k)),
                None,
            )
            meta = parse_image_metadata(image_name)

            task_family = TASK_CODE_TO_FAMILY.get(meta.get("task_code")) or detect_task_family(metric_scores)

            row = {
                "annotator_name": annotator,
                "task_family":    task_family,
                **meta,
            }
            for metric in ALL_METRICS:
                row[metric] = metric_scores.get(metric, math.nan)

            rows.append(row)

    return rows


def main() -> None:
    rows = []
    for path in JSON_FILES:
        print(f"  reading {path.name} …")
        rows.extend(load_tasks_from_json(path))

    df = pd.DataFrame(rows)

    dedup_cols = [c for c in ["model", "asset", "style", "run", "task_code", "task_family", "annotator_name"] if c in df.columns]
    df = df.drop_duplicates(subset=dedup_cols).reset_index(drop=True)

    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    print(f"\n✓ {len(df):,} rows → {OUTPUT_CSV}")


if __name__ == "__main__":
    main()

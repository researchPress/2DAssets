"""
Generates LaTeX tables (mean/std per metric and paired t-tests) from
all_evaluations_long_format.csv. Output goes to tables/.
Run build_evaluations_csv.py first.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR   = Path(__file__).resolve().parent
DATA_DIR   = BASE_DIR.parent / "data"
OUTPUT_DIR = BASE_DIR.parent / "tables"
OUTPUT_DIR.mkdir(exist_ok=True)

METRIC_MAX = {
    "frame_count_accuracy":             1.0,
    "frame_separability":               1.0,
    "frame_distinctness":               1.0,
    "edit_preservation":                1.0,
    "identity_consistency":             2.0,
    "semantic_prompt_correspondence":   2.0,
    "constraint_prompt_correspondence": 2.0,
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

METRIC_DISPLAY = {
    "frame_count_accuracy":             "Frame Count",
    "frame_separability":               "Separability",
    "frame_distinctness":               "Distinctness",
    "identity_consistency":             "Identity",
    "semantic_prompt_correspondence":   "Semantic",
    "constraint_prompt_correspondence": "Constraint",
    "edit_preservation":                "Preservation",
}

MODEL_ORDER   = ["gpt", "gemini_3_1", "qwen"]
MODEL_DISPLAY = {
    "gpt":        "GPT Image 1.5",
    "gemini_3_1": "Google Nano Banana 2",
    "qwen":       "Qwen Image/Edit",
}

STYLE_DISPLAY = {1: "8-bit", 2: "16-bit", 3: "Modern"}


def _normalise(series: pd.Series, metric: str) -> pd.Series:
    return series / METRIC_MAX[metric]


def _fmt(mean: float, std: float) -> str:
    if math.isnan(mean):
        return "-"
    return f"{mean:.2f} \\pm {std:.2f}"


def _bold(s: str) -> str:
    return f"$\\mathbf{{{s}}}$"


def _plain(s: str) -> str:
    return f"${s}$"


def _sig_stars(p: float) -> str:
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return "ns"


def compute_run_stability(
    raw_df: pd.DataFrame, family: str, style: int | None = None
) -> pd.DataFrame:
    """Per-model mean of per-condition run std, optionally filtered to one style."""
    family_metrics = TASK_FAMILY_METRICS[family]
    sub = raw_df[raw_df["task_family"] == family].copy()

    if style is not None:
        sub = sub[sub["style"] == style]

    if sub.empty:
        return pd.DataFrame(columns=["model"] + family_metrics)

    stability_group_cols = ["model", "asset", "style", "task_code"]
    available = [c for c in stability_group_cols if c in sub.columns]

    run_std = (
        sub.groupby(available, dropna=False)[family_metrics]
        .std(numeric_only=True)
        .reset_index()
    )

    result = (
        run_std.groupby("model")[family_metrics]
        .mean(numeric_only=True)
        .sort_index()
    )
    return result


def build_metric_table(
    raw_df: pd.DataFrame,
    family: str,
    style: int | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (mean_df, std_df) indexed by model, columns = family metrics, normalised to [0,1]."""
    family_metrics = TASK_FAMILY_METRICS[family]
    sub = raw_df[raw_df["task_family"] == family].copy()

    if style is not None:
        sub = sub[sub["style"] == style]

    if sub.empty:
        empty = pd.DataFrame(columns=family_metrics)
        return empty, empty

    mean_df = sub.groupby("model")[family_metrics].mean(numeric_only=True)
    std_df  = compute_run_stability(raw_df, family, style)

    for m in family_metrics:
        mean_df[m] = _normalise(mean_df[m], m)
        if m in std_df.columns:
            std_df[m] = _normalise(std_df[m], m)

    return mean_df, std_df


def make_latex_table(
    mean_df: pd.DataFrame,
    std_df: pd.DataFrame,
    family: str,
    style: int | None,
) -> str:
    family_metrics = TASK_FAMILY_METRICS[family]

    style_str = f", Style {style} ({STYLE_DISPLAY[style]})" if style else ""

    family_label_map = {
        "animation": "Animation",
        "edit":      "Edit",
        "text2img":  "Text-to-Image",
    }
    label_map = {
        "animation": "tab:animation",
        "edit":      "tab:edit",
        "text2img":  "tab:t2i",
    }
    style_suffix = f"_style{style}" if style else "_overall"

    caption_family = family_label_map[family]
    label = f"{label_map[family]}{style_suffix}"

    models = [m for m in MODEL_ORDER if m in mean_df.index]

    rows: dict[str, dict[str, tuple[float, float]]] = {}
    for m in family_metrics:
        rows[m] = {}
        for model in models:
            mean_val = mean_df.loc[model, m] if m in mean_df.columns else math.nan
            std_val  = std_df.loc[model, m]  if (model in std_df.index and m in std_df.columns) else math.nan
            rows[m][model] = (mean_val, std_val)

    overall: dict[str, float] = {}
    for model in models:
        vals = [rows[m][model][0] for m in family_metrics if not math.isnan(rows[m][model][0])]
        overall[model] = sum(vals) / len(vals) if vals else math.nan

    col_spec = "l" + "c" * len(models)
    model_header = " & ".join(f"\\textbf{{{MODEL_DISPLAY[m]}}}" for m in models)

    lines: list[str] = [
        r"\begin{table}[h]",
        r"\centering",
        f"\\caption{{{caption_family} results{style_str}. Scores are reported as mean $\\pm$ standard deviation across five runs.}}",
        f"\\label{{{label}}}",
        r"\resizebox{\columnwidth}{!}{",
        f"\\begin{{tabular}}{{{col_spec}}}",
        r"\hline",
        f"\\textbf{{Metric}} & {model_header} \\\\",
        r"\hline",
    ]

    for metric in family_metrics:
        metric_vals = [rows[metric][model][0] for model in models]
        valid_vals = [(v, i) for i, v in enumerate(metric_vals) if not math.isnan(v)]
        best_val   = max(v for v, _ in valid_vals) if valid_vals else math.nan
        best_set   = {i for v, i in valid_vals if abs(v - best_val) < 1e-9}

        cells = []
        for idx, model in enumerate(models):
            mean_val, std_val = rows[metric][model]
            cell_str = _fmt(mean_val, std_val)
            if idx in best_set:
                cells.append(_bold(cell_str))
            else:
                cells.append(_plain(cell_str))

        row_label = METRIC_DISPLAY[metric]
        lines.append(f"{row_label} & " + " & ".join(cells) + r" \\")

    lines.append(r"\hline")
    valid_overall = [(v, i) for i, (model, v) in enumerate(zip(models, [overall[m] for m in models])) if not math.isnan(v)]
    best_overall  = max(v for v, _ in valid_overall) if valid_overall else math.nan
    best_ov_set   = {i for v, i in valid_overall if abs(v - best_overall) < 1e-9}

    overall_cells = []
    for idx, model in enumerate(models):
        v = overall[model]
        if math.isnan(v):
            overall_cells.append("-")
        elif idx in best_ov_set:
            overall_cells.append(f"$\\mathbf{{{v:.2f}}}$")
        else:
            overall_cells.append(f"${v:.2f}$")

    lines.append("Overall & " + " & ".join(overall_cells) + r" \\")
    lines += [
        r"\hline",
        r"\end{tabular}",
        r"}",
        r"\end{table}",
    ]
    return "\n".join(lines)


def compute_pvalue_table(raw_df: pd.DataFrame, family: str) -> str:
    """Paired t-test table. Conditions paired on asset × style × task_code."""
    family_metrics = TASK_FAMILY_METRICS[family]

    sub = raw_df[raw_df["task_family"] == family].copy()
    if sub.empty:
        return f"% No data for {family}\n"

    condition_cols = ["model", "asset", "style", "task_code"]
    available = [c for c in condition_cols if c in sub.columns]

    cond_mean = (
        sub.groupby(available, dropna=False)[family_metrics]
        .mean(numeric_only=True)
        .reset_index()
    )

    for m in family_metrics:
        cond_mean[m] = cond_mean[m] / METRIC_MAX[m]

    join_keys = [c for c in ["asset", "style", "task_code"] if c in cond_mean.columns]

    model_dfs = {}
    for model in MODEL_ORDER:
        model_data = cond_mean[cond_mean["model"] == model][join_keys + family_metrics]
        model_dfs[model] = model_data.set_index(join_keys)

    pairs = [
        ("gpt",        "gemini_3_1"),
        ("gpt",        "qwen"),
        ("gemini_3_1", "qwen"),
    ]

    family_label_map = {
        "animation": "Animation",
        "edit":      "Edit",
        "text2img":  "Text-to-Image",
    }
    label = f"tab:pvalue_{family}"

    lines: list[str] = [
        r"\begin{table}[h]",
        r"\centering",
        f"\\caption{{Paired $t$-test results for {family_label_map[family]}. Conditions paired across asset $\\times$ style $\\times$ task. Significance: $^{{*}}p<0.05$, $^{{**}}p<0.01$, $^{{***}}p<0.001$, ns $p\\geq0.05$.}}",
        f"\\label{{{label}}}",
        r"\resizebox{\columnwidth}{!}{",
        r"\begin{tabular}{llcccc}",
        r"\hline",
        r"\textbf{Pair} & \textbf{Metric} & \textbf{$t$} & \textbf{$p$} & \textbf{$n$} & \textbf{Sig.} \\",
        r"\hline",
    ]

    for model_a, model_b in pairs:
        if model_a not in model_dfs or model_b not in model_dfs:
            continue

        merged = model_dfs[model_a].join(
            model_dfs[model_b], how="inner", lsuffix="_a", rsuffix="_b"
        )
        n = len(merged)
        pair_label = f"{MODEL_DISPLAY[model_a]} vs {MODEL_DISPLAY[model_b]}"

        first_row = True
        for metric in family_metrics:
            col_a = f"{metric}_a"
            col_b = f"{metric}_b"
            if col_a not in merged.columns or col_b not in merged.columns:
                continue

            y_a = merged[col_a].dropna()
            y_b = merged[col_b].dropna()
            valid = y_a.index.intersection(y_b.index)
            ya, yb = y_a.loc[valid].to_numpy(), y_b.loc[valid].to_numpy()

            if len(ya) < 2:
                t_val, p_val = math.nan, math.nan
            else:
                t_res  = stats.ttest_rel(ya, yb)
                t_val  = float(t_res.statistic)
                p_val  = float(t_res.pvalue)

            sig  = _sig_stars(p_val) if not math.isnan(p_val) else "-"
            t_str = f"{t_val:+.3f}" if not math.isnan(t_val) else "-"
            p_str = f"{p_val:.4f}"  if not math.isnan(p_val) else "-"
            metric_label = METRIC_DISPLAY[metric]
            pair_cell = pair_label if first_row else ""
            lines.append(f"{pair_cell} & {metric_label} & ${t_str}$ & ${p_str}$ & {n} & {sig} \\\\")
            first_row = False

        lines.append(r"\hline")

    lines += [
        r"\end{tabular}",
        r"}",
        r"\end{table}",
    ]
    return "\n".join(lines)


def main() -> None:
    long_csv = DATA_DIR / "all_evaluations_long_format.csv"
    if not long_csv.exists():
        raise FileNotFoundError(
            f"{long_csv} not found.\n"
            "Run analyze_sprite_model_evaluations_separated.py first."
        )

    print(f"Loading {long_csv} …")
    raw_df = pd.read_csv(long_csv, low_memory=False)
    print(f"  {len(raw_df):,} rows loaded.")

    families = ["animation", "edit", "text2img"]
    styles   = [None, 1, 2, 3]

    for family in families:
        for style in styles:
            mean_df, std_df = build_metric_table(raw_df, family, style)
            if mean_df.empty:
                print(f"  [skip] {family} style={style} — no data")
                continue

            latex = make_latex_table(mean_df, std_df, family, style)

            suffix   = f"style{style}" if style else "overall"
            out_path = OUTPUT_DIR / f"{family}_{suffix}.tex"
            out_path.write_text(latex + "\n", encoding="utf-8")
            print(f"  ✓ {out_path.name}")

    for family in families:
        latex    = compute_pvalue_table(raw_df, family)
        out_path = OUTPUT_DIR / f"pvalue_{family}.tex"
        out_path.write_text(latex + "\n", encoding="utf-8")
        print(f"  ✓ {out_path.name}")

    print(f"\nAll tables saved to {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()

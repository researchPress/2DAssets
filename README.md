# Paper Tiles – Conference Repo

Evaluation pipeline for the paper. Three models (GPT Image 1, Gemini, Qwen) generate game-asset sprite sheets across three art styles (8-bit, 16-bit, modern). Human annotators score the outputs in Label Studio; the scripts here turn those annotations into paper-ready LaTeX tables.


## Scripts

### `scripts/gen_img_gpt.py` / `gen_img_gemini.py` / `gen_img_qwen.py`
Generate assets for a given asset type and style. Each runs the same pipeline: text-to-image → edit → animations/sprite sheets, saving to `outputs/<model>/`.

```
python scripts/gen_img_gpt.py --asset ground_enemy --style 2 --runs 5
```

`style`: `1` = 8-bit, `2` = 16-bit, `3` = modern. Qwen runs locally; GPT and Gemini require `OPENAI_API_KEY` / `GOOGLE_API_KEY` in `.env`.

---

### `scripts/build_evaluations_csv.py`
Parses Label Studio JSON exports from `data/annotations/` and produces `data/all_evaluations_long_format.csv`. Each row is one annotation: model, asset, style, run, task, and per-metric scores.

```
python scripts/build_evaluations_csv.py
```

---

### `scripts/results.py`
Reads `data/all_evaluations_long_format.csv` and writes LaTeX tables to `tables/`:
- `{family}_overall.tex` and `{family}_style{1,2,3}.tex` — mean ± std per metric (best model bolded)
- `pvalue_{family}.tex` — paired t-test results across model pairs

```
python scripts/results.py
```

# Expression Analysis Toolkit (SECB3203 Assignment 2)

> Replace the text in this template. The README must let a stranger install, run and test the
> project with the exact commands below. All data are synthetic teaching data, not experimental data.

## Group

- Group ID: G04
- Members: Tey Xin Yi (A24CS0201), <full name (matric)>, <full name (matric)>

## What this project does

<Three or four sentences: what the toolkit cleans, what ExpressionDataset guarantees, what the pipeline writes.>

## Set up

```powershell
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> Note: On Windows PowerShell, if script execution is disabled, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once before activating `.venv`, or run `.\.venv\Scripts\python.exe` directly.

## Run

Run the full pipeline from the repository root with:

```
python src/a2_expression.py data results
```

This prints the cleaning log, gene filter summary, and dataset summary, and writes six CSV files to `results/`:

- `results/cleaned_expression.csv`: Cleaned and validated expression table produced from `data/expression_raw.csv`.
- `results/group_summary.csv`: Per-gene mean, sample standard deviation (`ddof=1`), and sample count grouped by `condition` (`control` vs `treated`).
- `results/group_summary_batch.csv`: Per-gene mean, sample standard deviation (`ddof=1`), and sample count grouped by `batch` after merging `data/sample_metadata.csv`.
- `results/ranking_expression.csv`: Top-ranked genes from the cleaned expression table ordered by `|Welch t|` (with group means, `log2_fold_change`, and `t_stat`).
- `results/ranking_counts.csv`: Top-ranked genes from `data/counts_matrix.csv` after CPM filtering, CPM normalisation, and `log2` transformation using the parameters in `data/params.json`.
- `results/counts_zscore.csv`: Z-score standardised expression table from the filtered, CPM-normalised, `log2`-transformed counts pipeline.

## Test and lint

```
python -m pytest
ruff check src
```

## Our parameters

Our pseudocount, min_cpm, min_samples and top_n are in data/params.json (<write the values here>).
They are read by main() and passed to the methods; they are not typed into the methods.

## Design

<Two or three sentences: why ExpressionDataset never changes its data, which methods return a new object, and
which parts use NumPy and which use pandas.>

## Results and interpretation

<Link to docs/interpretation.md and give the top gene of your counts ranking in one sentence.>

## Limitations

<At least two honest limitations, for example: four samples per group, synthetic data, no p-values.>

## Who did what

| Member | Main contributions | Commits |
|---|---|---|
| <name> | <files or methods> | <number> |

## AI use

<One sentence: see AI_USE_LOG.md. Say what AI was used for and how you checked it.>

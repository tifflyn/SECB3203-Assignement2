# Expression Analysis Toolkit (SECB3203 Assignment 2)

> Replace the text in this template. The README must let a stranger install, run and test the
> project with the exact commands below. All data are synthetic teaching data, not experimental data.

## Group

- Group ID: G04
- Member 1: Tey Xin Yi, A24CS0201, Coordinator (repository setup, task tracking, and Cleaning & Dataset Core Lead)
- Member 2: Najihah Binti Azhan Khan, A24CS0144, Reviewer (code review, shared AI_USE_LOG.md, and Metadata & Summaries Lead)
- Member 3: Dasneem Banu Binti Haja, A24CS0066, Tester (pytest/ruff verification and NumPy Normalisation Lead)
- Member 4: ZARIFF BIN MOHAMMAD AZAM, A24CS0217, Analyst (pipeline/results verification, README, and Ranking & Export Lead)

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

From our design, the results are logged in docs/interpretation.md. 
<Link to docs/interpretation.md and give the top gene of your counts ranking in one sentence.>

## Limitations

<At least two honest limitations, for example: four samples per group, synthetic data, no p-values.>

## Who did what

| Member | Main contributions | Commits |
|---|---|---|
| TEY XIN YI | gene_colums(df), clean_expression(raw), ExpressionDataset constructor | X |
| NAJIHAH KHAN | with_metadata(metadata), group_summary(by, metadata), to_csv(path) | X |
| DASNEEM BANU | counts_to_dataset(counts), cpm(), log2(pseudocount), zscore(), filter_genes(min_cpm, min_samples) | X |
| ZARIFF AZAM | rank_genes(top_n), export_ranking(ranking, path, decimals) | X |

## AI use

Our use of AI is documented in AI_USE_LOG.md. AI is mainly used to explain unfamiliar concepts, facilitate feature design and critique code. \
AI_USE_LOG.md is verified and maintained by our Reviewer

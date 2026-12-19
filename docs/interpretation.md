# Interpretation - Expression Analysis Toolkit

Run the pipeline on YOUR data first (python src/a2_expression.py data results) and answer from YOUR numbers.
Write in your own words. Short, precise answers (3 to 6 sentences each) are better than long ones.
This file is marked by the lecturer. Group ID: G04

## 1. What the cleaning did

Copy your cleaning log here (rows_in, rows_out, duplicates_removed, invalid_removed, missing_filled).
Which ONE cleaning decision could change the results most (for example how duplicates are resolved or how gaps are filled), and why?

## 2. The cleaned expression table

From results/group_summary.csv: which gene differs most between treated and control (difference of the two group means)?
Give the two means and the difference. Then look at results/group_summary_batch.csv: do the batches look balanced? What would you check next?

ANSWER:
From group_summary.csv, gene_D differs the most between trated and control: the treated mean is 4.6048 (n=21) and the control mean is 6.2056 (n=18), giving a difference of -1.6008 (treated minus control or 1.6008 in absulote terms). By comparison, the other genes show much smaller shifts: gene_A is +0.1429, gene_B is -0.0023 and gene_C is -0.0952. In group_summary_batch.csv, the batches are not evenly balanced in sample size: B1 has 14 samples, B2 has 9 and B3 has 16. Means also vary across batches for some genes (for example, gene_A averages 9.3333 in B2 versus 8.5357 in B1 and 8.5125 in B3 while gene_B rises from 5.775 in B1 to 6.4875 in B3). Next, I would cross tabulate batch against condition to check for confounding and inspect per-gene distributions for outliners. Compared with the 4 per group counts table, having 18 to 21 samples per group makes these group means much less sensitivve to a single noisy replicate thoough batch imbalance still needs to be checked before drawing strong conclusions.

## 3. The counts pipeline

Give the number of genes before and after your CPM filter (min_cpm and min_samples from your params). Why do we filter low-count genes before ranking?
List your top three genes from results/ranking_counts.csv with log2_fold_change and t_stat. Is the gene with the largest |t| also the gene with the largest fold change? Why can the two differ?

ANSWER:

Before filtering, `counts_matrix.csv` contained **20 genes**, and after applying `filter_genes(min_cpm=10000, min_samples=8)`, **19 genes** remained (**1 gene removed**). We filter low-count genes using CPM before ranking because near-zero counts are dominated by technical noise rather than real biology, and normalising by library size ensures samples with different sequencing depths are compared fairly; removing them also prevents inflated, unreliable fold changes from near-zero denominators.

From `results/ranking_counts.csv`, the top three genes are:
1. `gene_20` (`log2_fold_change`: `1.6799`, `t_stat`: `38.4662`)
2. `gene_16` (`log2_fold_change`: `-0.1984`, `t_stat`: `-5.8604`)
3. `gene_04` (`log2_fold_change`: `-0.1338`, `t_stat`: `-5.2068`)

Among these top three genes, **`gene_20`** has both the largest `|t|` (`38.4662`) and the largest fold change (`1.6799`), so in this case the two **do** match. However, they can differ in general because fold change only measures the difference between group means, whereas Welch's *t*-statistic divides that difference by the standard error—meaning a gene with a huge fold change but high sample-to-sample variance can get a smaller `|t|` than a gene with a smaller, more consistent shift.

Because the counts dataset only has **4 samples per group** (8 samples total), statistical power is low and each sample carries 25% of its group's weight, so a single outlier can skew both the mean and variance; without p-values or multiple-testing correction, high-ranking genes should be treated as exploratory rather than definitive.

## 4. A large fold change with few samples

Your counts data have only 4 samples per group. Your top gene has a large log2 fold change.
What does that tell you, and what does it NOT tell you? Mention (a) how stable a mean of 4 values is, (b) what the t-statistic adds,
(c) why a p-value and a correction for many genes are not in this toolkit and why that matters, and (d) what you would do next.

## 5. Two tables, two answers

The cleaned expression table has many more samples per group than the counts table. How should that change how much you trust each ranking?

## 6. Limits of this work

Name at least two limits (data, method, code) and one thing a reviewer should NOT conclude from your results.

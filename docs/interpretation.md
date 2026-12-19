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

Our top counts gene, gene_20, has a log2 fold change of 1.68, about a 3.2-fold increase, and a Welch t of 38.47. In this dataset the difference between the group means is large compared with the spread inside the groups, with a standard error about 0.44. It does not show that the treatment really changes the gene, because a mean of only 4 values is unstable. Eeach sample carries 25% of the group's weight, and one unusual sample can move both the mean and the variance. The t-statistic adds what the fold change ignores, namely the variability, but it is only a score. Therefore, turning it into evidence needs a p-value from the t-distribution with very few degrees of freedom, which this toolkit does not compute because we may not use SciPy. We also ranked 19 genes, and with that many, some will look impressive by chance, so a correction for many genes matters and is missing too. Next I would check the raw counts of gene_20 for an outlier, compute Welch p-values with a correction, and repeat the experiment with more samples per group.

## 5. Two tables, two answers

The cleaned expression table has 18 control and 21 treated samples, while the counts table has 4 per group, so the expression means are much more stable. The standard error shrinks with the square root of the sample size. The Welch degrees of freedom can reach about 37 instead of at most 6. This means a t-statistic from the expression table, such as gene_D at -4.44, can be stronger evidence than a larger t from the counts table, such as gene_16 at -5.86, and the expression ranking is more trusted. More samples do not fix every problem, as the batches are unbalanced (14, 9 and 16 samples), I have not checked whether batch is mixed up with condition, and 3 missing values were filled with medians during cleaning. The two tables also contain different genes (gene_A to gene_D versus gene_01 to gene_20), so one ranking cannot confirm the other.

## 6. Limits of this work

Data: \
all data are synthetic, the counts table has only 4 samples per group, and the expression table covers only 4 genes. \
Method: \
the ranking has no p-values and no correction for testing many genes, and our CPM filter (min_cpm = 10000 in at least 8 samples) requires a gene to pass in all 8 samples, which is strict. \
Code: \
the toolkit only handles the control versus treated design, and cleaning fills missing values with the gene median, which slightly reduces variation. 

A reviewer should NOT conclude that gene_20 is truly up-regulated by the treatment or that any gene has a biological role, because a ranking of synthetic data is a teaching exercise and not a test.

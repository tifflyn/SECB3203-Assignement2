"""Assignment 2 - expression analysis toolkit (synthetic teaching data only).

Clean a dirty expression table, wrap it in a validated ExpressionDataset, merge metadata,
summarise groups, normalise counts with NumPy and rank genes by log2 fold change and a
Welch t-statistic (NumPy only). Nothing here is a real experiment.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

GENE_PREFIX = "gene_"
CONDITIONS = ("control", "treated")
SCALES = ("raw", "cpm", "log2", "zscore")
SIGNED_SCALES = ("log2", "zscore")
CPM_FACTOR = 1_000_000
CLI_ARGUMENTS = 2


def gene_columns(df: pd.DataFrame) -> list[str]:
    """Names of the gene columns (they start with GENE_PREFIX), in table order."""
    return [col for col in df.columns if isinstance(col, str) and col.startswith(GENE_PREFIX)]


def clean_expression(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Return (cleaned copy, log). The input is never modified.

    Rules, in this order:
      1. sample ids: strip and upper-case; condition labels: strip and lower-case.
      2. gene columns are converted to numbers (text such as 'NA' becomes missing).
      3. a repeated sample id keeps the row with the fewest missing gene values
         (the first such row on a tie).
      4. rows with a negative gene value or a condition other than control or treated are dropped.
      5. remaining missing gene values are filled with that gene's median.
    Rows stay in file order. The log has the keys rows_in, rows_out, duplicates_removed,
    invalid_removed and missing_filled (all ints).
    """
    if not isinstance(raw, pd.DataFrame):
        raise TypeError("raw must be a pandas DataFrame")
    if "sample" not in raw.columns or "condition" not in raw.columns:
        raise ValueError("raw table must contain 'sample' and 'condition' columns")

    df = raw.copy(deep=True).reset_index(drop=True)
    rows_in = int(len(df))
    genes = gene_columns(df)

    # Rule 1: normalise sample IDs and condition labels without turning missing values into 'nan'.
    df["sample"] = df["sample"].astype("string").str.strip().str.upper()
    df["condition"] = df["condition"].astype("string").str.strip().str.lower()

    # Rule 2: coerce gene columns to numeric (non-numeric strings like 'NA' become NaN).
    if genes:
        df[genes] = df[genes].apply(pd.to_numeric, errors="coerce")

    # Rule 3: resolve duplicate samples by fewest missing gene values (stable sort breaks ties),
    # then restore original file order via sort_index().
    before_dedup = len(df)
    missing_per_row = df[genes].isna().sum(axis=1) if genes else pd.Series(0, index=df.index)
    order = missing_per_row.sort_values(kind="mergesort").index
    df = df.loc[order].drop_duplicates(subset=["sample"], keep="first").sort_index()
    duplicates_removed = before_dedup - len(df)

    # Rule 4: drop rows with invalid conditions or any negative gene value.
    before_valid = len(df)
    valid_condition = df["condition"].isin(CONDITIONS).fillna(False).astype(bool)
    has_negative = (
        (df[genes] < 0).fillna(False).any(axis=1) if genes else pd.Series(False, index=df.index)
    )
    df = df.loc[valid_condition & ~has_negative].reset_index(drop=True)
    invalid_removed = before_valid - len(df)

    # Rule 5: fill remaining missing gene values with each gene's post-Rule-4 median.
    missing_before = int(df[genes].isna().sum().sum()) if genes else 0
    if genes and missing_before > 0:
        medians = df[genes].median()
        df[genes] = df[genes].fillna(medians)
    missing_after = int(df[genes].isna().sum().sum()) if genes else 0
    missing_filled = missing_before - missing_after

    log = {
        "rows_in": rows_in,
        "rows_out": int(len(df)),
        "duplicates_removed": int(duplicates_removed),
        "invalid_removed": int(invalid_removed),
        "missing_filled": int(missing_filled),
    }
    return df, log


class ExpressionDataset:
    """A validated samples x genes expression table. Instances are never changed after creation.

    The table has the columns sample, condition and at least one gene column. The constructor
    raises ValueError unless: both required columns exist, there is at least one sample and one
    gene column, sample ids are unique and not missing, every condition is control or treated,
    every gene column is numeric with no missing values, scale is one of SCALES, and gene values
    are not negative unless the scale is log2 or zscore. It raises TypeError if table is not a
    DataFrame. The table passed in is copied, never modified.
    """

    @staticmethod
    def _validate_table(table: pd.DataFrame, scale: str) -> list[str]:
        """Validate constructor inputs and return the table's gene column names."""
        if not isinstance(table, pd.DataFrame):
            raise TypeError("table must be a pandas DataFrame")
        if scale not in SCALES:
            raise ValueError(f"scale must be one of {SCALES}, got {scale!r}")
        if "sample" not in table.columns or "condition" not in table.columns:
            raise ValueError("table must contain 'sample' and 'condition' columns")

        genes = gene_columns(table)
        if not genes:
            raise ValueError(f"table must contain at least one {GENE_PREFIX!r} column")
        if len(table) == 0:
            raise ValueError("table must contain at least one sample")

        if table["sample"].isna().any() or table["sample"].astype(str).str.strip().eq("").any():
            raise ValueError("sample ids must not be missing or blank")
        if not table["sample"].is_unique:
            raise ValueError("sample ids must be unique")

        if table["condition"].isna().any() or not table["condition"].isin(CONDITIONS).all():
            raise ValueError(f"every condition must be one of {CONDITIONS}")

        for col in genes:
            series = table[col]
            if not pd.api.types.is_numeric_dtype(series) or pd.api.types.is_bool_dtype(series):
                raise ValueError(f"gene column {col!r} must be numeric")
            if series.isna().any():
                raise ValueError(f"gene column {col!r} must not contain missing values")

        if scale not in SIGNED_SCALES and (table[genes] < 0).any().any():
            raise ValueError(f"gene values cannot be negative when scale is {scale!r}")

        return genes

    def __init__(
        self, table: pd.DataFrame, *, scale: str = "raw", cleaning_log: dict | None = None
    ):
        genes = self._validate_table(table, scale)
        self._table = table.copy(deep=True).reset_index(drop=True)
        self._genes = genes
        self._scale = scale
        self._log = {} if cleaning_log is None else dict(cleaning_log)

    @classmethod
    def from_raw(cls, raw: pd.DataFrame) -> "ExpressionDataset":
        """Clean a raw table with clean_expression and keep the cleaning log."""
        cleaned, log = clean_expression(raw)
        return cls(cleaned, scale="raw", cleaning_log=log)

    @property
    def table(self) -> pd.DataFrame:
        """A copy of the table, so callers cannot change the dataset by accident."""
        return self._table.copy(deep=True)

    @property
    def samples(self) -> list[str]:
        """Sample identifiers in table order (a new list)."""
        return [str(sample) for sample in self._table["sample"]]

    @property
    def genes(self) -> list[str]:
        """Gene column names in table order (a new list)."""
        return list(self._genes)

    @property
    def scale(self) -> str:
        """Current numeric scale of the expression values."""
        return self._scale

    @property
    def cleaning_log(self) -> dict:
        """A copy of the cleaning log dictionary."""
        return dict(self._log)

    def __len__(self) -> int:
        """Return the number of samples in the dataset."""
        return len(self._table)

    def __repr__(self) -> str:
        """Return a concise summary showing sample count, gene count, and scale."""
        return (
            f"ExpressionDataset(samples={len(self)}, genes={len(self._genes)}, "
            f"scale={self._scale!r})"
        )

    def matrix(self) -> np.ndarray:
        """Float array with one row per gene and one column per sample (a copy)."""
        return self._table[self._genes].to_numpy(dtype=float, copy=True).T.copy()

    def _rebuild(self, values: np.ndarray, scale: str) -> "ExpressionDataset":
        table = self.table
        table[self.genes] = values.T
        return ExpressionDataset(table, scale=scale, cleaning_log=self._log)

    def cpm(self) -> "ExpressionDataset":
        """Counts per million, per sample. Needs scale 'raw'; ValueError if a sample total is 0."""
        if self._scale != "raw":
            raise ValueError(f"cpm() requires scale 'raw', got {self._scale!r}")
        mat = self.matrix()     #return shape (genes, samples)
        lib_sizes = mat.sum(axis=0, keepdims=True)  #shape (1, samples)
        if np.any(lib_sizes == 0):
            raise ValueError("cannot compute CPM when a sample has a total count of 0")
        values = (mat / lib_sizes) * CPM_FACTOR
        return self._rebuild(values, scale="cpm")

    def log2(self, pseudocount: float = 1.0) -> "ExpressionDataset":
        """log2(value + pseudocount). Needs scale 'raw' or 'cpm'; pseudocount must be > 0."""
        # log2 is only allowed on raw or cpm data (not already log2 or zscore)
        if self._scale not in ("raw", "cpm"):
            raise ValueError(f"log2() requires scale 'raw' or 'cpm', got {self._scale!r}")

        # Pseudocount must be strictly positive to avoid log2(0) or negative inputs
        if pseudocount <= 0:
            raise ValueError(f"pseudocount must be > 0, got {pseudocount!r}")

        # Vectorised log2 transformation across all values at once
        values = np.log2(self.matrix() + pseudocount)

        # Return a NEW ExpressionDataset with scale='log2'
        return self._rebuild(values, scale="log2")

    def zscore(self) -> "ExpressionDataset":
        """Standardise each gene across samples (population std, ddof=0).

        A gene with zero variance becomes all 0.0. ValueError if already scale 'zscore'.
        """
       #Cannot z-score data that is already z-scored
        if self._scale == "zscore":
            raise ValueError("zscore() cannot be applied when scale is already 'zscore'")

        #Get matrix with shape (genes, samples)
        mat = self.matrix()

        #compute mean and population std (ddof=0) across samples (axis=1) for each gene
        #keepdims=True keeps shape (genes, 1) for row-wise broadcasting
        means = mat.mean(axis=1, keepdims=True)
        stds = mat.std(axis=1, ddof=0, keepdims=True)

        #pre-fill output with 0.0 so zero-variance genes automatically become all 0.0
        values = np.zeros_like(mat, dtype=float)

        #only divide where std is not 0 to avoid division-by-zero warnings
        np.divide(mat - means, stds, out=values, where=stds != 0)

        #Return a NEW ExpressionDataset with scale='zscore'
        return self._rebuild(values, scale="zscore")

    def filter_genes(self, min_cpm: float, min_samples: int) -> "ExpressionDataset":
        """Keep genes with CPM >= min_cpm in at least min_samples samples (raw counts needed).

        The kept genes keep their original column order and their original (raw) values.

        Raises:
            ValueError: if min_samples is below 1 or above the number of samples, or no gene passes.
        """
        # Filtering requires raw counts so CPM can be calculated internally
        if self._scale != "raw":
            raise ValueError(f"filter_genes() requires scale 'raw', got {self._scale!r}")

        # min_samples must be at least 1 and no more than the total number of samples
        if min_samples < 1 or min_samples > len(self):
            raise ValueError(
                f"min_samples must be between 1 and {len(self)}, got {min_samples!r}"
            )

        # Compute CPM matrix only to decide which genes pass (does not change raw values)
        cpm_mat = self.cpm().matrix()

        # Count how many samples each gene has CPM >= min_cpm (sum across axis=1)
        passing_samples = (cpm_mat >= min_cpm).sum(axis=1)

        # Boolean mask: True for genes that pass in enough samples
        keep_mask = passing_samples >= min_samples

        # Filter gene names while keeping their original order
        kept_genes = [gene for gene, keep in zip(self._genes, keep_mask, strict=True) if keep]

        # Raise an error if every gene was filtered out
        if not kept_genes:
            raise ValueError("no genes passed the CPM filter")

        # Keep sample, condition, and only the kept gene columns with their original raw values
        cols = ["sample", "condition", *kept_genes]
        return ExpressionDataset(self.table[cols], scale="raw", cleaning_log=self._log)

    def with_metadata(self, metadata: pd.DataFrame) -> pd.DataFrame:
        """Merge sample metadata onto the table (one row per sample on both sides).

        Extra metadata rows are ignored.

        Raises:
            ValueError: if metadata has no 'sample' column, repeats a sample id, or lacks a
                sample of the dataset.
        """
        if not isinstance(metadata, pd.DataFrame):
            raise TypeError("metadata must be a pandas DataFrame")
        if "sample" not in metadata.columns:
            raise ValueError("metadata must contain a 'sample' column")
        if metadata["sample"].isna().any():
            raise ValueError("metadata 'sample' must not contain missing values")
        if metadata["sample"].duplicated().any():
            raise ValueError("metadata must not contain duplicate sample ids")

        dataset_samples= self._table["sample"]
        meta_samples= set(metadata["sample"])
        if not set(dataset_samples).issubset(meta_samples):
            raise ValueError("metadata is missing one or more sample ids from the dataset")

        filtered_meta= metadata[metadata["sample"].isin(dataset_samples)].copy(deep=True)
        return pd.merge(
            self.table, filtered_meta, on="sample", how="left", validate="one_to_one"
        )

    def group_summary(
        self, by: str = "condition", metadata: pd.DataFrame | None = None
    ) -> pd.DataFrame:
        """Mean, sample standard deviation (ddof=1) and count of every gene per group.

        One row per group (sorted), first column `by`, then <gene>_mean, <gene>_std, <gene>_count.
        If `by` is not a column of the table, metadata is merged first.

        Raises:
            ValueError: if `by` cannot be found.
        """
        if by in self._table.columns:
            merged= self.table
        elif metadata is not None:
            merged= self.with_metadata(metadata)
            if by not in merged.columns:
                raise ValueError(f"column {by!r} not found in expression table or metadata")
        else:
                raise ValueError(f"column {by!r} not found in expression table and no metadata provided")

        groups= sorted(merged[by].unique())
        rows: list[dict]= []

        for grp in groups:
            subset= merged[merged[by] == grp]
            row: dict= {by: grp}
            for gene in self._genes:
                vals= subset[gene].to_numpy(dtype=float)
                row[f"{gene}_mean"]= float(np.mean(vals))
                row[f"{gene}_std"]= float(np.std(vals, ddof=1)) if len(vals) > 1 else np.nan
                row[f"{gene}_count"] = int(len(vals))
            rows.append(row)

        columns= [by]
        for gene in self._genes:
            columns.extend([f"{gene}_mean", f"{gene}_std", f"{gene}_count"])
        return pd.DataFrame(rows, columns= columns)

    def rank_genes(self, top_n: int | None = None) -> pd.DataFrame:
        """Rank genes by |Welch t| (treated versus control), largest first, ties by gene name.

        Columns: rank (from 1), gene, mean_treated, mean_control, log2_fold_change, t_stat.
        t = (mean_t - mean_c) / sqrt(var_t / n_t + var_c / n_c) with var using ddof=1; t is 0.0
        when the denominator is 0. log2_fold_change is mean_t - mean_c when scale is 'log2',
        otherwise log2(mean_t / mean_c).

        Raises:
            ValueError: if scale is 'zscore', a group has fewer than 2 samples, top_n < 1,
                or a group mean is not positive when a ratio is needed.
        """
        if self._scale == "zscore":
            raise ValueError("rank_genes() cannot be used when scale is 'zscore'")
        if top_n is not None and top_n < 1:
            raise ValueError(f"top_n must be at least 1, got {top_n!r}")

        # Split the samples (columns of the genes x samples matrix) into the two groups.
        conditions = self._table["condition"].to_numpy()
        treated_mask = conditions == "treated"
        control_mask = conditions == "control"
        n_t = int(treated_mask.sum())
        n_c = int(control_mask.sum())
        if n_t < 2 or n_c < 2:
            raise ValueError(
                f"each group needs at least 2 samples (treated={n_t}, control={n_c})"
            )

        mat = self.matrix()  # shape (genes, samples)
        treated = mat[:, treated_mask]
        control = mat[:, control_mask]

        # Group means and sample variances (ddof=1), one value per gene.
        mean_t = treated.mean(axis=1)
        mean_c = control.mean(axis=1)
        var_t = treated.var(axis=1, ddof=1)
        var_c = control.var(axis=1, ddof=1)

        # Welch t-statistic; where the standard error is 0 the statistic is defined as 0.0.
        diff = mean_t - mean_c
        std_err = np.sqrt(var_t / n_t + var_c / n_c)
        t_stat = np.zeros_like(diff, dtype=float)
        np.divide(diff, std_err, out=t_stat, where=std_err != 0)

        # Fold change: already on a log scale -> subtract; otherwise take log2 of the ratio.
        if self._scale == "log2":
            log2_fc = diff
        else:
            if np.any(mean_t <= 0) or np.any(mean_c <= 0):
                raise ValueError("group means must be positive to compute a fold change ratio")
            log2_fc = np.log2(mean_t / mean_c)

        # Largest |t| first; exact ties are broken by gene name (A-Z).
        result = pd.DataFrame(
            {
                "gene": self._genes,
                "mean_treated": mean_t,
                "mean_control": mean_c,
                "log2_fold_change": log2_fc,
                "t_stat": t_stat,
            }
        )
        result["_abs_t"] = result["t_stat"].abs()
        result = result.sort_values(
            by=["_abs_t", "gene"], ascending=[False, True], kind="mergesort"
        ).drop(columns="_abs_t")
        if top_n is not None:
            result = result.head(top_n)

        result = result.reset_index(drop=True)
        result.insert(0, "rank", np.arange(1, len(result) + 1))
        return result

    def to_csv(self, path) -> Path:
        """Write the table to a CSV file (no index column); parent folders are created."""
        out_path= Path(path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self._table.to_csv(out_path, index=False)
        return out_path


def counts_to_dataset(counts: pd.DataFrame) -> ExpressionDataset:
    """Turn a genes x samples count table (first column 'gene') into a raw ExpressionDataset.

    The first half of the sample columns are 'control', the second half 'treated'.

    Raises:
        ValueError: if the 'gene' column is missing or a gene name does not start with GENE_PREFIX.
    """
    #Check that the input is a pandas DataFrame
    if not isinstance(counts, pd.DataFrame):
        raise TypeError("counts must be a pandas DataFrame")

    #check that the 'gene' column exists
    if "gene" not in counts.columns:
        raise ValueError("counts table must contain a 'gene' column")

    #convert gene names to strings and verify each starts with 'gene_'
    gene_names = counts["gene"].astype(str).tolist()
    if any(not name.startswith(GENE_PREFIX) for name in gene_names):
        raise ValueError(f"every gene name must start with {GENE_PREFIX!r}")

    #All columns except 'gene' are sample columns
    sample_cols = [col for col in counts.columns if col != "gene"]

    #assign first half of samples as 'control', second half as 'treated'
    half = len(sample_cols) // 2
    conditions = ["control"] * half + ["treated"] * (len(sample_cols) - half)

    #transpose from (genes x samples) to (samples x genes) without mutating input
    transposed = counts.set_index("gene")[sample_cols].T.copy()
    transposed.columns = gene_names

    #insert 'condition' and 'sample' columns at the front
    transposed.insert(0, "condition", conditions)
    transposed.insert(0, "sample", sample_cols)

    #reset index to 0, 1, 2, ... and wrap in a validated raw ExpressionDataset
    transposed = transposed.reset_index(drop=True)
    return ExpressionDataset(transposed, scale="raw")


def export_ranking(ranking: pd.DataFrame, path, decimals: int = 4) -> Path:
    """Write a ranking table to CSV: numbers rounded to `decimals`, no index, parents created."""
    if not isinstance(ranking, pd.DataFrame):
        raise TypeError("ranking must be a pandas DataFrame")
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # round() only touches numeric columns, so 'gene' stays as text; the input is not modified.
    ranking.round(decimals).to_csv(out_path, index=False)
    return out_path


def load_params(path) -> dict:
    """Read the group parameters (data/params.json) into a dict."""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def main(argv: list[str] | None = None) -> int:
    """Command line: python src/a2_expression.py DATA_DIR OUT_DIR."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != CLI_ARGUMENTS:
        print("usage: python src/a2_expression.py data results")
        return 2
    data, out = Path(args[0]), Path(args[1])
    params = load_params(data / "params.json")

    dataset = ExpressionDataset.from_raw(pd.read_csv(data / "expression_raw.csv"))
    dataset.to_csv(out / "cleaned_expression.csv")
    metadata = pd.read_csv(data / "sample_metadata.csv")
    summary = dataset.group_summary("condition")
    summary.round(4).to_csv(out / "group_summary.csv", index=False)
    by_batch = dataset.group_summary("batch", metadata)
    by_batch.round(4).to_csv(out / "group_summary_batch.csv", index=False)
    export_ranking(dataset.rank_genes(params["top_n"]), out / "ranking_expression.csv")

    counts = counts_to_dataset(pd.read_csv(data / "counts_matrix.csv"))
    kept = counts.filter_genes(params["min_cpm"], params["min_samples"])
    logged = kept.cpm().log2(params["pseudocount"])
    export_ranking(logged.rank_genes(params["top_n"]), out / "ranking_counts.csv")
    logged.zscore().to_csv(out / "counts_zscore.csv")

    print("cleaning log:", dataset.cleaning_log)
    print(f"genes kept after the CPM filter: {len(kept.genes)} of {len(counts.genes)}")
    print(dataset)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

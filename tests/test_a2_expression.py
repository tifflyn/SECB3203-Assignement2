"""Unit tests for the Expression Analysis Toolkit (a2_expression.py).

Member 1 tests: gene_columns, clean_expression, and ExpressionDataset core
(validation, from_raw, read-only properties, __len__, __repr__, matrix, immutability).
"""
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from a2_expression import (
    ExpressionDataset,
    clean_expression,
    counts_to_dataset,
    export_ranking,
    gene_columns,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def valid_table() -> pd.DataFrame:
    """Return a small, clean DataFrame suitable for ExpressionDataset tests."""
    return pd.DataFrame(
        {
            "sample": ["S1", "S2", "S3", "S4"],
            "condition": ["control", "control", "treated", "treated"],
            "gene_A": [1.0, 2.0, 3.0, 4.0],
            "gene_B": [4.0, 3.0, 2.0, 9.0],
        }
    )


# ---------------------------------------------------------------------------
# Member 1: Cleaning & Dataset Core
# ---------------------------------------------------------------------------


def test_gene_columns_returns_prefixed_columns_in_order():
    df = pd.DataFrame(
        {
            "sample": ["S1"],
            "gene_Z": [1.0],
            "batch": ["B1"],
            "gene_A": [2.0],
            "condition": ["control"],
            "not_gene_X": [3.0],
        }
    )
    assert gene_columns(df) == ["gene_Z", "gene_A"]


def test_clean_expression_applies_all_five_rules_in_order():
    raw = pd.DataFrame(
        {
            "sample": [" s1 ", "S2", "S1", "s3", "S4", "S5", "S6"],
            "condition": ["Treated ", "control", "TREATED", "control", "unknown", "treated", "control"],
            "gene_A": ["10.0", "NA", "10.0", "-5.0", "2.0", "20.0", "30.0"],
            "gene_B": ["", "4.0", "6.0", "1.0", "2.0", "8.0", "NA"],
        }
    )
    raw_snapshot = raw.copy(deep=True)

    cleaned, log = clean_expression(raw)

    # Original input must never be modified.
    pd.testing.assert_frame_equal(raw, raw_snapshot)

    # S1 duplicate: row index 2 has 0 missing vs row index 0 with 1 missing -> row 2 kept in its position.
    # S3 dropped (negative gene_A), S4 dropped (invalid condition 'unknown').
    assert list(cleaned["sample"]) == ["S2", "S1", "S5", "S6"]
    assert list(cleaned["condition"]) == ["control", "treated", "treated", "control"]
    assert list(cleaned.index) == [0, 1, 2, 3]

    # Medians computed AFTER Rule 4 (remaining non-null gene_A: [10, 20, 30] -> 20.0;
    # remaining non-null gene_B: [4, 6, 8] -> 6.0).
    assert cleaned.loc[0, "gene_A"] == pytest.approx(20.0)
    assert cleaned.loc[3, "gene_B"] == pytest.approx(6.0)

    assert log == {
        "rows_in": 7,
        "rows_out": 4,
        "duplicates_removed": 1,
        "invalid_removed": 2,
        "missing_filled": 2,
    }
    assert all(type(value) is int for value in log.values())


def test_clean_expression_duplicate_tie_keeps_first_row_in_file_order():
    raw = pd.DataFrame(
        {
            "sample": ["s1", "s2", "S1 "],
            "condition": ["control", "treated", "treated"],
            "gene_A": [1.0, 2.0, 99.0],
            "gene_B": [3.0, 4.0, 88.0],
        }
    )
    cleaned, log = clean_expression(raw)
    assert list(cleaned["sample"]) == ["S1", "S2"]
    assert cleaned.loc[0, "gene_A"] == pytest.approx(1.0)
    assert log["duplicates_removed"] == 1


def test_dataset_valid_construction_properties_and_matrix():
    ds = ExpressionDataset(valid_table(), cleaning_log={"rows_in": 4, "rows_out": 4})

    assert len(ds) == 4
    assert ds.samples == ["S1", "S2", "S3", "S4"]
    assert ds.genes == ["gene_A", "gene_B"]
    assert ds.scale == "raw"
    assert ds.cleaning_log == {"rows_in": 4, "rows_out": 4}
    assert repr(ds).startswith("ExpressionDataset(")

    mat = ds.matrix()
    assert isinstance(mat, np.ndarray)
    assert np.issubdtype(mat.dtype, np.floating)
    assert mat.shape == (2, 4)
    assert np.allclose(mat[0], [1.0, 2.0, 3.0, 4.0])
    assert np.allclose(mat[1], [4.0, 3.0, 2.0, 9.0])


def test_dataset_rejects_non_dataframe_with_type_error():
    with pytest.raises(TypeError):
        ExpressionDataset(
            {"sample": ["S1"], "condition": ["control"], "gene_A": [1.0]}  # type: ignore[arg-type]
        )


@pytest.mark.parametrize(
    ("mutator", "scale"),
    [
        (lambda df: df.drop(columns=["sample"]), "raw"),
        (lambda df: df.drop(columns=["condition"]), "raw"),
        (lambda df: df.drop(columns=["gene_A", "gene_B"]), "raw"),
        (lambda df: df.iloc[0:0], "raw"),
        (lambda df: df.assign(sample=["S1", "S1", "S3", "S4"]), "raw"),
        (lambda df: df.assign(sample=["S1", None, "S3", "S4"]), "raw"),
        (lambda df: df.assign(condition=["control", "unknown", "treated", "treated"]), "raw"),
        (lambda df: df.assign(condition=["Control", "control", "treated", "treated"]), "raw"),
        (lambda df: df.assign(gene_A=["a", "b", "c", "d"]), "raw"),
        (lambda df: df.assign(gene_A=[1.0, np.nan, 3.0, 4.0]), "raw"),
        (lambda df: df.assign(gene_A=[-1.0, 2.0, 3.0, 4.0]), "raw"),
        (lambda df: df.assign(gene_A=[-1.0, 2.0, 3.0, 4.0]), "cpm"),
        (lambda df: df, "invalid_scale"),
    ],
)
def test_dataset_rejects_invalid_tables_and_scales(mutator, scale):
    bad = mutator(valid_table())
    with pytest.raises(ValueError):
        ExpressionDataset(bad, scale=scale)


@pytest.mark.parametrize("scale", ["log2", "zscore"])
def test_dataset_allows_negative_values_on_signed_scales(scale):
    signed = valid_table().assign(gene_A=[-2.5, 0.0, 1.5, -0.5])
    ds = ExpressionDataset(signed, scale=scale)
    assert ds.scale == scale
    assert ds.matrix()[0, 0] == pytest.approx(-2.5)


def test_dataset_immutability_copies_in_and_copies_out():
    source = valid_table()
    source_snapshot = source.copy(deep=True)
    log_in = {"rows_in": 4, "rows_out": 4}

    ds = ExpressionDataset(source, cleaning_log=log_in)

    # Mutating caller inputs after construction must not affect the dataset.
    source.loc[0, "gene_A"] = 999.0
    log_in["rows_in"] = 999
    assert ds.table.loc[0, "gene_A"] == pytest.approx(1.0)
    assert ds.cleaning_log["rows_in"] == 4

    # Mutating returned copies must not affect the dataset.
    out_table = ds.table
    out_table.loc[0, "gene_A"] = -500.0
    out_samples = ds.samples
    out_samples.append("S99")
    out_genes = ds.genes
    out_genes.clear()
    out_log = ds.cleaning_log
    out_log["extra"] = 1
    out_mat = ds.matrix()
    out_mat[0, 0] = -123.0

    pd.testing.assert_frame_equal(ds.table, source_snapshot)
    assert ds.samples == ["S1", "S2", "S3", "S4"]
    assert ds.genes == ["gene_A", "gene_B"]
    assert ds.cleaning_log == {"rows_in": 4, "rows_out": 4}
    assert ds.matrix()[0, 0] == pytest.approx(1.0)

    # Read-only properties cannot be reassigned.
    with pytest.raises(AttributeError):
        ds.scale = "cpm"  # type: ignore[misc]


def test_from_raw_cleans_group_dataset():
    raw = pd.read_csv(DATA_DIR / "expression_raw.csv")
    ds = ExpressionDataset.from_raw(raw)

    assert ds.scale == "raw"
    assert ds.cleaning_log == {
        "rows_in": 41,
        "rows_out": 39,
        "duplicates_removed": 1,
        "invalid_removed": 1,
        "missing_filled": 3,
    }
    assert len(ds) == 39
    assert ds.genes == ["gene_A", "gene_B", "gene_C", "gene_D"]
    assert ds.matrix().shape == (4, 39)

# ---------------------------------------------------------------------------
# Member 2 Codes
# ---------------------------------------------------------------------------


def _member1_valid_table() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "sample": ["S1", "S2", "S3"],
            "condition": ["control", "treated", "control"],
            "gene_A": [10.0, 20.0, 30.0],
            "gene_B": [1.0, 2.0, 3.0],
        }
    )


def test_constructor_type_and_value_errors():
    with pytest.raises(TypeError):
        ExpressionDataset("not_a_dataframe")  # type: ignore[arg-type]

    bad_condition = _member1_valid_table()
    bad_condition.loc[0, "condition"] = "invalid_cond"
    with pytest.raises(ValueError):
        ExpressionDataset(bad_condition, scale="raw")

    negative_raw = _member1_valid_table()
    negative_raw.loc[1, "gene_A"] = -5.0
    with pytest.raises(ValueError):
        ExpressionDataset(negative_raw, scale="raw")

    missing_val = _member1_valid_table()
    missing_val.loc[0, "gene_B"] = float("nan")
    with pytest.raises(ValueError):
        ExpressionDataset(missing_val, scale="raw")


def test_dataset_copies_in_and_out_without_mutating_input():
    raw_input = _member1_valid_table()
    snapshot = raw_input.copy(deep=True)

    ds = ExpressionDataset(raw_input, scale="raw")
    raw_input.loc[0, "gene_A"] = 999_999.0
    assert ds.table.loc[0, "gene_A"] == pytest.approx(10.0)

    out_table = ds.table
    out_table.loc[0, "gene_A"] = -123.0
    assert ds.table.loc[0, "gene_A"] == pytest.approx(10.0)

    mat = ds.matrix()
    mat[0, 0] = -999.0
    assert ds.matrix()[0, 0] == pytest.approx(10.0)
    assert raw_input.equals(snapshot) is False


def test_clean_expression_does_not_mutate_raw():
    dirty = pd.DataFrame(
        {
            "sample": [" s1 ", "S1", "s2"],
            "condition": ["CONTROL", "control", "Treated "],
            "gene_A": ["10", "NA", "20"],
            "gene_B": ["5", "6", "7"],
        }
    )
    before = dirty.copy(deep=True)

    cleaned, log = clean_expression(dirty)

    assert dirty.equals(before)
    assert log["rows_in"] == 3
    assert log["duplicates_removed"] == 1
    assert list(cleaned["sample"]) == ["S1", "S2"]


# ---------------------------------------------------------------------------
# Member 3: NumPy Normalisation & Filtering Tests
# ---------------------------------------------------------------------------


def _member3_raw_table() -> pd.DataFrame:
    """Return a small raw DataFrame with 4 samples, 2 normal genes, and 1 constant gene."""
    return pd.DataFrame(
        {
            "sample": ["S1", "S2", "S3", "S4"],
            "condition": ["control", "control", "treated", "treated"],
            "gene_A": [10.0, 30.0, 50.0, 70.0],
            "gene_B": [90.0, 70.0, 50.0, 30.0],
            "gene_const": [5.0, 5.0, 5.0, 5.0],  # zero-variance gene
        }
    )


def test_cpm_normalisation_and_immutability():
    # Create a raw dataset and snapshot its matrix before normalisation.
    ds = ExpressionDataset(_member3_raw_table(), scale="raw")
    original_matrix = ds.matrix().copy()

    cpm_ds = ds.cpm()

    # Verify new scale is 'cpm' and original dataset is unchanged.
    assert cpm_ds.scale == "cpm"
    assert ds.scale == "raw"
    np.testing.assert_array_equal(ds.matrix(), original_matrix)

    # Verify every sample column sums to 1,000,000.
    col_sums = cpm_ds.matrix().sum(axis=0)
    np.testing.assert_allclose(col_sums, np.full(4, 1_000_000.0))

    # handcalculated check for S1 sample (total = 10 + 90 + 5 = 105)
    np.testing.assert_allclose(cpm_ds.matrix()[0, 0], (10.0 / 105.0) * 1_000_000.0)
    np.testing.assert_allclose(cpm_ds.matrix()[1, 0], (90.0 / 105.0) * 1_000_000.0)

    # A sample with total count of 0 must raise ValueError.
    zero_df = pd.DataFrame(
        {
            "sample": ["S1", "S2"],
            "condition": ["control", "treated"],
            "gene_A": [0.0, 10.0],
        }
    )
    with pytest.raises(ValueError):
        ExpressionDataset(zero_df, scale="raw").cpm()


def test_log2_accuracy_and_pseudocount_validation():
    ds = ExpressionDataset(_member3_raw_table(), scale="raw")

    # Verify vectorised log2(value + pseudocount) matches expected values.
    logged = ds.log2(pseudocount=1.0)
    assert logged.scale == "log2"
    expected = np.log2(ds.matrix() + 1.0)
    np.testing.assert_allclose(logged.matrix(), expected)

    # Non-positive pseudocounts must raise ValueError.
    with pytest.raises(ValueError):
        ds.log2(pseudocount=0.0)
    with pytest.raises(ValueError):
        ds.log2(pseudocount=-0.5)


def test_zscore_values_and_zero_variance_gene():
    ds = ExpressionDataset(_member3_raw_table(), scale="raw")
    z_ds = ds.zscore()

    assert z_ds.scale == "zscore"
    mat = z_ds.matrix()

    # Non-constant gene (row 0) should have mean 0.0 and population std (ddof=0) 1.0.
    np.testing.assert_allclose(mat[0].mean(), 0.0, atol=1e-12)
    np.testing.assert_allclose(mat[0].std(ddof=0), 1.0, atol=1e-12)

    #handcalculated check for GENE_A
    expected_gene_a = np.array([-30.0, -10.0, 10.0, 30.0]) / np.sqrt(500.0)
    np.testing.assert_allclose(mat[0], expected_gene_a, atol=1e-12)

    # Constant gene (gene_const, row 2) must become all 0.0 (not NaN).
    np.testing.assert_array_equal(mat[2], np.zeros(4))


def test_scale_state_transition_errors():
    raw = ExpressionDataset(_member3_raw_table(), scale="raw")
    cpm = raw.cpm()
    logged = cpm.log2(pseudocount=1.0)
    z = logged.zscore()

    # cpm() requires scale 'raw'.
    with pytest.raises(ValueError):
        cpm.cpm()
    with pytest.raises(ValueError):
        logged.cpm()

    # log2() requires scale 'raw' or 'cpm'.
    with pytest.raises(ValueError):
        logged.log2()
    with pytest.raises(ValueError):
        z.log2()

    # zscore() cannot be applied to an already z-scored dataset.
    with pytest.raises(ValueError):
        z.zscore()

    # filter_genes() requires scale 'raw'.
    with pytest.raises(ValueError):
        cpm.filter_genes(min_cpm=100, min_samples=1)


def test_filter_genes_thresholds_and_errors():
    df = pd.DataFrame(
        {
            "sample": ["S1", "S2", "S3", "S4"],
            "condition": ["control", "control", "treated", "treated"],
            "gene_high": [990.0, 990.0, 990.0, 990.0],  # CPM = 990,000 in all 4 samples
            "gene_low": [10.0, 10.0, 10.0, 10.0],  # CPM = 10,000 in all 4 samples
        }
    )
    ds = ExpressionDataset(df, scale="raw")

    # Keep genes with CPM >= 500,000 in at least 3 samples -> only gene_high passes with raw values.
    kept = ds.filter_genes(min_cpm=500_000, min_samples=3)
    assert kept.scale == "raw"
    assert kept.genes == ["gene_high"]
    np.testing.assert_array_equal(kept.matrix(), np.array([[990.0, 990.0, 990.0, 990.0]]))

    # Invalid min_samples (< 1 or > number of samples) must raise ValueError.
    with pytest.raises(ValueError):
        ds.filter_genes(min_cpm=100, min_samples=0)
    with pytest.raises(ValueError):
        ds.filter_genes(min_cpm=100, min_samples=5)

    # Raising ValueError when no gene passes the threshold.
    with pytest.raises(ValueError):
        ds.filter_genes(min_cpm=1_000_000, min_samples=1)


def test_counts_to_dataset_valid_and_invalid():
    counts = pd.DataFrame(
        {
            "gene": ["gene_01", "gene_02"],
            "S01": [10, 20],
            "S02": [30, 40],
            "S03": [50, 60],
            "S04": [70, 80],
        }
    )
    ds = counts_to_dataset(counts)

    # Verify transposition and automatic control/treated split.
    assert ds.scale == "raw"
    assert ds.samples == ["S01", "S02", "S03", "S04"]
    assert ds.genes == ["gene_01", "gene_02"]
    assert list(ds.table["condition"]) == ["control", "control", "treated", "treated"]

    # Missing 'gene' column must raise ValueError.
    with pytest.raises(ValueError):
        counts_to_dataset(counts.drop(columns=["gene"]))

    # Gene name not starting with 'gene_' must raise ValueError.
    bad_counts = counts.copy()
    bad_counts["gene"] = ["bad_01", "gene_02"]
    with pytest.raises(ValueError):
        counts_to_dataset(bad_counts)

# ---------------------------------------------------------------------------
# Member 4: Ranking & Export Tests
# ---------------------------------------------------------------------------


def _member4_table() -> pd.DataFrame:
    """Tiny table (2 control + 2 treated) whose Welch statistics can be worked out by hand.

    gene_A: control [2, 4] (mean 3, var 2),  treated [6, 10] (mean 8, var 8)
            t = (8 - 3) / sqrt(8/2 + 2/2) = 5 / sqrt(5) = sqrt(5);  log2FC = log2(8/3)
    gene_B: mirror image of gene_A, so t = -sqrt(5) and log2FC = log2(3/8)
    gene_C: every value is 5 -> standard error is 0, so t must be 0.0 and log2FC = log2(1) = 0
    """
    return pd.DataFrame(
        {
            "sample": ["S1", "S2", "S3", "S4"],
            "condition": ["control", "control", "treated", "treated"],
            "gene_Z": [2.0, 4.0, 6.0, 10.0],  # same numbers as gene_A, placed in an earlier column
            "gene_A": [2.0, 4.0, 6.0, 10.0],
            "gene_B": [6.0, 10.0, 2.0, 4.0],
            "gene_C": [5.0, 5.0, 5.0, 5.0],
        }
    )


def test_rank_genes_hand_checked_fold_change_and_welch_t():
    ranking = ExpressionDataset(_member4_table()).rank_genes()
    by_gene = ranking.set_index("gene")

    assert list(ranking.columns) == [
        "rank", "gene", "mean_treated", "mean_control", "log2_fold_change", "t_stat",
    ]

    # gene_A worked out by hand: means 8 and 3, t = sqrt(5), log2FC = log2(8/3).
    assert by_gene.loc["gene_A", "mean_treated"] == pytest.approx(8.0)
    assert by_gene.loc["gene_A", "mean_control"] == pytest.approx(3.0)
    assert by_gene.loc["gene_A", "t_stat"] == pytest.approx(math.sqrt(5.0))
    assert by_gene.loc["gene_A", "log2_fold_change"] == pytest.approx(math.log2(8.0 / 3.0))

    # gene_B is the mirror image: the sign flips, the size stays the same.
    assert by_gene.loc["gene_B", "t_stat"] == pytest.approx(-math.sqrt(5.0))
    assert by_gene.loc["gene_B", "log2_fold_change"] == pytest.approx(math.log2(3.0 / 8.0))

    # gene_C has no variance at all: t is defined as 0.0 (not NaN or inf) and the ratio is 1.
    assert by_gene.loc["gene_C", "t_stat"] == 0.0
    assert by_gene.loc["gene_C", "log2_fold_change"] == pytest.approx(0.0)


def test_rank_genes_orders_by_abs_t_with_alphabetical_tie_break_and_top_n():
    ds = ExpressionDataset(_member4_table())
    ranking = ds.rank_genes()

    # gene_Z, gene_A and gene_B all have |t| = sqrt(5); ties go A-Z, the zero-t gene is last.
    assert list(ranking["gene"]) == ["gene_A", "gene_B", "gene_Z", "gene_C"]
    assert list(ranking["rank"]) == [1, 2, 3, 4]

    top2 = ds.rank_genes(top_n=2)
    assert list(top2["gene"]) == ["gene_A", "gene_B"]
    assert list(top2["rank"]) == [1, 2]
    assert list(top2.index) == [0, 1]

    # top_n larger than the number of genes just returns every gene.
    assert len(ds.rank_genes(top_n=100)) == 4


def test_rank_genes_uses_difference_of_means_on_log2_scale():
    ds = ExpressionDataset(_member4_table(), scale="log2")
    by_gene = ds.rank_genes().set_index("gene")
    # On a log scale the fold change is mean_treated - mean_control (no further log).
    assert by_gene.loc["gene_A", "log2_fold_change"] == pytest.approx(5.0)
    assert by_gene.loc["gene_B", "log2_fold_change"] == pytest.approx(-5.0)


def test_rank_genes_rejects_zscore_and_bad_arguments():
    zscored = ExpressionDataset(_member4_table(), scale="zscore")
    with pytest.raises(ValueError):
        zscored.rank_genes()

    ds = ExpressionDataset(_member4_table())
    with pytest.raises(ValueError):
        ds.rank_genes(top_n=0)
    with pytest.raises(ValueError):
        ds.rank_genes(top_n=-3)

    # Only one treated sample -> variance (ddof=1) is undefined.
    one_treated = _member4_table().iloc[[0, 1, 2]]
    with pytest.raises(ValueError):
        ExpressionDataset(one_treated).rank_genes()

    # A group mean of 0 makes the ratio meaningless on raw/cpm scales.
    zero_mean = _member4_table().assign(gene_C=[0.0, 0.0, 5.0, 5.0])
    with pytest.raises(ValueError):
        ExpressionDataset(zero_mean).rank_genes()


def test_rank_genes_does_not_change_the_dataset():
    ds = ExpressionDataset(_member4_table())
    before = ds.table
    ds.rank_genes()
    pd.testing.assert_frame_equal(ds.table, before)
    assert ds.scale == "raw"


def test_export_ranking_writes_rounded_csv_and_creates_folders(tmp_path):
    ranking = ExpressionDataset(_member4_table()).rank_genes()
    snapshot = ranking.copy(deep=True)
    out = tmp_path / "nested" / "results" / "ranking.csv"

    returned = export_ranking(ranking, out, decimals=2)

    assert returned == out
    assert out.exists()
    pd.testing.assert_frame_equal(ranking, snapshot)  # input table is not rounded in place

    written = pd.read_csv(out)
    assert list(written.columns) == list(ranking.columns)  # no index column was written
    assert len(written) == 4
    assert list(written["gene"]) == ["gene_A", "gene_B", "gene_Z", "gene_C"]
    assert written.loc[0, "t_stat"] == pytest.approx(2.24)  # sqrt(5) = 2.2360... rounded to 2 dp
    assert written.loc[0, "log2_fold_change"] == pytest.approx(1.42)  # log2(8/3) = 1.4150...


def test_export_ranking_default_decimals_and_type_check(tmp_path):
    ranking = ExpressionDataset(_member4_table()).rank_genes()
    out = export_ranking(ranking, tmp_path / "r.csv")  # default is 4 decimals
    assert pd.read_csv(out).loc[0, "t_stat"] == pytest.approx(2.2361)

    with pytest.raises(TypeError):
        export_ranking({"gene": ["gene_A"]}, tmp_path / "bad.csv")  # type: ignore[arg-type]

"""Unit tests for the Expression Analysis Toolkit (a2_expression.py).

Member 1 tests: gene_columns, clean_expression, and ExpressionDataset core
(validation, from_raw, read-only properties, __len__, __repr__, matrix, immutability).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from a2_expression import ExpressionDataset, clean_expression, gene_columns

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
from src.a2_expression import ExpressionDataset, clean_expression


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

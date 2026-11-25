
import pytest

from tools.csv_tool import analyze_csv
from config.settings import INPUT_DIR


def test_analyze_csv_success():
    """Test analysis of an existing CSV in the input directory."""

    result = analyze_csv("customers.csv")

    assert result["file_name"] == "customers.csv"
    assert result["total_rows"] == 6
    assert result["total_columns"] == 4


def test_analyze_csv_rejects_directory_traversal():
    """Test that access outside the input directory is rejected."""

    with pytest.raises(ValueError):
        analyze_csv("../AGENTS.md")


def test_analyze_csv_rejects_absolute_path():
    """Test that absolute paths are rejected."""

    with pytest.raises(ValueError):
        analyze_csv(str(INPUT_DIR / "customers.csv"))


def test_analyze_csv_rejects_non_csv_extension():
    """Test that non-CSV files are rejected."""

    with pytest.raises(ValueError):
        analyze_csv("customers.txt")


def test_analyze_csv_rejects_empty_filename():
    """Test that empty filenames are rejected."""

    with pytest.raises(ValueError):
        analyze_csv("")

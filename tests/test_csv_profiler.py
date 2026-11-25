
import pandas as pd
import pytest

from tools.csv_profiler import profile_csv


def test_profile_csv_returns_correct_summary(tmp_path):
    """Test basic CSV profiling statistics."""

    csv_file = tmp_path / "customers.csv"

    df = pd.DataFrame({
        "customer_id": [1, 2, 3, 3],
        "name": ["John", "Maria", "Peter", "Peter"],
        "age": [35, 28, None, None],
        "country": ["Greece", "Greece", "Germany", "Germany"],
    })

    df.to_csv(csv_file, index=False)

    result = profile_csv(str(csv_file))

    assert result["file_name"] == "customers.csv"
    assert result["total_rows"] == 4
    assert result["total_columns"] == 4
    assert result["duplicate_rows"] == 1

    assert result["columns"]["customer_id"]["missing_values"] == 0
    assert result["columns"]["customer_id"]["unique_values"] == 3

    assert result["columns"]["age"]["missing_values"] == 2
    assert result["columns"]["age"]["missing_percentage"] == 50.0


def test_profile_csv_file_not_found():
    """Test missing CSV file handling."""

    with pytest.raises(FileNotFoundError):
        profile_csv("non_existing_file.csv")


def test_profile_csv_rejects_non_csv_file(tmp_path):
    """Test file extension validation."""

    text_file = tmp_path / "customers.txt"
    text_file.write_text("customer_id,name", encoding="utf-8")

    with pytest.raises(ValueError):
        profile_csv(str(text_file))


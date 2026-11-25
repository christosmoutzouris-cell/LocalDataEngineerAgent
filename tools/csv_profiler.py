
from pathlib import Path
import argparse
import json

import pandas as pd


def profile_csv(file_path: str) -> dict:
    """Analyze a CSV file and return a data quality report."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported.")

    df = pd.read_csv(path)

    total_rows, total_columns = df.shape

    columns_report = {}

    for column in df.columns:
        series = df[column]

        columns_report[column] = {
            "data_type": str(series.dtype),
            "missing_values": int(series.isna().sum()),
            "missing_percentage": round(
                float(series.isna().mean() * 100), 2
            ),
            "unique_values": int(series.nunique()),
        }

    report = {
        "file_name": path.name,
        "total_rows": total_rows,
        "total_columns": total_columns,
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage_bytes": int(
            df.memory_usage(deep=True).sum()
        ),
        "columns": columns_report,
    }

    return report


def main():
    parser = argparse.ArgumentParser(
        description="CSV Data Quality Profiler"
    )

    parser.add_argument(
        "file",
        help="Path to the CSV file"
    )

    args = parser.parse_args()

    try:
        report = profile_csv(args.file)

        print(json.dumps(
            report,
            indent=4,
            ensure_ascii=False
        ))

    except Exception as error:
        print(f"ERROR: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()


from pathlib import Path

from config.settings import INPUT_DIR
from tools.csv_profiler import profile_csv


def analyze_csv(file_name: str) -> dict:
    """
    Analyze a CSV file located inside the project's input directory.

    The tool does not allow access to arbitrary filesystem paths.
    """

    if not isinstance(file_name, str) or not file_name.strip():
        raise ValueError("A valid CSV file name is required.")

    # Accept only a file name, not a filesystem path.
    if Path(file_name).name != file_name:
        raise ValueError(
            "Only file names are allowed. "
            "Files must be inside the input directory."
        )

    if Path(file_name).suffix.lower() != ".csv":
        raise ValueError("Only CSV files are supported.")

    input_dir = INPUT_DIR.resolve()
    candidate = (input_dir / file_name).resolve()

    # Prevent directory traversal.
    if candidate.parent != input_dir:
        raise ValueError("Access outside the input directory is forbidden.")

    if not candidate.is_file():
        raise FileNotFoundError(
            f"CSV file not found in input directory: {file_name}"
        )

    return profile_csv(str(candidate))

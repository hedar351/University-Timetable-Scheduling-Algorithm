
import csv
from pathlib import Path


def load_csv(filename: str) -> list[dict]:
    project_dir = Path(__file__).resolve().parent.parent
    file_path = project_dir / "csv_data" / filename

    if not file_path.is_file():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    with file_path.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        reader = csv.DictReader(file)
        return list(reader)

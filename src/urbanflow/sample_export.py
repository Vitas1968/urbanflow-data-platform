"""Export the Stage 0 Yellow Taxi sample to PostgreSQL-compatible CSV.

The export is mechanical: it renames columns to ``snake_case`` and writes values
unchanged, preserving row order. ``NULL`` is written as an unquoted empty field,
matching the PostgreSQL ``COPY ... CSV`` default ``NULL`` representation.
"""

from __future__ import annotations

import re
from pathlib import Path

import pyarrow.csv as pcsv
import pyarrow.parquet as pq

SAMPLE_PATH = Path("data/samples/yellow_tripdata_2024-01-19.parquet")
OUTPUT_PATH = Path("data/samples/yellow_tripdata_2024-01-19.csv")
EXPECTED_ROWS = 95_951
EXPECTED_COLUMNS = 19
NULL_MARKER = ""  # unquoted empty field


def snake_case(name: str) -> str:
    """Convert a PascalCase/camelCase column name to ``snake_case``."""
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    name = re.sub(r"([A-Z])([A-Z][a-z])", r"\1_\2", name)
    return name.lower()


def export_sample_csv(source: Path, output: Path) -> tuple[int, int]:
    """Write ``source`` Parquet to ``output`` CSV and return ``(rows, columns)``."""
    table = pq.read_table(source)
    renamed = table.rename_columns([snake_case(name) for name in table.column_names])
    options = pcsv.WriteOptions(
        include_header=True,
        quoting_header="none",
        null_string=NULL_MARKER,
        quoting_style="needed",
        eol="\n",
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    pcsv.write_csv(renamed, output, options)
    return renamed.num_rows, renamed.num_columns


def main() -> None:
    """Export the sample and report its shape."""
    rows, columns = export_sample_csv(SAMPLE_PATH, OUTPUT_PATH)
    if rows != EXPECTED_ROWS or columns != EXPECTED_COLUMNS:
        raise RuntimeError(
            f"Unexpected export shape: rows={rows}, columns={columns}; "
            f"expected rows={EXPECTED_ROWS}, columns={EXPECTED_COLUMNS}"
        )
    print(f"output: {OUTPUT_PATH.as_posix()}")
    print(f"rows: {rows}")
    print(f"columns: {columns}")
    print(f"null_marker: {NULL_MARKER!r}")


if __name__ == "__main__":
    main()

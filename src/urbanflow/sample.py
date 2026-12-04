"""Create the reproducible Stage 0 Yellow Taxi sample."""

from __future__ import annotations

from datetime import datetime
from hashlib import sha256
from pathlib import Path

import pyarrow.parquet as pq

SOURCE_PATH = Path("downloads/nyc_tlc/2024-01/yellow_tripdata_2024-01.parquet")
OUTPUT_PATH = Path("data/samples/yellow_tripdata_2024-01-19.parquet")
SOURCE_SHA256 = "c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510"
SAMPLE_START = datetime(2024, 1, 19)
SAMPLE_END = datetime(2024, 1, 20)
EXPECTED_ROWS = 95_951
EXPECTED_COLUMNS = 19


def file_sha256(path: Path) -> str:
    """Return the lowercase SHA-256 digest of a file."""
    digest = sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_time_window_sample(
    source: Path,
    output: Path,
    start: datetime,
    end: datetime,
) -> tuple[int, int]:
    """Write source rows whose pickup timestamp is in ``[start, end)``."""
    table = pq.read_table(
        source,
        filters=[
            ("tpep_pickup_datetime", ">=", start),
            ("tpep_pickup_datetime", "<", end),
        ],
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, output, compression="snappy")
    return table.num_rows, table.num_columns


def main() -> None:
    """Validate the source snapshot and create the fixed Stage 0 sample."""
    actual_source_sha256 = file_sha256(SOURCE_PATH)
    if actual_source_sha256 != SOURCE_SHA256:
        raise RuntimeError(
            f"Unexpected source SHA-256: {actual_source_sha256}; expected {SOURCE_SHA256}"
        )

    rows, columns = write_time_window_sample(
        SOURCE_PATH,
        OUTPUT_PATH,
        SAMPLE_START,
        SAMPLE_END,
    )
    if rows != EXPECTED_ROWS or columns != EXPECTED_COLUMNS:
        raise RuntimeError(
            "Unexpected sample shape: "
            f"rows={rows}, columns={columns}; "
            f"expected rows={EXPECTED_ROWS}, columns={EXPECTED_COLUMNS}"
        )

    print(f"output: {OUTPUT_PATH.as_posix()}")
    print(f"rows: {rows}")
    print(f"columns: {columns}")
    print(f"bytes: {OUTPUT_PATH.stat().st_size}")
    print(f"sha256: {file_sha256(OUTPUT_PATH)}")


if __name__ == "__main__":
    main()

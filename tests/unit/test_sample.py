from datetime import datetime

import pyarrow as pa
import pyarrow.parquet as pq

from urbanflow.sample import file_sha256, write_time_window_sample


def test_write_time_window_sample_uses_inclusive_start_and_exclusive_end(tmp_path) -> None:
    source = tmp_path / "source.parquet"
    output = tmp_path / "sample.parquet"
    table = pa.table(
        {
            "tpep_pickup_datetime": pa.array(
                [
                    datetime(2024, 1, 18, 23, 59, 59),
                    datetime(2024, 1, 19),
                    datetime(2024, 1, 19, 12),
                    datetime(2024, 1, 20),
                ],
                type=pa.timestamp("us"),
            ),
            "trip_distance": pa.array([1.0, 2.0, 3.0, 4.0]),
        }
    )
    pq.write_table(table, source)

    rows, columns = write_time_window_sample(
        source,
        output,
        datetime(2024, 1, 19),
        datetime(2024, 1, 20),
    )

    sample = pq.read_table(output)
    assert rows == 2
    assert columns == 2
    assert sample.column("trip_distance").to_pylist() == [2.0, 3.0]
    assert len(file_sha256(output)) == 64

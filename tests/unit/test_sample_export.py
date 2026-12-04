from __future__ import annotations

import pyarrow as pa
import pyarrow.parquet as pq

from urbanflow.sample_export import NULL_MARKER, export_sample_csv, snake_case

YELLOW_TRIP_COLUMNS = {
    "VendorID": "vendor_id",
    "tpep_pickup_datetime": "tpep_pickup_datetime",
    "tpep_dropoff_datetime": "tpep_dropoff_datetime",
    "passenger_count": "passenger_count",
    "trip_distance": "trip_distance",
    "RatecodeID": "ratecode_id",
    "store_and_fwd_flag": "store_and_fwd_flag",
    "PULocationID": "pu_location_id",
    "DOLocationID": "do_location_id",
    "payment_type": "payment_type",
    "fare_amount": "fare_amount",
    "extra": "extra",
    "mta_tax": "mta_tax",
    "tip_amount": "tip_amount",
    "tolls_amount": "tolls_amount",
    "improvement_surcharge": "improvement_surcharge",
    "total_amount": "total_amount",
    "congestion_surcharge": "congestion_surcharge",
    "Airport_fee": "airport_fee",
}


def test_snake_case_renames_all_yellow_trip_columns() -> None:
    assert [snake_case(name) for name in YELLOW_TRIP_COLUMNS] == list(
        YELLOW_TRIP_COLUMNS.values()
    )


def test_export_writes_snake_case_header_null_and_order(tmp_path) -> None:
    table = pa.table(
        {
            "VendorID": pa.array([1, None, 3], type=pa.int32()),
            "RatecodeID": pa.array([1, 2, 3], type=pa.int64()),
            "store_and_fwd_flag": pa.array(["Y", None, "N"], type=pa.large_string()),
            "trip_distance": pa.array([1.5, 2.5, 3.5], type=pa.float64()),
        }
    )
    source = tmp_path / "sample.parquet"
    pq.write_table(table, source)
    output = tmp_path / "sample.csv"

    rows, columns = export_sample_csv(source, output)

    assert (rows, columns) == (3, 4)
    lines = output.read_text().splitlines()
    assert lines[0] == "vendor_id,ratecode_id,store_and_fwd_flag,trip_distance"
    # NULL is written as the empty marker; string values are quoted; order preserved.
    assert lines[1] == '1,1,"Y",1.5'
    assert lines[2] == ",2,,2.5"
    assert lines[3] == '3,3,"N",3.5'
    assert NULL_MARKER == ""

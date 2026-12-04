import json
from datetime import datetime

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from urbanflow.profiling import generate_reports, schema_fingerprint
from urbanflow.sample import file_sha256


def _synthetic_table() -> pa.Table:
    duplicate_pickup = datetime(2024, 1, 3, 10)
    duplicate_dropoff = datetime(2024, 1, 3, 10, 15)
    return pa.table(
        {
            "VendorID": pa.array([1, 1, 1, 1, 1, 2], type=pa.int32()),
            "tpep_pickup_datetime": pa.array(
                [
                    datetime(2023, 12, 31, 23, 59),
                    datetime(2024, 1, 1),
                    datetime(2024, 1, 2, 1),
                    duplicate_pickup,
                    duplicate_pickup,
                    duplicate_pickup,
                ],
                type=pa.timestamp("us"),
            ),
            "tpep_dropoff_datetime": pa.array(
                [
                    datetime(2024, 1, 1, 0, 4),
                    datetime(2024, 1, 1, 0, 10),
                    datetime(2024, 1, 2, 0, 59),
                    duplicate_dropoff,
                    duplicate_dropoff,
                    duplicate_dropoff,
                ],
                type=pa.timestamp("us"),
            ),
            "passenger_count": pa.array([1, None, None, 2, 2, 2], type=pa.int64()),
            "trip_distance": pa.array([1.0, 0.0, -1.0, 2.0, 2.0, 2.0]),
            "PULocationID": pa.array([1, 2, 3, 4, 4, 4], type=pa.int32()),
            "DOLocationID": pa.array([2, 3, 4, 5, 5, 5], type=pa.int32()),
            "payment_type": pa.array([1, 2, 2, 1, 1, 1], type=pa.int64()),
            "fare_amount": pa.array([8.0, -6.0, 0.0, 15.0, 15.0, 15.0]),
            "total_amount": pa.array([10.0, -5.0, 0.0, 20.0, 20.0, 20.0]),
        }
    )


def _write_fixture(tmp_path, table: pa.Table | None = None):
    source = tmp_path / "source.parquet"
    manifest_path = tmp_path / "manifest.json"
    output_json = tmp_path / "profile.json"
    output_md = tmp_path / "profile.md"
    if table is None:
        table = _synthetic_table()
    pq.write_table(table, source)
    manifest = {
        "source_id": "synthetic_yellow_trip",
        "source_version_or_period": "2024-01",
        "file_name": source.name,
        "sha256": file_sha256(source),
        "schema_fingerprint": schema_fingerprint(pq.read_schema(source)),
    }
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return source, manifest_path, output_json, output_md, manifest


def test_generate_reports_profiles_quality_and_writes_both_formats(tmp_path) -> None:
    source, manifest_path, output_json, output_md, _ = _write_fixture(tmp_path)

    profile = generate_reports(source, manifest_path, output_json, output_md)

    assert profile["source"]["row_count"] == 6
    assert profile["source"]["column_count"] == 10
    passenger_schema = next(
        field for field in profile["schema"] if field["name"] == "passenger_count"
    )
    assert passenger_schema["null_count"] == 2
    assert profile["temporal"]["pickup_min"] == "2023-12-31T23:59:00"
    assert profile["temporal"]["pickup_max"] == "2024-01-03T10:00:00"
    assert profile["temporal"]["pickup_outside_january_2024"] == 1
    assert profile["temporal"]["dropoff_before_pickup"] == 1
    assert profile["temporal"]["duration_seconds"]["min"] == -60.0
    assert profile["temporal"]["duration_seconds"]["max"] == 900.0
    assert profile["trip_distance"]["negative_count"] == 1
    assert profile["trip_distance"]["zero_count"] == 1
    assert profile["total_amount"]["negative_count"] == 1
    assert profile["total_amount"]["zero_count"] == 1
    assert profile["total_amount"]["negative_by_payment_type"] == {"2": 1}
    assert profile["passenger_count"]["null_total"] == 2
    assert profile["passenger_count"]["null_by_payment_type"] == {"1": 0, "2": 2}
    assert profile["passenger_count"]["null_percent_by_payment_type"] == {
        "1": 0.0,
        "2": 100.0,
    }
    assert profile["duplicates"] == {
        "full_duplicate_rows": 1,
        "full_duplicate_groups": 1,
        "business_match_groups": 1,
    }
    assert len(profile["extreme"]["longest_duration"]) == 6
    assert json.loads(output_json.read_text(encoding="utf-8")) == profile
    markdown = output_md.read_text(encoding="utf-8")
    assert "Описание колонок источника" in markdown
    assert "| Колонка | Тип | Описание |" in markdown
    assert "| `VendorID` | `int32` |" in markdown
    assert "Как читать метрики" in markdown
    assert "Пройденное расстояние в милях" in markdown
    assert "Медиана: половина непустых значений" in markdown
    assert "Profiling не удаляет и не исправляет данные" in markdown
    assert "Вопросы для canonical schema" in markdown


def test_generate_reports_is_byte_stable(tmp_path) -> None:
    source, manifest_path, output_json, output_md, _ = _write_fixture(tmp_path)

    generate_reports(source, manifest_path, output_json, output_md)
    first_json = output_json.read_bytes()
    first_markdown = output_md.read_bytes()
    generate_reports(source, manifest_path, output_json, output_md)

    assert output_json.read_bytes() == first_json
    assert output_md.read_bytes() == first_markdown


def test_generate_reports_rejects_sha256_mismatch_without_outputs(tmp_path) -> None:
    source, manifest_path, output_json, output_md, manifest = _write_fixture(tmp_path)
    manifest["sha256"] = "0" * 64
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(RuntimeError, match="Unexpected source SHA-256"):
        generate_reports(source, manifest_path, output_json, output_md)

    assert not output_json.exists()
    assert not output_md.exists()


def test_generate_reports_rejects_schema_mismatch_without_outputs(tmp_path) -> None:
    source, manifest_path, output_json, output_md, manifest = _write_fixture(tmp_path)
    manifest["schema_fingerprint"] = "0" * 64
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(RuntimeError, match="Unexpected source schema fingerprint"):
        generate_reports(source, manifest_path, output_json, output_md)

    assert not output_json.exists()
    assert not output_md.exists()


def test_generate_reports_rejects_missing_required_column_without_outputs(tmp_path) -> None:
    table = _synthetic_table()
    incomplete = table.select([name for name in table.column_names if name != "fare_amount"])
    source, manifest_path, output_json, output_md, _ = _write_fixture(tmp_path, incomplete)

    with pytest.raises(RuntimeError, match="missing required columns: fare_amount"):
        generate_reports(source, manifest_path, output_json, output_md)

    assert not output_json.exists()
    assert not output_md.exists()

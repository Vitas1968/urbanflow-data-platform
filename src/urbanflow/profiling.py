"""Profile the immutable Stage 0 Yellow Taxi source snapshot."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from urbanflow.sample import file_sha256

SOURCE_PATH = Path("downloads/nyc_tlc/2024-01/yellow_tripdata_2024-01.parquet")
MANIFEST_PATH = Path("docs/data/manifests/nyc_tlc_yellow_trip_2024-01.json")
OUTPUT_JSON = Path("docs/data/profiling/nyc_tlc_yellow_trip_2024-01.json")
OUTPUT_MD = Path("docs/data/profiling/nyc_tlc_yellow_trip_2024-01.md")

PERIOD_START = datetime(2024, 1, 1)
PERIOD_END = datetime(2024, 2, 1)
REQUIRED_COLUMNS = (
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "trip_distance",
    "total_amount",
    "payment_type",
    "passenger_count",
    "PULocationID",
    "DOLocationID",
    "fare_amount",
)
BUSINESS_MATCH_COLUMNS = (
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "PULocationID",
    "DOLocationID",
    "trip_distance",
    "fare_amount",
    "total_amount",
    "payment_type",
    "passenger_count",
)
EXTREME_COLUMNS = (
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "trip_distance",
    "total_amount",
    "PULocationID",
    "DOLocationID",
    "payment_type",
    "passenger_count",
)
_ROW_MARKER = "__urbanflow_profile_row_marker"
DATA_DICTIONARY_URL = (
    "https://www.nyc.gov/assets/tlc/downloads/pdf/"
    "data_dictionary_trip_records_yellow.pdf"
)
COLUMN_DESCRIPTIONS = (
    ("VendorID", "Код поставщика TPEP, который передал запись о поездке."),
    (
        "tpep_pickup_datetime",
        "Дата и время включения таксометра — начало поездки.",
    ),
    (
        "tpep_dropoff_datetime",
        "Дата и время выключения таксометра — окончание поездки.",
    ),
    ("passenger_count", "Количество пассажиров в автомобиле."),
    (
        "trip_distance",
        "Пройденное расстояние в милях по показанию таксометра.",
    ),
    (
        "RatecodeID",
        "Код тарифа в конце поездки: 1 — стандартный, 2 — JFK, 3 — Newark, "
        "4 — Nassau/Westchester, 5 — договорной, 6 — групповой, 99 — неизвестно.",
    ),
    (
        "store_and_fwd_flag",
        "Признак отложенной передачи: Y — запись хранилась в автомобиле без связи; "
        "N — передавалась без store-and-forward.",
    ),
    ("PULocationID", "TLC Taxi Zone, в которой был включён таксометр."),
    ("DOLocationID", "TLC Taxi Zone, в которой был выключен таксометр."),
    (
        "payment_type",
        "Код оплаты: 0 — Flex Fare, 1 — карта, 2 — наличные, 3 — без оплаты, "
        "4 — спорная сумма, 5 — неизвестно, 6 — аннулированная поездка.",
    ),
    ("fare_amount", "Тариф за время и расстояние, рассчитанный таксометром."),
    ("extra", "Дополнительные сборы и надбавки."),
    ("mta_tax", "Налог MTA, автоматически применяемый для действующего тарифа."),
    (
        "tip_amount",
        "Чаевые, автоматически записанные при оплате картой; наличные чаевые не включены.",
    ),
    ("tolls_amount", "Общая сумма дорожных сборов за поездку."),
    (
        "improvement_surcharge",
        "Improvement surcharge, начисляемый при начале поездки.",
    ),
    (
        "total_amount",
        "Общая сумма, начисленная пассажиру; наличные чаевые не включены.",
    ),
    (
        "congestion_surcharge",
        "Сумма сбора штата Нью-Йорк за поездку в зоне congestion surcharge.",
    ),
    (
        "Airport_fee",
        "Сбор за посадку в аэропортах LaGuardia или John F. Kennedy; "
        "в словаре TLC поле называется airport_fee.",
    ),
)
METRIC_DESCRIPTIONS = (
    ("Snapshot", "row_count", "Количество строк в полном Parquet snapshot."),
    ("Snapshot", "column_count", "Количество колонок в схеме Parquet."),
    ("Snapshot", "sha256", "Контрольная сумма содержимого исходного файла."),
    (
        "Snapshot",
        "schema_fingerprint",
        "Контрольная сумма упорядоченного списка имён и типов колонок.",
    ),
    ("Схема", "type", "Физический тип колонки, прочитанный PyArrow."),
    ("Схема", "null_count", "Количество отсутствующих значений NULL."),
    ("Схема", "null_percent", "Доля NULL от всех строк, в процентах."),
    ("Время", "pickup_min / pickup_max", "Самое раннее и позднее время посадки."),
    ("Время", "dropoff_min / dropoff_max", "Самое раннее и позднее время высадки."),
    (
        "Время",
        "pickup_outside_january_2024",
        "Число непустых времён посадки вне полуинтервала января 2024 года.",
    ),
    (
        "Время",
        "dropoff_before_pickup",
        "Число строк, в которых время высадки меньше времени посадки.",
    ),
    (
        "Время",
        "duration_seconds",
        "Разница между временем высадки и посадки, в секундах.",
    ),
    ("Статистика", "min / mean / max", "Минимум, среднее арифметическое и максимум."),
    ("Статистика", "p50", "Медиана: половина непустых значений не превышает её."),
    ("Статистика", "p95 / p99 / p99_9", "95-й, 99-й и 99,9-й процентили."),
    ("Значения", "negative_count", "Количество непустых значений меньше нуля."),
    ("Значения", "zero_count", "Количество непустых значений, равных нулю."),
    (
        "Сумма",
        "negative_by_payment_type",
        "Количество отрицательных total_amount внутри каждого payment_type.",
    ),
    ("Пассажиры", "null_total", "Общее количество NULL в passenger_count."),
    (
        "Пассажиры",
        "null_by_payment_type",
        "Количество NULL passenger_count внутри каждого payment_type.",
    ),
    (
        "Пассажиры",
        "null_percent_by_payment_type",
        "Процент NULL passenger_count среди всех строк соответствующего payment_type.",
    ),
    (
        "Дубликаты",
        "full_duplicate_rows",
        "Число строк сверх первой в группах, совпавших по всем исходным колонкам.",
    ),
    (
        "Дубликаты",
        "full_duplicate_groups",
        "Число групп из двух и более полностью идентичных строк.",
    ),
    (
        "Дубликаты",
        "business_match_groups",
        "Число групп совпадений по 9 бизнес-полям; это только кандидаты в дубликаты.",
    ),
    (
        "Экстремумы",
        "longest_duration / longest_distance / largest_abs_total_amount",
        "До 10 строк с наибольшей длительностью, расстоянием или модулем total_amount.",
    ),
)


def schema_fingerprint(schema: pa.Schema) -> str:
    """Return the manifest-compatible SHA-256 fingerprint for a Parquet schema."""
    canonical = "\n".join(f"{field.name}:{field.type}" for field in schema)
    return sha256(canonical.encode("utf-8")).hexdigest()


def validate_source(
    source_path: Path,
    expected_sha256: str,
    expected_schema_fingerprint: str,
    required_columns: Sequence[str],
) -> pa.Schema:
    """Validate the immutable source before loading any data or writing reports."""
    if not source_path.exists():
        raise RuntimeError(f"Source snapshot does not exist: {source_path.as_posix()}")

    actual_sha256 = file_sha256(source_path)
    if actual_sha256 != expected_sha256:
        raise RuntimeError(
            f"Unexpected source SHA-256: {actual_sha256}; expected {expected_sha256}"
        )

    schema = pq.read_schema(source_path)
    actual_fingerprint = schema_fingerprint(schema)
    if actual_fingerprint != expected_schema_fingerprint:
        raise RuntimeError(
            "Unexpected source schema fingerprint: "
            f"{actual_fingerprint}; expected {expected_schema_fingerprint}"
        )

    missing_columns = [name for name in required_columns if name not in schema.names]
    if missing_columns:
        missing = ", ".join(missing_columns)
        raise RuntimeError(f"Source schema is missing required columns: {missing}")

    return schema


def _count_true(mask: pa.Array | pa.ChunkedArray) -> int:
    value = pc.sum(pc.cast(mask, pa.int64())).as_py()
    return int(value or 0)


def _scalar_value(value: pa.Scalar) -> Any:
    if not value.is_valid:
        return None
    result = value.as_py()
    if isinstance(result, datetime):
        return result.isoformat()
    return result


def _quantiles(values: pa.Array | pa.ChunkedArray) -> dict[str, float | None]:
    if pc.count(values).as_py() == 0:
        return {"p50": None, "p95": None, "p99": None, "p99_9": None}
    result = pc.quantile(
        values,
        q=[0.5, 0.95, 0.99, 0.999],
        interpolation="linear",
    ).to_pylist()
    return dict(zip(("p50", "p95", "p99", "p99_9"), result, strict=True))


def _numeric_statistics(values: pa.Array | pa.ChunkedArray) -> dict[str, Any]:
    if pc.count(values).as_py() == 0:
        return {
            "min": None,
            "mean": None,
            "max": None,
            "negative_count": 0,
            "zero_count": 0,
            **_quantiles(values),
        }
    return {
        "min": _scalar_value(pc.min(values)),
        "mean": _scalar_value(pc.mean(values)),
        "max": _scalar_value(pc.max(values)),
        "negative_count": _count_true(pc.less(values, 0)),
        "zero_count": _count_true(pc.equal(values, 0)),
        **_quantiles(values),
    }


def _duration_statistics(values: pa.Array | pa.ChunkedArray) -> dict[str, Any]:
    if pc.count(values).as_py() == 0:
        return {"min": None, "mean": None, "max": None, **_quantiles(values)}
    return {
        "min": _scalar_value(pc.min(values)),
        "mean": _scalar_value(pc.mean(values)),
        "max": _scalar_value(pc.max(values)),
        **_quantiles(values),
    }


def _grouped_row_counts(table: pa.Table, keys: Sequence[str]) -> pa.Table:
    selected = table.select(keys)
    marker = pa.array(bytearray([1]) * table.num_rows, type=pa.int8())
    selected = selected.append_column(_ROW_MARKER, marker)
    return selected.group_by(list(keys)).aggregate([(_ROW_MARKER, "sum")])


def _payment_type_sort_key(value: Any) -> tuple[bool, float]:
    return value is None, 0.0 if value is None else float(value)


def _payment_type_dictionary(counts: Mapping[Any, int | float]) -> dict[str, int | float]:
    ordered: dict[str, int | float] = {}
    for payment_type in sorted(counts, key=_payment_type_sort_key):
        key = "null" if payment_type is None else str(payment_type)
        ordered[key] = counts[payment_type]
    return ordered


def _counts_by_payment_type(table: pa.Table) -> dict[Any, int]:
    if table.num_rows == 0:
        return {}
    grouped = _grouped_row_counts(table, ["payment_type"])
    count_column = grouped.column(grouped.num_columns - 1).to_pylist()
    return dict(zip(grouped.column("payment_type").to_pylist(), count_column, strict=True))


def _passenger_count_statistics(table: pa.Table) -> dict[str, Any]:
    all_counts = _counts_by_payment_type(table)
    null_rows = table.filter(pc.is_null(table.column("passenger_count")))
    null_counts = _counts_by_payment_type(null_rows)
    null_by_payment_type = {
        payment_type: int(null_counts.get(payment_type, 0)) for payment_type in all_counts
    }
    null_percent_by_payment_type = {
        payment_type: 100.0 * null_by_payment_type[payment_type] / count
        for payment_type, count in all_counts.items()
    }
    return {
        "null_total": _count_true(pc.is_null(table.column("passenger_count"))),
        "null_by_payment_type": _payment_type_dictionary(null_by_payment_type),
        "null_percent_by_payment_type": _payment_type_dictionary(
            null_percent_by_payment_type
        ),
    }


def _duplicate_statistics(table: pa.Table) -> dict[str, int]:
    full_groups = _grouped_row_counts(table, table.column_names)
    full_counts = full_groups.column(full_groups.num_columns - 1)
    full_duplicate_rows = table.num_rows - full_groups.num_rows
    full_duplicate_groups = _count_true(pc.greater(full_counts, 1))
    del full_counts, full_groups

    business_groups = _grouped_row_counts(table, BUSINESS_MATCH_COLUMNS)
    business_counts = business_groups.column(business_groups.num_columns - 1)
    return {
        "full_duplicate_rows": full_duplicate_rows,
        "full_duplicate_groups": full_duplicate_groups,
        "business_match_groups": _count_true(pc.greater(business_counts, 1)),
    }


def _record_value(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()
    return value


def _extreme_records(
    table: pa.Table,
    metric_name: str,
    *,
    include_duration: bool = False,
) -> list[dict[str, Any]]:
    filtered = table.filter(pc.is_valid(table.column(metric_name)))
    sorted_table = filtered.sort_by(
        [(metric_name, "descending"), ("tpep_pickup_datetime", "ascending")]
    ).slice(0, 10)
    fields = (*EXTREME_COLUMNS, "duration_seconds") if include_duration else EXTREME_COLUMNS
    rows = sorted_table.select(fields).to_pylist()
    return [{name: _record_value(row[name]) for name in fields} for row in rows]


def _extreme_statistics(
    table: pa.Table,
    duration_seconds: pa.ChunkedArray,
) -> dict[str, Any]:
    with_duration = table.append_column("duration_seconds", duration_seconds)
    absolute_total = pc.abs(table.column("total_amount"))
    with_absolute_total = table.append_column("_absolute_total_amount", absolute_total)
    return {
        "longest_duration": _extreme_records(
            with_duration,
            "duration_seconds",
            include_duration=True,
        ),
        "longest_distance": _extreme_records(table, "trip_distance"),
        "largest_abs_total_amount": _extreme_records(
            with_absolute_total,
            "_absolute_total_amount",
        ),
    }


def profile_table(table: pa.Table, manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Calculate the approved Stage 0 profiling metrics for an already validated table."""
    row_count = table.num_rows
    schema_rows = []
    for field in table.schema:
        null_count = _count_true(pc.is_null(table.column(field.name)))
        schema_rows.append(
            {
                "name": field.name,
                "type": str(field.type),
                "null_count": null_count,
                "null_percent": 100.0 * null_count / row_count if row_count else 0.0,
            }
        )

    pickup = table.column("tpep_pickup_datetime")
    dropoff = table.column("tpep_dropoff_datetime")
    duration_seconds = pc.divide(
        pc.cast(pc.subtract(dropoff, pickup), pa.int64()),
        1_000_000.0,
    )
    pickup_type = pickup.type
    outside_period = pc.or_(
        pc.less(pickup, pa.scalar(PERIOD_START, type=pickup_type)),
        pc.greater_equal(pickup, pa.scalar(PERIOD_END, type=pickup_type)),
    )
    dropoff_before_pickup = pc.less(dropoff, pickup)

    total_amount = table.column("total_amount")
    negative_total_rows = table.filter(pc.less(total_amount, 0))
    total_amount_statistics = _numeric_statistics(total_amount)
    total_amount_statistics["negative_by_payment_type"] = _payment_type_dictionary(
        _counts_by_payment_type(negative_total_rows)
    )

    return {
        "source": {
            "source_id": manifest["source_id"],
            "period": manifest["source_version_or_period"],
            "file_name": manifest["file_name"],
            "sha256": manifest["sha256"],
            "schema_fingerprint": manifest["schema_fingerprint"],
            "pyarrow_version": pa.__version__,
            "row_count": row_count,
            "column_count": table.num_columns,
        },
        "schema": schema_rows,
        "temporal": {
            "pickup_min": _scalar_value(pc.min(pickup)),
            "pickup_max": _scalar_value(pc.max(pickup)),
            "dropoff_min": _scalar_value(pc.min(dropoff)),
            "dropoff_max": _scalar_value(pc.max(dropoff)),
            "pickup_outside_january_2024": _count_true(outside_period),
            "dropoff_before_pickup": _count_true(dropoff_before_pickup),
            "duration_seconds": _duration_statistics(duration_seconds),
        },
        "trip_distance": _numeric_statistics(table.column("trip_distance")),
        "total_amount": total_amount_statistics,
        "passenger_count": _passenger_count_statistics(table),
        "duplicates": _duplicate_statistics(table),
        "extreme": _extreme_statistics(table, duration_seconds),
    }


def _display(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)


def _metric_table(title: str, metrics: Mapping[str, Any]) -> list[str]:
    lines = [f"### {title}", "", "| Метрика | Значение |", "|---|---:|"]
    lines.extend(f"| `{name}` | {_display(value)} |" for name, value in metrics.items())
    lines.append("")
    return lines


def _extreme_table(title: str, rows: Sequence[Mapping[str, Any]]) -> list[str]:
    lines = [f"### {title}", ""]
    if not rows:
        return [*lines, "Строки отсутствуют.", ""]
    fields = list(rows[0])
    lines.extend(
        [
            "| " + " | ".join(fields) + " |",
            "|" + "|".join("---" for _ in fields) + "|",
        ]
    )
    for row in rows:
        lines.append("| " + " | ".join(_display(row[field]) for field in fields) + " |")
    lines.append("")
    return lines


def render_markdown(profile: Mapping[str, Any]) -> str:
    """Render a deterministic human-readable report from the JSON profile structure."""
    source = profile["source"]
    temporal = profile["temporal"]
    passenger_count = profile["passenger_count"]
    duplicates = profile["duplicates"]
    column_descriptions = dict(COLUMN_DESCRIPTIONS)
    lines = [
        "# Profiling NYC TLC Yellow Taxi — 2024-01",
        "",
        "## Snapshot",
        "",
        "| Параметр | Значение |",
        "|---|---|",
        f"| Source ID | `{source['source_id']}` |",
        f"| Период | `{source['period']}` |",
        f"| Файл | `{source['file_name']}` |",
        f"| SHA-256 | `{source['sha256']}` |",
        f"| Schema fingerprint | `{source['schema_fingerprint']}` |",
        f"| PyArrow | `{source['pyarrow_version']}` |",
        f"| Строк | {source['row_count']} |",
        f"| Колонок | {source['column_count']} |",
        "",
        "## Описание колонок источника",
        "",
        "| Колонка | Тип | Описание |",
        "|---|---|---|",
    ]
    lines.extend(
        f"| `{field['name']}` | `{field['type']}` | "
        f"{column_descriptions[field['name']]} |"
        for field in profile["schema"]
    )
    lines.extend(
        [
            "",
            "Описания переведены по [официальному Yellow Taxi Data Dictionary]"
            f"({DATA_DICTIONARY_URL}), редакция от 18 марта 2025 года. Коды и допустимость "
            "значений для snapshot 2024-01 должны быть явно закреплены в будущей canonical "
            "schema; эта таблица сама по себе не задаёт правила качества.",
            "",
            "## Как читать метрики",
            "",
            "| Раздел | Метрика | Что означает |",
            "|---|---|---|",
        ]
    )
    lines.extend(
        f"| {section} | `{metric}` | {description} |"
        for section, metric, description in METRIC_DESCRIPTIONS
    )
    lines.extend(
        [
            "",
            "## Схема и пропуски",
            "",
            "| Колонка | Тип | NULL | NULL, % |",
            "|---|---|---:|---:|",
        ]
    )
    for field in profile["schema"]:
        lines.append(
            f"| `{field['name']}` | `{field['type']}` | {field['null_count']} | "
            f"{_display(field['null_percent'])} |"
        )
    lines.append("")

    temporal_summary = {
        "pickup_min": temporal["pickup_min"],
        "pickup_max": temporal["pickup_max"],
        "dropoff_min": temporal["dropoff_min"],
        "dropoff_max": temporal["dropoff_max"],
        "pickup_outside_january_2024": temporal["pickup_outside_january_2024"],
        "dropoff_before_pickup": temporal["dropoff_before_pickup"],
    }
    lines.extend(_metric_table("Временные границы", temporal_summary))
    lines.extend(_metric_table("Длительность поездки, секунды", temporal["duration_seconds"]))
    lines.extend(_metric_table("Расстояние поездки", profile["trip_distance"]))
    total_without_groups = {
        key: value
        for key, value in profile["total_amount"].items()
        if key != "negative_by_payment_type"
    }
    lines.extend(_metric_table("Итоговая сумма", total_without_groups))
    lines.extend(
        _metric_table(
            "Отрицательная итоговая сумма по способу оплаты",
            profile["total_amount"]["negative_by_payment_type"],
        )
    )
    lines.extend(
        _metric_table(
            "NULL passenger_count",
            {"null_total": passenger_count["null_total"]},
        )
    )
    lines.extend(
        _metric_table(
            "NULL passenger_count по способу оплаты",
            passenger_count["null_by_payment_type"],
        )
    )
    lines.extend(
        _metric_table(
            "Доля NULL passenger_count по способу оплаты, %",
            passenger_count["null_percent_by_payment_type"],
        )
    )
    lines.extend(_metric_table("Кандидаты в дубликаты", duplicates))

    lines.extend(["## Обнаруженные отклонения", ""])
    deviations = [
        (
            temporal["pickup_outside_january_2024"],
            "pickup timestamp вне января 2024",
        ),
        (temporal["dropoff_before_pickup"], "высадок раньше посадки"),
        (profile["trip_distance"]["negative_count"], "отрицательных расстояний"),
        (profile["total_amount"]["negative_count"], "отрицательных итоговых сумм"),
        (passenger_count["null_total"], "строк с NULL passenger_count"),
        (duplicates["full_duplicate_groups"], "групп полных дубликатов"),
        (duplicates["business_match_groups"], "групп совпадений по бизнес-полям"),
    ]
    for count, description in deviations:
        lines.append(f"- {count} {description}.")
    lines.append("")

    lines.extend(["## Экстремальные строки", ""])
    lines.extend(
        _extreme_table(
            "Наибольшая длительность",
            profile["extreme"]["longest_duration"],
        )
    )
    lines.extend(
        _extreme_table(
            "Наибольшее расстояние",
            profile["extreme"]["longest_distance"],
        )
    )
    lines.extend(
        _extreme_table(
            "Наибольшая абсолютная итоговая сумма",
            profile["extreme"]["largest_abs_total_amount"],
        )
    )

    lines.extend(
        [
            "## Факты и предварительные рекомендации",
            "",
            "### Факты",
            "",
            "- Значения выше рассчитаны непосредственно из зафиксированного source snapshot.",
            "- Совпадение бизнес-полей означает только кандидата в дубликаты, а не доказанный дубль.",
            "- Profiling не удаляет и не исправляет данные.",
            "",
            "### Предварительные рекомендации",
            "",
            "- Явно определить правила допустимости времени, расстояния и денежных значений.",
            "- Разделить обязательные поля и поля, для которых допустим NULL.",
            "- Не удалять кандидатов в дубликаты до утверждения идентичности записи и ADR.",
            "",
            "## Вопросы для canonical schema",
            "",
            "1. Какие временные границы и длительности считаются допустимыми?",
            "2. Как обрабатывать отрицательные и нулевые расстояния и суммы?",
            "3. Допустим ли NULL в `passenger_count`, и как он влияет на будущие продукты?",
            "4. Как отличать повторную поставку записи от разных поездок с одинаковыми полями?",
            "5. Какие исходные типы и имена должны стать каноническими?",
            "",
        ]
    )
    return "\n".join(lines)


def generate_reports(
    source_path: Path,
    manifest_path: Path,
    output_json: Path,
    output_md: Path,
    required_columns: Sequence[str] = REQUIRED_COLUMNS,
) -> dict[str, Any]:
    """Validate a source, calculate its profile and write both approved reports."""
    if not source_path.exists():
        raise RuntimeError(f"Source snapshot does not exist: {source_path.as_posix()}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    validate_source(
        source_path,
        manifest["sha256"],
        manifest["schema_fingerprint"],
        required_columns,
    )
    table = pq.read_table(source_path)
    profile = profile_table(table, manifest)
    json_content = json.dumps(profile, ensure_ascii=False, indent=2) + "\n"
    markdown_content = render_markdown(profile)

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json_content, encoding="utf-8")
    output_md.write_text(markdown_content, encoding="utf-8")
    return profile


def main() -> None:
    """Create deterministic profiling reports for the fixed Stage 0 snapshot."""
    profile = generate_reports(SOURCE_PATH, MANIFEST_PATH, OUTPUT_JSON, OUTPUT_MD)
    print(f"source: {SOURCE_PATH.as_posix()}")
    print(f"rows: {profile['source']['row_count']}")
    print(f"columns: {profile['source']['column_count']}")
    print(f"json: {OUTPUT_JSON.as_posix()}")
    print(f"markdown: {OUTPUT_MD.as_posix()}")


if __name__ == "__main__":
    main()

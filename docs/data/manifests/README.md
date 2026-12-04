# Source manifests

This directory records immutable metadata for the NYC TLC source snapshots used by UrbanFlow.

Download commands, required local paths and SHA-256 verification are documented in the
[local development runbook](../../runbooks/local-development.md).

## Parquet reader

PyArrow 26.0.1 is the smallest suitable tool for the current task: `pyarrow.parquet.read_schema`
reads the Parquet schema directly, without introducing the DuckDB SQL engine or the pandas or
Polars dataframe frameworks. Fastparquet can also read Parquet metadata, but PyArrow 26.0.1 was
selected and pinned by the project owner.

## Schema fingerprints

Each fingerprint is a lowercase SHA-256 hex digest of a deterministic UTF-8 representation:

- Parquet: `sha256("\n".join(f"{field.name}:{field.type}" for field in read_schema(path)))`.
- CSV: `sha256(first_line.rstrip("\r\n"))`.
- ZIP: `sha256("\n".join(archive_names_in_stored_order))`.

The representation is encoded as UTF-8 immediately before hashing. The Parquet representation
depends on the PyArrow 26.0.1 field type rendering and must be recalculated with that version.

## Recalculate fingerprints

Run these commands from the repository root with the project virtual environment activated.

Parquet:

```bash
python -c "import hashlib, pyarrow.parquet as pq; s=pq.read_schema('downloads/nyc_tlc/2024-01/yellow_tripdata_2024-01.parquet'); c='\n'.join(f'{f.name}:{f.type}' for f in s); print(hashlib.sha256(c.encode()).hexdigest())"
```

Taxi zone lookup CSV:

```bash
python -c "import hashlib; p='downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zone_lookup.csv'; f=open(p, encoding='utf-8', newline=''); h=f.readline().rstrip('\r\n'); f.close(); print(hashlib.sha256(h.encode()).hexdigest())"
```

Taxi zones ZIP:

```bash
python -c "import hashlib, zipfile; p='downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zones.zip'; z=zipfile.ZipFile(p); n=z.namelist(); z.close(); print(hashlib.sha256('\n'.join(n).encode()).hexdigest())"
```

The printed values must match `schema_fingerprint` in the corresponding JSON manifest.

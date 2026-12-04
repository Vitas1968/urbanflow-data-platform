# Reproducible source samples

This directory records recipes and observed metadata for reproducible samples derived from
immutable source snapshots. Generated sample files are local artifacts under `data/samples/` and
are intentionally excluded from Git.

The current Stage 0 sample is generated with:

```bash
python -m urbanflow.sample
```

Its selection rule and expected metadata are recorded in
[the Yellow Taxi sample manifest](yellow_tripdata_2024-01-19.json).

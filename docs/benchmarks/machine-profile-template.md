# Baseline machine profile

- Profile version: 1
- Recorded at: 2026-11-24T12:04:14+07:00
- Operating system: Microsoft Windows 11 Pro 10.0.26200, 64-bit
- Git commit: not available; the repository has no commits yet

## CPU

- Model: AMD Ryzen 9 5900HS with Radeon Graphics
- Physical cores: 8
- Logical processors: 16

## Memory

- Installed RAM: 16 GiB installed (15.4 GiB available to Windows), 2 x 8 GiB at 4266 MT/s
- Memory limit for containers: not measured; the Docker Desktop engine was not running

## Storage

- Disk model and type: WDC PC SN530 SDBPTPZ-1T00-1002, NVMe SSD
- Filesystem: NTFS
- Total capacity: 953.9 GiB physical; 952.1 GiB formatted across C: and D:
- Free space before benchmark: 503.0 GiB total (352.9 GiB on C:, 150.1 GiB on D:)

## Runtime

- Python: 3.13.5
- Java: Eclipse Temurin OpenJDK 21.0.12.1 LTS, 64-bit
- Docker: CLI 28.3.3; Docker Desktop engine was not running
- Spark: not available; `spark-submit` was not found
- Power mode: `Моя настраиваемая схема 1` (`9e6b96ca-d0b9-478d-bfe6-00678810a77f`)

## Benchmark constraints

- Processes running in parallel: not recorded; capture immediately before each benchmark
- Dataset and record count: not selected; specify in each benchmark manifest
- Cold or warm run: not selected; specify for each benchmark run
- Known limitations: shared interactive laptop; 16 GiB RAM; Docker memory limit is unknown; Spark is not installed; laptop thermal behaviour has not been measured

## Relationship to resource budgets

This profile records available host capacity and benchmark conditions. It does not define a
workload resource budget. Each mandatory local runtime profile receives a separate versioned
budget only after a baseline run; that budget references this machine-profile version and records
configured CPU, RAM and storage limits, measured peaks, safety reserve, and behaviour on
exceedance.

No per-profile resource budget has been established yet because the corresponding workloads and
baseline measurements do not exist.

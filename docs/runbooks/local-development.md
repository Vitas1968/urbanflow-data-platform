# Локальный запуск UrbanFlow

Этот runbook описывает только уже существующий локальный сценарий проекта. Он расширяется по мере
появления новых компонентов. Сейчас для запуска базового Python-пакета Docker, PostgreSQL и
исходные данные не требуются. Исходные данные нужны перед созданием sample и profiling.

Все команды выполняются из корня репозитория.

## Требования

- Python 3.11–3.13;
- Git;
- `curl` и доступ в интернет — только для загрузки исходных данных.

Docker потребуется на следующих этапах и в текущий сценарий не входит.

## 1. Подготовить Python-окружение

Создать виртуальное окружение и установить проект с development-зависимостями:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

В Git Bash виртуальное окружение активируется так:

```bash
source .venv/Scripts/activate
```

## 2. Запустить текущий baseline

```bash
urbanflow
```

Ожидаемый результат:

```text
UrbanFlow Data Platform 0.1.0 - foundation
```

Для этого запуска исходные данные не нужны.

Проверки проекта выполняет владелец локального стенда:

```bash
ruff check .
pytest
```

## 3. Подготовить исходные данные для sample и profiling

Этот шаг нужен перед работами с данными, но не перед запуском `urbanflow`, Ruff или unit-тестов,
которые не обращаются к исходным snapshots.

Метаданные, официальные URL, размеры и контрольные суммы находятся в
[source manifests](../data/manifests/README.md). Файлы сохраняются в локальный каталог
`downloads/`, который исключён из Git.

Команды для Git Bash:

```bash
mkdir -p downloads/nyc_tlc/2024-01
mkdir -p downloads/nyc_tlc/taxi_zones/2026-12-04

curl -L --fail \
  -o downloads/nyc_tlc/2024-01/yellow_tripdata_2024-01.parquet \
  https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet

curl -L --fail \
  -o downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zone_lookup.csv \
  https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv

curl -L --fail \
  -o downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zones.zip \
  https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip
```

После загрузки должны существовать файлы:

```text
downloads/nyc_tlc/2024-01/yellow_tripdata_2024-01.parquet
downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zone_lookup.csv
downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zones.zip
```

## 4. Проверить исходные файлы

В Git Bash:

```bash
sha256sum \
  downloads/nyc_tlc/2024-01/yellow_tripdata_2024-01.parquet \
  downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zone_lookup.csv \
  downloads/nyc_tlc/taxi_zones/2026-12-04/taxi_zones.zip
```

Ожидаемые SHA-256:

```text
c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510  yellow_tripdata_2024-01.parquet
1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed  taxi_zone_lookup.csv
f6d711917bb4340f8f644d5366c51665489eb2d426dd1a4a55677721ae5adf17  taxi_zones.zip
```

Если хотя бы одна сумма отличается, файл нельзя использовать: удалите только этот файл, скачайте
его повторно по URL из соответствующего manifest и снова проверьте SHA-256.

Команды проверки schema fingerprints приведены в
[README каталога manifests](../data/manifests/README.md).

## 5. Создать воспроизводимый sample

Для Stage 0 используется полный день 19 января 2024 года. Это 95 951 строка — день, близкий к
среднему дневному объёму выбранного месяца. Генератор сначала проверяет SHA-256 исходного Parquet,
затем выбирает полуинтервал `2024-01-19 00:00:00 <= tpep_pickup_datetime < 2024-01-20 00:00:00`.

```bash
python -m urbanflow.sample
```

Ожидаемый результат:

```text
output: data/samples/yellow_tripdata_2024-01-19.parquet
rows: 95951
columns: 19
bytes: 1974470
sha256: 647d766df055a57a38051f6bf919a80037fe54e553f5bd02d073cf7e58008ba4
```

Рецепт и зафиксированные метаданные находятся в
[sample manifest](../data/samples/yellow_tripdata_2024-01-19.json). Сам файл sample является
локальным генерируемым артефактом и не добавляется в Git.

## Восстановление после нового клонирования

Каталог `downloads/` намеренно не входит в репозиторий. После нового клонирования:

1. заново подготовьте Python-окружение;
2. повторите загрузку исходных данных, если планируется sample или profiling;
3. обязательно сравните SHA-256 с manifests;
4. повторно создайте sample командой `python -m urbanflow.sample`, если он нужен;
5. не добавляйте исходные и сгенерированные файлы в Git.

## Пока не реализовано

На текущем этапе отсутствуют команды profiling, загрузки в PostgreSQL и запуска batch pipeline.
Они будут добавлены в этот runbook только после появления соответствующего кода и проверенного
сценария. Наличие целевых компонентов в архитектурных документах не означает, что их уже можно
запускать.

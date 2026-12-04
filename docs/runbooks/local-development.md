# Локальный запуск UrbanFlow

Этот runbook описывает только уже существующий локальный сценарий проекта. Он расширяется по мере
появления новых компонентов. Сейчас для запуска базового Python-пакета Docker, PostgreSQL и
исходные данные не требуются. Исходные данные нужны перед созданием sample и profiling.

Все команды выполняются из корня репозитория.

## Требования

- Python 3.11–3.13;
- Git;
- `curl` и доступ в интернет — только для загрузки исходных данных;
- PostgreSQL 18.x — только для SQL-практики из раздела 6.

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

## 6. Локальная PostgreSQL-база для SQL-практики

Учебная база `urbanflow_learning` со схемой `learning` не является canonical storage UrbanFlow:
это локальный тренажёр для SQL. Скрипты не удаляют существующие базы и таблицы; повторная
загрузка перезаписывает строки через `TRUNCATE`, а не дублирует их.

Требуется запущенный PostgreSQL 18.x и рабочее подключение пользователем `postgres` к служебной
БД `postgres`. Пароль передаётся при подключении и в репозиторий не сохраняется.

### 6.1 Создать базу и таблицы

```powershell
psql -U postgres -d postgres -c "CREATE DATABASE urbanflow_learning;"
psql -U postgres -d urbanflow_learning -f sql/0001_create_schema.sql
psql -U postgres -d urbanflow_learning -f sql/0002_create_tables.sql
```

`CREATE DATABASE` нельзя выполнять внутри транзакции; при повторном запуске команда завершится
ошибкой «database already exists» — это ожидаемо, база не удаляется. Если база уже создана,
этот шаг пропускается.

### 6.2 Экспортировать sample в CSV

```bash
python -m urbanflow.sample_export
```

Создаёт `data/samples/yellow_tripdata_2024-01-19.csv`: 95 951 строка, 19 колонок, `NULL` — пустое
поле. Экспорт механический: только snake_case имён колонок, без очистки и валидации данных.

### 6.3 Загрузить данные

```bash
psql -U postgres -d urbanflow_learning -f sql/load_yellow_trips.sql
psql -U postgres -d urbanflow_learning -f sql/load_taxi_zones.sql
```

`\copy` читает файлы на клиентской машине, поэтому команды выполняются из корня репозитория.

### 6.4 Проверить результат

```bash
psql -U postgres -d urbanflow_learning -c "SELECT version();"
psql -U postgres -d urbanflow_learning -c "SELECT count(*) FROM learning.yellow_trips;"
psql -U postgres -d urbanflow_learning -c "SELECT count(*) FROM learning.taxi_zones;"
psql -U postgres -d urbanflow_learning -c "SELECT min(tpep_pickup_datetime), max(tpep_pickup_datetime) FROM learning.yellow_trips;"
```

Ожидаемые результаты:

- `version()` — содержит `18.3`;
- поездки — `95951`;
- зоны — по фактическому CSV (265 строк);
- min/max `tpep_pickup_datetime` — внутри `2024-01-19`;
- повторный запуск загрузки не увеличивает количество строк.

Учебные SQL-задания находятся в [sql/exercises/01-sql-basics.md](../../sql/exercises/01-sql-basics.md).

## 7. Выполнить profiling полного snapshot

Profiling читает полный Yellow Taxi snapshot за январь 2024 года. Перед вычислениями команда
сверяет SHA-256, schema fingerprint и наличие обязательных колонок с manifest. Она не очищает,
не исправляет и не удаляет исходные строки.

Требуется исходный Parquet из раздела 3 с контрольной суммой из раздела 4. Запуск выполняет
владелец локального стенда:

```bash
python -m urbanflow.profiling
```

Ожидаемый вывод содержит путь к исходному snapshot, фактическое число строк, `19` колонок и пути
к двум созданным отчётам. Число строк заранее не зашито в код и определяется полным snapshot.

После успешного запуска создаются два детерминированных отчёта:

```text
docs/data/profiling/nyc_tlc_yellow_trip_2024-01.json
docs/data/profiling/nyc_tlc_yellow_trip_2024-01.md
```

JSON предназначен для автоматических проверок и следующего шага проектирования canonical schema.
Markdown содержит те же факты в читаемом виде: схему и NULL, временные границы, распределения,
аномалии, кандидатов в дубликаты и экстремальные строки. Совпадение диагностических бизнес-полей
считается только кандидатом в дубликаты и не разрешает автоматическое удаление записей.

Проверки после запуска:

```bash
python -m json.tool docs/data/profiling/nyc_tlc_yellow_trip_2024-01.json
ruff check src/urbanflow/profiling.py tests/unit/test_profiling.py
pytest tests/unit/test_profiling.py
```

Для проверки воспроизводимости повторите `python -m urbanflow.profiling` и сравните SHA-256 обоих
отчётов до и после повторного запуска: суммы не должны измениться.

## Восстановление после нового клонирования

Каталог `downloads/` намеренно не входит в репозиторий. После нового клонирования:

1. заново подготовьте Python-окружение;
2. повторите загрузку исходных данных, если планируется sample или profiling;
3. обязательно сравните SHA-256 с manifests;
4. повторно создайте sample командой `python -m urbanflow.sample`, если он нужен;
5. не добавляйте исходные и сгенерированные файлы в Git.

## Пока не реализовано

На текущем этапе отсутствует команда запуска batch pipeline. Она будет добавлена в этот runbook
только после появления соответствующего кода и проверенного сценария. Наличие целевых компонентов
в архитектурных документах не означает, что их уже можно запускать.

# UrbanFlow — Canonical Trip Schema

## 1. Статус и основание

| Параметр | Значение |
|---|---|
| Версия | `v0.1` |
| Статус | `draft` |
| Data product | `trip_facts` |
| Основание | [Profiling NYC TLC Yellow Taxi — 2024-01](../docs/data/profiling/nyc_tlc_yellow_trip_2024-01.md) и [машинный JSON](../docs/data/profiling/nyc_tlc_yellow_trip_2024-01.json) |
| Source snapshot SHA-256 | `c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510` |

Это draft-контракт версии `v0.1`. Машинная YAML/JSON-схема и ADR модели идентичности
`event_id`/`source_record_id` создаются отдельными задачами.

## 2. Grain

Одна строка `trip_facts` представляет одну зарегистрированную поездку. Канонический продукт
предназначен для слоя Silver/Iceberg.

## 3. Исходная схема TLC (as-is)

Имена и физические типы ниже прочитаны из Parquet snapshot без переименования.

| Исходная колонка | Arrow-тип |
|---|---|
| `VendorID` | `int32` |
| `tpep_pickup_datetime` | `timestamp[us]` |
| `tpep_dropoff_datetime` | `timestamp[us]` |
| `passenger_count` | `int64` |
| `trip_distance` | `double` |
| `RatecodeID` | `int64` |
| `store_and_fwd_flag` | `large_string` |
| `PULocationID` | `int32` |
| `DOLocationID` | `int32` |
| `payment_type` | `int64` |
| `fare_amount` | `double` |
| `extra` | `double` |
| `mta_tax` | `double` |
| `tip_amount` | `double` |
| `tolls_amount` | `double` |
| `improvement_surcharge` | `double` |
| `total_amount` | `double` |
| `congestion_surcharge` | `double` |
| `Airport_fee` | `double` |

## 4. Канонические технические поля

| Поле | Тип | Nullability | Временная зона | Семантика |
|---|---|---|---|---|
| `event_id` | `string` | required | не применимо | Технический идентификатор события; алгоритм формирования определяется отдельным ADR. |
| `source_record_id` | `string` | required | не применимо | Идентификатор записи внутри источника; алгоритм формирования определяется отдельным ADR. |
| `source` | `string` | required | не применимо | Код источника; для этого контракта — `nyc_tlc_yellow_trip`. |
| `source_file` | `string` | required | не применимо | Имя или логический путь исходного файла. |
| `source_file_checksum` | `string` | required | не применимо | SHA-256 исходного файла. |
| `schema_version` | `string` | required | не применимо | Версия применённого контракта. |
| `event_time` | `timestamp` | required | `UTC` | Время посадки, нормализованное в UTC. |
| `processing_time` | `timestamp` | required | `UTC` | Время обработки записи. |
| `ingested_at` | `timestamp` | required | `UTC` | Время загрузки записи в платформу. |
| `pipeline_run_id` | `string` | required | не применимо | Идентификатор запуска pipeline. |
| `business_fingerprint` | `string` | nullable | не применимо | Диагностический отпечаток бизнес-полей, не авторитетный ключ. |
| `business_fingerprint_version` | `string` | nullable | не применимо | Версия алгоритма и состава полей отпечатка. |

`event_id` и `source_record_id` обязательны в целевой канонической записи, но алгоритмы их
формирования этот draft не определяет.

## 5. Канонические бизнес-поля и mapping

| Каноническое поле | Исходное поле | Тип | Nullability | Временная зона | Семантика |
|---|---|---|---|---|---|
| `vendor_id` | `VendorID` | `integer` | required | не применимо | Код поставщика TPEP, передавшего запись о поездке. |
| `pickup_datetime` | `tpep_pickup_datetime` | `timestamp` | required | `America/New_York` в источнике; `UTC` в Silver | Дата и время включения таксометра — начало поездки. |
| `dropoff_datetime` | `tpep_dropoff_datetime` | `timestamp` | required | `America/New_York` в источнике; `UTC` в Silver | Дата и время выключения таксометра — окончание поездки. |
| `passenger_count` | `passenger_count` | `bigint` | nullable | не применимо | Количество пассажиров в автомобиле. |
| `trip_distance` | `trip_distance` | `double precision` | required | не применимо | Пройденное расстояние в милях по показанию таксометра. |
| `ratecode_id` | `RatecodeID` | `bigint` | nullable | не применимо | Код тарифа в конце поездки. |
| `store_and_fwd_flag` | `store_and_fwd_flag` | `text` | nullable | не применимо | Признак отложенной передачи записи: `Y` — хранилась в автомобиле без связи; `N` — передавалась без store-and-forward. |
| `pickup_location_id` | `PULocationID` | `integer` | required | не применимо | TLC Taxi Zone, в которой был включён таксометр. |
| `dropoff_location_id` | `DOLocationID` | `integer` | required | не применимо | TLC Taxi Zone, в которой был выключен таксометр. |
| `payment_type` | `payment_type` | `bigint` | required | не применимо | Код способа оплаты. |
| `fare_amount` | `fare_amount` | `double precision` | required | не применимо | Тариф за время и расстояние, рассчитанный таксометром. |
| `extra` | `extra` | `double precision` | required | не применимо | Дополнительные сборы и надбавки. |
| `mta_tax` | `mta_tax` | `double precision` | required | не применимо | Налог MTA, применяемый для действующего тарифа. |
| `tip_amount` | `tip_amount` | `double precision` | required | не применимо | Чаевые, записанные при оплате картой; наличные чаевые не включены. |
| `tolls_amount` | `tolls_amount` | `double precision` | required | не применимо | Общая сумма дорожных сборов за поездку. |
| `improvement_surcharge` | `improvement_surcharge` | `double precision` | required | не применимо | Improvement surcharge, начисляемый при начале поездки. |
| `total_amount` | `total_amount` | `double precision` | required | не применимо | Общая сумма, начисленная пассажиру; наличные чаевые не включены. |
| `congestion_surcharge` | `congestion_surcharge` | `double precision` | nullable | не применимо | Сумма сбора штата Нью-Йорк за поездку в зоне congestion surcharge. |
| `airport_fee` | `Airport_fee` | `double precision` | nullable | не применимо | Сбор за посадку в аэропортах LaGuardia или John F. Kennedy. |

Коды `ratecode_id` и `payment_type` описаны в profiling-отчёте. Их наблюдаемая связь с
отклонениями не считается доказанной причиной этих отклонений.

## 6. Правила качества данных

| Правило | Измеренный факт для snapshot 2024-01 | Действие | Причина и ограничение |
|---|---|---|---|
| NULL в `passenger_count`, `ratecode_id`, `store_and_fwd_flag`, `congestion_surcharge`, `airport_fee` | В каждой колонке 140 162 NULL (`4.727817%`); NULL `passenger_count` встречается только при `payment_type = 0` | принять | Поля объявлены nullable. Связь с `payment_type` является корреляцией, а не причиной. |
| `dropoff_datetime < pickup_datetime` | 56 строк | quarantine | Причина `dropoff_before_pickup`; исходная запись сохраняется. |
| `pickup_datetime` вне полуинтервала `[2024-01-01, 2024-02-01)` | 18 строк | quarantine | Причина `pickup_outside_snapshot_period`; запись исключается из канонического набора января, но не удаляется. |
| `trip_distance < 0` | 0 строк | quarantine при появлении | Защитный инвариант; текущих нарушений нет. |
| `total_amount < 0` | 35 504 строки: `payment_type` 0 → 2, 1 → 29, 2 → 8 326, 3 → 5 741, 4 → 21 406 | пометить | Причина `negative_total_amount`; запись сохраняется. Значение не считается ни доказанной ошибкой, ни подтверждённым возвратом. |
| `trip_distance = 0` | 60 371 строка | принять | Нулевое значение фиксируется как наблюдаемый факт и само по себе не является основанием для quarantine. |
| `total_amount = 0` | 416 строк | принять | Нулевое значение фиксируется как наблюдаемый факт и само по себе не является основанием для quarantine. |
| Длительность больше `6892.262` секунды | Диагностический порог равен p99.9 snapshot | пометить и принять | Порог snapshot-specific и не является постоянным бизнес-ограничением. |
| `trip_distance > 29.50377` мили | Диагностический порог равен p99.9 snapshot | пометить и принять | Порог snapshot-specific и не является постоянным бизнес-ограничением. |
| `total_amount > 175.7` | Диагностический порог приближён к p99.9 (`175.67754`) snapshot | пометить и принять | Порог snapshot-specific и не является постоянным бизнес-ограничением. |
| Полное совпадение исходных строк | 0 групп и 0 строк сверх первой | принять | Автоматическое удаление не применяется. |
| Совпадение утверждённых бизнес-полей | 0 групп-кандидатов | принять | Совпадение означает только кандидата в дубликаты и не доказывает идентичность поездок. |

Ни одно правило этого контракта не разрешает физическое удаление исходных данных. Превышение
диагностического порога само по себе не ведёт к quarantine или отклонению. Механика записи
диагностических пометок и quarantine реализуется отдельной задачей pipeline.

## 7. Ограничения идентичности

NYC TLC не предоставляет авторитетный уникальный идентификатор поездки. Поэтому:

- семантика и алгоритмы формирования `source_record_id` и `event_id` фиксируются отдельным ADR;
- `business_fingerprint` и `business_fingerprint_version` используются только для диагностики
  вероятных бизнес-дубликатов;
- совпадение бизнес-полей или fingerprint не является основанием для автоматического удаления;
- до утверждения ADR этот документ не определяет техническую дедупликацию.

## 8. Временная семантика

Правила времени следуют разделу [«Временная семантика» NFR](../docs/requirements/non-functional-requirements.md#временная-семантика):

- исходные timestamps NYC TLC интерпретируются в `America/New_York`;
- в каноническом Silver время хранится в `UTC`;
- `event_time` равен времени посадки, нормализованному в `UTC`;
- исходное локальное время сохраняется, когда оно требуется для аудита;
- преобразование должно различать повторяющиеся локальные часы при переходе DST с помощью UTC
  offset и признака `fold` либо эквивалентного механизма;
- правила неоднозначных и отсутствующих DST-интервалов проверяются отдельными contract tests при
  реализации pipeline.

### Границы draft v0.1

Контракт описывает логическую каноническую схему и решения по качеству данных. Он не реализует
Iceberg-таблицу, pipeline, quarantine, преобразование временных зон или PostgreSQL-схему. Эти
компоненты должны использовать данный контракт как вход после появления соответствующих задач.

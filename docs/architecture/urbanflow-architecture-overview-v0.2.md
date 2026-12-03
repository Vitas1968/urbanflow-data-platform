# UrbanFlow Data Platform — Architecture Overview

| Параметр | Значение |
|---|---|
| Версия документа | 0.2 |
| Статус | актуальная целевая архитектура |
| Дата | 2026-12-02 |
| Roadmap | [Master Plan v1.7](../urbanflow-data-platform-master-plan-v1.7.md) |
| Продуктовый scope | [Product Requirements](../requirements/product-requirements.md) |
| Фактическое состояние | [Project Status](../project-status.md) |

[← Data Product Catalog](../data/data-product-catalog.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Non-functional Requirements →](../requirements/non-functional-requirements.md)

## Назначение и границы

Документ определяет архитектурные принципы, целевые компоненты, направления зависимостей и
ответственность компонентов UrbanFlow. Все описанные компоненты являются **целевой архитектурой**,
пока их реализация не подтверждена в Project Status. Документ не дублирует перечень источников,
data product contracts, числовые SLO, учебную программу или критерии приёмки.

Разрешённые данные определяет [Source Catalog](../data/source-catalog.md), логические выходы —
[Data Product Catalog](../data/data-product-catalog.md), измеримые ограничения —
[Non-functional Requirements](../requirements/non-functional-requirements.md), способы проверки —
[Benchmark and Evaluation Protocol](../quality/benchmark-and-evaluation.md).

## Архитектурные принципы

### Immutable Raw

Исходные файлы сохраняются без изменения вместе с checksum и metadata. Любой производный слой можно пересоздать из Raw.

### Один канонический источник истины

Проверенные факты поездок хранятся в Silver/Iceberg. ClickHouse является производным serving layer.

### Batch и streaming сходятся по идентичности события

Одна поездка может быть доставлена batch- и streaming-путём, но не должна быть учтена дважды.

После profiling отдельный ADR утверждает три разных понятия идентичности:

1. `source_record_id` — стабильная идентичность конкретной записи в неизменяемом Raw;
2. `event_id` — авторитетный идентификатор события для схождения batch и streaming;
3. `business_fingerprint` — версионированный диагностический отпечаток канонических бизнес-полей для поиска вероятных дублей, но не ключ автоматического удаления.

Предпочтительный кандидат для `source_record_id` исторического Parquet:

```text
source_type
+ source_file_checksum
+ parquet_row_group_number
+ row_position_inside_row_group
```

Для исторического TLC `event_id` первоначально равен `source_record_id`, если profiling не обнаружит надёжный идентификатор источника. Event Replay Service обязан повторно использовать этот `event_id`. Идентификаторы не пересчитываются из физической раскладки Bronze, Silver или Gold и не меняются после repartition или compaction.

Если источник публикует исправленную версию файла, связь старой и новой версии обрабатывается отдельной supersession/correction policy; записи нельзя молча объединять только по совпадению бизнес-полей.

Целевой end-to-end контракт Portfolio Release 1.0 — **at-least-once delivery с идемпотентной обработкой**, bounded stateful deduplication по `event_id` в streaming и финальной reconciliation в lakehouse. Проект не заявляет exactly-once для всей цепочки. Фактическая семантика producer, Kafka, checkpoint, state store и каждого sink подтверждается ADR и failure tests на этапе 5.

### Предварительное отделено от финального

Streaming обеспечивает оперативность. Batch выполняет reconciliation и формирует воспроизводимый финальный результат.

### Data Quality встроено в pipeline

Проверки начинаются в ingestion, усиливаются перед Silver и блокируют публикацию некорректного Gold.

### Airflow управляет конечными процессами

Airflow оркестрирует ingestion, batch, backfill, reconciliation и maintenance jobs. Долгоживущий streaming job разворачивается и контролируется отдельно.

### Решения подтверждаются benchmark

Partitioning, joins, caching, число Kafka partitions и file sizing выбираются по результатам измерений.

### ML datasets являются версионированными data products

Feature pipeline читает канонический Silver, применяет point-in-time корректные преобразования и публикует неизменяемую версию training dataset. Notebook не должен самостоятельно собирать данные из Raw или повторять бизнес-логику feature pipeline.

### Training и scoring используют общую feature logic

Признаки для обучения и batch inference рассчитываются одним версионированным feature pipeline. Model training является потребителем training dataset, а scoring job — потребителем scoring dataset и model artifact. Это снижает риск training-serving skew и делает prediction воспроизводимой.

### AI работает только с опубликованными продуктами

Knowledge pipeline, retrieval и tools читают версионированные contracts, dataset cards, quality metadata и serving products. Они не обходят governance платформы прямым произвольным доступом к Raw или внутренним служебным данным.

### Evaluations предшествуют автономности

Новые model, prompt, retrieval strategy и tool contract сначала проверяются на версионированном evaluation suite. Сложность agent loop, memory и число tools увеличиваются только после измеренного ограничения более простого workflow.

## Целевая архитектура

```mermaid
flowchart LR
    TLC[NYC TLC files]
    WX[Weather]
    ZONES[Taxi Zones]

    TLC --> ING[Python ingestion]
    WX --> ING
    ZONES --> ING

    ING --> RAW[(Immutable Raw\nMinIO / S3)]

    RAW --> BATCH[Spark Batch]
    RAW --> REPLAY[Event Replay Service]
    REPLAY --> KAFKA[(Kafka)]
    KAFKA --> STREAM[Spark Structured Streaming]

    BATCH --> BRONZE[(Normalized Bronze\nParquet / Iceberg)]
    STREAM --> BRONZE
    BRONZE --> VALIDATE[Validation and canonicalization]

    VALIDATE --> QUARANTINE[(Quarantine)]
    VALIDATE --> SILVER[(Canonical Silver\nIceberg)]

    SILVER --> GOLD[Reproducible Gold jobs]
    SILVER --> FEATURES[Point-in-time feature jobs]
    STREAM --> REALTIME[Provisional realtime aggregates]

    FEATURES --> MLDATA[(Versioned training datasets\nIceberg / Parquet)]
    FEATURES --> MLSCORESET[(Versioned scoring datasets)]
    MLDATA --> MLLEARN[ML learning / baseline training]
    MLLEARN --> MODEL[Versioned baseline model artifact]
    MLSCORESET --> BATCHSCORE[Batch scoring job]
    MODEL --> BATCHSCORE
    BATCHSCORE --> PREDICTIONS[(Demand forecast predictions)]

    GOLD --> CLICKHOUSE[(ClickHouse)]
    REALTIME --> CLICKHOUSE
    PREDICTIONS --> CLICKHOUSE
    CLICKHOUSE --> CONSUMERS[Dashboard / SQL consumers]

    AIRFLOW[Airflow] --> ING
    AIRFLOW --> BATCH
    AIRFLOW --> GOLD
    AIRFLOW --> FEATURES
    AIRFLOW --> BATCHSCORE
    AIRFLOW --> MAINT[Compaction / maintenance]

    ING -. metrics .-> PROM[Prometheus]
    BATCH -. metrics .-> PROM
    STREAM -. metrics .-> PROM
    KAFKA -. exporters .-> PROM
    CLICKHOUSE -. metrics .-> PROM
    PROM --> GRAFANA[Grafana]
```

После Portfolio Release 1.0 платформа расширяется отдельным AI-слоем:

```mermaid
flowchart LR
    DOCS[Contracts / ADR / runbooks] --> KP[Knowledge publishing]
    GOLD[(Gold / quality metadata)] --> TOOLS[Shared read-only data tools]
    CLICKHOUSE[(ClickHouse)] --> TOOLS
    KP --> KSTORE[(Versioned knowledge documents)]
    KSTORE --> RETRIEVAL[Retrieval]
    RETRIEVAL --> ASSISTANT[Grounded Assistant]
    RETRIEVAL --> AGENT[Operations and Analytics Agent]
    ADAPTER[Provider-neutral model adapter] --> ASSISTANT
    ADAPTER --> AGENT
    TOOLS --> ASSISTANT
    TOOLS --> AGENT
    ASSISTANT --> TRACE[(Responses and traces)]
    AGENT --> TRACE
    EVALS[Versioned evaluation cases] --> EVALRUN[Evaluation pipeline]
    ASSISTANT --> EVALRUN
    AGENT --> EVALRUN
    TRACE --> EVALRUN
```

## Ответственность компонентов

| Компонент | Ответственность | Не является |
|---|---|---|
| MinIO / S3 Raw | Неизменяемые исходники | Аналитической БД |
| Kafka | Доставка и временная буферизация событий | Историческим source of truth |
| Spark Batch | Backfill, очистка, joins, финальные расчёты | Serving layer |
| Spark Streaming | Оперативная обработка, windows, watermark | Источником окончательного результата без batch reconciliation |
| Iceberg Silver | Канонические проверенные факты | Пользовательским BI-интерфейсом |
| Gold | Воспроизводимые data products | Архивом исходников |
| ML training/scoring datasets | Версионированные features, labels и splits | Произвольными notebook-выгрузками |
| Baseline batch scoring | Проверка пригодности data platform для ML и публикация predictions | Production online model serving |
| ClickHouse | Быстрые аналитические запросы | Единственным хранилищем результата |
| Airflow | Оркестрация конечных процессов | Process manager для вечного streaming job |
| Prometheus/Grafana | Наблюдаемость и диагностика | Средством исправления данных |
| PostgreSQL | SQL-практика и optional CDC source | Ядром lakehouse |
| AI knowledge documents / retrieval index | Версионированный разрешённый контекст и его производный индекс | Новым источником истины |
| Model adapter | Единый контракт вызова модели, structured output и usage metadata | Местом хранения provider-specific бизнес-логики |
| Grounded Assistant | Ответы с подтверждениями и отказом при недостатке данных | Универсальным экспертом без ограничений |
| UrbanFlow Read-Only Data Tool | Общий валидируемый контракт доступа к данным для assistant и agent | Прямым произвольным SQL-доступом модели |
| Agent runtime и дополнительные read-only tools | Управляемое планирование и детерминированное исполнение разрешённых действий | Автономным оператором инфраструктуры |
| Evaluation pipeline | Regression-проверка качества, безопасности, latency и cost | Заменой production monitoring |

### Границы отказов и восстановления

Ключевые failure modes закрепляются на границах компонентов и проверяются сценариями из NFR и
Delivery Plan:

- недоступность или неполнота источника — manifest/checksum, повторяемый ingestion и quarantine;
- повторная доставка, late event или расхождение batch/stream — `event_id`, state-retention,
  watermark и reconciliation;
- retry/backfill после сбоя batch — идемпотентная публикация и воспроизводимый результат;
- несовместимая схема, compaction или повреждённый snapshot — schema checks, versioned snapshot
  и восстановление из Raw/lakehouse;
- недоступность ClickHouse или превышение resource budget — alert, runbook и восстановление
  serving-слоя из lakehouse;
- timeout модели, пустой retrieval или invalid tool output — deterministic validation, refusal,
  redaction и обязательный human handoff для запрещённого действия.

## Эволюция архитектуры

Компоненты появляются только тогда, когда их требует текущий этап roadmap:

1. Foundation фиксирует границы, contracts и воспроизводимый локальный runtime.
2. Batch MVP создаёт первый end-to-end data flow.
3. Reliable Batch добавляет orchestration, quality и recovery.
4. Spark at Scale добавляет benchmark, skew/shuffle control и единый point-in-time feature pipeline.
5. Streaming Beta вводит event-time обработку и reconciliation.
6. Lakehouse and Operations закрепляет каноническое хранение и эксплуатационные свойства.
7. Release 1.0 публикует завершённую платформу и ML-ready outputs.
8. Release 1.5 добавляет Grounded LLM только поверх опубликованных products.
9. Release 2.0 добавляет read-only agent tools и policy enforcement вне модели.

Изменение component boundaries, source of truth, направления зависимости или обязательного
runtime требует ADR и проверки влияния на профильные документы.

---

[← Data Product Catalog](../data/data-product-catalog.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Non-functional Requirements →](../requirements/non-functional-requirements.md)

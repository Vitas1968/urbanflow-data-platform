# UrbanFlow — Data Product Catalog

| Параметр | Значение |
|---|---|
| Версия | 1.1 |
| Статус | актуальный логический каталог data products |
| Дата | 2026-12-02 |
| Разрешённые входы | [Source Catalog](source-catalog.md) |
| Архитектурные границы | [Architecture Overview](../architecture/urbanflow-architecture-overview-v0.2.md) |

[← Source Catalog](source-catalog.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Architecture Overview →](../architecture/urbanflow-architecture-overview-v0.2.md)

## Назначение

Документ определяет логические data products, их назначение, grain, обязательные свойства и
потребителей. Физические схемы, форматы и имена объектов уточняются этапными контрактами и ADR.
Наличие продукта в каталоге означает требование, а не факт реализации; фактическое состояние
фиксирует [Project Status](../project-status.md).

## Каталог data products

### Канонический факт

`trip_facts` имеет grain «одна зарегистрированная поездка» и хранится в Silver/Iceberg.

Обязательные технические поля:

```text
event_id
source_record_id
source
source_file
source_file_checksum
schema_version
event_time
processing_time
ingested_at
pipeline_run_id
```

`business_fingerprint` и `business_fingerprint_version` могут добавляться как диагностические поля для поиска вероятных бизнес-дубликатов. Они не являются авторитетным ключом и не используются для автоматического удаления записей без отдельного подтверждённого правила.

TLC не предоставляет авторитетный уникальный идентификатор поездки. Семантика
`source_record_id` и `event_id` уточняется после profiling выбранного месяца и фиксируется ADR;
до этого перечень технических полей является требованием целевой канонической модели, а не
описанием готовой схемы источника.

### Финальные витрины

| Data product | Grain | Режим | Назначение |
|---|---|---|---|
| `trips_per_hour` | час × pickup zone | Batch final | Динамика спроса |
| `gross_charged_amount_per_zone` | день × pickup zone | Batch final | Валовая начисленная сумма и средний чек |
| `popular_routes` | день × pickup zone × dropoff zone | Batch final | Популярные направления |
| `average_trip_duration` | час × pickup zone | Batch final | Скорость и длительность |
| `demand_by_weather` | час × zone × weather class | Batch final | Влияние погоды |
| `data_quality_summary` | pipeline run × dataset | Batch final | Качество данных |
| `pipeline_freshness` | pipeline × момент измерения | Operational | Свежесть данных |

### Оперативные витрины

| Data product | Grain | Статус |
|---|---|---|
| `realtime_demand_5m` | окно 5 минут × zone | Предварительный до закрытия watermark |
| `realtime_gross_charged_amount_15m` | окно 15 минут × zone | Предварительный до reconciliation |
| `stream_health` | consumer group × момент измерения | Технический operational product |

Streaming-витрины оптимизированы для оперативности. Финальный batch-процесс сверяет и переиздаёт закрытые периоды.

### Финансовая семантика

`gross_charged_amount` рассчитывается из `total_amount` завершённых поездок по правилам
версионированного контракта. Это валовая начисленная пассажиру сумма, а не чистый доход или
прибыль mobility-компании. Открытые данные не содержат полных наличных чаевых, внутренних
расходов, выплат водителям, комиссий, налогов компании и всех возможных корректировок. Поэтому
названия `revenue`, `income` и `profit` без этого уточнения в data products не используются.

### ML-ready data products

Главный ML data product — набор для обучения модели прогноза спроса на следующий час.

| Data product | Grain | Назначение |
|---|---|---|
| `demand_features_hourly` | `feature_time` × pickup zone | Признаки, доступные на момент прогноза |
| `demand_labels_hourly` | `label_time` × pickup zone | Фактический спрос в прогнозируемом часу |
| `ml_demand_training_set` | dataset version × `feature_time` × zone | Воспроизводимый training dataset |
| `ml_demand_scoring_set` | scoring version × `prediction_time` × zone | Признаки без будущего label для batch inference |
| `demand_forecast_predictions` | model version × `prediction_time` × zone | Версионированный прогноз спроса |

#### Покрытие основного ML-набора

- один неизменный месяц используется для Foundation, profiling и первого Batch MVP;
- предварительная цель Portfolio Release 1.0 — 12 последовательных месяцев TLC для основного
  training dataset;
- достижимость 12 месяцев подтверждается после baseline-прогона первого месяца на контрольной
  машине; изменение цели допускается только через ADR с измерениями;
- 24 месяца являются необязательным расширением для сравнения год к году и более надёжной оценки
  праздничных эффектов.

Двенадцать месяцев дают календарное покрытие для портфельного baseline, но одно наблюдение
каждого ежегодного праздника не доказывает устойчивый праздничный эффект.

### Зафиксированный каталог бизнес-прогнозов

Каталог использует только публичные источники со статусом, зафиксированным в
[Source Catalog](source-catalog.md). Он задаёт последовательность расширений после проверки
demand baseline и не расширяет обязательный критерий готовности Portfolio Release 1.0.

| Приоритет | Сценарий | Результат для бизнеса | Граница применимости и предварительное условие |
|---|---|---|---|
| Обязателен для Release 1.0 | Прогноз спроса | число поездок по зоне посадки на следующий час | Главный ML use case и источник для остальных сценариев. |
| Производный после demand baseline | Вероятные пики и риск перегрузки | зоны и часы с ожидаемым высоким спросом или превышением согласованного порога | Использует опубликованный прогноз спроса; отдельная модель не требуется, пока достаточно согласованного порога. |
| Производный после demand baseline | Нормативная потребность в машинах | план требуемого числа машин по зоне и часу | Детерминированный расчёт из прогноза спроса, длительности поездок и явно заданной целевой метрики обслуживания. Это не фактическое число свободных машин. |
| Следующий ML use case | Прогноз валовой начисленной суммы и среднего чека | ожидаемая сумма `total_amount` по согласованной зоне и периоду | Не является прогнозом прибыли или чистого дохода. Отдельный ML use-case contract фиксирует формулу, grain, horizon, reconciliation, target, datasets и метрики. |
| Экспериментальный ML use case | Прогноз длительности поездки | оценка оборачиваемости транспорта и пропускной способности | Собственный point-in-time contract и метрики после demand baseline. |
| После profiling качества поля | Прогноз пассажиропотока | ожидаемое число пассажиров по зоне и часу | Используется только после проверки качества и полноты `passenger_count`; это не прогноз спроса на неоформленные поездки. |
| Планируемый аналитико-прогнозный сценарий | Потоки маршрутов и рекомендации по перераспределению | ожидаемые направления `pickup → dropoff` и гипотетические зоны, где транспорт стоило бы иметь заранее | Требует достаточной плотности маршрутов и отдельного контракта. Рекомендация не является автоматической командой и не подтверждает реальное положение машин. |
| Планируемый аналитико-прогнозный сценарий | Такси-поток к транспортным хабам | прогноз поездок к/от аэропортов, железнодорожных и автобусных терминалов, паромных причалов | Использует производный версионированный справочник из Taxi Zones и разрешённых источников хабов. Показывает поток такси в зоне хаба, а не пассажиропоток соответствующего транспорта. |
| Сценарный анализ | Влияние погоды | изменение спроса, валовой начисленной суммы и длительности при наблюдавшихся погодных условиях | Исторические наблюдения допустимы для ретроспективной аналитики. Для будущего ML-scoring требуется forecast snapshot, известный не позднее `feature_time`; наблюдаемая постфактум погода его не заменяет. |
| Операционное раннее предупреждение | Аномалия спроса | отклонение фактического спроса от опубликованного прогноза и исторического диапазона | Это detection, а не самостоятельный числовой прогноз. |
| Вне scope публичных источников | Фактическая доступность, время ожидания, отмены, невыполненный спрос и прибыль | — | Не заявляются как измеримые результаты: для них требуются закрытые dispatch, request, cost или GPS-данные. |

Первоначальные группы признаков:

- обязательные календарные признаки прогнозируемого локального часа: `local_hour`, `day_of_week`, `is_weekend`;
- `is_holiday` и при обоснованной пользе `holiday_type`, `is_pre_holiday` и `is_post_holiday`: только из версионированного календаря выбранной юрисдикции и только после проверки покрытия исторических данных;
- zone metadata;
- lagged demand за 1, 24 и 168 часов;
- rolling statistics, рассчитанные только по прошлым данным;
- погодный forecast snapshot, доступный не позднее `feature_time`, — только после утверждения
  point-in-time контракта; исторические наблюдения не входят в обязательный baseline как замена
  такого прогноза;
- технические признаки полноты входных данных.

Обязательные поля training dataset:

```text
dataset_version
feature_contract_version
feature_time
label_time
prediction_horizon
entity_id
source_snapshot_id
pipeline_run_id
split
```

Для scoring dataset и predictions дополнительно обязательны:

```text
scoring_version
prediction_time
model_version
prediction_created_at
```

Training dataset публикуется вместе с manifest, содержащим:

- границы train/validation/test;
- Iceberg snapshot IDs;
- версии contracts;
- git commit feature pipeline;
- source manifests;
- статистики строк, nulls и распределений;
- результаты leakage checks.

Календарные признаки вычисляются для `label_time` training dataset и `prediction_time` scoring dataset в локальной зоне Нью-Йорка. Они известны не позднее `feature_time`: день недели и выходной выводятся из времени, а праздник — из заранее опубликованной версии календаря. Федеральный календарь не считается полным календарём событий Нью-Йорка. На 12 месяцах праздничные признаки проверяются ablation, но влияние праздников не объявляется доказанным по единичным наблюдениям; в отчёте фиксируются coverage и число строк в каждом праздничном разрезе.

Prediction manifest связывает каждую публикацию прогноза с:

- версией scoring dataset;
- версией feature contract;
- версией model artifact;
- git commit scoring job;
- `pipeline_run_id`;
- границами прогнозируемого периода.

Разбиение выполняется хронологически. Случайное перемешивание строк между train и test не используется для временного прогноза.

### Контракт каждого data product

Для каждой витрины фиксируются:

- владелец и потребитель;
- grain;
- ключ;
- источники;
- формула расчёта;
- partitioning и ordering;
- refresh cadence;
- freshness SLO;
- late-update policy;
- правила backfill;
- проверки качества.

Для ML-ready data products дополнительно фиксируются:

- entity и prediction time;
- prediction horizon;
- label definition;
- feature availability time;
- point-in-time join rules;
- split policy;
- timezone и правила расчёта календарных признаков;
- для праздничных признаков — юрисдикция, источник, версия и coverage календаря;
- training/scoring feature parity;
- dataset version и reproducibility manifest;
- leakage и distribution checks.

### AI-ready data products

LLM и агент получают доступ не к произвольным таблицам и файлам, а к ограниченным версионированным продуктам:

| Data product | Grain | Назначение |
|---|---|---|
| `ai_knowledge_documents` | document version × chunk | Contracts, dataset cards, ADR и runbooks с source metadata |
| `llm_evaluation_cases` | evaluation version × case | Вопрос, разрешённый контекст, ожидаемые факты и критерии ответа |
| `agent_evaluation_cases` | evaluation version × task | Задача, допустимые tools, ожидаемый результат и запрещённые действия |
| `llm_evaluation_runs` | run × case × model configuration | Результаты correctness, groundedness, latency и cost |
| `agent_execution_traces` | agent run × step | Решения, tool calls, результаты, ошибки, handoffs и стоимость |

Для knowledge document обязательны `document_id`, `document_version`, `source_uri`, `source_checksum`, `published_at`, `valid_from` и применимый dataset или contract version. Retrieval index является производным представлением и полностью пересобирается из `ai_knowledge_documents`.

Если для retrieval выбрана vector или hybrid strategy, индекс дополнительно фиксирует embedding model и её версию, размерность и правила нормализации, версию индекса и lifecycle удаления/tombstone. Эти параметры входят в reproducibility manifest и не могут меняться без новой версии индекса.

## Слои хранения и публикации

```text
s3://urbanflow/raw/
s3://urbanflow/bronze/
s3://urbanflow/silver/
s3://urbanflow/gold/
s3://urbanflow/ml/features/
s3://urbanflow/ml/training/
s3://urbanflow/ai/knowledge/
s3://urbanflow/ai/evaluations/
s3://urbanflow/ai/traces/
s3://urbanflow/checkpoints/
s3://urbanflow/quarantine/
```

| Слой | Назначение |
|---|---|
| Raw | Неизменяемые файлы источников |
| Bronze | Нормализованные записи и ingestion metadata |
| Silver | Валидные канонические факты в Iceberg |
| Gold | Воспроизводимые аналитические продукты |
| ML Features | Point-in-time корректные признаки и labels |
| ML Training | Неизменяемые версионированные training datasets и manifests |
| AI Knowledge | Опубликованные документы и metadata для retrieval |
| AI Evaluations | Версионированные cases, runs и regression reports |
| AI Traces | Обезличенные и ограниченные по retention трассы ответов и agent runs |
| Checkpoints | Состояние streaming processing |
| Quarantine | Невалидные записи с причиной отклонения |

Raw никогда не перезаписывается. Silver и Gold изменяются только через документированные операции, обеспечивающие воспроизводимость и идемпотентность.

## Управление контрактами

Для каждого реализуемого продукта создаётся отдельный versioned contract. Изменение grain,
ключей, временной семантики, обязательных полей, quality gates или потребителя проверяется на
совместимость и при необходимости фиксируется ADR. Data products не добавляются только ради
демонстрации технологии.

---

[← Source Catalog](source-catalog.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Architecture Overview →](../architecture/urbanflow-architecture-overview-v0.2.md)

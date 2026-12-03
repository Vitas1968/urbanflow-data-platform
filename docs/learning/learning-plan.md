# UrbanFlow — Learning Plan

| Параметр | Значение |
|---|---|
| Версия | 1.1 |
| Статус | актуальная учебная программа |
| Дата | 2026-12-02 |
| Порядок и сроки | [Master Plan v1.7](../urbanflow-data-platform-master-plan-v1.7.md) |
| Практический результат | [Delivery and Acceptance Plan](../delivery/delivery-and-acceptance-plan.md) |

[← Non-functional Requirements](../requirements/non-functional-requirements.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Benchmark and Evaluation Protocol →](../quality/benchmark-and-evaluation.md)

## Назначение

Документ определяет компетенции, диагностический подход, содержание учебных этапов, обязательные
реализации, эксперименты, портфельные результаты и вопросы защиты. Календарные приоритеты задаёт
Master Plan; фактическое закрытие этапа подтверждают критерии и артефакты Delivery and Acceptance
Plan и Project Status.

## Профессиональная цель и исходный профиль

UrbanFlow одновременно решает две равноправные задачи:

1. сформировать практические компетенции Big Data Engineer уровня Middle и затем расширить их до Applied LLM и AI Agent Engineering;
2. создать качественный production-like проект для портфолио и технических собеседований.

Целевая траектория:

```text
Middle Big Data Engineer
    → Applied LLM Engineering foundation
    → AI Agent Engineer
```

Первый обязательный рубеж — **Big Data Engineer, способный строить общую data platform для BI, аналитики, Machine Learning и downstream AI-систем**. После него проект учит создавать grounded LLM-приложения и управляемых агентов поверх проверенных data products.

Для цели AI Agent Engineer не требуется сначала становиться исследователем LLM или инженером по обучению foundation-моделей. Обязателен прикладной слой: модели как внешний компонент, prompting, structured outputs, retrieval, tool use, evaluation, observability, security и контроль стоимости. Глубокое обучение и обслуживание собственных моделей остаются отдельной необязательной специализацией.

### Исходный профиль автора

Подтверждённый входной факт: автор имеет пять лет коммерческого опыта Android-разработки. Этот опыт позволяет строить переход как переобучение действующего software engineer, а не как обучение программированию с нуля. Он не считается коммерческим опытом Data Engineering и сам по себе не подтверждает владение Python, SQL, распределённой обработкой, ML-data или LLM engineering.

До зачёта конкретного навыка короткая входная диагностика должна подтвердить его практическим результатом. В частности, проверяются, а не предполагаются автоматически: декомпозиция и модульный дизайн, Git и code review, тестирование и debugging, работа с API и интеграциями, CI/CD, observability и эксплуатационное мышление.

Для персонализации используется три статуса:

| Статус | Значение | Влияние на обучение |
|---|---|---|
| Подтверждён перенос | Навык показан на диагностической задаче или существующем проверяемом артефакте | Отдельный вводный курс пропускается; навык сразу применяется в UrbanFlow |
| Нужен bridge | Инженерная основа знакома, но меняются язык, runtime, семантика или объект проектирования | Выполняется короткая сравнительная практика и один артефакт в контексте данных |
| Новая компетенция | Навык специфичен для Data/ML/LLM Engineering и не подтверждён прошлым опытом | Проходится полный цикл «теория → реализация → эксперимент → защита» |

### Персонализированная стратегия перехода

Основные bridge-направления:

- Kotlin/Java → idiomatic Python, typing, packaging, CLI/services и Python testing;
- контракты мобильных API → data contracts, schema evolution и data product interfaces;
- управление состоянием, конкурентностью, retries и offline-сценариями → event time, idempotency, delivery semantics, backfill и recovery;
- Gradle и application delivery → воспроизводимые data jobs, orchestration, runtime contracts и CI/CD для pipelines;
- application logs и monitoring → data quality, lineage, freshness, SLO и pipeline observability.

К доменно новым обязательным областям относятся SQL и моделирование данных, Spark, Kafka, Airflow, lakehouse/Iceberg, ClickHouse, point-in-time корректные ML datasets, batch inference, LLM evaluation, retrieval, tool contracts и agent safety. До практического подтверждения они не засчитываются по факту Android-опыта; если отдельная область уже знакома, её статус меняется только по результату диагностики. Прошлый software engineering experience может ускорить реализацию, но не сокращает доказательства понимания и Definition of Done.

Карьерное позиционирование должно быть честным: «пять лет коммерческой software development практики + проверяемый переход в Data/AI Engineering», а не «пять лет Data Engineering». После Release 1.0 основной профиль — Big Data / ML Data Engineer; после Release 1.5 добавляется обоснованная цель AI Data Engineer / LLM Data Engineer. Release 2.0 усиливает профиль AI Agent Engineer, но не является условием первого выхода на рынок.

Эти задачи не ведутся отдельно. Каждая изученная тема обязана завершаться изменением работающей платформы, измеримым экспериментом и артефактом, который можно показать работодателю.

```text
Инженерная компетенция
    → учебная задача
    → изменение платформы
    → инженерный эксперимент
    → измеримый результат
    → портфельный артефакт
    → материал для собеседования
```

## Целевые компетенции

Проект считается соответствующим целевому уровню, если автор способен самостоятельно выполнять работу в следующих областях.

### Требования и проектирование

- переводить бизнес-вопросы в data products;
- определять grain, ключи, источники и SLA/SLO;
- проектировать data contracts;
- разделять source of truth, processing и serving layers;
- фиксировать решения и альтернативы в ADR;
- объяснять границы системы и осознанно сокращать scope.

### SQL и моделирование

- писать сложные joins, CTE и оконные функции;
- моделировать факты и измерения;
- читать планы выполнения;
- выбирать индексы и порядок хранения на основании измерений;
- проектировать воспроизводимые аналитические витрины.

### Python engineering

- создавать типизированные и тестируемые приложения;
- работать с HTTP, файлами и object storage;
- реализовывать retries, timeouts и structured logging;
- управлять конфигурацией и секретами;
- упаковывать CLI и сервисы;
- писать unit, integration и contract tests.

### Distributed batch processing

- разрабатывать Spark batch jobs;
- понимать lazy evaluation и execution plans;
- диагностировать shuffle, skew и memory pressure;
- выбирать partitions и join strategy;
- управлять размерами файлов;
- строить инкрементальные расчёты и backfill.

### Streaming

- понимать topics, partitions, offsets и consumer groups;
- различать event time и processing time;
- применять windows и watermarks;
- обрабатывать дубликаты и late events;
- восстанавливать processing state из checkpoint;
- объяснять фактические delivery semantics системы.

### Lakehouse и хранение

- использовать object storage и Parquet;
- проектировать partitioning на основании access patterns;
- применять Iceberg snapshots, schema evolution и partition evolution;
- выполнять compaction и обслуживание таблиц;
- восстанавливать прошлое состояние данных.

### Надёжность и эксплуатация

- обеспечивать идемпотентность;
- строить quality gates и quarantine;
- выполнять reconciliation между слоями;
- определять и валидировать версионированный runtime/configuration contract локальных профилей;
- отделять обычную конфигурацию от секретов и не допускать секреты в Git, логи и артефакты;
- задавать ресурсные бюджеты CPU, RAM и storage на основании измерений;
- применять лёгкий общий шаблон/checklist жизненного цикла pipeline без преждевременного platform framework;
- определять технические и бизнес-метрики;
- находить причину сбоя по логам и дашбордам;
- писать runbooks;
- проводить контролируемые failure experiments.

### Data platform для Machine Learning

- переводить ML use case в feature и label contracts;
- строить point-in-time корректные признаки;
- предотвращать target leakage;
- формировать хронологические train/validation/test splits;
- версионировать training datasets;
- разделять training и scoring datasets;
- переиспользовать одинаковые feature definitions при обучении и inference;
- выполнять label backfill после наступления прогнозируемого интервала;
- публиковать batch predictions как версионированный data product;
- связывать dataset с исходными файлами, Iceberg snapshot и версией кода;
- обеспечивать воспроизводимость feature pipeline;
- объяснять границу ответственности Data Engineer, Data Scientist и ML Engineer.

### Инженерная коммуникация

- объяснять решения без чтения README;
- показывать количественные результаты до и после оптимизации;
- отличать учебное упрощение от production-решения;
- аргументированно отвечать, что и почему нужно изменить при росте нагрузки.

### Applied LLM Engineering foundation

- выбирать модель и режим интеграции под требования к качеству, latency, приватности и стоимости;
- проектировать provider-neutral model adapter, structured outputs и проверяемые schemas ответов;
- строить retrieval только по опубликованным data products и версионированной документации;
- обеспечивать grounding, ссылки на источники и явный отказ при недостатке данных;
- составлять versioned evaluation dataset и измерять correctness, groundedness, latency и cost;
- защищать систему от prompt injection, утечки секретов и неограниченного доступа к данным;
- трассировать ответ до model, prompt, context, dataset snapshot и evaluation version.

### AI Agent Engineering

- описывать ограниченную цель агента, его состояние и критерии завершения;
- проектировать типизированные read-only tools с минимальными правами;
- отделять планирование модели от детерминированного исполнения и валидации;
- применять limits, timeouts, retries и обязательный human handoff при заблокированном действии; отличать его от approve-then-resume flow;
- сохранять agent trace: вход, решения, tool calls, результаты, ошибки, стоимость и итог;
- проверять task success, безопасность, повторяемость и деградацию на regression suite;
- объяснять, когда достаточно обычного workflow и когда действительно нужен агент.

Проект не заменяет коммерческий опыт и не является автоматическим подтверждением должности или уровня. Он должен предоставить максимально сильные проверяемые доказательства перечисленных компетенций по каждому завершённому релизу.

## Модель учебного этапа

Каждый этап содержит пять обязательных частей:

1. **Теория** — понятия и внутренние механизмы.
2. **Реализация** — изменение UrbanFlow.
3. **Эксперимент** — вопрос, условия, метрики и вывод.
4. **Портфельный результат** — код или документ, который можно показать.
5. **Защита** — вопросы, которые автор объясняет без подсказки.

Для этапов 0–9 часть «Защита» централизована в разделе «Вопросы для защиты проекта» и не повторяется внутри каждого этапа. Для AI-1…AI-4 специфичные вопросы защиты указаны непосредственно внутри соответствующих AI-этапов, а итоговый раздел сохраняет общий перечень для защиты всего проекта.

Персонализированный режим изменяет объём подготовки, но не критерии этапа. Перед каждым этапом автор обновляет диагностическую карту и для каждого пункта «Изучить» выбирает один из трёх режимов: подтвердить перенос навыка, пройти короткий bridge или изучить новую компетенцию полностью. Если навык подтверждён практической задачей, отдельный вводный материал можно пропустить и сразу перейти к реализации. Реализация, эксперимент, портфельный результат, защита и «Готово, когда» обязательны во всех случаях.

Этап не завершается только потому, что сервис запущен или tutorial повторён.

## Сводная матрица обучения и проекта

| Этап | Компетенции | Вертикальный прирост | Главный портфельный результат |
|---|---|---|---|
| 0. Требования и контракты | Entry diagnostic, Python bridge, system design, profiling, ADR, draft Runtime Contract | Подтверждённая карта перехода, границы, contracts, local runtime и sample | Entry skill assessment, charter и architecture defense |
| 1. SQL и моделирование | SQL, plans, fact/dimensions | Модель поездок и Gold | SQL portfolio |
| 2. Batch MVP | Python, MinIO, Parquet, Spark, resource measurement | Raw → Silver → Gold → ClickHouse и первый profile budget | Первый end-to-end demo |
| 3. Reliable Batch | Airflow, DQ, backfill, pipeline lifecycle | Перезапускаемые pipelines и общий checklist | Failure/recovery demo |
| 4. Spark at Scale | Shuffle, skew, joins, point-in-time features | Оптимизированная обработка и training/scoring feature pipeline | Benchmark и ML dataset report |
| 5. Streaming Beta | Kafka, event time, state | Replay и realtime marts | Streaming demo |
| 6. Lakehouse | Iceberg, evolution, compaction, dataset versioning | Канонический Silver и ML snapshots | Time-travel/recovery demo |
| 7. Serving and Operations | SLO, monitoring, ClickHouse, resource budgets | Эксплуатируемая система с измеримыми ограничениями | Dashboards, budgets и runbooks |
| 8. Portfolio 1.0 | CI/CD, runtime/secret validation, docs, presentation, ML consumer validation | Завершённый продукт и batch predictions | Public-quality ML-oriented BDE release |
| AI-1. Applied LLM Foundation | Model API, prompting, structured outputs, evals | Provider-neutral AI foundation | Baseline evaluation report |
| AI-2. Grounded Assistant | Knowledge publishing, retrieval, citations, security | Проверяемый вопрос-ответ по UrbanFlow | Grounded LLM Release 1.5 |
| AI-3. Agent Engineering | Tool contracts, state, planning, guardrails, traces | Read-only operations and analytics agent | Agent regression report |
| AI-4. Agentic Portfolio | Observability, failure scenarios, docs, demo | Завершённый AI-слой платформы | Agentic Release 2.0 |
| Optional. Cluster Experiment | Cloud, IaC, node failure | Временный multi-node test | Cost/failure report |

## Этап 0 — требования, profiling и contracts

### Изучить

- методику evidence-based диагностики переносимых навыков и gap analysis;
- Python для production-like data applications: idioms, typing, packaging, CLI, error handling и tests — в объёме выявленных пробелов;
- границы системы;
- functional и non-functional requirements;
- data contract;
- profiling;
- ADR;
- тестовые fixtures;
- применение Git, CI и Docker Compose в data project;
- разделение configuration, secrets и runtime contract;
- отличие доступной мощности машины от бюджета конкретного профиля.

### Реализовать

- `entry skill assessment`: подтверждённый опыт, результаты диагностики, статусы «перенос / bridge / новая компетенция» и персональная карта пробелов без завышения опыта Data Engineering;
- Python bridge exercise: типизированный CLI или модуль, который читает небольшой fixture, валидирует его, обрабатывает ошибки и покрывается unit tests;
- структуру репозитория;
- воспроизводимое окружение разработки;
- загрузку небольшого sample;
- profiling одного месяца Yellow Taxi;
- описание источников и лицензий;
- draft canonical trip schema;
- data product contracts;
- contract обязательного ML use case;
- определения `feature_time`, label и prediction horizon;
- contracts training, scoring и prediction data products;
- перечень допустимых features и рисков leakage;
- ADR для `event_id`, времени и источника истины;
- draft Runtime Contract начального окружения с классификацией configuration/secrets без значений секретов;
- lint, unit tests и базовый CI.

### Эксперимент

Сначала провести ограниченную по времени диагностику: объяснить и изменить существующий Python-код, реализовать небольшое типизированное преобразование с тестом и решить SQL-задачу на sample. Результат определяет только объём bridge-обучения и не отменяет результаты этапа. Затем определить фактические проблемы данных: nulls, невозможные даты, отрицательные суммы, нулевые расстояния, дубликаты и изменения схемы. Отдельно проверить, достаточно ли временного покрытия и гранулярности данных для прогноза спроса на следующий час.

### Портфельный результат

- entry skill assessment и персонализированная карта перехода Android → Data/AI Engineering;
- project charter;
- architecture diagram;
- profiling report;
- contracts;
- ML use-case contract и draft dataset card;
- первые ADR;
- draft Runtime Contract;
- reproducible sample.

### Готово, когда

Диагностическая карта отделяет подтверждённые переносимые навыки от bridge и новых компетенций, не выдаёт Android-опыт за Data Engineering и содержит подтверждение Python bridge. Новый разработчик запускает profiling и tests по README без недокументированной конфигурации, секретные ключи отделены от обычной конфигурации, границы валидной поездки описаны без неоднозначностей, а target, horizon и доступность будущих features определены до начала feature engineering.

## Этап 1 — SQL и моделирование

### Изучить

- joins, CTE и оконные функции;
- нормализацию и dimensional modeling;
- индексы;
- планы запросов;
- транзакции;
- grain и ключи витрин.

### Реализовать

- `fact_trips` и минимальные dimensions в PostgreSQL;
- десять бизнес-запросов;
- baseline timings;
- варианты индексации;
- SQL-проверки качества;
- draft DDL будущих Gold-витрин;
- SQL-прототип `demand_features_hourly` и `demand_labels_hourly` на sample.
- SQL-прототип scoring dataset без использования будущего label.
- SQL-профиль спроса по `local_hour`, `day_of_week`, `is_weekend` и, при наличии покрытия, `is_holiday` с числом наблюдений в каждой группе.

### Эксперимент

Сравнить планы и время запросов до и после индексации на одном наборе данных.

### Портфельный результат

SQL portfolio с постановкой задачи, запросом, `EXPLAIN ANALYZE` и выводом.

### Готово, когда

Запросы воспроизводимы, а выбор grain, ключей и индексов объяснён.

## Этап 2 — Batch MVP

### Изучить

- Python packaging и typing;
- HTTP, retries и checksums;
- object storage;
- CSV/JSON/Parquet;
- Spark DataFrame API;
- базовый partitioning;
- интеграционное тестирование;
- измерение CPU, RAM и storage локального batch-профиля.

### Реализовать

- CLI downloader для TLC и зон; downloader погоды добавляется только после утверждения
  конкретного источника и его контракта;
- manifest загруженных файлов;
- Raw в MinIO;
- Spark pipeline Raw → Bronze → Silver → Gold;
- минимальные quality gates;
- quarantine;
- одну ClickHouse-витрину;
- первую небольшую ML-ready выборку для проверки контракта;
- scoring sample для следующего прогнозируемого часа;
- baseline resource measurement и первый версионированный budget batch-профиля;
- команду локального end-to-end запуска.

На этом этапе Silver/Gold могут использовать Parquet. Переход на Iceberg выполняется позже как осознанная эволюция архитектуры.

### Эксперимент

Сравнить CSV, JSON и Parquet на одинаковом срезе по размеру, времени чтения и объёму фактически прочитанных данных. Для воспроизводимого end-to-end baseline отдельно зафиксировать peak CPU, RAM, storage и spill, после чего определить первый budget batch-профиля с safety reserve.

### Портфельный результат

Первый работающий вертикальный срез от источника до аналитического запроса с baseline resource measurement и budget batch-профиля.

### Готово, когда

- повторный ingestion не скачивает файл повторно;
- повреждённый файл попадает в quarantine;
- pipeline можно поднять по README;
- одна бизнес-витрина доступна в ClickHouse;
- результат имеет `pipeline_run_id` и lineage до файла;
- budget batch-профиля ссылается на версию Runtime Contract, machine profile и фактическое baseline measurement.

## Этап 3 — Reliable Batch

### Изучить

- Airflow DAG и task lifecycle;
- retries, catchup и backfill;
- идемпотентность;
- atomic partition replacement;
- freshness и reconciliation;
- integration и failure tests;
- стандартизацию повторяющегося pipeline lifecycle без преждевременного framework.

### Реализовать

- DAG загрузки поездок;
- DAG погоды — только после утверждения исторического погодного источника, станций и coverage;
- backfill выбранного периода;
- проверки схемы, диапазонов и uniqueness;
- проверки уникальности `entity_id + feature_time` и полноты labels;
- point-in-time и leakage checks для ML-ready sample;
- reconciliation Raw → Silver → Gold;
- безопасный повтор task;
- уведомление об ошибке;
- freshness check;
- короткий версионированный pipeline template/checklist, извлечённый из реально повторяющихся
  требований trip pipeline и второго фактически реализованного pipeline: configuration validation,
  `pipeline_run_id`, logs, metrics, retries, идемпотентность, tests, DQ/failure handling и ссылка
  на runbook.

### Эксперимент

Остановить task на разных шагах и доказать, что повторный запуск не создаёт дубликаты и не оставляет частично опубликованный Gold. Отдельно внедрить feature с недопустимым availability time и убедиться, что leakage gate блокирует ML dataset.

### Портфельный результат

Failure/recovery сценарий, reconciliation report, ADR по идемпотентной публикации и reusable pipeline template/checklist.

### Готово, когда

Преднамеренно повреждённый batch блокируется до Gold, backfill одинакового периода даёт эквивалентный результат, а два фактически реализованных pipelines используют общий checklist либо явно документируют обоснованное отклонение.

## Этап 4 — Spark at Scale

### Изучить

- Spark execution plan;
- partitions и shuffle;
- broadcast и sort-merge joins;
- skew;
- caching;
- memory model;
- small files;
- benchmark methodology.

### Реализовать

- инкрементальную обработку периода;
- обязательный join с зонами и отдельный ретроспективный join с погодой только после утверждения
  источника и coverage;
- Spark pipeline для `demand_features_hourly` и `demand_labels_hourly`;
- единый feature pipeline для training и scoring datasets;
- расчёт и contract tests календарных признаков для обычных дат, выходных, DST-переходов и доступных праздничных дат;
- point-in-time joins и leakage tests;
- skew diagnostics;
- compaction для Parquet;
- конфигурации для 1, 10 и 50 млн записей;
- сбор Spark metrics и сохранение планов.

### Эксперимент

Для одной медленной операции сравнить минимум две стратегии и измерить duration, shuffle read/write, spill и число output files.

### Портфельный результат

Benchmark report с baseline, оптимизацией, количественным результатом и ограничениями, dataset card первой масштабной ML-ready выборки и calendar-coverage report.

### Готово, когда

Автор способен открыть Spark UI, указать узкое место и доказать эффект оптимизации числами. Training dataset проходит point-in-time и leakage checks; календарные признаки одинаково рассчитываются для training и scoring и имеют документированное coverage.

## Этап 5 — Streaming Beta

### Изучить

- Kafka topics, partitions и retention;
- offsets и consumer groups;
- ordering и delivery semantics;
- Spark Structured Streaming;
- micro-batches и checkpoints;
- event time, windows и watermarks;
- stateful deduplication;
- end-to-end delivery semantics и границы exactly-once;
- state-retention trade-off для late duplicates;
- provisional-to-final publication и reconciliation.

### Реализовать

- versioned event contract;
- Event Replay Service;
- Kafka topic strategy;
- Kafka → Spark streaming → Bronze/Silver;
- `realtime_demand_5m`;
- `realtime_gross_charged_amount_15m`;
- `stream_health`;
- controlled duplicates и late events;
- throughput, lag и latency metrics;
- восстановление из checkpoint;
- ADR по delivery semantics для producer, Kafka, Structured Streaming, checkpoint/state store и sinks;
- ADR-проект batch/stream convergence: ключ, state-retention window, судьба дубля после истечения окна, late-update policy, reconciliation и переиздание закрытого периода;
- протокол публикации provisional и final-версий в ClickHouse без неявной перезаписи статуса данных.

### Эксперимент

Провести шесть сценариев:

1. повторная доставка;
2. событие до watermark;
3. событие после watermark;
4. рестарт job при накопленном lag;
5. доставка одного `event_id` через batch и streaming;
6. поздний дубль после истечения state-retention window с последующей reconciliation.

### Портфельный результат

Streaming demo, ADR по delivery semantics и convergence, отчёт по late-event policy и lag/throughput dashboard.

### Готово, когда

Повторная доставка в пределах заявленного state-retention window не удваивает валовую начисленную
сумму, судьба каждого класса late events подтверждается тестом, а эффект позднего дубля после
истечения окна устраняется финальной reconciliation по документированному протоколу.

## Этап 6 — Lakehouse и Iceberg

### Изучить

- Iceberg catalog;
- snapshots и manifests;
- atomic commits;
- `MERGE` и row-level changes;
- schema и partition evolution;
- compaction и snapshot expiration.

### Реализовать

- локальный Iceberg catalog;
- миграцию Silver на Iceberg;
- при необходимости Gold на Iceberg;
- реализацию batch/stream convergence по `event_id` согласно ADR этапа 5;
- идемпотентное переиздание закрытых периодов и замену provisional-результата финальным;
- добавление nullable-поля;
- partition evolution;
- compaction;
- time travel и rollback demo;
- versioned `ml_demand_training_set` и `ml_demand_scoring_set` с manifests;
- maintenance jobs.

### Эксперимент

Добавить новую версию схемы, обработать старые и новые данные, воспроизвести предыдущий snapshot, повторно собрать ту же версию ML dataset и сравнить small-files до и после compaction.

### Портфельный результат

Lakehouse ADR, schema-evolution demo и recovery report.

### Готово, когда

Старые и новые схемы читаются одновременно, snapshot воспроизводим, а batch и stream не создают двойной факт.

## Этап 7 — Serving and Operations

### Изучить

- ClickHouse MergeTree;
- `ORDER BY`, partitioning и projections;
- materialized views;
- Prometheus exporters;
- Grafana;
- logs, correlation IDs и alerting;
- SLI/SLO и runbooks.

### Реализовать

- полный набор финальных витрин;
- идемпотентную публикацию в ClickHouse;
- пять ключевых аналитических запросов;
- dashboard для бизнес-показателей;
- dashboard lag, throughput, latency, errors и freshness;
- метрики свежести, полноты и распределений ML-ready datasets;
- structured logs с `pipeline_run_id`;
- SLO и alerts;
- runbooks для типовых отказов;
- измерение CPU, RAM и storage по обязательным локальным профилям, появившимся к этому этапу;
- версионированные resource budgets этих профилей на основании baseline measurements.

### Эксперимент

Искусственно создать:

- недоступность ClickHouse;
- остановку Kafka consumer;
- сбой Spark job;
- повреждённый batch;
- недостаток дискового пространства на безопасном тестовом контуре;
- превышение одного безопасно ограниченного resource budget с фиксацией наблюдаемого сигнала и recovery path.

### Портфельный результат

Grafana screenshots, query benchmark, resource budget/usage report, alert examples и runbooks.

### Готово, когда

Причина каждого тестового сбоя определяется по метрикам и логам, восстановление выполняется по runbook, а фактические пики ресурсов сопоставлены с бюджетами соответствующих профилей.

## Этап 8 — Portfolio Release 1.0

### Изучить

- release engineering;
- CI/CD;
- техническую презентацию;
- архитектурное интервью;
- оформление benchmark и ограничений.

### Реализовать

- чистый запуск из нового окружения;
- unit, integration, contract, DQ и load tests;
- CI pipeline;
- единый финальный Runtime Contract обязательных локальных профилей;
- автоматические или воспроизводимые проверки configuration validation и отсутствия секретов в публикуемых артефактах;
- финальный resource budget/usage report;
- pipeline template/checklist и подтверждение его применения минимум к двум pipelines;
- финальный README;
- data lineage;
- ADR index;
- demo dataset;
- полный demo scenario;
- versioned ML-ready training dataset с предварительной целью покрытия 12 последовательных
  месяцев либо утверждённым ADR об изменении цели на основании месячного benchmark;
- versioned scoring dataset;
- dataset card и reproducibility manifest;
- временной train/validation/test split;
- простой baseline model как consumer acceptance test;
- lightweight experiment and model tracking после первого baseline через MLflow: параметры,
  метрики, dataset version, Git SHA и model artifact;
- воспроизводимый batch scoring job;
- `demand_forecast_predictions` в ClickHouse;
- сравнение baseline с наивным прогнозом по MAE/RMSE;
- отчёт MAE/RMSE и числа наблюдений по `local_hour`, `day_of_week`, `is_weekend` и, если календарное покрытие достаточно, `is_holiday`;
- ablation-сравнение baseline с обязательными календарными признаками и варианта с праздничными признаками; праздничные признаки остаются в feature contract только при измеримом улучшении или ином документированном обосновании, а одно наблюдение ежегодного праздника не выдаётся за устойчивый эффект;
- benchmark 10/50/100+ млн записей;
- короткое видео;
- раздел production improvements.

### Эксперимент

Попросить независимого человека воспроизвести quick start по Runtime Contract без недокументированных настроек, собрать указанную версию training dataset, запустить baseline training, выполнить batch scoring и пройти demo без устных подсказок. Отдельно проверить ошибку при отсутствующей обязательной конфигурации и отсутствие значений секретов в публикуемых артефактах.

### Портфельный результат

Публично показываемый релиз с кодом, единым Runtime Contract, resource budget/usage report, pipeline template/checklist, документацией, измерениями, ML training/scoring data products и воспроизводимыми predictions.

### Готово, когда

Проект можно последовательно защитить как систему: от бизнес-задачи и проверяемого локального runtime до failure recovery, ресурсных ограничений, воспроизводимого обучения, batch scoring и стоимости масштабирования.

## Этап 9 — Cluster Experiment, необязательный

Выполняется только после Portfolio Release 1.0.

### Изучить

- сеть и IAM;
- IaC;
- distributed storage;
- node failure;
- horizontal scaling;
- cloud cost management.

### Реализовать

- временное multi-node окружение;
- автоматизированное развёртывание;
- удалённый object storage;
- тест потери worker;
- teardown;
- cost report.

### Эксперимент

Ответить на один заранее сформулированный вопрос, который нельзя корректно проверить на одной машине: например, как меняется время Spark job при добавлении worker с учётом сетевого обмена.

### Готово, когда

Эксперимент воспроизводим, стоимость известна, ресурсы полностью удаляются по инструкции.

## AI-программа после Portfolio Release 1.0

AI-программа начинается только после завершения Portfolio Release 1.0. Она расширяет, а не заменяет Big Data Engineering: качество LLM- и agent-системы зависит от contracts, lineage, data quality, observability и воспроизводимых data products, созданных на предыдущих этапах.

Выбор конкретного model provider выполняется перед началом AI-1 на основании доступности, цены, поддерживаемых structured outputs и политики данных. Product Requirements и Architecture Overview фиксируют provider-neutral подход, а не конкретную модель или SDK.

### AI-1 — Applied LLM Engineering Foundation

#### Изучить

- устройство LLM на уровне, необходимом прикладному инженеру: tokens, context window, sampling и ограничения генерации;
- model API, retries, rate limits, latency, usage и cost accounting;
- system/user/tool messages и versioned prompt templates;
- structured outputs, schema validation и deterministic post-processing;
- основные классы LLM evaluations и разницу между offline и online monitoring;
- угрозы prompt injection, data leakage, excessive agency и insecure output handling.

#### Реализовать

- provider-neutral model adapter минимум с одной реализацией;
- типизированные request/response schemas;
- prompt registry с версией и checksum;
- набор `llm_evaluation_cases` с ожидаемыми фактами и критериями отказа;
- evaluation runner, сохраняющий model configuration, prompt version, output, scores, latency, token usage и cost;
- baseline без retrieval и отчёт о его ограничениях.

#### Эксперимент

На неизменном evaluation-наборе сравнить не менее двух конфигураций prompt/model или structured-output режима. Зафиксировать качество, invalid-output rate, latency, token usage и стоимость. Это сравнение не требует двух разных коммерческих providers.

#### Портфельный результат

**Baseline LLM Evaluation Report:** provider-neutral adapter, versioned prompt registry, evaluation manifest, результаты сравнения конфигураций и документированные ограничения baseline без retrieval.

#### Защита

Автор объясняет выбор model configuration, границы применимости prompting, механизм schema validation, воспроизводимость evaluation run, основные угрозы и стоимость корректного ответа.

#### Готово, когда

Один и тот же evaluation run воспроизводим по manifest; invalid structured output обнаруживается до использования; секреты не попадают в artifacts; выбор baseline подтверждён измерениями.

### AI-2 — Grounded UrbanFlow Assistant

#### Изучить

- RAG и альтернативы retrieval: lexical, vector и hybrid search;
- chunking, metadata filtering, ranking и context assembly;
- embeddings: выбор модели, версия, размерность, нормализация и совместимость с индексом;
- citations, groundedness и answerability;
- freshness, versioning и пересборку индекса;
- защиту knowledge pipeline от недоверенного содержимого.

#### Реализовать

- publishing pipeline для contracts, dataset cards, ADR, runbooks и quality summaries;
- `ai_knowledge_documents` и полностью воспроизводимый retrieval index;
- embedding contract с моделью и её версией, размерностью, нормализацией и checksum;
- versioned index lifecycle: upsert, удаление/tombstone, пересборка и исключение удалённых документов из retrieval;
- Grounded UrbanFlow Assistant с цитатами и явным отказом при недостатке подтверждений;
- общий `UrbanFlow Read-Only Data Tool Contract` и его реализацию для text-to-SQL: allowlist источников и операций, `LIMIT`, timeout и запрет произвольного SQL;
- Forecast Copilot для объяснения опубликованного прогноза спроса, вероятных пиков и расчёта рекомендуемой потребности в машинах: численные значения извлекаются только из версионированных predictions или детерминированных расчётов, а ответ содержит период, источники, допущения и неопределённость;
- regression-набор вопросов о данных, lineage, качестве, метриках и интерпретации прогноза;
- tracing и redaction policy.

#### Эксперимент

Сравнить lexical baseline с vector или hybrid retrieval, а затем baseline без retrieval с grounded pipeline на одном evaluation-наборе. Для retrieval зафиксировать Recall@k и MRR (или обоснованную альтернативу для выбранного набора), а для end-to-end pipeline измерить factual correctness, citation correctness, groundedness, answer rate, unsafe-tool attempts, latency и стоимость корректного ответа.

#### Портфельный результат

**Grounded LLM Release 1.5:** самостоятельный демонстрируемый релиз с evaluation report, воспроизводимым knowledge index, цитатами, refusal behavior и общим `UrbanFlow Read-Only Data Tool Contract`.

#### Защита

Автор объясняет выбор retrieval strategy, версионирование knowledge, проверку citations, критерии отказа, защиту от prompt injection и ограничения общего read-only tool contract.

#### Готово, когда

Ассистент проходит утверждённые пороги evaluation suite, подтверждает ответы источниками, корректно отказывается на вопросах вне доступных данных, а все запросы к данным ограничены read-only tool contract. Фактические пороги определяются после первого baseline и фиксируются ADR до оптимизации.

### AI-3 — AI Agent Engineering

#### Изучить

- различие deterministic workflow, router и agent loop;
- tool calling, state machine, planning и termination conditions;
- idempotency, retries, timeouts и limits для tools;
- human handoff/blocking и его отличие от необязательного approve-then-resume flow;
- agent evaluations: task success, trajectory quality, tool correctness и policy compliance;
- AgentOps: traces, debugging, cost и failure taxonomy.

#### Реализовать

- UrbanFlow Data Operations & Analytics Agent;
- переиспользование общего `UrbanFlow Read-Only Data Tool Contract` из AI-2 для ограниченного аналитического запроса;
- дополнительные типизированные read-only tools: найти data product, прочитать contract, проверить freshness/quality и сформировать объяснение;
- явное состояние задачи, максимальное число шагов, budget и termination policy;
- policy enforcement вне модели;
- `agent_execution_traces` с redaction и retention;
- `agent_evaluation_cases` с ожидаемым результатом, разрешёнными tools и запрещёнными действиями;
- блокировку state-changing действий с передачей человеку.

#### Эксперимент

Сравнить agent loop с заранее заданным workflow на одном наборе задач. Измерить task success, лишние и ошибочные tool calls, policy violations, число шагов, latency и стоимость. Если workflow решает use case не хуже, он остаётся production path, а agent loop документируется как исследованный вариант.

#### Портфельный результат

**Agent Regression Report:** versioned agent evaluation dataset, сравнение workflow и agent loop, task-success и policy metrics, redacted traces и разбор характерных отказов.

#### Защита

Автор объясняет необходимость agent loop, границы состояния и tools, enforcement permissions вне модели, termination policy, human handoff и восстановление ошибочной траектории по trace.

#### Готово, когда

Агент завершает обязательные read-only сценарии в пределах budgets, не может расширить свои permissions через prompt, корректно обрабатывает ошибку tool и оставляет воспроизводимую трассу каждого решения.

### AI-4 — Agentic Portfolio Release

#### Изучить

- release engineering для LLM- и agent-систем;
- online observability и связь production signals с offline evaluations;
- red teaming и failure taxonomy;
- управление latency, token usage и cost budgets;
- подготовку технической демонстрации с проверяемыми доказательствами.

#### Реализовать

- end-to-end regression pipeline для assistant и agent;
- dashboards качества, latency, errors, token usage и cost;
- failure scenarios для недоступной модели, пустого retrieval, timeout tool, invalid output и prompt injection;
- threat model, runbooks, архитектурные ADR и cost report;
- 15–20-минутную техническую демонстрацию от вопроса до источника и от задачи агента до execution trace.

#### Эксперимент

Выполнить версионированную failure matrix для недоступной модели, пустого retrieval, invalid output, timeout/error tool, исчерпания limits и prompt injection. Для каждого сценария зафиксировать наблюдаемое поведение, trace, alert, recovery path и отсутствие запрещённого внешнего эффекта.

#### Портфельный результат

**Agentic Release 2.0:** самостоятельный public-quality релиз с assistant и agent regression reports, AgentOps dashboard, threat model, failure report, runbooks, cost report и технической демонстрацией.

#### Защита

Автор объясняет end-to-end архитектуру AI-слоя, результаты regression и failure suite, границы автономности, observability, стоимость, известные ограничения и план production-развития.

#### Готово, когда

Изменение model, prompt, knowledge index или tool contract проверяется regression suite; деградация видна в отчёте; система безопасно останавливается при исчерпании limits; Release 2.0 воспроизводим по документации на чистом окружении.

### CDC — необязательный трек

CDC через PostgreSQL и Debezium не входит в обязательную траекторию. Если он добавляется после Release 1.0, необходимо показать insert/update/delete, ordering и версию записи, tombstones, восстановление consumer, идемпотентное применение изменений и отличие CDC-event от immutable trip event.

## Вопросы для защиты проекта

Автор должен уверенно объяснять:

- почему выбран такой grain и ключ;
- как формируется `event_id`;
- где находится source of truth;
- как batch и streaming избегают двойного учёта;
- что происходит с late event после watermark;
- почему Parquet и зачем Iceberg;
- как решается small-files problem;
- как устроен backfill;
- как публикуется ClickHouse без дублей;
- где обнаружен skew и как он измерен;
- как восстанавливается streaming job;
- почему Airflow не управляет вечным streaming process;
- какие SLO выбраны;
- какие ограничения есть у локального benchmark;
- чем Runtime Contract отличается от конкретного config-файла и orchestration layer;
- как секретные ключи передаются без попадания значений в Git, логи и артефакты;
- как resource budget связан с machine profile и фактическими измерениями;
- почему pipeline checklist не превращён в преждевременный framework;
- как обеспечивается point-in-time correctness;
- почему случайный train/test split недопустим для выбранного временного прогноза;
- как календарные признаки для следующего часа доступны на момент прогноза;
- почему влияние праздников нельзя утверждать без достаточного покрытия и ablation-сравнения;
- как воспроизвести конкретную версию training dataset;
- как обеспечивается одинаковая feature logic для training и scoring;
- как prediction трассируется до model и dataset versions;
- чем batch inference отличается от online feature serving;
- где проходит граница между feature pipeline и ML notebook;
- почему LLM не является источником истины;
- как ответ трассируется до model, prompt, context и data product versions;
- как измеряются groundedness и citation correctness;
- почему retrieval выбран вместо передачи всей документации в context;
- как система обрабатывает недостаток данных и prompt injection;
- почему tool permissions проверяются вне модели;
- чем deterministic workflow отличается от agent loop и почему выбран текущий вариант;
- как ограничиваются число шагов, время и стоимость agent run;
- как воспроизводится и отлаживается ошибочная траектория агента;
- какие действия вызывают обязательный human handoff и чем он отличается от approve-then-resume flow;
- что изменилось бы в настоящем production.

## Правило персонализации

Диагностика может сократить объём вводной теории, но не реализацию, эксперимент, портфельный
результат, защиту и критерии готовности. Статус «подтверждён перенос» присваивается только по
практическому доказательству. Отсутствие доказательства означает bridge или полное изучение
компетенции.

---

[← Non-functional Requirements](../requirements/non-functional-requirements.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Benchmark and Evaluation Protocol →](../quality/benchmark-and-evaluation.md)

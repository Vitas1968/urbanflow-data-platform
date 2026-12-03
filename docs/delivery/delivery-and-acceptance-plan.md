# UrbanFlow — Delivery and Acceptance Plan

| Параметр | Значение |
|---|---|
| Версия | 1.1 |
| Статус | актуальный план артефактов и приёмки |
| Дата | 2026-12-02 |
| Порядок релизов | [Master Plan v1.7](../urbanflow-data-platform-master-plan-v1.7.md) |
| Фактическое выполнение | [Project Status](../project-status.md) |

[← Benchmark and Evaluation Protocol](../quality/benchmark-and-evaluation.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Project Status →](../project-status.md)

## Назначение

Документ определяет ожидаемую структуру репозитория, обязательные портфельные артефакты, первый
спринт и Definition of Done релизов. Он отвечает на вопрос **чем доказать готовность**. Наличие
пункта здесь не означает его выполнение; фактическое состояние и подтверждающие ссылки ведутся
только в Project Status.

## Целевая структура репозитория

```text
urbanflow-data-platform/
├── ingestion/
├── replay-service/
├── contracts/
├── kafka/
├── spark/
│   ├── batch/
│   └── streaming/
├── airflow/
├── sql/
├── iceberg/
├── clickhouse/
├── data-quality/
├── monitoring/
├── ml/
│   ├── features/
│   ├── datasets/
│   ├── baseline/
│   ├── batch-scoring/
│   └── dataset-cards/
├── ai/
│   ├── model-adapters/
│   ├── knowledge/
│   ├── retrieval/
│   ├── tools/
│   ├── agents/
│   ├── evals/
│   └── traces/
├── infrastructure/
│   ├── docker/
│   └── cloud/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── contract/
│   ├── data-quality/
│   └── load/
├── benchmarks/
├── docs/
│   ├── architecture/
│   ├── adr/
│   ├── benchmarks/
│   ├── data/
│   ├── delivery/
│   ├── learning/
│   ├── quality/
│   ├── requirements/
│   ├── contracts/
│   │   └── runtime-contract.md
│   ├── templates/
│   │   └── pipelines/
│   ├── runbooks/
│   └── diagrams/
├── docker-compose.yml
├── .env.example
└── README.md
```

## Промежуточные портфельные checkpoints

- **0.2 Batch MVP** — минимальный демонстрируемый вертикальный срез: воспроизводимый запуск,
  источник → Raw → Bronze → Silver/Gold → один запрос ClickHouse, lineage и краткий benchmark.
  Если проект временно останавливается здесь, checkpoint оформляется отдельным tag/release и
  коротким demo.
- **0.5 Reliable Batch** — первый сильный промежуточный релиз для отклика на вакансии: Airflow,
  идемпотентный backfill, DQ gates, reconciliation, failure/recovery scenario, Spark benchmark и
  ML-ready sample с leakage test.

Checkpoint не означает достижение полного Middle-level outcome и не заменяет Portfolio Release
1.0. Release 1.0 публикуется отдельно до начала AI-этапов; Releases 1.5 и 2.0 также получают
собственные tags, demos и evaluation reports.

## Обязательные портфельные артефакты

Артефакты создаются по коротким версионированным шаблонам. До Portfolio Release 1.0 dataset card и reproducibility manifest обязательны только для основного ML use case; отдельный полный комплект документов для каждой вспомогательной витрины не требуется. Документ считается полезным, только если он подтверждает решение, эксперимент, восстановление или воспроизводимость.

### Portfolio Release 1.0

- README с бизнес-задачей и quick start;
- архитектурная схема;
- data product contracts;
- ML use-case и feature contracts;
- source manifests и отчёт о покрытии предварительных 12 последовательных месяцев основного
  ML-набора;
- calendar-coverage и error-slice report для day-of-week/weekend/holiday;
- dataset card и reproducibility manifest;
- point-in-time/leakage tests;
- baseline model results как проверка пригодности data product;
- tracking report после первого baseline в MLflow с параметрами, метриками, dataset version,
  Git SHA и model artifact;
- scoring dataset contract и prediction manifest;
- воспроизводимый batch scoring report;
- event contract;
- data lineage;
- ADR index;
- unit, integration, contract и DQ tests;
- CI pipeline;
- единый Runtime Contract обязательных локальных профилей и описание secret boundary;
- resource budget/usage report со ссылкой на версию machine profile;
- pipeline template/checklist и подтверждение применения минимум к двум pipelines;
- Spark benchmark report;
- streaming benchmark report;
- Grafana screenshots;
- reconciliation report;
- failure scenarios;
- runbooks;
- demo script;
- короткое видео;
- ограничения и production improvements.

### Grounded LLM Release 1.5 и Agentic Release 2.0

- provider-neutral model adapter и structured-output contracts;
- versioned LLM и agent evaluation datasets;
- сравнение lexical, vector и hybrid retrieval с зафиксированной retrieval strategy и versioned embedding contract для выбранного vector/hybrid варианта;
- grounded assistant с цитатами и documented refusal behavior;
- read-only tool contracts и security threat model;
- regression reports для Releases 1.5 и 2.0;
- redacted response/agent traces и AgentOps dashboard;
- AI failure scenarios, runbooks и cost report;
- отдельные demo scripts для Grounded LLM Release 1.5 и Agentic Release 2.0.

## Первый спринт

### Цель

Зафиксировать требования и получить проверяемый data foundation без Kafka, Airflow и облака.

### Задачи

1. Зафиксировать entry profile, провести диагностическую карту переносимых software engineering навыков и определить конкретные Python/Data/AI bridge gaps.
2. Создать репозиторий и базовый CI.
3. Выбрать и скачать один неизменный месяц Yellow Taxi и snapshot Taxi Zones, сохранить source
   URLs, условия использования, checksum и manifest.
4. Создать воспроизводимый sample для tests.
5. Выполнить profiling.
6. Зафиксировать canonical trip schema draft.
7. Описать grain и contracts первых витрин.
8. Зафиксировать ML use case: entity, `feature_time`, target, horizon и метрику.
9. Описать training, scoring и prediction contracts.
10. Составить draft feature list с availability time и рисками leakage.
11. Загрузить sample в PostgreSQL.
12. Написать первые аналитические SQL-запросы.
13. Сохранить `EXPLAIN ANALYZE` и baseline timings.
14. Создать ADR:
    - источник и лицензия;
    - модель `source_record_id`, `event_id` и `business_fingerprint`;
    - временная семантика;
    - границы валидной поездки;
    - стратегия Raw storage;
    - source of truth.
15. Создать паспорт контрольной машины: CPU, RAM, тип и свободный объём диска, ОС, лимиты Docker/Spark, режим питания и версии компонентов.
16. Измерить фактическое потребление диска и памяти.
17. На основании фактических данных обновить план этапа 2 и сценарий измерения, по которому после первого end-to-end baseline будет зафиксирован resource budget Batch MVP.
18. Создать draft Runtime Contract начального окружения: профили, зависимости, configuration keys, secret boundary, validation, команды запуска и диагностики без значений секретов.

### Результат

- entry skill assessment с доказательствами, статусами «перенос / bridge / новая компетенция» и персонализированным порядком обучения;
- рабочий репозиторий;
- profiling report;
- sample dataset;
- manifests выбранного месяца Yellow Taxi и Taxi Zones;
- schema и contracts draft;
- ML use-case, training, scoring и prediction contracts, draft dataset card;
- SQL portfolio draft;
- шесть ADR;
- версионированный паспорт и фактическая оценка локальной машины;
- обоснованный план Batch MVP со сценарием измерения и последующей фиксации resource budget;
- draft Runtime Contract и документированная secret boundary.

### Спринт завершён, когда

Все результаты воспроизводятся по README без недокументированной конфигурации, Runtime Contract отделяет configuration от secret values, ключевые решения основаны на фактах из исходных данных, а ML use case имеет однозначные entity, target, prediction horizon и feature availability rules. Месячный baseline содержит измерения, по которым подтверждается или через ADR корректируется предварительная цель масштабирования основного ML-набора до 12 последовательных месяцев. Entry skill assessment подтверждает, какие инженерные навыки действительно переносятся из Android-разработки, и не заменяет доказательства новых Data/AI-компетенций.

## Definition of Done релизов

### Portfolio Release 1.0

UrbanFlow Portfolio Release 1.0 готов, когда автор может самостоятельно:

- развернуть систему с нуля;
- развернуть обязательные локальные профили по единому версионированному Runtime Contract без недокументированных настроек;
- показать ранний отказ при отсутствующей или невалидной обязательной конфигурации и отсутствие значений секретов в Git, логах и публикуемых артефактах;
- сопоставить фактическое потребление CPU, RAM и storage с версионированными resource budgets;
- показать общий pipeline template/checklist на двух pipelines и объяснить документированные отклонения;
- провести данные от источника до витрины;
- объяснить архитектуру и модель данных;
- безопасно повторить ingestion и backfill;
- доказать отсутствие двойного учёта;
- показать обработку late events;
- найти медленный Spark stage через Spark UI;
- восстановить pipeline после искусственного отказа;
- продемонстрировать schema evolution и compaction;
- восстановить ClickHouse из lakehouse;
- воспроизвести по manifest основной ML training dataset с 12 последовательными месяцами данных
  либо показать утверждённый ADR с измерениями, если месячный benchmark потребовал изменить
  предварительную цель;
- доказать отсутствие temporal leakage;
- показать спрос и ошибку модели по часу, дням недели, выходным и доступным праздничным датам с числом наблюдений;
- объяснить версию и coverage календаря, а также решение включить или не включить праздничные признаки после ablation-сравнения; не выдавать одно годовое наблюдение каждого праздника за доказанный устойчивый эффект;
- обучить простой baseline model как consumer acceptance test;
- воспроизвести MLflow tracking record baseline с параметрами, метриками, dataset version,
  Git SHA и model artifact;
- воспроизвести batch scoring и опубликованные predictions по manifest;
- привести воспроизводимые benchmark results;
- объяснить альтернативы и ограничения;
- провести 15–20-минутную техническую демонстрацию проекта.

### Grounded LLM Release 1.5

Grounded LLM Release 1.5 готов, когда автор может самостоятельно:

- воспроизвести knowledge index из опубликованных документов;
- объяснить выбор lexical, vector или hybrid retrieval, версию embedding/index и результаты Recall@k, MRR либо обоснованной альтернативной retrieval-метрики;
- объяснить границы model adapter, retrieval и deterministic validation;
- показать ответ с корректными citations и трассировкой версий;
- продемонстрировать явный отказ при недостатке подтверждений;
- доказать ограничения read-only data tool;
- запустить regression evaluation по versioned manifest;
- сравнить baseline и grounded pipeline по качеству, latency и cost;
- показать обработку invalid output, model timeout и prompt injection;
- провести отдельную техническую демонстрацию релиза.

### Agentic Release 2.0

Agentic Release 2.0 готов, когда автор может самостоятельно:

- объяснить, почему use case требует agent loop или почему часть сценариев оставлена workflow;
- выполнить обязательные read-only задачи через типизированные tools;
- показать enforcement permissions вне модели;
- продемонстрировать limits, termination и human handoff;
- воспроизвести agent evaluation run по manifest;
- восстановить ошибочную траекторию по execution trace;
- показать безопасное поведение при tool error, timeout и injection attempt;
- сравнить agent с deterministic workflow по task success, latency и cost;
- провести 15–20-минутную техническую демонстрацию Agentic Release 2.0.

## Правила приёмки

- результат принимается только по существующему артефакту и воспроизводимому сценарию;
- «сервис запускается» не заменяет проверку корректности, отказа, восстановления и ограничений;
- benchmark и AI evaluation выполняются по отдельному versioned protocol;
- необязательный scope не блокирует обязательный релиз;
- Project Status обновляется раньше README и презентационных материалов;
- релиз публикуется отдельно и не скрывается за последующим AI-этапом.

---

[← Benchmark and Evaluation Protocol](../quality/benchmark-and-evaluation.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Project Status →](../project-status.md)

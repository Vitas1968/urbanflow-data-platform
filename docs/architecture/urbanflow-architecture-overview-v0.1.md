# UrbanFlow Data Platform — Architecture Overview

| Параметр | Значение |
|---|---|
| Версия документа | 0.1 |
| Статус | Initial architecture baseline |
| Дата сверки | 2 декабря 2026 года |
| Область | UrbanFlow Data Platform целиком: Releases 1.0, 1.5 и 2.0 |
| Источник обязательного scope | [Master Plan v1.6](../urbanflow-data-platform-master-plan-v1.6.md) |
| Источник состояния реализации | [Статус проекта](../project-status.md) и текущие файлы репозитория |

## 1. Назначение и границы

Этот документ описывает устойчивую целевую архитектуру UrbanFlow, границы компонентов и её
поэтапное развитие от текущего минимального Python-проекта до трёх самостоятельных результатов:

1. **Portfolio Release 1.0** — Big Data Platform с ML-ready продуктами и batch scoring;
2. **Grounded LLM Release 1.5** — ассистент с проверяемыми источниками;
3. **Agentic Release 2.0** — управляемый аналитический агент с доступом только на чтение.

Для учебного проекта документ также служит картой понимания: он связывает каждый архитектурный
слой с причиной его появления, изучаемым механизмом, проверочным экспериментом и вопросами,
которые автор должен уметь объяснить без подсказки. Цель — не только собрать работающий стек, но
и последовательно понять, как данные, состояние, контракты и отказы проходят через всю систему.

Architecture Overview не является доказательством реализации, детальным ТЗ или заменой контрактов.
Он не фиксирует конкретные схемы, имена Kafka topics, API, порты, версии технологий и параметры
развёртывания, пока они не подтверждены реализацией, этапным ТЗ или ADR.

Статусы в документе:

- **Реализовано** — подтверждено текущими файлами репозитория;
- **Запланировано** — требуется Master Plan v1.6, но ещё не реализовано;
- **Решение не принято** — `TBD — требуется ADR`, profiling или измерение;
- **Вне scope** — сознательно исключено из обязательной траектории.

Все схемы, кроме снимка текущего состояния, показывают целевую архитектуру. Они не означают, что
изображённые сервисы уже работают.

## 2. Место документа в системе проектирования

```text
Master Plan v1.6
    задаёт цели, обязательный scope, порядок этапов и критерии релизов
        ↓
Architecture Overview
    фиксирует устойчивые границы системы, компонентов, данных и их эволюцию
        ↓
ADR
    утверждает одно конкретное решение, альтернативы, последствия и способ проверки
        ↓
Требования и ТЗ этапа
    уточняют контракты, параметры, версии, сценарии и acceptance criteria
        ↓
Реализация, тесты, manifests, benchmarks и runbooks
    дают проверяемое доказательство фактического поведения
```

При конфликте текущий код и проверенные артефакты определяют, что реализовано; Master Plan v1.6
определяет обязательную цель; `project-status.md` определяет состояние выполнения. Исторические
Master Plans не используются как источник текущих требований.

## 3. Текущий архитектурный baseline

На дату сверки подтверждено следующее.

| Область | Статус | Подтверждённое состояние |
|---|---|---|
| Python foundation | **Реализовано** | Минимальный пакет `urbanflow` версии `0.1.0` и CLI entry point |
| Автоматическая проверка | **Частично реализовано** | Есть один unit-тест и GitHub Actions workflow для Ruff и Pytest; фактический успешный запуск CI не подтверждён |
| Конфигурация проекта | **Реализовано** | `pyproject.toml`, базовые dev-зависимости, `.env.example`, ignore-правила для секретов и локальных данных |
| Документация | **Реализовано** | README, Master Plan v1.6, project status, ADR template и паспорт контрольной машины |
| Данные и contracts | **Запланировано** | Raw, sample, profiling, manifests, schemas и data contracts отсутствуют |
| Data platform runtime | **Запланировано** | PostgreSQL, MinIO, Spark, Airflow, Kafka, Iceberg, ClickHouse и monitoring ещё не добавлены |
| ML, LLM и agent layer | **Запланировано** | Код, datasets, models, adapters, tools и evaluations отсутствуют |

Текущий этап — **Этап 0: требования, profiling и contracts**. Наличие целевого компонента в этом
документе не меняет его статус на реализованный.

### 3.1. Учебная функция архитектуры

Каждый этап UrbanFlow проходит пять обязательных частей из Master Plan:

1. **Теория** — понять назначение компонента, внутренний механизм и компромиссы.
2. **Реализация** — встроить механизм в один работающий вертикальный срез UrbanFlow.
3. **Эксперимент** — сформулировать вопрос, зафиксировать условия и метрики, получить наблюдение.
4. **Портфельный результат** — сохранить код, contract, ADR, benchmark, report или demo.
5. **Защита** — своими словами объяснить выбор, data flow, state, failure modes и границы решения.

Запуск сервиса или повторение tutorial не завершает этап. Компонент считается освоенным, когда
автор может проследить вход и выход, назвать владельца данных и источник истины, объяснить
состояние и семантику повторной обработки, воспроизвести отказ и обосновать решение измерением.

### 3.2. Как разбирать каждый компонент

Перед реализацией нового компонента автор последовательно отвечает на вопросы:

1. Какую проверяемую проблему текущего этапа он решает и почему существующих компонентов мало?
2. Какие входы, выходы, grain, ключи, временная семантика и версии образуют его контракт?
3. Где хранится состояние, кто имеет право записи и что является source of truth?
4. Как проходит обычный успешный сценарий от источника до потребителя?
5. Что происходит при повторе, опоздании, частичном результате, рестарте и недоступности sink?
6. Какие метрики и эксперимент отличат рабочее решение от случайно запустившегося demo?
7. Какие альтернативы рассмотрены, почему выбран текущий вариант и что изменилось бы в production?

Ответы сначала фиксируются в contract, ADR или плане эксперимента, затем проверяются кодом и
наблюдением. Неизвестный механизм не маскируется конфигурацией «как в примере»: он остаётся
`TBD — требуется ADR` или блокирующим вопросом до получения evidence.

### 3.3. Пошаговая карта понимания

Таблица задаёт учебную логику архитектурной эволюции. Детальные задачи и критерии готовности
остаются в Master Plan и этапных ТЗ.

| Этап | Главный вопрос | Что нужно понять до реализации | Проверка понимания | Что автор защищает |
|---|---|---|---|---|
| 0. Требования и contracts | Какие факты и продукты действительно нужны? | System boundary, profiling, grain, keys, time, data contracts, ADR, configuration/secrets | Найти реальные дефекты sample и проверить пригодность данных для выбранного прогноза | Почему выбраны такие границы, идентичность, время и source of truth |
| 1. SQL и моделирование | Как выразить бизнес-вопрос в воспроизводимой модели и запросе? | Facts/dimensions, joins, windows, indexes, transactions и query plans | Сравнить планы и timings до и после обоснованного индекса | Grain, ключи, формулу витрины и причину изменения плана |
| 2. Batch MVP | Как провести один файл до проверяемого аналитического результата? | HTTP/retries/checksums, object storage, Parquet, Spark DataFrame, partitioning и lineage | Сравнить CSV/JSON/Parquet и измерить CPU, RAM, storage, spill | Путь Raw → Bronze → Silver → Gold → ClickHouse и идемпотентный ingestion |
| 3. Reliable Batch | Как безопасно повторить, восстановить и переиздать расчёт? | Airflow lifecycle, idempotency, atomic publication, DQ, backfill и reconciliation | Прервать разные шаги, повторить run и внедрить DQ/leakage violation | Почему повтор не создаёт дубль или частичный Gold и как работает runbook |
| 4. Spark at Scale | Что реально происходит в распределённом job? | Execution plan, shuffle, skew, joins, memory, caching, small files и point-in-time features | Сравнить две стратегии одной операции по duration, shuffle, spill и file count | Где найдено узкое место и почему измерение подтверждает оптимизацию |
| 5. Streaming Beta | Как система обрабатывает время, состояние, повторы и опоздания? | Kafka offsets/groups, delivery semantics, windows, watermark, checkpoint и state retention | Прогнать duplicate, late event, restart, batch/stream duplicate и late duplicate after retention | Почему система at-least-once, где действует dedup и зачем нужна reconciliation |
| 6. Lakehouse | Как версионировать канонические данные и безопасно эволюционировать их? | Iceberg snapshots/manifests, atomic commits, schema/partition evolution и compaction | Изменить schema, воспроизвести snapshot, rollback и повторно собрать ML dataset | Почему Silver — source of truth и как time travel помогает recovery |
| 7. Serving и operations | Как обнаружить и восстановить отказ по наблюдаемым сигналам? | ClickHouse layout, SLI/SLO, metrics, logs, alerts, budgets и runbooks | Вызвать контролируемые сбои sink/consumer/job/data/disk/resource budget | Как сигнал связан с причиной, recovery path и ограничением локальной машины |
| 8. Portfolio 1.0 | Можно ли воспроизвести и защитить всю систему без устных подсказок? | Release engineering, CI, runtime/secret validation, documentation и ML consumer validation | Чистый запуск независимым человеком, rebuild dataset и batch scoring | Полный путь от бизнес-задачи до prediction, recovery и стоимости масштабирования |
| AI-1. LLM foundation | Как измеримо и безопасно вызвать модель как внешний компонент? | Model API, prompting, structured outputs, schema validation, evals, latency и cost | Сравнить две model/prompt configurations на одном evaluation set | Выбор adapter/configuration, invalid output handling и стоимость корректного ответа |
| AI-2. Grounded Assistant | Как ответ связать с опубликованным evidence? | Publishing, retrieval, chunking/ranking, citations, refusal и prompt-injection boundary | Сравнить baseline без retrieval с grounded pipeline | Почему ответ подтверждён, когда нужен отказ и почему tool остаётся read-only |
| AI-3. Agent Engineering | Когда нужен agent loop и как ограничить его полномочия? | Workflow vs agent, state, tools, policies, termination, handoff и traces | Сравнить workflow и agent loop по task success, calls, violations, latency и cost | Почему permissions проверяются вне модели и как восстановить trajectory |
| AI-4. Agentic Release | Как эксплуатировать и регрессировать AI-слой? | AgentOps, offline/online signals, threat model, cost budgets и failure taxonomy | Выполнить failure matrix model/retrieval/output/tool/limits/injection | Безопасная остановка, отсутствие внешнего эффекта, regression и recovery |
| Optional cluster experiment | Что нельзя честно измерить на одной машине? | Network, distributed storage, node failure, scaling и cloud cost | Один заранее выбранный multi-node вопрос с teardown и cost report | Отличие локального benchmark от распределённого результата |

### 3.4. Правило выбора востребованного стека

Основной стек UrbanFlow формируется **market-first**: по умолчанию выбираются распространённые
инструменты, которые регулярно указаны в вакансиях целевой роли и подтверждены реальными проектами
работодателей. Технически интересный, но редкий инструмент не заменяет востребованный аналог в
критическом пути проекта только ради новизны или необычности портфолио.

Перед началом этапа создаётся dated market snapshot:

- фиксируются целевая роль, seniority, география или remote-рынок, дата и источники вакансий;
- различаются обязательное требование, желательное требование и простое упоминание;
- оцениваются частота инструмента у разных работодателей и его типичные сочетания с другими
  компонентами стека;
- engineering blogs, публичные доклады и архитектурные материалы самих компаний подтверждают,
  что инструмент используется в реальных проектах, а не только упоминается в вакансии;
- кандидаты ранжируются по рыночной востребованности, после чего среди лидирующих вариантов
  проверяются архитектурная пригодность, совместимость, поддерживаемые версии, локальные ресурсы и
  возможность получить глубокий hands-on опыт.

Инструмент получает один из статусов:

- **Core market stack** — регулярно встречается в вакансиях и реальных проектах; используется в
  основном решении UrbanFlow и получает полноценный operational сценарий и защиту;
- **Secondary market tool** — применяется работодателями, но встречается реже либо нужен для
  дополнительной архитектурной компетенции; не вытесняет core без подтверждённой причины;
- **Experimental / emerging tool** — новый перспективный кандидат; исследуется только отдельным
  ограниченным экспериментом после реализации востребованного core-варианта;
- **Supporting library** — внутренняя зависимость, которая не позиционируется как ключевая часть
  собеседовательного стека;
- **Deferred / rejected** — экзотичный, невостребованный или не подходящий проекту вариант.

Новый перспективный инструмент переводится в core только после того, как свежая выборка вакансий
и материалы нескольких работодателей подтверждают реальный спрос и применение. До этого он не
попадает в критический data path и не увеличивает обязательный scope релиза.

Актуальность основного стека проверяется в начале соответствующего этапа, перед портфельным
release и непосредственно перед активным выходом на собеседования. Если за время разработки рынок
существенно изменился, сначала оценивается замена или небольшой bridge experiment с новым
востребованным аналогом. Изменение, затрагивающее обязательный scope, source of truth, data
products, целевую архитектуру или критерии релиза, требует решения владельца и новой версии Master
Plan.

Портфельный проект не выдаётся за коммерческий production-опыт. Он подтверждает hands-on опыт с
рыночно востребованным инструментом: проектирование, интеграцию, конфигурацию, диагностику,
benchmark, failure/recovery и объяснение trade-offs.

## 4. Цели и архитектурные ограничения

UrbanFlow должен принимать публичные исторические данные городских поездок и их управляемый
replay, обрабатывать их в batch- и streaming-режимах, хранить проверенные факты в lakehouse и
публиковать аналитические, ML- и AI-ready продукты с воспроизводимостью, lineage, контролем
качества и наблюдаемым восстановлением.

Обязательные ограничения:

- Raw неизменяем; производные слои должны пересоздаваться из Raw и версионированных контрактов;
- канонический источник истины для проверенных фактов — Silver/Iceberg; ClickHouse производен;
- batch и streaming сходятся по единой идентичности события и не обещают end-to-end exactly-once;
- streaming-представления предварительны, batch reconciliation формирует финальный результат;
- публикация Gold и ML datasets блокируется quality gates;
- feature logic общая для training и scoring, будущие данные не используются;
- AI читает только опубликованные продукты и не становится источником истины;
- permissions, limits и policy enforcement находятся вне модели;
- секреты не хранятся в Git, логах, manifests, traces и демонстрационных артефактах;
- локальные профили и resource budgets появляются по мере реализации и подтверждаются измерениями;
- конкретные topology, partitioning, file sizing и не зафиксированные ниже thresholds выбираются
  по profiling/benchmarks.

### 4.1. Начальные SLO и проверяемые цели

Master Plan v1.6 задаёт следующие начальные цели для контрольной локальной машины. Это
**запланированные критерии**, а не подтверждённые характеристики текущей реализации. После первого
baseline они могут быть изменены один раз через ADR с объяснением причин; stretch target не
блокирует Portfolio Release 1.0.

| Метрика | Начальная цель |
|---|---:|
| Streaming throughput | Не менее 1 000 events/s стабильно |
| Stretch streaming throughput | 10 000 events/s с документированными ограничениями |
| Streaming end-to-end latency | p95 не более 60 секунд при baseline load |
| Recovery streaming job | Не более 5 минут после рестарта процесса |
| ClickHouse latency | p95 не более 2 секунд для пяти ключевых запросов |
| Duplicate effect | 0 повторно учтённых событий в контрольном тесте |
| Injected DQ violations | 100% обнаружены до финальной публикации |
| Backfill reproducibility | Одинаковый business result и reconciliation checksum |
| ML dataset reproducibility | Одинаковые строки и dataset checksum по одному manifest |
| Leakage control | 0 нарушений в обязательном point-in-time test suite |
| Prediction reproducibility | Scoring run воспроизводится по prediction manifest |

`Duplicate effect = 0`, `Injected DQ violations = 100%` и `Leakage control = 0` относятся только к
версионированным контрольным сценариям, определённым Master Plan, и не обещают обнаружение любого
неизвестного дефекта. Batch duration фиксируется для 1, 10 и 50 млн записей после появления
воспроизводимого Spark benchmark; 100+ млн — portfolio-scale эксперимент.

## 5. Пользователи и основные сценарии

| Пользователь | Основной сценарий | Результат |
|---|---|---|
| Аналитик или менеджер | Исследует спрос, выручку, маршруты, длительность, погоду и качество | Финальные Gold-витрины и быстрые запросы в ClickHouse |
| Операционный центр | Наблюдает спрос в окнах, lag, latency, late/rejected events и состояние pipelines | Предварительные realtime-витрины и operational dashboards |
| Data Scientist / ML Engineer | Получает point-in-time корректный набор для временного прогноза | Версионированные training/scoring datasets и manifests |
| Операционный потребитель ML | Планирует нагрузку по прогнозу спроса | Опубликованные batch predictions и детерминированные производные расчёты |
| Пользователь Grounded Assistant | Задаёт вопросы о contracts, lineage, качестве, метриках и прогнозах | Ответ с citations или явный отказ |
| Data Operations | Исследует freshness, quality и аналитические показатели | Read-only agent run с ограниченными tools и воспроизводимой трассой |

## 6. Граница системы и внешние зависимости

### 6.1. Публичные источники

| Источник | Роль | Статус и ограничение |
|---|---|---|
| NYC TLC Trip Record Data | Исторические факты поездок; начальный scope — один месяц Yellow Taxi | **Запланировано**; конкретный месяц, URL, лицензия и checksum должны быть зафиксированы |
| NYC Taxi Zones | Версионируемый справочник pickup/dropoff zones | **Запланировано** |
| Публичные погодные данные | Почасовая погода Нью-Йорка для enrichment и backtest | **Запланировано**; provider и contract: `TBD — требуется ADR` |
| Публичный справочник транспортных хабов | Связь taxi zone с аэропортом, вокзалом, автобусным или паромным терминалом | **Запланировано**; источник и правила близости: `TBD — требуется ADR` |
| Публичные агрегированные отчёты TLC | Необязательный исторический контекст активного парка | **Необязательно**; не является доступностью машин по зоне/часу |
| Model API | Внешняя модель за provider-neutral adapter | **Запланировано для Release 1.5**; provider выбирается перед AI-1 |

### 6.2. Явно исключённые данные

**Вне scope:** закрытые dispatch-данные, GPS-телеметрия, статусы и фактическое местоположение машин,
смены водителей, запросы без состоявшейся поездки, отмены, фактическое ожидание, невыполненный спрос,
внутренние cost-данные и фактическая прибыль. Поэтому UrbanFlow не заявляет фактическую
доступность машин, реальное время ожидания или прибыль. «Потребность в машинах» — нормативный
сценарный расчёт, а не наблюдение парка.

### 6.3. System Context

```mermaid
flowchart LR
    TLC["NYC TLC Trip Records"]
    ZONES["Taxi Zones и публичные хабы"]
    WEATHER["Публичная погода"]
    MODEL["Внешний Model API"]

    UF["UrbanFlow Data Platform\nцелевая система"]

    ANALYST["Аналитик / менеджер"]
    OPS["Операционный центр / Data Operations"]
    DS["Data Scientist / ML Engineer"]

    TLC --> UF
    ZONES --> UF
    WEATHER --> UF
    UF <--> MODEL
    UF --> ANALYST
    UF --> OPS
    UF --> DS
```

Реальный transactional ride service не интегрируется. Event Replay имитирует поток, читая
исторический Raw с сохранением исходного `event_time` и стабильного `event_id`.

## 7. Общая целевая архитектура

```mermaid
flowchart TB
    subgraph Sources["Публичные источники"]
        S1["TLC files"]
        S2["Zones / hubs"]
        S3["Weather"]
    end

    subgraph DataPlane["Data plane — Release 1.0"]
        ING["Python ingestion"]
        RAW[("Immutable Raw\nMinIO / S3-compatible")]
        BATCH["Spark Batch"]
        REPLAY["Event Replay"]
        KAFKA[("Kafka")]
        STREAM["Spark Structured Streaming"]
        BRONZE[("Bronze")]
        DQ["Validation / DQ"]
        SILVER[("Canonical Silver\nIceberg")]
        GOLD[("Gold")]
        QUAR[("Quarantine")]
        CH[("ClickHouse serving")]
        ML["ML datasets / scoring"]
    end

    subgraph Control["Control и operations"]
        AIRFLOW["Airflow finite workflows"]
        OBS["Prometheus / Grafana / logs"]
        CONTRACTS["Contracts / ADR / manifests / runbooks"]
    end

    subgraph AI["AI layer — Releases 1.5 и 2.0"]
        KNOW["Knowledge publishing / retrieval"]
        TOOLS["Read-only data tools"]
        ASSIST["Grounded Assistant"]
        AGENT["Read-only Agent"]
        EVAL["Evaluations / redacted traces"]
    end

    Sources --> ING --> RAW
    RAW --> BATCH --> BRONZE
    RAW --> REPLAY --> KAFKA --> STREAM --> BRONZE
    BRONZE --> DQ
    DQ --> SILVER
    DQ --> QUAR
    SILVER --> GOLD --> CH
    SILVER --> ML --> CH
    AIRFLOW -. orchestrates .-> ING
    AIRFLOW -. orchestrates .-> BATCH
    AIRFLOW -. orchestrates .-> ML
    DataPlane -. metrics .-> OBS
    CONTRACTS --> KNOW
    GOLD --> TOOLS
    CH --> TOOLS
    KNOW --> ASSIST
    TOOLS --> ASSIST
    KNOW --> AGENT
    TOOLS --> AGENT
    ASSIST --> EVAL
    AGENT --> EVAL
```

## 8. Слои данных и source of truth

| Слой | Назначение | Владелец записи | Источник истины / восстановление | Статус |
|---|---|---|---|---|
| Raw | Неизменяемые файлы, checksum и source metadata | Ingestion | Оригинальный публичный источник + download manifest; Raw повторно скачивается по manifest | **Запланировано, этап 2** |
| Bronze | Нормализованные записи и ingestion metadata без канонического бизнес-утверждения | Batch/stream processing | Пересоздаётся из Raw | **Запланировано, этап 2** |
| Quarantine | Невалидные записи и причины отклонения | Validation/DQ | Пересоздаётся из соответствующего входа и версии правил | **Запланировано, этап 2** |
| Silver | Проверенные канонические факты поездок | Canonicalization pipeline | **Канонический source of truth**; восстанавливается из Raw через Bronze и contracts | **Parquet: этап 2; Iceberg: этап 6** |
| Gold | Воспроизводимые финальные аналитические продукты | Gold jobs | Производен от versioned Silver snapshot и кода расчёта | **Запланировано, этапы 2–7** |
| Realtime | Предварительные оконные агрегаты | Streaming job | Не финален; сверяется и переиздаётся batch-процессом | **Запланировано, этап 5** |
| ML Features / Training / Scoring | Point-in-time features, labels, splits и immutable dataset versions | Feature pipeline | Производны от Silver snapshot, feature contract и manifest | **Запланировано, этапы 4, 6 и 8** |
| Predictions | Версионированные batch-прогнозы | Scoring job | Производны от scoring dataset, model artifact и prediction manifest | **Запланировано, этап 8** |
| Serving | Быстрые аналитические представления | Publication jobs | ClickHouse не source of truth; восстанавливается из Gold/predictions | **Запланировано, этапы 2 и 7** |
| AI Knowledge | Опубликованные версии contracts, ADR, dataset cards, runbooks и quality summaries | Knowledge publisher | Документы — разрешённый источник; retrieval index полностью производен | **Запланировано, Release 1.5** |
| AI Evaluations / Traces | Cases, regression results и redacted execution traces | Evaluation/agent runtime | Версионированные manifests и ограниченные retention/redaction policies | **Запланировано, Releases 1.5–2.0** |

### 8.1. Именованные Gold- и realtime-продукты

ML- и AI-продукты далее раскрыты подробнее из-за дополнительных требований к temporal
correctness, manifests, grounding и policy. Для равномерного охвата ниже зафиксирован целевой
каталог аналитических продуктов Master Plan; схемы и физическая реализация остаются предметом
контрактов соответствующих этапов.

| Финальный продукт | Grain | Режим / назначение |
|---|---|---|
| `trips_per_hour` | час × pickup zone | Batch final; динамика спроса |
| `revenue_per_zone` | день × pickup zone | Batch final; выручка и средний чек |
| `popular_routes` | день × pickup zone × dropoff zone | Batch final; популярные направления |
| `average_trip_duration` | час × pickup zone | Batch final; скорость и длительность |
| `demand_by_weather` | час × zone × weather class | Batch final; влияние погоды |
| `data_quality_summary` | pipeline run × dataset | Batch final; качество данных |
| `pipeline_freshness` | pipeline × момент измерения | Operational; свежесть данных |

| Оперативный продукт | Grain | Статус / назначение |
|---|---|---|
| `realtime_demand_5m` | окно 5 минут × zone | Предварительный до закрытия watermark |
| `realtime_revenue_15m` | окно 15 минут × zone | Предварительный до reconciliation |
| `stream_health` | consumer group × момент измерения | Технический operational product |

Raw не перезаписывается. Изменения Silver/Gold выполняются только документированными идемпотентными
операциями. Конкретные bucket names, physical paths, retention и cleanup policy:
`TBD — требуется ADR` и Runtime Contract.

## 9. Batch- и streaming-потоки

```mermaid
flowchart LR
    SRC["Public files"] --> ING["Download + checksum + manifest"]
    ING --> RAW[("Raw")]

    RAW --> BATCH["Spark batch"]
    BATCH --> BRONZE[("Bronze")]

    RAW --> REPLAY["Event Replay\nstable event_id"]
    REPLAY --> KAFKA[("Kafka")]
    KAFKA --> STREAM["Structured Streaming\nwindows / watermark / bounded dedup"]
    STREAM --> BRONZE
    STREAM --> RT[("Provisional realtime")]

    BRONZE --> VALIDATE["Validate + canonicalize"]
    VALIDATE -->|valid| SILVER[("Silver / Iceberg")]
    VALIDATE -->|invalid| QUAR[("Quarantine")]
    SILVER --> GOLD["Final Gold jobs"]
    GOLD --> CH[("ClickHouse")]
    RT --> CH
    SILVER --> RECON["Batch reconciliation"]
    RECON --> GOLD
    RECON --> CH
```

### 9.1. Идентичность, идемпотентность и доставка

- `source_record_id` стабильно идентифицирует запись в конкретном неизменяемом Raw;
- `event_id` является авторитетным ключом схождения batch и streaming;
- `business_fingerprint` служит только диагностике вероятных бизнес-дубликатов;
- Event Replay повторно использует `event_id`, а не создаёт новый;
- целевой контракт — at-least-once delivery с идемпотентной обработкой;
- bounded stateful deduplication действует в пределах утверждённого state-retention window;
- поздний дубль после окна устраняется финальной lakehouse reconciliation;
- проект не заявляет end-to-end exactly-once.

Формула идентификаторов, политика исправленных source files, окно state retention и фактическая
семантика каждого sink: `TBD — требуется ADR` после profiling и failure tests.

### 9.2. Late events, reconciliation и backfill

Watermark определяет закрытие оперативного окна, но не удаляет обязанность финальной сверки.
Политика должна различать событие до watermark, событие после watermark и поздний дубль после
очистки state. Batch reconciliation сравнивает вход, accepted, rejected/quarantined и published
records, затем идемпотентно переиздаёт закрытый период. Backfill читает зафиксированную версию Raw,
использует те же contracts и публикует эквивалентный business result без двойного учёта.

Конкретные watermark, максимально допустимое опоздание, atomic publication protocol и checksum
reconciliation: `TBD — требуется ADR`.

## 10. Паспорта основных компонентов

В колонке «владелец данных» указан компонент, который имеет право записывать соответствующий
продукт, а не организационная роль.

### 10.1. Data plane и serving

| Компонент | Ответственность | Входы → выходы | Владелец данных / source of truth | Основные контракты | Режим | Ключевые failure modes | Сознательно не делает | Появление |
|---|---|---|---|---|---|---|---|---|
| Python ingestion | Скачать, проверить checksum, создать manifest и положить неизменяемый source object | Публичные HTTP/files → Raw + manifest | Ingestion пишет Raw; источник + manifest подтверждают происхождение | Source/license, download manifest, retry/timeout, checksum | Batch | Недоступный источник, partial/corrupt file, schema drift | Не очищает бизнес-данные и не перезаписывает Raw | Этап 2 |
| Raw object storage | Хранить immutable source objects и metadata | Ingestion → versioned files | Только ingestion; исходник для восстановления | Immutability, retention, cleanup, source checksum | Storage | Потеря объекта, low disk, неверный checksum | Не служит BI и не является canonical business layer | Этап 2 |
| PostgreSQL | Дать среду для ранней SQL-практики и моделирования; при отдельном необязательном решении стать CDC source | Публично производный sample/load → relational models и query results | SQL load jobs пишут учебные таблицы; PostgreSQL не canonical source of truth | DDL, grain/keys, load manifest, SQL checks; CDC contract только в optional track | Batch/analytical; optional CDC source | Duplicate/partial load, schema mismatch, slow query | Не является ядром lakehouse | Этап 1; optional CDC после Release 1.0 |
| Spark Batch | Нормализация, joins, backfill, final calculations | Raw/Bronze/Silver → Bronze/Silver/Gold | Batch jobs пишут производные datasets; Silver — canonical после validation | Schema/data product contracts, run manifest, idempotency | Batch | OOM, skew, spill, partial output, small files | Не обслуживает пользовательские запросы | Этап 2, масштабирование этап 4 |
| Event Replay | Воспроизводимо превратить Raw record в поток | Raw + event contract → events | Replay не владеет фактом; сохраняет authoritative `event_id` | Event schema/version, time scaling, rate/late/duplicate controls | Streaming source | Повтор, pause, rate burst, неверная временная шкала | Не изображает реальный live-source | Этап 5 |
| Kafka | Доставка и временная буферизация | Replay events → ordered partition streams | Producer владеет event payload; Kafka не historical truth | Topic/partition/retention strategy, serialization contract | Streaming | Broker loss, lag, rebalance, retention expiry | Не хранит каноническую историю | Этап 5 |
| Spark Structured Streaming | Windows, watermark, bounded dedup и provisional aggregates | Kafka → Bronze/Silver candidates + realtime marts + checkpoint | Streaming job пишет provisional outputs/state; финал остаётся за reconciliation | Event-time, watermark, state, checkpoint, sink contracts | Streaming | Checkpoint corruption, state growth, late data, sink retry | Не объявляет provisional output финальным | Этап 5 |
| Validation / DQ | Проверить schema, ranges, uniqueness, completeness и публикационные gates | Bronze/features → valid + rejected | DQ пишет results/quarantine; не меняет source truth скрытно | Versioned DQ rules, rejection reason, quality summary | Batch/stream | False reject/accept, rule drift, missing metrics | Не исправляет запись без явного правила | Этапы 2–3 |
| Quarantine | Сохранить отклонённые records с причиной и lineage | DQ rejects → quarantined records | DQ pipeline; восстанавливается повторной проверкой входа | Rejection schema, retention, reprocessing policy | Batch/stream | Потеря причины, бесконтрольный рост | Не является корзиной для молчаливой потери данных | Этап 2 |
| Silver / Iceberg | Хранить проверенный canonical `trip_facts` | Valid canonical records → snapshots | Canonicalization pipeline; canonical source of truth | Canonical schema, identity, snapshots, evolution, commits | Batch + convergence | Commit conflict, schema incompatibility, duplicate fact | Не служит UI и не принимает произвольные notebook writes | Parquet этап 2; Iceberg этап 6 |
| Gold jobs | Выпускать воспроизводимые аналитические продукты | Silver snapshot → Gold datasets | Gold job владеет своей витриной; source truth — Silver + contract | Grain/key/formula, cadence, backfill, freshness, DQ | Batch final | Неполный период, неверный grain, partial publish | Не хранит исходники | Этапы 2–7 |
| ClickHouse publication | Идемпотентно публиковать быстрые serving views | Gold/realtime/predictions → query tables | Publication job; ClickHouse производен | Publication/version status, query contract, recovery | Serving | Duplicate publish, stale view, unavailable sink | Не становится единственным хранилищем результата | Первый slice этап 2; полный этап 7 |

### 10.2. Control, ML и AI plane

| Компонент | Ответственность | Входы → выходы | Владелец данных / source of truth | Основные контракты | Режим | Ключевые failure modes | Сознательно не делает | Появление |
|---|---|---|---|---|---|---|---|---|
| Airflow | Оркестрировать конечные ingestion, batch, backfill, reconciliation и maintenance workflows | Schedules/manifests → finite task runs | DAG/task owns run state; data truth остаётся в data layers | DAG params, retries, idempotency, runbook | Batch control | Retry storm, partial DAG, scheduler outage | Не управляет вечным streaming process | Этап 3 |
| Observability | Собирать metrics, structured logs, dashboards и alerts | Components → Prometheus/logs → Grafana | Каждый producer владеет сигналом; dashboards производны | SLI/SLO, labels, `pipeline_run_id`, retention | Operations | Missing metrics, cardinality, alert noise | Не исправляет данные | Этапы 5–7 |
| Feature pipeline | Единообразно строить point-in-time features и labels | Silver + calendars/weather → feature/label products | Feature pipeline; source truth — Silver snapshot + feature contract | Entity/time/horizon, availability, joins, leakage | Batch | Temporal leakage, DST error, training/scoring skew | Не переносит feature logic в notebook | Этап 4 |
| Dataset publisher | Выпускать immutable training/scoring versions и manifests | Features/labels → datasets + manifest | Dataset publisher; manifest связывает snapshots/code/contracts | Split, checksum, dataset version, reproducibility | Batch | Overlap split, missing lineage, non-reproducible output | Не обучает модель | Этапы 4 и 6 |
| Baseline training | Проверить пригодность data product простым временным baseline | Training dataset → model artifact + metrics | Training job владеет artifact; dataset остаётся truth для input | Model/dataset version, temporal validation, MAE/RMSE | Batch | Leakage, overfit, unreproducible environment | Не является глубоким AutoML/MLOps | Этап 8 |
| Batch scoring | Рассчитать и опубликовать predictions | Scoring dataset + model → predictions + manifest | Scoring job; truth — model + scoring dataset + manifest | Prediction grain/time/version, publication | Batch/serving | Version mismatch, stale features, partial publish | Не предоставляет online model serving | Этап 8 |
| Knowledge publishing | Опубликовать разрешённые документы с version/source metadata | Contracts/ADR/cards/runbooks/quality → knowledge docs | Publisher владеет knowledge dataset; source documents остаются truth | Document id/version/checksum/validity | Batch | Stale/poisoned content, missing provenance | Не индексирует Raw и секреты | Release 1.5 |
| Retrieval | Найти разрешённый контекст и собрать evidence | Knowledge docs → ranked context + citations | Indexer владеет производным index; docs — source of truth | Index version, filters, ranking, citation mapping | Serving | Empty/irrelevant context, stale index, injection text | Не решает permissions и не выдумывает факты | Release 1.5 |
| Model adapter | Скрыть provider-specific вызов, валидировать structured output и usage | Typed request → typed response + usage metadata | Adapter пишет response metadata; provider не business truth | Request/response schema, retry, timeout, usage/cost | Serving | Timeout, rate limit, invalid output, provider outage | Не содержит provider-specific business rules | AI-1 |
| Read-only data tools | Выполнить ограниченный запрос к опубликованным данным | Typed tool call → bounded result + provenance | Tool runtime пишет audit result; Silver/Gold/serving остаются truth | Allowlist, read-only operations, limit, timeout, output schema | Serving | Unsafe query attempt, timeout, oversized result | Не даёт модели shell, arbitrary SQL или writes | Release 1.5 |
| Grounded Assistant / Forecast Copilot | Ответить по evidence, объяснить published predictions и расчёты | Retrieval/tool evidence → cited answer/refusal | Response store владеет ответом; источники/predictions — truth | Prompt/schema/citation/refusal, trace versions | Serving | Hallucination, bad citation, prompt injection, tool error | Не создаёт числовой прогноз из свободного текста | Release 1.5 |
| Agent runtime | Спланировать ограниченную read-only задачу и сохранить trajectory | User task + allowed tools → result/handoff + trace | Agent runtime владеет trace; data products — truth | State, allowed tools, step/time/cost limits, termination | Serving | Loop, wrong tool, policy violation, budget exhaustion | Не меняет данные/инфраструктуру; не auto-resume после handoff | Release 2.0 |
| Evaluation pipeline | Проверить regression качества, безопасности, latency и cost | Versioned cases + assistant/agent → reports | Evaluator владеет run report; cases/manifests — evidence base | Rubrics, deterministic checks, versions, redaction | Batch | Flaky evaluator, biased cases, leaked sensitive output | Не заменяет production monitoring и не полагается только на LLM judge | AI-1, расширение Releases 1.5–2.0 |

## 11. ML-ready architecture и каталог прогнозов

```mermaid
flowchart LR
    SILVER[("Silver snapshot")]
    CAL["Versioned calendar"]
    WX["Weather available by feature_time"]
    FEAT["Shared feature pipeline\npoint-in-time joins"]
    TRAIN[("Versioned training dataset\nchronological split + manifest")]
    SCORE[("Versioned scoring dataset\nwithout future label")]
    LEARN["Simple baseline training"]
    MODEL[("Versioned model artifact")]
    INFER["Batch scoring"]
    PRED[("Demand forecast predictions\n+ prediction manifest")]
    SERVE[("ClickHouse")]

    SILVER --> FEAT
    CAL --> FEAT
    WX --> FEAT
    FEAT --> TRAIN --> LEARN --> MODEL
    FEAT --> SCORE --> INFER
    MODEL --> INFER --> PRED --> SERVE
```

Обязательный use case Release 1.0 — число поездок для pickup zone на следующий абсолютный час.
Training/scoring используют одну feature implementation. Splits хронологические. Manifest связывает
dataset с source manifests, Iceberg snapshots, contract version и кодом. Каждая prediction
трассируется до scoring dataset, feature contract, model artifact и pipeline run.

| Приоритет | Сценарий | Архитектурная граница |
|---|---|---|
| Обязательный Release 1.0 | Прогноз спроса по зоне на следующий час | Первый ML data product и основа производных сценариев |
| После baseline | Пики и риск перегрузки | Детерминированный threshold над published demand forecast, пока отдельная модель не обоснована |
| После baseline | Нормативная потребность в машинах | Детерминированный расчёт из спроса, длительности и целевой service metric; не фактическая доступность |
| Следующий ML use case | Выручка и средний чек | Отдельный contract финансовой метрики, target, horizon, datasets и reconciliation |
| Экспериментальный | Длительность поездки | Отдельный point-in-time contract и метрики |
| После profiling | Пассажиропоток | Только при доказанном качестве `passenger_count` |
| Планируемый аналитико-прогнозный | Потоки маршрутов и рекомендации по перераспределению | Ожидаемые направления pickup → dropoff требуют достаточной плотности и отдельного контракта; рекомендация не является автоматической командой и не подтверждает реальное положение машин |
| Планируемый аналитико-прогнозный | Такси-поток к транспортным хабам | Использует версионированный hub mapping; показывает поток такси в зоне хаба, а не пассажиропоток соответствующего транспорта |
| Сценарный | Влияние погоды | Для будущего периода — только прогноз погоды, доступный к `feature_time` |
| Detection | Аномалия спроса | Отклонение от published forecast/history, не новый числовой forecast |
| **Вне scope** | Доступность, ожидание, отмены, unmet demand, прибыль | Требуют закрытых dispatch/request/GPS/cost данных |

Baseline algorithm, holiday calendar, достаточность coverage, service metric для потребности и
financial target для revenue: `TBD — требуется ADR` после profiling/ablation.

## 12. Grounded LLM и agent layer

```mermaid
flowchart TB
    DOCS["Published contracts / ADR / cards / runbooks"] --> PUB["Knowledge publishing"]
    PUB --> KDOC[("Versioned knowledge documents")]
    KDOC --> RET["Retrieval"]

    GOLD[("Gold / quality metadata")] --> TOOL["Read-only data tool gateway"]
    CH[("ClickHouse")] --> TOOL
    PRED[("Published predictions")] --> TOOL

    ADAPTER["Provider-neutral model adapter"] --> ASSIST["Grounded Assistant\nForecast Copilot"]
    RET --> ASSIST
    TOOL --> ASSIST

    ADAPTER --> AGENT["Read-only agent runtime"]
    RET --> AGENT
    TOOL --> AGENT
    POLICY["Deterministic policy\nallowlists / limits / termination"] --> TOOL
    POLICY --> AGENT

    ASSIST --> TRACE[("Redacted responses / traces")]
    AGENT --> TRACE
    CASES[("Versioned evaluation cases")] --> EVAL["Regression evaluation"]
    TRACE --> EVAL
```

### 12.1. Grounded LLM Release 1.5

- knowledge publishing принимает только разрешённые опубликованные документы и metadata;
- retrieval index воспроизводится полностью из versioned knowledge documents;
- model adapter не привязывает бизнес-логику к одному provider;
- typed read-only tools ограничивают sources, operations, result size и execution time;
- ответ содержит citations к документам, snapshots или выполненному запросу;
- при недостатке evidence ассистент явно отказывается;
- Forecast Copilot объясняет published predictions и детерминированные расчёты, включая период,
  версии источников, допущения и неопределённость;
- model, prompt, retrieval и tool contract проходят regression evaluation перед публикацией.

Provider/model, lexical/vector/hybrid retrieval, chunking/ranking и пороги evaluation:
`TBD — требуется ADR` после AI-1 baseline. Отдельная vector database не обязательна.

### 12.2. Agentic Release 2.0

- агент переиспользует общий read-only tool contract и получает дополнительные typed tools для
  поиска data product, чтения contract, проверки freshness/quality и объяснения результата;
- модель предлагает шаг, но deterministic runtime проверяет разрешение, schema, limits и timeout;
- run имеет явное состояние, максимальные шаги, time/token/cost budgets и termination conditions;
- trace хранит вход, решения, tool calls, bounded results, ошибки, стоимость, итог или handoff;
- state-changing действие блокируется и передаётся человеку без автоматического продолжения;
- workflow сравнивается с agent loop; если workflow не хуже, он остаётся production path.

**Вне scope Release 2.0:** autonomous state-changing tools, approve-then-resume, multi-agent
orchestration, долговременная персональная memory и прямой доступ модели к SQL, shell или
инфраструктуре.

## 13. Оркестрация, observability, quality, security и recovery

### Оркестрация

Airflow управляет только конечными workflows: ingestion, batch, backfill, reconciliation,
feature/scoring и maintenance. Долгоживущий streaming job запускается и контролируется отдельно.
Общий pipeline checklist вводится после повторения требований минимум в trip и weather pipelines;
собственный platform framework заранее не создаётся.

### Observability

Каждый run использует `pipeline_run_id`, structured logs и технические/бизнес-метрики. Целевые
dashboards покрывают throughput, lag, latency, errors, freshness, DQ, ресурсные пики, ClickHouse
latency, ML dataset health, а позже — LLM quality, token usage, cost и agent policy signals.
Prometheus/Grafana диагностируют состояние, но не исправляют данные.

### Data quality

Проверки усиливаются от ingestion к Silver и блокируют некорректный Gold/ML publication. Rejected
и quarantined records входят в reconciliation. ML gates отдельно проверяют point-in-time
correctness, split overlap, leakage, training/scoring parity и распределения.

### Security и secrets

Обычная конфигурация отделена от secret values. Runtime Contract называет secret keys и способ
передачи, но не хранит значения. AI traces проходят redaction; prompts и tools не получают raw
personal data, secrets или неограниченные выгрузки. Read-only policy и запреты проверяются вне
модели. Централизованные IAM/secrets platforms — вне обязательного scope.

### Recovery

- Raw повторно скачивается по manifest и служит началом пересборки;
- Bronze, Silver, Gold и ML datasets воспроизводятся по contracts, snapshots и run manifests;
- ClickHouse восстанавливается из lakehouse/predictions;
- streaming восстанавливает processing state из checkpoint, затем проходит reconciliation;
- knowledge index полностью пересобирается из published documents;
- для типовых отказов создаются runbooks и failure experiments;
- конкретные RPO/RTO сверх начальных targets фиксируются после измерений: `TBD — требуется ADR`.

## 14. Локальные runtime-профили

Минимальный Python package, lint, unit test и CI config образуют текущий **foundation baseline**, но
не являются отдельным именованным runtime-профилем Master Plan и поэтому не включены в таблицу.
Именованные профили ниже пока не реализованы.

Профиль появляется в Runtime Contract только тогда, когда его компоненты реализованы. После
первого измеримого прогона профиль получает resource budget CPU, RAM и storage со ссылкой на
версию machine profile. Все сервисы не обязаны работать постоянно; `full` нужен для интеграционной
демонстрации.

| Профиль | Целевой состав | Появление | Статус |
|---|---|---|---|
| `core` | PostgreSQL + MinIO | Этапы 1–2 | **Запланировано** |
| `batch` | core + Spark + Airflow | Этапы 2–3 | **Запланировано** |
| `streaming` | MinIO + Kafka + Spark Structured Streaming | Этап 5 | **Запланировано** |
| `analytics` | MinIO + ClickHouse + dashboard | Этап 7 | **Запланировано** |
| `ml` | MinIO + Spark + ML dataset consumer/scoring | Этапы 4–8 | **Запланировано** |
| `observability` | Prometheus + Grafana + exporters | Этапы 5–7 | **Запланировано** |
| `ai-eval` | Evaluation cases + adapter + runner | AI-1 | **Запланировано** |
| `ai-grounded` | ai-eval + retrieval + assistant + read-only tools | Release 1.5 | **Запланировано** |
| `agentic` | ai-grounded + agent runtime + additional read-only tools | Release 2.0 | **Запланировано** |
| `full` | Интеграционная демонстрация реализованных обязательных профилей | Каждый release | **Запланировано** |

Точные service composition, commands, ports, volumes, health checks и budgets не определяются этим
документом: `TBD — Runtime Contract и измерения соответствующего этапа`.

## 15. Целевой технологический стек

| Технология / подход | Назначение | Статус |
|---|---|---|
| Python | Ingestion, services, tooling и project package | **Используется сейчас** как минимальный package; расширяется по этапам |
| Pytest, Ruff, GitHub Actions | Unit checks, lint и CI | **Конфигурация используется сейчас**, успешный CI run не подтверждён |
| SQL и PostgreSQL | Раннее моделирование, SQL portfolio, optional CDC source | **Запланировано, этап 1**; не canonical lakehouse |
| MinIO / S3-compatible storage | Raw и object-storage слои | **Запланировано, этап 2** |
| Parquet | Колонночный формат Bronze/Silver/Gold на ранних этапах | **Запланировано, этап 2** |
| Spark Batch | Distributed transforms, backfill, Gold и features | **Запланировано, этапы 2–4** |
| Airflow | Конечные workflows | **Запланировано, этап 3** |
| Kafka | Replay delivery и buffering | **Запланировано, этап 5** |
| Spark Structured Streaming | Event-time windows, watermark, dedup | **Запланировано, этап 5** |
| Iceberg | Canonical snapshots, schema/partition evolution, convergence | **Запланировано, этап 6** |
| ClickHouse | Аналитический serving | **Запланировано, первый slice этап 2, полный этап 7** |
| Prometheus / Grafana | Metrics, dashboards и alerting | **Запланировано, этапы 5–7** |
| Docker Compose | Воспроизводимые локальные профили | **Запланировано по мере появления сервисов** |
| Простой baseline ML | Consumer acceptance test и batch demand forecast | **Запланировано, этап 8**; конкретная библиотека/модель не выбрана |
| Model API через adapter | LLM inference | **Запланировано, AI-1**; provider-neutral, provider не выбран |
| Retrieval | Grounding по published knowledge | **Запланировано, Release 1.5**; стратегия выбирается по evaluation |
| Отдельная vector database / local LLM | Возможное расширение после baseline | **Необязательно**, только при измеренной необходимости |
| Kubernetes, постоянный cloud cluster, multi-region HA | Production-scale deployment | **Вне обязательного scope** |
| Централизованные IAM/secrets, multi-tenancy, control plane | Enterprise platform capabilities | **Вне обязательного scope** |
| Online feature store, online model serving, model registry | Полный MLOps | **Вне обязательного scope** |
| Собственная GPU-инфраструктура, foundation-model training, обязательный fine-tuning | Model engineering | **Вне обязательного scope** |
| Autonomous write tools, multi-agent orchestration | Расширенная агентность | **Вне обязательного scope Release 2.0** |

Конкретные версии не фиксируются здесь; они принадлежат build/runtime manifests этапов. Перед
первым использованием и перед портфельным релизом основной стек сверяется с рыночным правилом из
§3.4. Наличие технологии в таблице не заменяет hands-on evidence:
настройку, integration test, metrics, failure/recovery scenario и объяснимые trade-offs.

## 16. Эволюция по релизам

```mermaid
flowchart LR
    NOW["Сейчас\nминимальный Python foundation"]
    R01["0.1 Foundation\nprofiling / contracts / SQL"]
    R02["0.2 Batch MVP\nRaw → Silver/Gold → ClickHouse"]
    R05["0.5 Reliable Batch\nAirflow / DQ / backfill"]
    R07["0.7 Streaming Beta\nReplay / Kafka / Streaming"]
    R09["0.9 Lakehouse + Operations\nIceberg / observability"]
    R10["1.0 Portfolio Release\nML datasets + batch predictions"]
    R15["1.5 Grounded LLM\nretrieval / citations / read-only tools"]
    R20["2.0 Agentic\nread-only agent / policies / traces"]

    NOW --> R01 --> R02 --> R05 --> R07 --> R09 --> R10 --> R15 --> R20
```

| Релиз | Архитектурный прирост | Независимый результат |
|---|---|---|
| Portfolio 1.0 | Полный batch/stream/lakehouse/serving контур, DQ, observability, recovery, versioned ML datasets и batch scoring | Законченная Big Data Platform без зависимости от AI |
| Grounded LLM 1.5 | Knowledge publishing, retrieval, provider-neutral adapter, citations/refusal, shared read-only tool contract и LLM evaluations | Проверяемый Grounded Assistant / Forecast Copilot |
| Agentic 2.0 | Agent state, typed tools, external policy enforcement, limits, traces, handoff и agent evaluations | Управляемый read-only Data Operations & Analytics Agent |

AI-этапы начинаются только после самостоятельного Release 1.0 и не обходят его contracts,
lineage, DQ и published products.

## 17. Архитектурные риски и компромиссы

| Риск / компромисс | Последствие | Архитектурная мера |
|---|---|---|
| Локальная машина ограничена по RAM/storage | Нельзя постоянно держать весь стек; benchmarks не равны production capacity | Профили, budgets, sequential demos, storage cleanup и честные ограничения |
| Исторический TLC вместо live feed | Streaming не доказывает реальную source integration | Явно называть replay симуляцией и тестировать event-time/failure semantics |
| Нет надёжного source event ID до profiling | Риск дублей и нестабильной идентичности | Separate source/event/fingerprint concepts; ADR до production path |
| At-least-once и bounded state | Поздний дубль может пережить streaming dedup | Финальная lakehouse reconciliation и переиздание закрытых периодов |
| Parquet до Iceberg | Два этапа storage architecture | Осознанная эволюция: ранний vertical slice, затем snapshots/evolution/convergence |
| ClickHouse производен | Дополнительная публикация и recovery path | Lakehouse остаётся truth; serving восстанавливается |
| Публичные данные ограничивают бизнес-выводы | Нельзя измерить availability, cancellations, wait time и profit | Явные границы и нормативные, а не фактические, сценарии |
| Temporal leakage и DST | Завышенная ML quality и неверные labels | Point-in-time contract, chronological splits и DST contract tests |
| Provider/model volatility | Cost/latency/quality меняются | Provider-neutral adapter, versioned prompts и regression evals |
| Retrieval poisoning / prompt injection | Неподтверждённые ответы или попытка расширить permissions | Published knowledge boundary, citations, deterministic policy и redaction |
| Agent loops | Лишние calls, стоимость и non-termination | Workflow comparison, hard limits, termination и human handoff |
| Документация опережает реализацию | Целевая схема воспринимается как работающая | Статусы, project-status как источник выполнения и регулярная сверка |

## 18. Решения, требующие ADR

Ниже перечислены решения, которые этот обзор намеренно не принимает.

| Решение | Статус | Нужные данные / причина |
|---|---|---|
| Конкретный TLC месяц, source URLs, лицензии и correction policy | `TBD — требуется ADR` | Проверка доступности, лицензии, checksum и повторных публикаций |
| Формирование `source_record_id`, `event_id` и versioned `business_fingerprint` | `TBD — требуется ADR` | Profiling реальных Parquet files и поиск authoritative source ID |
| Временная семантика source fields и DST edge cases | `TBD — требуется ADR` | Profiling timestamps и contract tests |
| Границы валидной поездки и DQ severity/actions | `TBD — требуется ADR` | Распределения nulls, dates, amounts, distances и duplicates |
| Raw storage layout, retention, supersession и cleanup | `TBD — требуется ADR` | Объёмы, повторные source versions и storage budget |
| Формальное утверждение source-of-truth и publication boundaries | `TBD — требуется ADR` | Контракты Silver/Gold/serving и recovery scenarios |
| Weather provider и forecast availability contract | `TBD — требуется ADR` | License, coverage, historical/forecast timestamps и missingness |
| Transport hub source и zone-to-hub mapping | `TBD — требуется ADR` | Публичный справочник, versioning и правила близости |
| Kafka topic/partition/retention и serialization strategy | `TBD — требуется ADR` | Target load, ordering key и benchmark; имена topics заранее не задаются |
| Watermark, state-retention, sink semantics и batch/stream convergence | `TBD — требуется ADR` | Late-event profiling и шесть failure scenarios этапа 5 |
| Iceberg catalog, partition evolution, compaction и snapshot retention | `TBD — требуется ADR` | Query/access patterns и file-size benchmarks |
| ClickHouse physical model и atomic publication protocol | `TBD — требуется ADR` | Five key queries, latency benchmark и failure recovery |
| Holiday calendar jurisdiction/version/coverage и feature inclusion | `TBD — требуется ADR` | Источник календаря, coverage report и ablation result |
| Baseline model algorithm и acceptance thresholds | `TBD — требуется ADR` | Naive baseline, temporal validation, MAE/RMSE slices |
| Service metric для потребности в машинах и revenue target definition | `TBD — требуется ADR` | Подтверждённые business definitions и доступные public fields |
| Runtime profile ports, health checks и resource budgets | `TBD — Runtime Contract / ADR` | Реализованный профиль и baseline measurements |
| Model provider/configuration и data policy | `TBD — требуется ADR` | Availability, structured outputs, privacy, latency и cost baseline |
| Retrieval strategy, index technology, chunking и ranking | `TBD — требуется ADR` | Evaluation lexical/vector/hybrid alternatives |
| LLM/agent evaluation thresholds | `TBD — требуется ADR` | Первый versioned baseline до оптимизации |
| Workflow или agent loop как production path | `TBD — требуется ADR` | Сравнение task success, calls, policy, latency и cost |
| Trace retention/redaction и AI cost budgets | `TBD — требуется ADR` | Threat model, storage budget и evaluation measurements |

## 19. Критерии актуализации документа

Architecture Overview пересматривается, когда:

- новый компонент впервые реализован или изменил статус;
- ADR меняет границу, источник истины, контракт или responsibility компонента;
- Master Plan получает новую версию или меняет обязательный scope/порядок релизов;
- profiling/benchmark заменяет `TBD` подтверждённым решением;
- появляется новый обязательный runtime profile;
- меняется high-risk boundary: event identity, lakehouse, serving, ML prediction, AI tool policy;
- фактическая структура репозитория расходится с описанной целевой эволюцией;
- готовится release tag 1.0, 1.5 или 2.0;
- начинается активная подготовка к собеседованиям и актуальная выборка вакансий показывает
  существенное изменение требований к целевой роли.

При обновлении необходимо сверить текущий код, `project-status.md`, действующие ADR, contracts,
manifests и tests; обновить дату и версию документа; сохранить различие между реализованным,
запланированным, нерешённым и исключённым. Изменение цели, обязательного scope, source of truth,
основных data products или критериев релизов требует новой версии Master Plan, а не только правки
этого обзора.

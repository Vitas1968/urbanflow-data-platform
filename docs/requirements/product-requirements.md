# UrbanFlow — Product Requirements

| Параметр | Значение |
|---|---|
| Версия | 1.1 |
| Статус | актуальные продуктовые требования |
| Дата | 2026-12-02 |
| Владелец порядка и приоритетов | [Master Plan v1.7](../urbanflow-data-platform-master-plan-v1.7.md) |
| Источник фактического состояния | [Project Status](../project-status.md) |

[← Master Plan](../urbanflow-data-platform-master-plan-v1.7.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Source Catalog →](../data/source-catalog.md)

## Назначение

Документ определяет бизнес-цель, пользователей, обязательный и необязательный продуктовый scope
UrbanFlow. Он отвечает на вопрос **что должна дать система**, но не описывает устройство
компонентов, физические схемы, учебную последовательность или текущий статус реализации.

Источники определяются в [Source Catalog](../data/source-catalog.md), публикуемые наборы —
в [Data Product Catalog](../data/data-product-catalog.md), архитектурный способ реализации —
в [Architecture Overview](../architecture/urbanflow-architecture-overview-v0.2.md), измеримые
свойства — в [Non-functional Requirements](non-functional-requirements.md).

## Цель продукта

Спроектировать и реализовать production-like платформу обработки данных городского транспорта, которая принимает исторические и потоковые события поездок, надёжно обрабатывает их в batch- и streaming-режимах, хранит канонические данные в lakehouse, контролирует их качество и публикует аналитические, ML- и AI-ready data products с измеримыми требованиями к корректности, свежести, воспроизводимости, производительности, безопасности и восстановлению после отказов.

Итог развивается по трём самостоятельным рубежам:

1. **Portfolio Release 1.0** — законченная Big Data Platform с ML-ready продуктами и batch inference;
2. **Grounded LLM Release 1.5** — проверяемый LLM-ассистент, отвечающий по опубликованным данным и документации;
3. **Agentic Release 2.0** — управляемый read-only агент, который планирует аналитическую задачу, вызывает разрешённые инструменты и сохраняет трассу выполнения.

Ни LLM, ни агент не становятся источником истины: они работают поверх версионированных data products, contracts и quality metadata. Итогом должен стать не набор контейнеров и AI-демо, а связная система с доказуемыми инженерными свойствами.

## Бизнес-сценарий и потребители

Воображаемый заказчик — mobility-компания, выполняющая городские поездки. UrbanFlow является её внутренней data-платформой.

### Потребители данных

**Аналитики и менеджеры** используют исторические витрины для анализа:

- числа поездок по времени и районам;
- валовой начисленной суммы и среднего чека;
- популярных маршрутов;
- пикового спроса;
- влияния погоды;
- аномальных поездок;
- качества и свежести данных.

**Операционный центр** использует близкие к реальному времени показатели:

- текущего спроса по зонам;
- числа событий в окнах 5–15 минут;
- задержки обработки;
- Kafka consumer lag;
- доли ошибочных и опоздавших событий;
- состояния основных процессов.

**Data Scientists и ML Engineers** используют подготовленные и версионированные наборы данных для:

- прогнозирования спроса по зоне и часу;
- экспериментов с прогнозированием длительности поездки;
- поиска аномальных поездок;
- проверки новых feature definitions без повторной ручной подготовки исходных данных.

**Операционные потребители ML-результатов** используют прогноз спроса и вероятные пики для планирования транспорта по зонам. После стабилизации этого сценария система рассчитывает рекомендуемую потребность в машинах по зоне и часу из прогноза спроса, прогнозной или исторической длительности поездки и явно зафиксированной целевой метрики обслуживания. Это нормативный план потребности, а не утверждение о фактическом числе свободных машин или фактическом дефиците: последнее требует отдельного источника диспетчерских данных. Прогноз валовой начисленной суммы по `total_amount` может дополнять сценарий ожидаемым денежным объёмом, но не интерпретируется как прибыль или чистый доход компании.

**Аналитики и инженеры через Grounded UrbanFlow Assistant** задают вопросы о data products, качестве, lineage, агрегатах и опубликованных прогнозах. В сценарии Forecast Copilot ассистент получает через разрешённые инструменты готовый прогноз спроса, определяет вероятные пиковые часы и зоны, объясняет расчёт рекомендуемой потребности в машинах, а после появления отдельного ML data product — прогноз валовой начисленной суммы. Число в ответе должно происходить из опубликованного prediction или детерминированного сценарного расчёта; ассистент указывает период, версии источников, допущения и неопределённость, а не создаёт неподтверждённый числовой прогноз сам.

**Data Operations через UrbanFlow Data Operations & Analytics Agent** выполняет ограниченные read-only сценарии: находит нужный data product, проверяет freshness и quality metadata, строит безопасный аналитический запрос, объясняет результат и предлагает следующий шаг. Если сценарий требует изменения данных, инфраструктуры или конфигурации, обязательный Release 2.0 блокирует действие и выполняет human handoff без автоматического продолжения. Approve-then-resume flow, в котором человек разрешает действие и агент продолжает выполнение, не входит в обязательный Release 2.0.

Обязательный ML use case Release 1.0 — прогноз количества поездок для выбранной зоны на следующий час. UrbanFlow доводит этот сценарий от канонических данных до batch predictions. Обязательный LLM use case Release 1.5 — grounded ответы по данным и документации платформы. Обязательный agent use case Release 2.0 — read-only исследование состояния и показателей платформы через ограниченные инструменты.

### Реалистичное ограничение источников

NYC TLC предоставляет исторические файлы, а не настоящий live-feed. Поэтому Event Replay Service в проекте является управляемым заменителем операционного сервиса поездок.

Публичные TLC-файлы описывают завершённые зарегистрированные поездки и не содержат фактическую
доступность машин, их текущие координаты, ожидание, отмены, невыполненные запросы, внутренние
расходы или прибыль. Публичные месячные агрегаты активного парка не восстанавливают эти показатели
по зоне и часу.

В реальной системе события поступали бы от transactional ride service. В UrbanFlow историческая
запись преобразуется в событие с исходным `event_time`; стабильный `event_id` назначается только
по контракту, утверждённому после profiling, поскольку TLC не публикует авторитетный trip ID.

Проект обязан честно называть streaming-path симуляцией production-потока, а не реальной интеграцией с транспортной компанией.

## Обязательный scope

### Portfolio Release 1.0 — Big Data Engineering

- Python;
- SQL и PostgreSQL;
- MinIO/S3-compatible storage;
- Parquet;
- Spark Batch;
- Airflow;
- Kafka;
- Spark Structured Streaming;
- Iceberg;
- ClickHouse;
- Data Quality;
- Prometheus и Grafana;
- Docker Compose;
- tests и CI;
- единый версионированный Runtime Contract локальных профилей и configuration validation;
- secret boundary без хранения значений секретов в Git, логах и публикуемых артефактах;
- измеримые resource budgets CPU, RAM и storage для обязательных профилей;
- reusable pipeline template/checklist, применённый минимум к двум pipelines;
- benchmarks, ADR и runbooks;
- ML-ready feature/label pipeline;
- основной training dataset с предварительной целью покрытия 12 последовательных месяцев,
  подтверждаемой benchmark после обработки первого месяца;
- versioned training и scoring datasets;
- dataset card, baseline validation и reproducible batch scoring;
- lightweight experiment and model tracking после первого baseline (MLflow): параметры,
  метрики, dataset version, Git SHA и model artifact.

### Grounded LLM Release 1.5 — Applied LLM Engineering

- provider-neutral model adapter минимум для одного model API;
- versioned prompts и structured outputs;
- knowledge publishing и воспроизводимый retrieval index;
- сравнение lexical, vector и hybrid retrieval; для выбранного vector/hybrid варианта — versioned embedding contract с моделью, версией, размерностью и правилами нормализации;
- grounded answers, citations и refusal behavior;
- общий `UrbanFlow Read-Only Data Tool Contract`, используемый ассистентом и агентом;
- versioned LLM evaluation dataset и regression pipeline;
- tracing, redaction, latency, token и cost accounting;
- threat model, ADR, runbook и отдельный demo.

### Agentic Release 2.0 — AI Agent Engineering

- ограниченный UrbanFlow Data Operations & Analytics Agent;
- переиспользование `UrbanFlow Read-Only Data Tool Contract`, дополнительные типизированные read-only tools и policy enforcement вне модели;
- явное состояние, termination conditions, limits и budgets;
- human handoff/blocking без автоматического продолжения для state-changing действий;
- versioned agent evaluation dataset;
- execution traces, failure taxonomy и AgentOps dashboard;
- regression, security и recovery scenarios;
- отдельные docs, cost report и demo.

## Необязательный scope

Только после завершения релиза, от которого зависит расширение:

- Kubernetes;
- централизованный secrets manager и полноценная IAM platform;
- production multi-tenancy, self-service portal и platform control plane;
- Debezium и полноценный CDC;
- постоянно работающий cloud cluster;
- multi-region/high availability;
- сложный UI;
- дополнительные предметные области;
- enterprise data catalog;
- enterprise security/governance в полном объёме;
- online feature store;
- production model serving;
- model registry и полноценный MLOps pipeline;
- глубокий подбор и оптимизация ML-моделей;
- обучение foundation-модели с нуля;
- fine-tuning как обязательная часть решения;
- собственная GPU-инфраструктура и оптимизация model serving;
- локальная LLM и отдельная vector database, если baseline не доказал их необходимость;
- сравнение нескольких коммерческих providers ради самого сравнения;
- multi-agent orchestration;
- долговременная персональная memory;
- multimodal input;
- автономные state-changing tools;
- approve-then-resume flow для state-changing действий.

## Сознательные исключения и ограничения

- не начинать с Kubernetes;
- не строить multi-tenancy, self-service control plane или централизованную IAM/secrets platform в обязательном Release 1.0;
- не создавать pipeline framework до подтверждённого повторения требований минимум в двух pipelines;
- не добавлять Hadoop только ради резюме;
- не запускать все сервисы постоянно;
- не строить сложный API или UI до стабильных pipelines;
- не подключать источники, отсутствующие в утверждённом Source Catalog, до обоснования use case;
- не хранить сотни гигабайт без manifest и cleanup policy;
- не объявлять exactly-once без доказательства всей цепочки;
- не считать количество технологий мерой качества проекта;
- не переносить feature logic в notebook;
- не использовать будущие данные в features;
- не реализовывать training и scoring features двумя независимыми кодовыми путями;
- не превращать Big Data Engineering roadmap в соревнование по качеству ML-модели;
- не подбирать benchmark targets после получения результата без ADR;
- не начинать AI-этапы до самостоятельного Portfolio Release 1.0;
- не выдавать fluent response за корректный без evaluation;
- не давать модели прямой неограниченный доступ к lakehouse, SQL, shell или инфраструктуре;
- не хранить секреты и чувствительные данные в prompts или traces;
- не добавлять vector database, agent framework, memory или multi-agent слой без измеренной необходимости;
- не использовать LLM-as-a-judge как единственную проверку критических фактов и permissions;
- не разрешать агенту менять данные или инфраструктуру в обязательном Release 2.0;
- не скрывать provider, prompt, context, tool calls и стоимость за невоспроизводимым demo.

## Правило выбора инфраструктуры и провайдеров

Проект в первую очередь использует воспроизводимый локальный runtime. Серверы, облачные
вычисления, object storage и внешние model API подключаются только когда они нужны текущему
этапу или подтверждённому сценарию; постоянный cloud cluster не является предварительным
условием проекта.

Если внешний ресурс необходим, российский сервер, облачное хранилище или LLM-провайдер может быть
выбран наравне с зарубежным вариантом, если он бесплатен либо его совокупная стоимость ниже или
сопоставима с сопоставимым зарубежным решением. Сравнение учитывает не только тариф, но и лимиты,
минимальные платежи, хранение, трафик, доступность, latency, квоты API, стоимость эксплуатации и
условия бесплатного использования.

Цена не является единственным критерием. Выбранный вариант также должен удовлетворять требованиям
к безопасности, границам секретов, доступности, совместимости API, воспроизводимости, требуемым
проверкам и сохранению профессионально значимых core-технологий проекта. Российский провайдер не
заменяет обязательную рыночную технологию только по признаку страны происхождения.

Конкретный выбор фиксируется в ADR или ТЗ перед первым использованием. В записи указываются
рассмотренные альтернативы, дата и условия сравнения цены, ограничения бесплатного тарифа или
квот, регион и границы хранения данных, версия/API, риски lock-in и допустимый путь замены.

### Предварительный рыночный срез российских провайдеров

Срез выполнен 03.12.2026 и является ориентиром для последующего выбора, а не утверждённым
провайдером или ценовым обязательством. Тарифы, квоты и условия необходимо перепроверить в
момент появления соответствующего этапа и перед оплатой.

- **Вычисления и серверы.** Yandex Compute Cloud публикует конфигурации от 1 659 ₽/мес. для
  2 vCPU/2 ГБ и от 2 513 ₽/мес. для 2 vCPU/2 ГБ с SSD; Selectel публикует Standard от
  948,50 ₽/мес., HighFreq от 1 809,79 ₽/мес. и GPU Line от 21 999,36 ₽/мес. Cloud.ru и
  MWS остаются кандидатами для более управляемого enterprise-стека; сопоставимую стоимость
  нужно считать по конкретной конфигурации. Источники: [Yandex Compute](https://yandex.cloud/ru/services/compute),
  [Selectel Cloud Servers](https://selectel.ru/services/cloud/servers/?section=prices),
  [Cloud.ru VM](https://cloud.ru/docs/virtual-machines/ug/topics/pricing), [MWS Cloud](https://mws.ru/cloud/).
- **Object Storage.** Для Cloud.ru Evolution Object Storage опубликованы ориентиры 1,1346
  ₽/ГБ·мес. для однозонного S3, 0,97905 ₽ для холодного и 0,489525 ₽ для ледяного класса.
  Yandex Object Storage предоставляет S3 API, бесплатные первые 1 ГБ и 100 000 операций в
  месяц; Selectel предлагает pay-as-you-go S3, бесплатный входящий и внутренний трафик,
  API/Terraform и хранение данных в трёх экземплярах. Цена одного гигабайта не заменяет
  сравнение репликации, запросов и исходящего трафика. Источники: [Cloud.ru Object Storage](https://cloud.ru/documents/tariffs/evolution/object-storage),
  [Yandex Object Storage](https://yandex.cloud/ru/services/storage), [Selectel S3](https://selectel.ru/services/cloud/storage/).
- **LLM API.** GigaChat предоставляет физлицам 365 млн бесплатных токенов на 12 месяцев,
  но freemium разрешён только для личного некоммерческого использования; новые платные
  пакеты через прежний API после 01.11.2026 не подключаются, а корпоративный путь перенесён
  на Cloud.ru. Yandex AI Studio поддерживает API к собственным и сторонним моделям; для
  DeepSeek V4 Flash опубликован пример 0,3 ₽ за 1 000 входящих и 0,5 ₽ за 1 000 исходящих
  токенов. Cloud.ru и MWS GPT Model Hub рассматриваются как дополнительные корпоративные
  варианты после проверки актуального каталога и договора. Источники: [GigaChat для физлиц](https://developers.sber.ru/docs/ru/gigachat/tariffs/individual-tariffs),
  [коммерческое использование GigaChat](https://developers.sber.ru/docs/ru/gigachat/tariffs/commercial),
  [Yandex AI Studio](https://yandex.cloud/ru/blog/yandex-ai-studio-deepseek-v4-flash).

Предварительное рабочее направление для UrbanFlow: до завершения локального baseline не
покупать облачные ресурсы; для первого внешнего пилота сравнить Yandex Cloud и Selectel на
одинаковой конфигурации VM + S3; LLM подключать только через provider-neutral adapter и
сначала сравнить GigaChat (личный учебный режим) с Yandex AI Studio. Аренда GPU и постоянный
cloud cluster не являются базовым вариантом и требуют отдельного измеренного обоснования.

## Управление изменениями

Изменение бизнес-сценария, обязательного scope или границ релизов требует проверки влияния на
Master Plan, каталоги данных, архитектуру, NFR и критерии приёмки. Новая функция не считается
обязательной, пока она не зафиксирована здесь и не включена в roadmap.

---

[← Master Plan](../urbanflow-data-platform-master-plan-v1.7.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Source Catalog →](../data/source-catalog.md)

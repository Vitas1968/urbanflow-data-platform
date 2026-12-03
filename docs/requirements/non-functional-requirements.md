# UrbanFlow — Non-functional Requirements

| Параметр | Значение |
|---|---|
| Версия | 1.1 |
| Статус | актуальные NFR, SLO и системные инварианты |
| Дата | 2026-12-02 |
| Архитектура | [Architecture Overview v0.2](../architecture/urbanflow-architecture-overview-v0.2.md) |
| Проверка | [Benchmark and Evaluation Protocol](../quality/benchmark-and-evaluation.md) |

[← Architecture Overview](../architecture/urbanflow-architecture-overview-v0.2.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Learning Plan →](../learning/learning-plan.md)

## Назначение

Документ определяет измеримые требования к корректности, производительности, временной семантике,
локальному runtime, безопасности, восстановлению и ресурсам. Значения являются начальными целями,
пока baseline не подтвердил их достижимость. Разрешённая процедура измерения и пересмотра
определена в [Benchmark and Evaluation Protocol](../quality/benchmark-and-evaluation.md).

## SLO и системные инварианты

### Инварианты корректности

Эти требования обязательны независимо от производительности оборудования:

- повторная доставка события не изменяет итоговую валовую начисленную сумму второй раз;
- повторный backfill того же периода даёт эквивалентный результат;
- каждая опубликованная строка трассируется до источника и `pipeline_run_id`;
- невалидная запись не попадает в финальную Gold-витрину;
- rejected и quarantined records входят в reconciliation;
- закрытый период можно воспроизвести из Raw;
- ClickHouse можно восстановить из lakehouse;
- late-event policy описана и покрыта тестами;
- несовместимое изменение схемы обнаруживается до публикации;
- training dataset полностью воспроизводится по manifest;
- ни один признак не использует данные, появившиеся после `feature_time`;
- train, validation и test разделены по времени без пересечения;
- изменение feature contract создаёт новую версию dataset;
- каждая prediction трассируется до model, feature, scoring dataset и source snapshot versions;
- training и scoring используют одну реализацию feature definitions.

### Начальные performance targets

Это исходные цели для контрольной локальной машины. До первого benchmark создаётся версионированный паспорт машины, содержащий модель и число ядер CPU, объём RAM, тип и доступный объём диска, ОС, лимиты Docker/Spark, режим питания и версии основных компонентов. Каждый локальный benchmark ссылается на версию этого паспорта.

После первого baseline targets могут быть изменены один раз через ADR с объяснением причин. Stretch target не является блокирующим условием Portfolio Release 1.0.

| Метрика | Начальная цель |
|---|---:|
| Streaming throughput | не менее 1 000 events/s стабильно |
| Stretch streaming throughput | 10 000 events/s с документированными ограничениями |
| Streaming end-to-end latency | p95 не более 60 секунд при baseline load |
| Recovery streaming job | не более 5 минут после рестарта процесса |
| ClickHouse latency | p95 не более 2 секунд для пяти ключевых запросов |
| Duplicate effect | 0 повторно учтённых событий в контрольном тесте |
| Injected DQ violations | 100% обнаружены до финальной публикации |
| Backfill reproducibility | одинаковый business result и reconciliation checksum |
| ML dataset reproducibility | одинаковые строки и dataset checksum по одному manifest |
| Leakage control | 0 нарушений в обязательном point-in-time test suite |
| Prediction reproducibility | scoring run воспроизводится по prediction manifest |

Границы контрольных проверок:

- `Duplicate effect = 0` означает отсутствие повторного влияния одного `event_id` на финальные Silver/Gold и закрытые batch-витрины в заданных сценариях повторной доставки, batch/stream replay и reconciliation. Для provisional streaming-витрин отдельно измеряется поведение дубля после истечения state-retention window;
- `Injected DQ violations = 100%` относится к конечному версионированному набору заранее определённых и искусственно внедрённых нарушений, а не к обещанию обнаружить любой неизвестный дефект данных;
- `Leakage control = 0` относится к обязательному версионированному point-in-time test suite и не заменяет анализ новых feature definitions;
- бизнес-дубликат и технический дубль по `event_id` измеряются раздельно.

Batch duration фиксируется для 1, 10 и 50 млн записей после появления воспроизводимого Spark benchmark. Цель 100+ млн является portfolio-scale экспериментом, а не условием разработки каждой функции.

### Инварианты локального runtime

- единый версионированный Runtime Contract описывает каждый обязательный локальный профиль после его появления: состав сервисов и зависимостей, обязательные и необязательные ключи конфигурации, безопасные значения по умолчанию, правила валидации, порты, volumes, health checks и команды запуска, остановки и восстановления;
- контракт называет секретные ключи и способ их передачи, но не содержит их значений; секреты не попадают в Git, образы, manifests, логи, benchmark reports и demo artifacts;
- отсутствующая или невалидная обязательная конфигурация обнаруживается до начала обработки данных и завершается диагностируемой ошибкой;
- для каждого обязательного профиля после baseline фиксируется ресурсный бюджет CPU, RAM и storage, версия паспорта контрольной машины и фактические пики потребления; превышение не скрывается увеличением лимита без измерения и объяснения;
- новые production pipelines следуют одному короткому checklist/template для конфигурации, `pipeline_run_id`, structured logs, metrics, retries, идемпотентности, tests, DQ/failure handling и runbook; отклонения документируются, но общий framework не создаётся без повторяющейся подтверждённой необходимости.

### Инварианты LLM и agent layer

- содержательный ответ по данным содержит ссылки на использованные документы, snapshots или выполненный запрос;
- неподтверждённое утверждение не представляется как факт; при недостатке контекста система явно отказывается отвечать;
- SQL выполняется только через read-only tool, ограниченный allowlist схем, операций, объёма результата и времени;
- секреты, raw personal data и неограниченные выгрузки не попадают в prompt, trace или evaluation artifacts;
- каждый ответ трассируется до model configuration, prompt version, context versions и evaluation version;
- изменение model, prompt, retrieval или tool contract запускает regression evaluation до публикации;
- обязательный Release 2.0 не содержит автономных state-changing tools;
- действия, требующие записи или внешнего эффекта, блокируются и передаются человеку;
- prompt injection в данных или документах не расширяет полномочия модели и не меняет tool policy.

## Временная семантика

Временные правила являются частью data contract:

- исходные timestamps NYC TLC интерпретируются в `America/New_York`;
- в каноническом Silver время хранится в UTC;
- исходное локальное время сохраняется при необходимости аудита;
- `event_time` поездки — время посадки;
- `processing_time` — время обработки streaming job;
- `feature_time` — момент, на который формируется состояние признаков;
- `label_time` — начало прогнозируемого интервала;
- данные с availability time позже `feature_time` не могут использоваться как признаки;
- ретроспективный join с наблюдавшейся погодой выполняется по часу посадки в локальной зоне
  Нью-Йорка;
- погодный признак будущего scoring использует только forecast snapshot с `issued_at` не позже
  `feature_time`; историческое наблюдение постфактум не подменяет такой прогноз;
- prediction horizon «следующий час» определяется как следующий абсолютный 60-минутный интервал в UTC;
- локальные календарные признаки содержат UTC offset и признак повторного часа (`fold` или эквивалент);
- `local_hour`, `day_of_week` и `is_weekend` вычисляются в `America/New_York` для прогнозируемого интервала;
- `is_holiday` и связанные признаки используют календарь с зафиксированными юрисдикцией, версией и coverage; отсутствие даты в таком календаре не заменяется предположением о празднике;
- при весеннем переходе не создаётся искусственный label для несуществующего локального часа;
- при осеннем переходе два одинаково названных локальных часа считаются разными UTC-интервалами и не объединяются;
- неоднозначные и отсутствующие DST-интервалы покрываются отдельными contract tests;
- watermark и максимально допустимое опоздание фиксируются в streaming ADR.

## Локальные runtime-профили

```text
core:           PostgreSQL + MinIO
batch:          core + Spark + Airflow
streaming:      MinIO + Kafka + Spark
analytics:      MinIO + ClickHouse + dashboard
ml:             MinIO + Spark + ML dataset consumer
ai-eval:        evaluation-case seed + model adapter + evaluation runner
ai-grounded:    ai-eval + retrieval + Grounded Assistant
agentic:        ai-grounded + read-only tools + agent runtime
observability:  Prometheus + Grafana + exporters
full:           интеграционная демонстрация
```

Все сервисы не должны постоянно работать одновременно. Full-профиль предназначен для интеграционной проверки и демонстрации.

После появления обязательного профиля он добавляется в единый Runtime Contract, а после первого измеримого прогона для него фиксируется ресурсный бюджет. Это документация и проверяемые ограничения локального запуска, а не отдельный orchestration layer. До появления профиля его раздел контракта и бюджет не проектируются заранее.

## Ресурсные бюджеты и хранение

Паспорт контрольной машины описывает доступную мощность host, но не является бюджетом workload. После первого baseline каждый обязательный локальный профиль получает отдельный версионированный resource budget:

- профиль и версия Runtime Contract;
- ожидаемый объём данных и допустимый параллелизм;
- настроенные лимиты CPU и RAM;
- плановый storage footprint, временный spill и safety reserve;
- фактические peak/steady-state measurements;
- поведение при превышении и recovery path.

Бюджет выводится из измерений и ограничений текущей машины. Он не выдаётся за production capacity planning и не увеличивается молча после неудачного прогона: изменение фиксируется новой версией с причиной.

Плановый data-volume масштабируется ступенчато: один месяц TLC для Foundation и первого
измеримого pipeline, затем предварительно 12 последовательных месяцев для основного ML-baseline
Release 1.0. Переход к 12 месяцам выполняется только после фиксации peak RAM, storage, spill и
duration месячного baseline. Изменение этой цели требует ADR с фактическими измерениями;
24 месяца остаются необязательным экспериментом.

До масштабных прогонов создаётся storage budget:

```text
Raw
+ Bronze
+ Silver
+ Gold
+ ML datasets
+ AI knowledge indexes
+ evaluation datasets and reports
+ redacted execution traces
+ Kafka retention
+ checkpoints
+ Spark temporary spill
+ Docker images and volumes
+ safety reserve
```

Обязательны:

- manifest загруженных файлов;
- retention policy;
- cleanup procedure;
- disk usage dashboard;
- безопасный low-disk alert;
- возможность повторно скачать Raw по manifest;
- token и денежный budget для каждого AI evaluation run;
- retention и redaction policy для prompts, responses и traces;
- возможность полностью пересобрать knowledge index из опубликованных документов.

Проект стартует на имеющейся локальной машине. Покупка сервера или постоянного облачного кластера не является предварительным условием.

## Управление изменениями

Изменение SLO, временной семантики, safety boundary или системного инварианта требует ADR с
baseline, причиной, риском и сценарием повторной проверки. Ресурсный бюджет нового профиля
фиксируется после первого измеримого прогона и не выводится только из мощности контрольной машины.

---

[← Architecture Overview](../architecture/urbanflow-architecture-overview-v0.2.md) ·
[Индекс](../../INDEX.md) ·
[Далее: Learning Plan →](../learning/learning-plan.md)
